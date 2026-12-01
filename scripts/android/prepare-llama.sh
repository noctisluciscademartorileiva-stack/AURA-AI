#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
TARGET="$ROOT/02_ANDROID_SOURCE/app/src/main/cpp/llama.cpp"
if [ -d "$TARGET/.git" ]; then
  git -C "$TARGET" fetch --depth 1 origin tag v1.1.0
  git -C "$TARGET" checkout --detach v1.1.0
else
  rm -rf "$TARGET"
  git clone --depth 1 --branch v1.1.0 https://github.com/ggml-org/llama.cpp.git "$TARGET"
fi
