# Open Source / Open Weights — Android

AURA Android code is part of the AURA AI project and follows the repository's MIT licensing declaration only for project-owned files covered by that license.

Third-party components remain under their own licenses. In particular:
- llama.cpp is a separately licensed third-party dependency; review its upstream license and notices before redistributing binaries.
- Android SDK, NDK, Gradle, CMake and transitive libraries retain their respective terms.
- GGUF model files selected by the user are not relicensed by AURA. Each model's weights and usage terms must be checked independently.

AURA does not bundle model weights in this APK. The user selects a compatible model file, and compatibility/performance depend on the device and model. The availability of model weights does not automatically mean that a model is Open Source or unrestricted.

This document records policy; it is not a substitute for a complete software bill of materials (SBOM) or a verified third-party notices bundle.
