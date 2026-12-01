"""Reproducible evaluation utilities; scores are evidence, not guarantees."""
import json, time
from pathlib import Path
from .learning_common import data_root, safe_name, write_json

class AuraEvaluation:
    def __init__(self): self.root=data_root()/"evaluations"; self.root.mkdir(parents=True,exist_ok=True)
    def record(self,name,metrics,notes="",baseline=None):
        name=safe_name(name)
        if not isinstance(metrics,dict) or not metrics: raise ValueError("metrics must be a non-empty object")
        clean={}
        for k,v in metrics.items():
            if isinstance(v,bool) or not isinstance(v,(int,float)): raise ValueError("Metrics must be numeric.")
            if not 0<=float(v)<=1: raise ValueError("Metrics must be normalized to 0..1.")
            clean[str(k)[:100]]=float(v)
        result={"name":name,"metrics":clean,"notes":str(notes)[:5000],"baseline":baseline,"timestamp":time.time()}
        write_json(self.root/(name+".json"),result); return result
    def list(self):
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.root.glob("*.json"))]
EVALUATION=AuraEvaluation()
