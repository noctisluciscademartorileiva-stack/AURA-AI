# AURA conversation format v1

All AURA clients export and import conversations using `aura-conversation-v1` JSON. This allows explicit transfer between Windows and Android without pretending cloud sync exists. Each message contains only `role` (`user` or `assistant`) and `content`. Exports identify the product as `aura-ai` and include an export timestamp.

Android now supports importing and exporting this format through the system file picker. Windows currently has chat memory local to its app profile; the next client change will add matching conversation import/export there.

This is file-based interoperability, not automatic cross-device synchronization.