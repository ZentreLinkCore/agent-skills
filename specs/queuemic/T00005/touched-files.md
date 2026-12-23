# Touched Files — QueueMic Desktop Offline Host App

| Field | Value |
| --- | --- |
| Ticket | T00005 (queuemic) |
| Context Run | v1 — 2026-12-21 |

## 1. Modify

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| None yet | — | New standalone `desktop/` app; any `mobapp/` pairing tweaks will be decided in `/webkit-specify T00005` | Context v1 |

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `desktop/` | No desktop shell (`electron/`, `src-tauri/`, `desktop/`) exists at repo root | Root listing `Get-ChildItem -Name d:\herd\queuemic` → no match |
| `desktop/package.json` | Desktop app manifest, build scripts, and packaging config | Candidate |
| `desktop/src/main/` | Main process: embedded LAN HTTP/WS server, SQLite catalog, local MIDI/video runner | Candidate |
| `desktop/src/renderer/` | Desktop React UI styled with mobile theme tokens and `web/` layout baseline | Candidate |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `web/src/theme/colors.ts` | Cyber Dark palette matching `mobapp/src/theme/colors.ts` | Identical design tokens for Desktop UI |
| `web/src/pages/HostPlayerPage.tsx` | Desktop TV host layout (video stage + queue + controls + modals) | Exact layout baseline requested by user |
| `web/src/pages/HomePage.tsx` | Entry landing layout | Visual baseline for desktop home |
| `web/src/pages/CreateRoomPage.tsx` | Room setup form layout | Visual baseline for desktop room setup |
| `web/src/components/common/GlassCard.tsx` | Glassmorphism card primitive | Matches mobile `GlassCard` design |
| `web/src/components/common/NeonButton.tsx` | Primary/accent button primitive | Matches mobile `NeonButton` design |
| `web/src/components/queue/WebQueueList.tsx` | Queue list presentation | Desktop queue layout reference |
| `web/src/components/search/WebSongSearchModal.tsx` | Desktop song search modal | Layout baseline for offline catalog search |
| `web/src/components/room/WebQRCodeDisplay.tsx` | QR display modal for guests | Pairing modal baseline |
| `mobapp/src/utils/standaloneProtocol.cjs` | RFC 1918 guard, `qm-local://` QR codec, WS envelope validator | Direct protocol parity with mobile Guest app |
| `mobapp/src/utils/standaloneQueue.cjs` | Non-interruptive room/queue state machine | Proven queue semantics (PIN, idempotency, roles) |
| `mobapp/src/utils/standaloneRouter.cjs` | `/api/v1/*` REST router + search contract | Matches existing mobile API clients |
| `mobapp/src/utils/midiTimeline.cjs` | Cue highlight timing + `ktvStage` | Shared KTV lyrics intro/countdown/singing behavior |
| `mobapp/src/utils/midiBackground.cjs` | Theme-per-song background video cycling | Shared KTV background stage behavior |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `web/` | Online-only web app baseline; must stay untouched |
| `backend/` | Existing online & PC-LAN Laravel server; untouched by Desktop app |
| `mobapp/src/api/client.ts` | Shared online HTTP client |
| `mobapp/src/store/useAuthStore.ts` | Online session auth store |
| `mobapp/src/store/useRoomStore.ts` | Shared room store |
| `backend/vendor/`, `web/node_modules/`, `mobapp/node_modules/` | Generated / vendored dependencies |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `mobapp/__tests__/standaloneProtocol.test.cjs` | exists — reference | Protocol & QR contract parity |
| `mobapp/__tests__/standaloneQueue.test.cjs` | exists — reference | Non-interruptive queue invariants |
| `mobapp/__tests__/standaloneHost.test.cjs` | exists — reference | REST router & 47,870-song search benchmark |
| `desktop/__tests__/` | new (candidate) | Desktop embedded server, SQLite catalog, MIDI player, and UI smoke tests |
