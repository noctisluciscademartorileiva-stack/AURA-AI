"""Optional neural training adapters; dependencies are lazy-loaded and never downloaded implicitly."""
import importlib.util
from .learning_common import data_root

def capabilities():
    modules=("torch","transformers","datasets","peft","accelerate","sklearn")
    return {name:importlib.util.find_spec(name) is not None for name in modules}

def train_torch_classifier(train_step, steps=100, learning_rate=1e-4, device="auto"):
    """Run a caller-supplied PyTorch step. The callback owns model, optimizer, loss and data."""
    try: import torch
    except ImportError as exc: raise RuntimeError("Install the optional PyTorch runtime for this device first.") from exc
    steps=max(1,min(int(steps),100000)); lr=float(learning_rate)
    if not 0<lr<=1: raise ValueError("learning_rate must be in (0,1].")
    selected=("cuda" if torch.cuda.is_available() else "cpu") if device=="auto" else device
    history=[]
    for step in range(steps):
        loss=train_step(torch,selected,lr)
        if hasattr(loss,"item"): loss=loss.item()
        history.append({"step":step+1,"loss":float(loss)})
    return {"device":selected,"steps":steps,"history":history[-100:]}

def prepare_transformer_lora(base_model, output_dir=None, rank=8, alpha=16):
    """Create a PEFT LoRA config; caller supplies a licensed model and training data."""
    try:
        from peft import LoraConfig, TaskType
    except ImportError as exc: raise RuntimeError("Install the optional training dependencies first.") from exc
    rank=max(1,min(int(rank),256)); alpha=max(1,min(int(alpha),1024))
    cfg=LoraConfig(r=rank,lora_alpha=alpha,lora_dropout=0.05,bias="none",task_type=TaskType.CAUSAL_LM)
    return {"base_model":str(base_model),"output_dir":str(output_dir or data_root()/"adapters"),"config":cfg}

def train_transformer_lora(model, tokenizer, tokenized_dataset, output_dir, epochs=1, batch_size=1, learning_rate=2e-5, rank=8, alpha=16):
    """Fine-tune an already-loaded Transformers causal LM using PEFT LoRA."""
    try:
        from peft import get_peft_model
        from transformers import Trainer, TrainingArguments, DataCollatorForLanguageModeling
    except ImportError as exc: raise RuntimeError("Install training extras: torch, transformers, peft and accelerate.") from exc
    prepared=prepare_transformer_lora(getattr(model,"name_or_path","local-model"),output_dir,rank,alpha)
    adapted=get_peft_model(model,prepared["config"])
    args=TrainingArguments(output_dir=str(output_dir),num_train_epochs=max(1,min(float(epochs),20)),
        per_device_train_batch_size=max(1,min(int(batch_size),32)),learning_rate=float(learning_rate),
        save_strategy="epoch",logging_strategy="steps",logging_steps=10,report_to=[])
    collator=DataCollatorForLanguageModeling(tokenizer=tokenizer,mlm=False)
    trainer=Trainer(model=adapted,args=args,train_dataset=tokenized_dataset,data_collator=collator)
    result=trainer.train()
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))
    return {"output_dir":str(output_dir),"train_metrics":result.metrics,"adapter":"LoRA"}

def fit_sklearn(estimator, features, labels=None):
    """Fit a supplied sklearn estimator: labels enables supervised; omit for unsupervised."""
    try: import sklearn
    except ImportError as exc: raise RuntimeError("Install scikit-learn with the training extras.") from exc
    if labels is None: estimator.fit(features); mode="unsupervised"
    else: estimator.fit(features,labels); mode="supervised"
    return {"estimator":estimator.__class__.__name__,"mode":mode,"fitted":True}

def optimize_parameters(search_fn, candidates):
    """Finite, explicit hyperparameter search; never consumes unbounded compute."""
    if not isinstance(candidates,list) or not candidates or len(candidates)>10000: raise ValueError("Provide 1-10,000 candidates.")
    results=[{"parameters":p,"score":float(search_fn(p))} for p in candidates]
    return max(results,key=lambda x:x["score"])
