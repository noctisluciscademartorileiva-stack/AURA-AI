"""Explicit-source research ingestion; no silent crawling or hidden training."""
from pathlib import Path
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.parse import urlparse
import ipaddress
import socket
import re
import html
from .AURA_MEMORY import MEMORY

def ingest_text(text, source="user-provided text", domain="general"):
    return {"memory_id": MEMORY.add(text, source, domain), "characters": len(text)}

def ingest_file(path, domain="general"):
    p = Path(path).expanduser().resolve()
    if not p.is_file() or p.stat().st_size > 20_000_000:
        raise ValueError("File missing or larger than 20 MB.")
    suffix=p.suffix.lower()\n    if suffix in (".txt", ".md", ".csv", ".json", ".xml", ".html", ".htm"):\n        text=p.read_text(encoding="utf-8")\n        if suffix in (".html", ".htm"):\n            text=html.unescape(re.sub(r"<script[\\s\\S]*?</script>|<style[\\s\\S]*?</style>|<[^>]+>"," ",text,flags=re.I))\n    elif suffix == ".pdf":\n        try: from pypdf import PdfReader\n        except ImportError as exc: raise RuntimeError("Install the documents extra to read PDFs.") from exc\n        text="\\n".join(page.extract_text() or "" for page in PdfReader(str(p)).pages)\n    elif suffix == ".docx":\n        try: from docx import Document\n        except ImportError as exc: raise RuntimeError("Install the documents extra to read DOCX files.") from exc\n        text="\\n".join(paragraph.text for paragraph in Document(str(p)).paragraphs)\n    else:\n        raise ValueError("Supported documents: TXT, Markdown, CSV, JSON, XML, HTML, PDF and DOCX.")\n    return ingest_text(text,str(p),domain)

class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Redirects are disabled for safe research ingestion.")

def fetch_url(url, domain="general", timeout=15):
    parsed = urlparse(str(url))
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Only explicit HTTPS URLs are accepted.")
    try:
        addresses = socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
            raise ValueError("Research URLs must resolve only to public IP addresses.")
    except OSError as exc:
        raise ValueError("Could not validate the research host.") from exc
    request = Request(url, headers={"User-Agent": "AURA-AI-Research/1.0"})
    opener = build_opener(_NoRedirect)
    with opener.open(request, timeout=max(3, min(int(timeout), 30))) as response:
        if response.status != 200:
            raise ValueError(f"HTTP status {response.status}")
        data = response.read(5_000_001)
    if len(data) > 5_000_000:
        raise ValueError("Page exceeds 5 MB.")
    content = data.decode("utf-8", errors="replace")
    content = html.unescape(re.sub(r"<script[\s\S]*?</script>|<style[\s\S]*?</style>|<[^>]+>", " ", content, flags=re.I))
    content = re.sub(r"\s+", " ", content).strip()
    return ingest_text(content, url, domain)
