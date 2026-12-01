#!/usr/bin/env python3
"""Audit AURA App Creator JSON projects before exporting their files.

This tool never executes generated code and never writes project files.
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import PurePosixPath
from typing import Any

MAX_FILES, MAX_FILE_BYTES, MAX_TOTAL_BYTES = 25, 500_000, 8_000_000
BLOCKED_SUFFIXES = {".exe", ".dll", ".msi", ".bat", ".cmd", ".ps1", ".com", ".scr", ".lnk"}
RESERVED = re.compile(r"^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?$", re.IGNORECASE)
SECRET_PATTERNS = [
    ("possible API key", re.compile(r"""(?i)\b(api[_-]?key|secret[_-]?key)\s*[:=]\s*['"][^'"]{8,}""")),
    ("possible private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("possible token", re.compile(r"""(?i)\b(access[_-]?token|refresh[_-]?token)\s*[:=]\s*['"][^'"]{8,}""")),
]

def validate_path(raw: Any) -> str | None:
    if not isinstance(raw, str) or not raw or "\\" in raw:
        return "invalid or empty relative path"
    if raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        return "absolute path is not allowed"
    parts = raw.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return "empty, dot, or parent path segment is not allowed"
    for part in parts:
        if any(ord(ch) < 32 for ch in part) or any(ch in '<>:"|?*' for ch in part):
            return "path contains forbidden characters"
        if part.endswith((".", " ")) or RESERVED.match(part):
            return "path contains a Windows-reserved name"
    if PurePosixPath(raw).suffix.lower() in BLOCKED_SUFFIXES:
        return "executable or installer script is not allowed"
    return None

def audit(project: Any) -> list[str]:
    issues: list[str] = []
    if not isinstance(project, dict):
        return ["project must be a JSON object"]
    if not isinstance(project.get("name"), str) or not project["name"].strip():
        issues.append("project name is missing")
    files = project.get("files")
    if not isinstance(files, list) or not files:
        return issues + ["files must be a non-empty array"]
    if len(files) > MAX_FILES:
        issues.append(f"too many files: {len(files)} (maximum {MAX_FILES})")
    seen: set[str] = set()
    total = 0
    for index, item in enumerate(files):
        label = f"files[{index}]"
        if not isinstance(item, dict):
            issues.append(f"{label}: entry must be an object")
            continue
        path, content = item.get("path"), item.get("content")
        error = validate_path(path)
        if error:
            issues.append(f"{label}: {error}: {path!r}")
            continue
        key = path.casefold()
        if key in seen:
            issues.append(f"{label}: duplicate path (case-insensitive): {path}")
        seen.add(key)
        if not isinstance(content, str):
            issues.append(f"{label}: content must be text: {path}")
            continue
        size = len(content.encode("utf-8"))
        total += size
        if size > MAX_FILE_BYTES:
            issues.append(f"{label}: file exceeds 500 KB: {path}")
        for description, pattern in SECRET_PATTERNS:
            if pattern.search(content):
                issues.append(f"{label}: {description} detected in {path}")
    if total > MAX_TOTAL_BYTES:
        issues.append(f"project exceeds 8 MB total ({total} bytes)")
    return issues

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_json", help="Path to project JSON, or - for stdin")
    args = parser.parse_args()
    try:
        raw = sys.stdin.read() if args.project_json == "-" else open(args.project_json, encoding="utf-8").read()
        issues = audit(json.loads(raw))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if issues:
        print("AURA project audit: REVIEW REQUIRED")
        for issue in issues:
            print(f"- {issue}")
        return 1
    print("AURA project audit: PASS (static checks only; code was not executed)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
