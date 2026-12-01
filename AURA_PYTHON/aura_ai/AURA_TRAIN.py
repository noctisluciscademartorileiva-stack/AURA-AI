"""Optional neural training adapters. Heavy frameworks are lazy-loaded and never downloaded implicitly."""
import importlib.util
from pathlib import Path
from .learning_common import data_root

def capabilities():
    return {name:importlib.util.find_spec(name) is not None for name in ("torch","transformers","datasets","peft","accelerate","scikit_learn")}
def train_torch_classifier(train_step, steps=100, learning_rate=1e-4, device="auto"):
    """Run a caller-supplied PyTorch training step; caller owns model/data and validation."""
    try: import torch
    except ImportError as exc: raise RuntimeError("Install the optional PyTorch runtime for this device first.") from exc
    steps=max(1,min(int(steps),100000)); lr=float(learning_rate)
    if not 0<lr<=1: raise ValueError("learning_rate must be in (0,1].")
    selected=("cuda" if torch.cuda.is_available() else "cpu") if device=="auto" else device
    history=[]
    for step in range(steps):
        loss=train_step(torch,selected)
        if hasattr(loss,"item"): loss=float(loss.item())
        history.append({"step":step+1,"loss":float(loss)})
    return {"device":selected,"steps":steps,"history":history[-100:]}
def prepare_transformer_lora(base_model, output_dir=None, rank=8, alpha=16):
    """Prepare a Transformers + PEFT LoRA config; caller must supply a licensed local model."""
    try:
        from peft import LoraConfig, TaskType
    except ImportError as exc: raise RuntimeError("Install compatible transformers, peft and torch extras first.") from exc
    rank=max(1,min(int(rank),256)); alpha=max(1,min(int(alpha),1024))
    cfg=LoraConfig(r=rank,lora_alpha=alpha,lora_dropout=0.05,bias="none",task_type=TaskType.CAUSAL_LM)
    return {"base_model":str(base_model),"output_dir":str(output_dir or data_root()/"adapters"),"config":cfg,
            "note":"Load and train the base model explicitly; check model, dataset and adapter licenses."}
def optimize_parameters(search_fn, candidates):
    """Evaluate a finite, user-supplied candidate set; avoids unbounded resource use."""
    if not isinstance(candidates,list) or not candidates or len(candidates)>10000: raise ValueError("Provide 1-10,000 candidates.")
    results=[{"parameters":p,"score":float(search_fn(p))} for p in candidates]
    return max(results,key=lambda x:x["score"])
