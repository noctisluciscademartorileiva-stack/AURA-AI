"""Auditable capability proposals; never self-modifies or executes core code automatically."""
from pathlib import Path
import time
from .learning_common import data_root, safe_name, write_json, read_json

class AuraEvolution:
    def __init__(self): self.root=data_root()/"proposals"; self.root.mkdir(parents=True,exist_ok=True)
    def propose(self,name,description,files=None,tests=None):
        name=safe_name(name); payload={"name":name,"description":str(description)[:10000],
          "files":files or [],"tests":tests or [],"status":"proposed","created":time.time()}
        if not isinstance(payload["files"],list) or len(payload["files"])>30: raise ValueError("At most 30 proposed files.")
        for item in payload["files"]:
            if not isinstance(item,dict) or not isinstance(item.get("path"),str) or not isinstance(item.get("content"),str):
                raise ValueError("Each file proposal needs path and content.")
            rel=Path(item["path"])
            if rel.is_absolute() or ".." in rel.parts or len(item["content"].encode())>200000: raise ValueError("Unsafe path or oversized proposed file.")
        write_json(self.root/(name+".json"),payload); return payload
    def list(self): return [read_json(p,{}) for p in sorted(self.root.glob("*.json"))]
EVOLUTION=AuraEvolution()
