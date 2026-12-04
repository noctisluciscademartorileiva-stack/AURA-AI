# AURA Android native GGUF runtime

The Android native runtime is built against the pinned llama.cpp `v1.1.0` source fetched by `scripts/android/prepare-llama.sh`.

## Chat formatting

Kotlin passes the conversation as parallel arrays of role and content strings. The JNI bridge validates their sizes, roles, and aggregate payload size before creating the llama.cpp chat-message list.

When the loaded model exposes a default chat template, AURA calls the llama.cpp C API:

- `llama_model_chat_template(model, nullptr)`
- `llama_chat_apply_template(..., add_ass=true, ...)`

The returned prompt is tokenized and evaluated by the native generation loop. This lets supported model families use their own GGUF chat template rather than forcing a single generic `System/User/Assistant` serialization.

If the model has no default template, or llama.cpp cannot apply that template, AURA falls back to a plain role-labelled prompt. This fallback improves compatibility but is not guaranteed to match every model's preferred formatting. Some Jinja templates are not supported by llama.cpp's C template helper; unsupported templates use the fallback.

## Limits and validation

- Maximum native conversation: 41 messages (one system message plus up to 40 stored turns).
- Maximum combined role/content payload: 2 MiB.
- Only `system`, `user`, and `assistant` roles are accepted.
- The native context and output budget are bounded by the model's trained context length.
- A successful APK build does not prove that every GGUF architecture or template will run correctly. Validate with representative models on actual ARM64 devices and report unsupported architectures/templates clearly.
