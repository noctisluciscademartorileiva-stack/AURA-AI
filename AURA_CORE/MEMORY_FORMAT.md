# AURA AI shared memory format v1

AURA stores user-created memory entries in a platform-neutral format so Windows and Android can exchange them.

## Shape

- Schema: `aura-memory-v1`
- Product: `aura-ai`
- Maximum: 100 entries
- Each entry has `text` (1–5000 characters) and `createdAt` (ISO-8601 timestamp string).

The LAN conversation-sync envelope currently carries the same entries in an optional `memories` array alongside `aura-conversation-v1` messages. This preserves compatibility with older clients that only understand conversations.

## Current behavior

- Windows persists memories in its local app profile.
- Android persists memories in app-private preferences.
- Both clients merge distinct memory texts received from the paired device, up to 100 entries.
- The latest 12 memories are added as optional context when generating a reply.
- Synchronization is limited to the same trusted private Wi-Fi and requires the existing one-time pairing.
- The current merge behavior is additive. Deleting a memory on one device is not yet propagated as a deletion to the other device.
- The LAN transport is HTTP, not encrypted. Do not expose its port to the Internet or use it on an untrusted Wi-Fi network.

This format does not imply cloud sync, cross-network sync, or automatic model training.
