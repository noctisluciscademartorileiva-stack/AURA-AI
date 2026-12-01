"""Small persistent memory for AURA's local autonomous agent."""
import json
from pathlib import Path

MAX_ITEMS = 200
MAX_ITEM_CHARS = 4000


def memory_path(workspace):
    return Path(workspace) / ".aura" / "agent_memory.json"


def load_memory(workspace):
    path = memory_path(workspace)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (OSError, ValueError, TypeError):
        return []


def remember(workspace, text, category="note"):
    value = str(text or "").strip()
    if not value or len(value) > MAX_ITEM_CHARS:
        raise ValueError("Memory must contain between 1 and 4000 characters.")
    category = str(category or "note").strip()[:40] or "note"
    items = load_memory(workspace)
    items.append({"category": category, "text": value})
    path = memory_path(workspace)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(items[-MAX_ITEMS:], ensure_ascii=False, indent=2), encoding="utf-8")
    return {"saved": True, "count": min(len(items), MAX_ITEMS)}


def recall(workspace, query="", limit=10):
    terms = [part.casefold() for part in str(query or "").split() if len(part) > 1]
    items = load_memory(workspace)
    if terms:
        items = [item for item in items if all(term in (item.get("text", "") + " " + item.get("category", "")).casefold() for term in terms)]
    return items[-max(1, min(int(limit), 20)):]
