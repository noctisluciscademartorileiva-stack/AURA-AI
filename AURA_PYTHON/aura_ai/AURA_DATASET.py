"""Dataset ingestion, validation and JSONL export for supervised and preference training."""
import json
from pathlib import Path
from .learning_common import data_root, safe_name

class AuraDataset:
    def __init__(self, root=None):
        self.root = Path(root or data_root() / "datasets")
        self.root.mkdir(parents=True, exist_ok=True)

    def add(self, name, records):
        name = safe_name(name)
        if not isinstance(records, list) or not records:
            raise ValueError("records must be a non-empty list")
        if len(records) > 100000:
            raise ValueError("Dataset exceeds 100,000 records per import.")
        clean = []
        for i, record in enumerate(records):
            if not isinstance(record, dict):
                raise ValueError(f"Record {i} must be an object.")
            valid = (("text" in record and str(record["text"]).strip())
                     or ("messages" in record and isinstance(record["messages"], list))
                     or ("prompt" in record and "completion" in record))
            if not valid:
                raise ValueError(f"Record {i} needs text, messages, or prompt/completion.")
            if len(json.dumps(record, ensure_ascii=False).encode("utf-8")) > 1_000_000:
                raise ValueError(f"Record {i} exceeds 1 MB.")
            clean.append(record)
        path = self.root / (name + ".jsonl")
        with path.open("a", encoding="utf-8") as stream:
            for record in clean:
                stream.write(json.dumps(record, ensure_ascii=False) + "\n")
        return {"name": name, "added": len(clean), "path": str(path)}

    def list(self):
        return [{"name": p.stem, "bytes": p.stat().st_size}
                for p in sorted(self.root.glob("*.jsonl"))]

    def read(self, name, limit=10000):
        path = self.root / (safe_name(name) + ".jsonl")
        if not path.is_file():
            raise FileNotFoundError(name)
        out = []
        with path.open(encoding="utf-8") as stream:
            for line in stream:
                if len(out) >= max(1, min(int(limit), 100000)):
                    break
                if line.strip():
                    out.append(json.loads(line))
        return out

DATASETS = AuraDataset()
