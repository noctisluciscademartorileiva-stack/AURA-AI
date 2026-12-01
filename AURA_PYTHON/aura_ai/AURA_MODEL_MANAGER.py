"""Local model and adapter registry with license/provenance metadata."""
from pathlib import Path
from .learning_common import data_root, safe_name, read_json, write_json
class AuraModelManager:
    def __init__(self): self.path=data_root()/"models.json"
    def register(self,name,location,kind="language",code_license="unknown",weights_license="unknown",source="local"):
        name=safe_name(name); p=Path(location).expanduser().resolve()
        if not p.exists(): raise FileNotFoundError(str(p))
        items=read_json(self.path,{})
        items[name]={"location":str(p),"kind":str(kind),"code_license":str(code_license),"weights_license":str(weights_license),"source":str(source)}
        write_json(self.path,items); return {"name":name,**items[name]}
    def list(self): return read_json(self.path,{})
    def remove(self,name):
        items=self.list(); key=safe_name(name)
        if key not in items: return False
        del items[key]; write_json(self.path,items); return True
MODELS=AuraModelManager()
