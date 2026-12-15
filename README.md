# BILLI R-20 AI LAB

BILLI-OS AI — modular AI and robotics test lab for the future BILLI R-20 robot.

## Local memory configuration

The consent-gated memory endpoints require:
- `BILLI_ADMIN_TOKEN`
- `BILLI_MEMORY_DB` writable SQLite path

Endpoints:
- `POST /api/memory/remember`
- `POST /api/memory/recall`

Memory is never stored or returned without an explicit `consent: true`. Chat can store an explicitly supplied key/value only when `memory_consent: true`, admin authentication is valid, and `BILLI_MEMORY_DB` is configured.

Hosted persistence is not claimed. Vercel filesystems are ephemeral; configure a managed persistent database before enabling hosted writes.

## Honest feature status

- Mem0 Lite: consent-gated local SQLite helper with API/chat orchestration now implemented; no automatic background memory capture.
- AI providers: not configured.
- Hardware: simulation only.
- Google Drive: not configured.
- Never commit .env files, OAuth credentials, API keys, or admin tokens.

- Multilingual response composition: deterministic English/Tamil/Sinhala phrases with script detection; no LLM translation claim.

- Multilingual retrieval: chat now reuses the selected/detected language for local FTS5 search; user text is tokenized before SQLite MATCH to avoid syntax failures.

- Face animation foundation: browser-loaded renderer-agnostic state engine validates CALM/RUGGED modes, expressions, blink and intensity tokens; this is not yet a 3D renderer and uses no fabricated reference asset.

- Face timing helpers: deterministic FPS/duration frame progression with reduced-motion support and browser smoke assertions; still not a 3D renderer.

- Face asset/config boundary: added a provider-free asset schema and renderer adapter contract. No real reference asset or 3D renderer is claimed.

- Hardware contract: provider-free simulator endpoint and deterministic ESP32 MicroPython command export are implemented; no physical device connection is claimed and no credentials are embedded.

- Hardware simulator state model: deterministic face/servo/sensor/speech state is now replayable through a provider-free adapter boundary; MicroPython remains export-only and disconnected.

- Hardware replay: added a deterministic `/api/hardware/replay` timeline endpoint for browser/CI command playback; it remains simulation-only and does not connect to ESP32 hardware.

- Hardware transport envelope: added `backend/billi/transport.py` with versioned canonical JSON + SHA-256 checksum validation. It is an integrity contract only; no serial/network transport or firmware execution is claimed.

- Hardware envelope replay: added a validated `/api/hardware/replay-envelope` path that reuses the deterministic simulator timeline after version/checksum validation; still simulation-only.

- Bounded transport envelopes: replay requests now reject more than 32 commands or canonical payloads larger than 64 KiB before simulation, preventing unbounded replay work. These are resource limits, not authentication or encryption.

- Offline envelope files: added deterministic UTF-8 JSON export/import helpers with schema-version, checksum, size, and command validation. Import validates only; it never executes hardware commands.

- Offline replay helper: `replay_envelope()` validates an exported envelope before feeding it into the disconnected simulator; `/api/hardware/replay-envelope-text` accepts offline JSON text only and never opens transport.


- Offline replay CLI: `python -m billi.replay_cli <file-or->` validates an envelope, replays the disconnected simulator, and uses deterministic exit categories; it never opens hardware transport.

- Offline replay example: `examples/billi-envelope.json` can be exercised with `PYTHONPATH=. python -m billi.replay_cli examples/billi-envelope.json --compact` or `sh scripts/smoke_replay_example.sh`; this is a simulator-only smoke path and does not claim CI or hardware execution.

- Offline replay example regression fixture: `backend/tests/test_example_envelope.py` validates the checked-in envelope, checksum marker, and deterministic simulator shape without hardware or provider access.

- CI smoke coverage: backend workflow now executes the checked-in offline replay envelope through `billi.replay_cli`; this verifies the documented fixture path in CI without claiming hardware connectivity.
