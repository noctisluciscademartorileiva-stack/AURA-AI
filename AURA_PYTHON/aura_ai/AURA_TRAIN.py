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
    if tokenizer.pad_token is None and tokenizer.eos_token is not None:\n        tokenizer.pad_token=tokenizer.eos_token\n    collator=DataCollatorForLanguageModeling(tokenizer=tokenizer,mlm=False)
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


def train_mlp_classifier(features, labels, hidden_sizes=(128,64), epochs=5, batch_size=32, learning_rate=1e-3, device="auto", output_path=None):
    """Train a small neural classifier from scratch using PyTorch and supplied numeric data."""
    try:
        import torch
        from torch import nn
        from torch.utils.data import TensorDataset, DataLoader
    except ImportError as exc:
        raise RuntimeError("Install the optional PyTorch training dependencies first.") from exc
    x=torch.as_tensor(features,dtype=torch.float32)
    y=torch.as_tensor(labels,dtype=torch.long)
    if x.ndim != 2 or y.ndim != 1 or len(x) != len(y) or len(x) < 2:
        raise ValueError("features must be a 2D array and labels a matching 1D class-index array.")
    sizes=[max(4,min(int(v),4096)) for v in list(hidden_sizes)[:8]]
    if not sizes: sizes=[64]
    if int(torch.min(y).item()) < 0: raise ValueError("Class labels must be non-negative integers.")
    classes=int(torch.max(y).item())+1
    if classes < 2: raise ValueError("At least two class labels are required.")
    layers=[]; width=x.shape[1]
    for size in sizes:
        layers.extend([nn.Linear(width,size),nn.ReLU()]); width=size
    layers.append(nn.Linear(width,classes))
    selected=("cuda" if torch.cuda.is_available() else "cpu") if device=="auto" else device
    model=nn.Sequential(*layers).to(selected)
    loader=DataLoader(TensorDataset(x,y),batch_size=max(1,min(int(batch_size),512)),shuffle=True)
    optimizer=torch.optim.AdamW(model.parameters(),lr=float(learning_rate))
    criterion=nn.CrossEntropyLoss(); history=[]
    for epoch in range(max(1,min(int(epochs),500))):
        model.train(); total=0.0; count=0
        for batch_x,batch_y in loader:
            batch_x=batch_x.to(selected); batch_y=batch_y.to(selected)
            optimizer.zero_grad(); loss=criterion(model(batch_x),batch_y); loss.backward(); optimizer.step()
            total += float(loss.item())*len(batch_x); count += len(batch_x)
        history.append({"epoch":epoch+1,"loss":total/max(1,count)})
    target=output_path or (data_root()/"models"/"aura_mlp_classifier.pt")
    from pathlib import Path
    target=Path(target).expanduser().resolve(); target.parent.mkdir(parents=True,exist_ok=True)
    torch.save({"state_dict":model.state_dict(),"input_features":int(x.shape[1]),"hidden_sizes":sizes,"classes":classes},target)
    return {"model_path":str(target),"device":selected,"classes":classes,"history":history}

def train_reinforcement_agent(env_id, total_timesteps=10000, algorithm="PPO", output_dir=None):
    """Train a Gymnasium-compatible RL policy with Stable-Baselines3; environment must be trusted."""
    try:
        import gymnasium as gym
        from stable_baselines3 import PPO, A2C, DQN, SAC, TD3
    except ImportError as exc:
        raise RuntimeError("Install the optional RL extras (gymnasium and stable-baselines3).") from exc
    algorithms={"PPO":PPO,"A2C":A2C,"DQN":DQN,"SAC":SAC,"TD3":TD3}
    key=str(algorithm).upper()
    if key not in algorithms: raise ValueError("Unsupported RL algorithm.")
    steps=max(100,min(int(total_timesteps),10000000))
    env=gym.make(str(env_id))
    try:
        model=algorithms[key]("MlpPolicy",env,verbose=0)
        model.learn(total_timesteps=steps)
        target=str(output_dir or (data_root()/"rl_models"/str(env_id).replace("/","_")))
        model.save(target)
        return {"algorithm":key,"environment":str(env_id),"timesteps":steps,"model_path":target}
    finally:
        env.close()


def train_transformer_lora_from_files(model_path, dataset_path, output_dir, tokenizer_path=None, epochs=1, batch_size=1, learning_rate=2e-5, rank=8, alpha=16, max_length=2048):
    """Load local model + JSONL dataset and run supervised LoRA fine-tuning."""
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from datasets import load_dataset
    except ImportError as exc:
        raise RuntimeError("Install the training extras (transformers, datasets, torch and peft).") from exc
    from pathlib import Path
    model_dir=Path(model_path).expanduser().resolve()
    data_file=Path(dataset_path).expanduser().resolve()
    if not model_dir.exists() or not data_file.is_file():
        raise FileNotFoundError("Model directory and JSONL dataset file must exist locally.")
    tokenizer=AutoTokenizer.from_pretrained(str(tokenizer_path or model_dir),local_files_only=True,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(str(model_dir),local_files_only=True,trust_remote_code=False)
    dataset=load_dataset("json",data_files=str(data_file),split="train")
    def encode_record(record):
        if isinstance(record.get("messages"),list):
            messages=record["messages"]
            if getattr(tokenizer,"chat_template",None):
                text=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=False)
            else:
                text="\n".join(str(m.get("role","user"))+": "+str(m.get("content","")) for m in messages if isinstance(m,dict))
        elif "prompt" in record and "completion" in record:
            text=str(record["prompt"])+str(record["completion"])
        else:
            text=str(record.get("text",""))
        encoded=tokenizer(text,truncation=True,max_length=max(128,min(int(max_length),8192)))
        encoded["labels"]=list(encoded["input_ids"])
        return encoded
    tokenized=dataset.map(encode_record,remove_columns=dataset.column_names)
    return train_transformer_lora(model,tokenizer,tokenized,output_dir,epochs,batch_size,learning_rate,rank,alpha)

def fit_sklearn_builtin(estimator_name, features, labels=None, output_path=None):
    """Select from a small allowlist of sklearn estimators and save the fitted artifact."""
    from pathlib import Path
    try:
        from sklearn.linear_model import LogisticRegression
        from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, IsolationForest
        from sklearn.cluster import KMeans
        from sklearn.decomposition import PCA
        import joblib
    except ImportError as exc:
        raise RuntimeError("Install scikit-learn in the training extras.") from exc
    choices={
        "logistic_regression":(LogisticRegression(max_iter=1000),"supervised"),
        "random_forest_classifier":(RandomForestClassifier(n_estimators=200,random_state=42),"supervised"),
        "random_forest_regressor":(RandomForestRegressor(n_estimators=200,random_state=42),"supervised"),
        "kmeans":(KMeans(n_clusters=8,n_init="auto",random_state=42),"unsupervised"),
        "isolation_forest":(IsolationForest(random_state=42),"unsupervised"),
        "pca":(PCA(n_components=2),"unsupervised")
    }
    key=str(estimator_name).lower()
    if key not in choices: raise ValueError("Unsupported estimator. Choose an allowlisted sklearn estimator.")
    estimator,mode=choices[key]
    if mode=="supervised":
        if labels is None: raise ValueError("This estimator requires labels.")
        estimator.fit(features,labels)
    else:
        estimator.fit(features)
    target=Path(output_path or (data_root()/"sklearn"/(key+".joblib"))).expanduser().resolve()
    target.parent.mkdir(parents=True,exist_ok=True); joblib.dump(estimator,target)
    return {"estimator":key,"mode":mode,"model_path":str(target)}
