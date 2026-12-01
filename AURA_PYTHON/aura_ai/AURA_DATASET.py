"""Dataset ingestion, validation and JSONL export for supervised and preference training."""
import json
from pathlib import Path
from .learning_common import data_root, safe_name

class AuraDataset:
    def __init__(self, root=None): self.root=Path(root or data_root()/"datasets"); self.root.mkdir(parents=True,exist_ok=True)
    def add(self, name, records):
        name=safe_name(name); clean=[]
        if not isinstance(records,list) or not records: raise ValueError("records must be a non-empty list")
        if len(records)>100000: raise ValueError("Dataset exceeds 100,000 records per import.")
        for i,r in enumerate(records):
            if not isinstance(r,dict): raise ValueError(f"Record {i} must be an object.")
            if not (("text" in r and str(r["text"]).strip()) or ("messages" in r and isinstance(r["messages"],list)) or ("prompt" in r and "completion" in r)):
                raise ValueError(f"Record {i} needs text, messages, or prompt/completion.")
            raw=json.dumps(r,ensure_ascii=False)
            if len(raw.encode())>1_000_000: raise ValueError(f"Record {i} exceeds 1 MB.")
            clean.append(r)
        path=self.root/(name+".jsonl")
        with path.open("a",encoding="utf-8") as f:
            for r in clean: f.write(json.dumps(r,ensure_ascii=False)+"\\n")
        return {"name":name,"added":len(clean),"path":str(path)}
    def list(self):
        return [{"name":p.stem,"bytes":p.stat().st_size} for p in sorted(self.root.glob("*.jsonl"))]
    def read(self,name,limit=10000):
        path=self.root/(safe_name(name)+".jsonl")
        if not path.is_file(): raise FileNotFoundError(name)
        out=[]
        with path.open(encoding="utf-8") as f:
            for line in f:
                if len(out)>=max(1,min(int(limit),100000)): break
                if line.strip(): out.append(json.loads(line))
        return out
DATASETS=AuraDataset()
