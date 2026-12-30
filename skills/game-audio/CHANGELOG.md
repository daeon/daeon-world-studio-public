# Changelog

## 2.0.0 — Hosted ElevenLabs MCP

- Replaced the custom/local Game Audio MCP dependency with the official ElevenLabs hosted MCP.
- Removed API-key, `configure.py`, secure-tunnel and local-server setup requirements from the skill workflow.
- Added OAuth-first credential rules; the skill must never request/store API keys in chat or Memory.
- Added dynamic capability-based tool discovery so the skill does not depend on unstable MCP tool names.
- Added an audio-bible step for coherent multi-asset packs.
- Added gameplay-first generation rules for repetition tolerance, mix space and hierarchy.
- Added one-candidate-first cost discipline and biggest-defect iteration.
- Added explicit evidence states: generated → auditioned → engine-tested → approved.
- Retained strict anti-fabrication rules for files, previews, listening claims and loop verification.
- Updated darkly comic dungeon prompt recipes for the hosted ElevenLabs workflow.
