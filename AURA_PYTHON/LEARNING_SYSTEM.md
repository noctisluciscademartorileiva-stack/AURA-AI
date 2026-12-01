# AURA AI Continuous Learning System

This subsystem is a modular learning and research framework, not a pretrained foundation model or an unlimited-compute promise. It stores user-authorized knowledge, builds datasets, supports optional local training runtimes, records evaluations, and stages proposed self-improvements for review.

## Modules

| Module | Responsibility |
|---|---|
| AURA_LEARN | Orchestrates ingestion, retrieval, training capabilities, model registry and evaluation |
| AURA_TRAIN | PyTorch MLP training, Transformers/PEFT LoRA fine-tuning, sklearn supervised/unsupervised fitting, RL adapters and finite hyperparameter search |
| AURA_MEMORY | Persistent SQLite knowledge memory with source and domain metadata |
| AURA_RESEARCH | Explicit text, local-file and HTTPS research ingestion; no silent crawling |
| AURA_EVALUATION | Versioned normalized metrics and baseline records |
| AURA_EVOLUTION | Reviewable change proposals; never applies code changes automatically |
| AURA_DATASET | Validated JSONL datasets for text, chat and prompt/completion examples |
| AURA_MODEL_MANAGER | Local model registry with separate code and weights license metadata |
| AURA_MULTIMODAL | Image captioning, audio transcription, TTS/audio generation, video frame extraction, image generation and compatible diffusion video generation |
| AURA_KNOWLEDGE_GRAPH | Explicit nodes and relations for graph-expanded retrieval (RAG) |

## Install

Core runtime uses the Python standard library. Optional runtimes are intentionally not installed automatically because they are large and device-specific.

    cd AURA_PYTHON
    python -m pip install -e ".[training,image,audio,video,documents,rl]"

Install only the extras appropriate for the hardware. PyTorch CUDA builds, Android ARM64 builds and GPU-specific packages may require platform-specific installation commands. Models and weights are downloaded separately, only after the user selects a model and checks its license.

## Learning API

- GET /v1/learning/status — installed optional runtimes, model registry, dataset inventory and supported specialties.
- POST /v1/learning/ingest — JSON: text, source and domain.
- POST /v1/learning/search — JSON: query and limit.\n- POST /v1/learning/semantic-search — JSON: query, local embedding model path and limit.
- POST /v1/learning/research — JSON: query, pages, per_page and domain; uses AURA search provider and stores sourced result snippets.\n- POST /v1/learning/research-url — JSON: HTTPS url and domain; validates public DNS addresses, rejects redirects, and limits response size.
- POST /v1/learning/datasets — JSON: dataset name and records containing text, messages, or prompt/completion.
- POST /v1/learning/evaluate — JSON: name and normalized numeric metrics.
- POST /v1/learning/graph/nodes — JSON: node_id, label and kind.
- POST /v1/learning/graph/edges — JSON: source_id, relation and target_id.
- POST /v1/learning/graph/search — JSON: node_id, depth and limit.

The agent also exposes corresponding learning, graph, model registration, training, research and multimodal tools. The local API binds to localhost by default.

## Training

- train_mlp_classifier trains a small PyTorch classifier from scratch on supplied numeric features and class-index labels, saving a checkpoint.
- fit_sklearn_builtin selects an allowlisted sklearn classifier, regressor, clustering model, anomaly detector or PCA model for supervised or unsupervised fitting.
- train_transformer_lora_from_files loads a local model and JSONL dataset and fine-tunes it with PEFT LoRA.
- train_reinforcement_agent trains supported Stable-Baselines3 policies in a Gymnasium environment.
- optimize_parameters evaluates a finite candidate list rather than running an uncontrolled search.

Training can damage model quality through overfitting, bad data or catastrophic forgetting. Keep a baseline, held-out evaluation data and recoverable checkpoints. The current Python MLP and RL adapters are optional experiments; they do not train the shipped Android/Windows foundation model in place.

## Multimodal adapters

Image captioning and speech recognition use explicitly selected local Transformers models. Neural text-to-audio uses a local Transformers model; basic TTS can use the installed system voice through pyttsx3. Video understanding currently includes frame extraction; video generation requires a compatible Diffusers video pipeline. Model architectures differ, so not every Diffusers model supports video.

## Continuous improvement lifecycle

1. Ingest explicitly authorized material and retain source metadata.
2. Validate, clean and label data before adding it to a training dataset.
3. Retrieve knowledge using memory and graph relationships.
4. Train a selected model or adapter only when the optional runtime and hardware are available.
5. Evaluate against held-out tests and compare with a recorded baseline.
6. Stage improvements as proposals; review, test and approve before changing core code or releasing a new app build.

## License, safety and practical limits

AURA's own Python code is MIT-licensed where the repository says so. Model code, model weights, datasets, fonts, audio voices, video pipelines and dependencies retain their individual licenses. Open Weights does not automatically mean Open Source or unrestricted commercial use.

Research is explicit and HTTPS-only. Respect source terms, copyright, privacy, consent and rate limits. Medical and other high-impact material needs expert validation. Agent-generated Python runs with the user's operating-system permissions; use trusted code and keep backups. The system cannot be literally unlimited: available RAM/VRAM, CPU/GPU, disk, time, data quality, model context, provider quotas and licenses remain real constraints.
