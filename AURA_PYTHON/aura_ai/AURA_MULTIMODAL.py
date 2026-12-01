"""Multimodal asset catalog and optional-runtime capability detection."""
from pathlib import Path
from .learning_common import data_root, read_json, write_json
class AuraMultimodal:
    def __init__(self): self.path=data_root()/"multimodal_assets.json"
    def capabilities(self):
        import importlib.util
        return {"image":{x:importlib.util.find_spec(x) is not None for x in ("PIL","transformers","torch")},
                "audio":{x:importlib.util.find_spec(x) is not None for x in ("soundfile","librosa","transformers")},
                "video":{x:importlib.util.find_spec(x) is not None for x in ("cv2","imageio","decord")}}
    def register(self,path,modality,description="",license="unknown"):
        p=Path(path).expanduser().resolve()
        if not p.is_file(): raise FileNotFoundError(str(p))
        if modality not in ("image","audio","video"): raise ValueError("modality must be image, audio or video")
        items=read_json(self.path,[])
        item={"path":str(p),"modality":modality,"description":str(description)[:2000],"license":str(license)}
        items.append(item); write_json(self.path,items); return item
    def list(self): return read_json(self.path,[])
MULTIMODAL=AuraMultimodal()
