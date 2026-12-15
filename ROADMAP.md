# BILLI R-20 Roadmap

## Deployment foundation
- [x] Root FastAPI entrypoint (main.py)
- [x] Root Python dependencies and Python 3.12 pin
- [x] Static web assets under public/
- [x] Vercel project configuration
- [x] CI workflow for backend tests
- [ ] Verify first Vercel deployment in the user's Vercel account

## Application modules
- [x] Deterministic Nanobot Lite intent router (starter)
- [x] Consent-gated Mem0 Lite SQLite helper (starter)
- [x] CALM / RUGGED visual mode preview
- [x] Expression control preview
- [x] Browser voice capability detection
- [x] ESP32 hardware simulator view
- [x] SQLite/FTS5 local knowledge engine with multilingual metadata and JSONL export
- [x] Wire FTS5 store into authenticated knowledge/search API
- [x] Chat-to-memory orchestration with explicit consent
- [x] Full multilingual response composition (deterministic local phrases; provider-free)
- [x] Language-aware chat retrieval with safe FTS5 query handling
- [~] Reference-matched face animation foundation (validated state/timing engine plus asset-config and renderer-adapter boundary; 3D renderer/reference asset still pending)
- [ ] Persistent cloud storage integration
- [ ] Google Drive OAuth and private sync
- [~] ESP32 export validation and physical firmware integration (command schema, deterministic simulator state model, replay timeline endpoint, versioned checksum envelope, validated envelope replay endpoint, bounded command-count/payload-size limits, deterministic offline envelope export/import, safe offline replay helper and text endpoint, and credential-free MicroPython export implemented; serial transport and physical validation pending)

## Safety / status rules

A demo intent response is not a full language model. An empty or unconfigured knowledge source must not be represented as connected. Hardware remains simulated until a physical ESP32 is connected and tested. Vercel filesystem data is ephemeral; use a persistent managed database before relying on hosted memory or knowledge writes. Private knowledge and memory endpoints require an explicit admin token and configured local database paths; writes and reads are blocked without explicit consent for memory.

### Offline tooling
- [x] File/stdin replay entrypoint with deterministic JSON output and exit categories (input, validation, runtime)
- [x] Checked-in example envelope and dependency-free offline replay smoke command (simulation-only)
- [x] Regression test validates the checked-in example envelope checksum and simulator timeline shape
- [x] CI workflow executes the checked-in offline replay fixture through the dependency-light CLI smoke path
