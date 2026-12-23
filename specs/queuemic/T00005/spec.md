# Feature Specification — QueueMic Desktop Offline Host App

## Metadata

| Field | Value |
| --- | --- |
| Project Name | QueueMic |
| Ticket Number | T00005 |
| Feature Name | QueueMic Desktop Offline Host App (Electron) |
| Created Date | 2026-12-21 |
| Specification Version | 1.0 |
| Status | Draft |

---

## 1. Overview

- **What is being built:** A standalone Windows-first Electron Desktop Host application (`desktop/`) that bundles the TV KTV stage player, local SQLite MIDI catalog, embedded HTTP + WebSocket LAN server, and optional built-in mobile browser songbook into one app.
- **Problem it solves:** Running offline karaoke currently requires manually starting Laravel Herd, Reverb (`8082`), Caddy, cloudflared, and Expo on a PC.
- **Why this feature exists:** Double-clicking one desktop app gives home parties and KTV setups an instant, zero-internet, non-interruptive karaoke host where guests connect via Wi-Fi/Hotspot using either the QueueMic mobile app or their phone browser.

---

## 2. Objective

### Main Goals

1. Launch a single Electron desktop app (`desktop/`) that starts an embedded HTTP/1.1 + WebSocket LAN server on `0.0.0.0:8787` (with port fallback) with zero external services required.
2. Deliver the **exact QueueMic mobile visual identity** (`#0D0E15`, `#8B5CF6`, `#EC4899`, `#06B6D4`, `#F59E0B`, glass cards, neon buttons) using the existing `web/` React layout (`HostPlayerPage`, queue panel, search modal, QR modal, controls) as the desktop baseline.
3. Let Guest phones connect over local Wi-Fi/Hotspot (via **QueueMic Mobile App `qm-local://` QR** or **built-in Mobile Web Songbook**) and search/queue songs **without interrupting** the song currently playing on the TV stage.
4. Reuse existing verified pure JS offline modules (`standaloneProtocol.cjs`, `standaloneQueue.cjs`, `standaloneRouter.cjs`, `midiTimeline.cjs`, `midiBackground.cjs`) without modifying `web/` or `backend/`.

### Expected Outcome

A host opens QueueMic Desktop on Windows, picks their MIDI folder, SoundFont `.sf2`, and background videos folder once (persisted in local app config), clicks **Launch Party Room**, and sees the full KTV stage with a scannable QR code. Any guest phone on the same Wi-Fi/Hotspot scans the QR code, searches 47,870+ songs instantaneously, adds songs to the queue, and sees live queue/now-playing updates while the TV stage keeps playing audio, lyrics, and looping background video uninterrupted.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Zero external runtime dependencies | Works offline with no Herd, Laravel, Reverb, Caddy, cloudflared, or internet | MT-01 |
| SC-02 | Non-interruptive Guest queueing | 0 audio dropouts, 0 pauses, 0 restarts during 10 concurrent Guest joins, searches, and queue additions | Automated test + MT-02 |
| SC-03 | Catalog search speed | Multi-word and song-number search over 47,870 songs returns p95 ≤ 100 ms | Automated benchmark |
| SC-04 | Real-time LAN sync | Queue and playback events reach connected Guests in ≤ 300 ms over local Wi-Fi | MT-03 |
| SC-05 | Design parity | Matches QueueMic mobile palette (`#0D0E15`, `#8B5CF6`, `#EC4899`, `#06B6D4`) and `web/` desktop layout | Visual review + MT-04 |

---

## 3. Background and Motivation

- **Current limitation:** Offline PC-LAN mode (`T00004`) depends on multiple background processes and cannot connect directly to a browser on `localhost:8081` because `RequireMidiApp.php` blocks web clients when `MIDI_ENABLED=true`.
- **Technical fit:** Electron gives built-in Chromium H.264/MP3/video decoding, native Node.js TCP/HTTP/WS server APIs, direct reuse of existing `*.cjs` offline modules, and direct reuse of React 19 + Vite + Tailwind v4 patterns from `web/`.
- **Why this solution is needed:** Packaging host playback + LAN server + songbook into one desktop app eliminates operator friction and delivers a true KTV-appliance experience.

---

## 4. Scope

### Included

- New standalone `desktop/` project (Electron + React 19 + Vite + Tailwind CSS v4 + TypeScript).
- Electron **Main Process** hosting:
  - Embedded HTTP/1.1 + WebSocket LAN server (`0.0.0.0:8787`, auto-fallback up to `8807`).
  - Local IPv4 discovery (prefers Wi-Fi / Hotspot interfaces) and rotating 6-char room PIN.
  - Persistent settings store in Electron `userData` JSON (`midiRoot`, `soundfontPath`, `videoRoot`, `synthBinPath`, `ffmpegBinPath`, `lastPort`).
  - Fast local MIDI folder indexer + metadata cache (JSON/SQLite index, avoiding re-scanning 47k files on every launch).
  - On-demand MIDI audio preparation (FluidSynth + FFmpeg worker queue with rolling LRU cache, separate from the active playback stream).
  - Safe local HTTP byte-range streaming for background `.mp4` clips organized by theme subfolder (matching `T00004` `spec-background-video.md`).
  - Built-in lightweight **Mobile Web Songbook** served at `GET /` on the LAN port so guests without the mobile app can also search and queue from their phone browser.
- Electron **Preload Bridge** (`contextIsolation: true`, `nodeIntegration: false`) exposing typed IPC methods to the Renderer.
- Electron **Renderer UI** matching mobile app colors/tokens and `web/` desktop layout:
  - `HomeView` — Desktop landing with room launch + Media Folder Setup card.
  - `HostStageView` — TV Stage (`MidiStagePlayer`: 16:9 / Fullscreen, theme-per-song background video with 900 ms A/B crossfade, centered intro title, 3-2-1 countdown dots, 2-line alternating KTV lyrics) + Queue Sidebar + Search Modal + QR Pairing Modal (supports both `qm-local://` app QR and `http://<ip>:<port>` browser QR) + Members Modal.
- Automated Node/Vitest tests covering the embedded HTTP/WS server, non-interruptive queueing, media path traversal guards, and 47,870-song search benchmark.

### Not Included

- Modifying `web/`, `backend/`, or `mobapp/` source code.
- Online YouTube karaoke mode inside `desktop/` (Desktop v1 is strictly offline host).
- macOS code-signing or notarization in v1 (Windows `.exe` packaging first; code remains cross-platform).
- Bundling copyrighted MIDI libraries, `.sf2` SoundFonts, or `.mp4` video packs inside the `.exe` installer.

---

## 5. User Flow

### Flow 1 — First-Run Media Setup

**Entry point:** QueueMic Desktop launch → **Media Folders** card

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Select MIDI folder, SoundFont `.sf2`, optional `fluidsynth`/`ffmpeg` binaries, and background videos folder | Electron Main validates paths via native folder/file dialog and saves config in `userData/settings.json` | Folder paths persist across restarts |
| 2 | Click **Index Library** | Scans `.mid` / `.kar` filenames into fast local index (number, title, artist, relative path) without rendering MP3s up front | Displays exact indexed song count (e.g. `47,870 songs ready`) |

**Failure paths:**

- Invalid or unreadable folder: shows inline error banner without clearing previously saved valid paths.

### Flow 2 — Launch Desktop Host Room

**Entry point:** `HomeView` → **Launch Karaoke Room**

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Enter Room Name + Host Nickname and click **Launch Karaoke Room** | Main process creates room via `standaloneQueue.cjs`, starts HTTP + WS server on `0.0.0.0:8787`, discovers private LAN IPv4 | Transitions to `HostStageView` showing `LIVE ON 192.168.x.x:8787` |
| 2 | Click **QR** button | Modal displays both **App QR** (`qm-local://<ip>:<port>/<code>?pin=<pin>`) and **Browser QR** (`http://<ip>:<port>/?code=<code>&pin=<pin>`) | Guests can scan with either app or phone camera |

### Flow 3 — Guest Joins & Queues Without Interrupting Playback

**Entry point:** Guest phone (same Wi-Fi / Hotspot)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Guest scans QR code (mobile app or phone browser) | Connects to `http://<ip>:<port>` and upgrades WebSocket `/ws?token=...` | Guest receives `room.snapshot` (now playing, queue, members) |
| 2 | Guest searches songs and taps **+ Queue** | Server appends item to `pending` queue, broadcasts `queue.updated`, optionally starts low-priority pre-warm for upcoming song | **TV playback continues smoothly with zero pause, stutter, or restart** |
| 3 | Current song ends or Host clicks **Next** | Desktop advances to next pending song, broadcasts `song.started` + `queue.updated` | TV plays next song with new background video theme and lyrics |

---

## 6. Functional Requirements

- **FR-01 — Embedded LAN HTTP + WebSocket Server:** Electron Main MUST bind HTTP/1.1 + WebSocket server on `0.0.0.0:<port>` (default `8787`, auto-fallback up to `8807`) on launch of a hosted room, using zero external services.
- **FR-02 — Reuse Proven Offline Core:** Main process MUST reuse the queue/protocol/router contracts from `mobapp/src/utils/standaloneProtocol.cjs`, `standaloneQueue.cjs`, and `standaloneRouter.cjs` (same PIN auth, `403 HOST_ONLY`, `Idempotency-Key`, sequential `1..N` positions, and non-interruptive append rule).
- **FR-03 — Dual Guest Access (App + Browser):** Server MUST serve both `/api/v1/*` + `/ws` (for QueueMic Mobile App) AND a lightweight responsive mobile songbook HTML/JS page at `GET /` (for any phone browser on the same Wi-Fi/Hotspot).
- **FR-04 — Local Catalog Indexing & Search:** Host indexes `.mid`/`.kar` files from user-configured `midiRoot` and serves multi-word, flexible song-number (`2197` / `#2197` / `002197`), `field` (`all|title|artist|number`), `filter` (`all|ready|popular`), and paginated (`limit`, `page`, `has_more`, `total`) search.
- **FR-05 — Desktop KTV Stage (Design Parity):** Renderer MUST apply the QueueMic mobile color palette (`#0D0E15`, `#12131C`, `#8B5CF6`, `#EC4899`, `#06B6D4`, `#F59E0B`) and `web/` desktop layout baseline (`HostPlayerPage` structure: main stage player + side queue manager + top header with room code, QR, members count, settings, search modal).
- **FR-06 — Lyrics & Background Video Stage:** Stage plays theme-per-song muted looping `.mp4` clips (900 ms A/B crossfade), centered intro title card, 3-2-1 countdown dots, and 2-line alternating KTV lyrics synchronized to audio playback time via `midiTimeline.cjs` and `midiBackground.cjs`.
- **FR-07 — Non-Interruptive Playback & Background Pre-Warm:** Adding songs while a track is playing MUST only append to `pending` and broadcast `queue.updated`. Any upcoming-song MIDI rendering runs asynchronously in a single serialized low-priority child process without blocking HTTP/WS or active audio.
- **FR-08 — Local Media Security:** All media streaming endpoints canonicalize paths and strictly reject any request attempting path traversal outside `midiRoot` or `videoRoot`.
- **FR-09 — Clean Shutdown:** Closing the room or quitting the Electron app broadcasts `room.closed`, terminates WebSocket clients, kills any active pre-warm child process, and closes the TCP listener cleanly.

---

## 7. Non-Functional Requirements

| Category | Budget / Requirement | Failure Condition |
| --- | --- | --- |
| **Performance — Search** | p95 ≤ 100 ms across 47,870 songs | Blocking renderer thread or full disk rescan per query |
| **Performance — Playback** | 0 pauses / 0 restarts when 10 Guests join & queue simultaneously | Shared lock or synchronous FFmpeg call during request handling |
| **Real-time Sync** | ≤ 300 ms WebSocket event delivery on local Wi-Fi | Polling fallback used instead of WS push |
| **Security** | Electron `contextIsolation: true`, `nodeIntegration: false`, strict IPC allowlist | Exposing `fs` or `child_process` directly to Renderer |
| **Packaging** | Windows installer/portable build via `electron-builder` | Missing native modules or broken asset paths in packaged build |
| **Isolation** | Zero modifications to `web/`, `backend/`, or `mobapp/` | Any edits outside `desktop/` and `.agents/specs/queuemic/T00005/` |

---

## 8. Technical Design

### 8.1 Architecture

```text
[ Desktop Electron App (Windows) ]
  ├─ Renderer Process (React 19 + Vite + Tailwind v4 — web/ layout + mobile tokens)
  │    ├─ HomeView (Media Folder Setup + Launch Room)
  │    └─ HostStageView (KTV Video+Lyric Stage, Queue Manager, Search, QR, Members)
  ├─ Preload Bridge (typed window.queuemicDesktop IPC, contextIsolation: true)
  └─ Main Process (Node.js)
       ├─ Embedded HTTP/1.1 + WebSocket Server (0.0.0.0:8787)
       │    ├─ /api/v1/* + /ws  ◄──► QueueMic Mobile App (qm-local:// QR)
       │    └─ GET / (songbook) ◄──► Guest Phone Browser (http:// QR)
       ├─ Room/Queue State Machine (reusing standaloneQueue.cjs / standaloneRouter.cjs)
       ├─ Local Catalog Index (47k+ MIDI metadata, persisted in userData)
       └─ Background Media Manager (FluidSynth/FFmpeg serialized worker + LRU cache + MP4 range stream)
```

### 8.2 Key Files (all under `desktop/`)

| Path | Status | Purpose |
| --- | --- | --- |
| `desktop/package.json` | **New** | Electron + React 19 + Vite + Tailwind v4 + `electron-builder` scripts |
| `desktop/src/main/index.ts` | **New** | Electron lifecycle, BrowserWindow, IPC handlers, clean shutdown |
| `desktop/src/main/config.ts` | **New** | Persisted settings (`midiRoot`, `soundfontPath`, `videoRoot`, `synthBinPath`, `ffmpegBinPath`) |
| `desktop/src/main/server.ts` | **New** | Embedded HTTP/1.1 + WebSocket LAN server + local IPv4 discovery + static mobile songbook |
| `desktop/src/main/catalog.ts` | **New** | Fast `.mid`/`.kar` filename scanner, parser metadata, and indexed search cache |
| `desktop/src/main/media.ts` | **New** | Safe path-guarded MP4 range streaming + background MIDI render queue + LRU cache |
| `desktop/src/main/guest-songbook.html` | **New** | Lightweight self-contained mobile web songbook (QueueMic dark theme) for browser guests |
| `desktop/src/preload/index.ts` | **New** | Context-isolated `window.queuemicDesktop` API bridge |
| `desktop/src/renderer/theme/colors.ts` | **New** | Exact mirror of `web/src/theme/colors.ts` / `mobapp/src/theme/colors.ts` |
| `desktop/src/renderer/views/HomeView.tsx` | **New** | Landing + media folder picker + Launch Karaoke Room |
| `desktop/src/renderer/views/HostStageView.tsx` | **New** | Desktop TV host layout based on `web/src/pages/HostPlayerPage.tsx` |
| `desktop/src/renderer/components/KtvStage.tsx` | **New** | 16:9 / fullscreen stage with A/B crossfade BG video, intro card, 3-2-1 countdown, lyrics |
| `desktop/src/renderer/components/SearchModal.tsx` | **New** | Desktop catalog search modal (tabs, quick filters, infinite scroll, clean `#002197` badge) |
| `desktop/src/renderer/components/QrModal.tsx` | **New** | Dual QR pairing modal (QueueMic App `qm-local://` + Phone Browser `http://`) |

---

## 9. Implementation Plan

Tasks, phases, dependencies, and tests live in [plan.md](plan.md).

---

## 10. Acceptance Criteria

- **AC-01:** Launching a hosted room binds `0.0.0.0:<port>` (starting at `8787`, auto-fallback if occupied) and reports a valid private LAN IPv4 address with zero external server processes.
- **AC-02:** Desktop `HomeView` allows selecting & persisting `midiRoot`, `soundfontPath`, `videoRoot`, and displays indexed song count after scanning.
- **AC-03:** Guest scanning the Browser QR (`http://<ip>:<port>/?code=<code>&pin=<pin>`) opens the mobile-responsive songbook directly in their phone browser and joins with the valid PIN.
- **AC-04:** Guest scanning the App QR (`qm-local://<ip>:<port>/<code>?pin=<pin>`) joins via the QueueMic mobile app using the exact same `/api/v1/*` + `/ws` contract.
- **AC-05:** Guest adding a song while a track is playing appends to `pending`, emits `queue.updated` with sequential `1..N` positions, and leaves the active playing song and audio position completely untouched.
- **AC-06:** Search supports multi-word queries, short song numbers (`2197`), `field` (`all|title|artist|number`), `filter` (`all|ready|popular`), and pagination with p95 ≤ 100 ms over 47,870 indexed tracks.
- **AC-07:** Media streaming endpoints reject `../` path traversal outside `midiRoot` and `videoRoot` with `403`/`404`.
- **AC-08:** Host stage matches QueueMic dark cyber theme (`#0D0E15`, `#8B5CF6`, `#EC4899`, `#06B6D4`) and `web/` desktop layout, with smooth looping BG video, intro title card, 3-2-1 countdown, and synced 2-line lyrics.
- **AC-09:** Electron Renderer runs with `contextIsolation: true` and `nodeIntegration: false`.
- **AC-10:** Closing the room or exiting Electron emits `room.closed`, closes sockets, stops child processes, and frees the port.
- **AC-11:** Zero edits to `web/`, `backend/`, or `mobapp/`.

---

## 11. Edge Cases

- Port `8787` occupied → automatically retries `8788..8807` and encodes the bound port in both QR codes.
- No Wi-Fi/Hotspot connected → Desktop still launches in solo TV mode with a clear non-blocking banner showing how to enable Wi-Fi/Hotspot for guests.
- Missing/corrupt background video clip → falls back cleanly to `#0D0E15` stage without stopping audio or lyrics.
- Double-tap queue submit or flaky Guest Wi-Fi → `Idempotency-Key` prevents duplicate entries.
- Windows Firewall prompt → document/display clear one-line notice to allow Private network access on first run.

---

## 12. Testing Strategy

- **Automated tests (`desktop/__tests__/`):**
  - `server.test.mjs` — HTTP `/health`, `/rooms/join`, invalid PIN `401`, non-interruptive `/queue` append while playing, `403 HOST_ONLY`, WS broadcast, path traversal rejection (`AC-01`, `AC-03`–`AC-07`).
  - `catalog.test.mjs` — filename parser, multi-word + short song-number search, pagination, and 47,870-song p95 ≤ 100 ms benchmark (`AC-06`).
- **Build & typecheck:**
  - `cd desktop && npm run typecheck && npm run build`
- **Manual checks:**
  - **MT-01:** Run Desktop with no Herd/Reverb/Caddy/internet — verify room launches and plays local song + BG video.
  - **MT-02:** Connect phone browser via Browser QR and queue 5 songs during active playback — verify zero interruption.
  - **MT-03:** Confirm WS sync latency ≤ 300 ms and Guest sees live Now Playing + Queue.
  - **MT-04:** Visual check against `mobapp` palette & `web/src/pages/HostPlayerPage.tsx` layout.

---

## 13. Security Considerations

- Electron `contextIsolation: true`, `nodeIntegration: false`, `sandbox: true` on Renderer.
- Strict path canonicalization (`path.resolve` + prefix check) on all MIDI/video file endpoints.
- Rotating 6-character PIN required on join; bearer tokens required on all room mutations; `403 HOST_ONLY` on Host controls.
- Max 64 KB JSON request body cap; max 30 concurrent WS clients.

---

## 14. Implementation Notes

- Keep `desktop/` completely self-contained so it never breaks `web/`, `backend/`, or `mobapp/`.
- Reuse pure JS modules from `../mobapp/src/utils/*.cjs` via clean imports (or local copy with parity test) so there is a single source of truth for queue/protocol invariants.
- Store user configuration and LRU audio cache inside Electron `app.getPath('userData')`.

---

## 15. Assumptions and Decisions

- **A-01:** Default Guest access supports **both** the QueueMic Mobile App (`qm-local://`) and a built-in **Mobile Browser Songbook** (`http://<ip>:<port>/`) for maximum party convenience.
- **A-02:** Windows `.exe` is the primary target for v1; Electron code avoids Windows-only APIs where trivial.
- **D-01 (Confirmed by user):** **Electron** chosen over Tauri for direct reuse of JS/Node offline modules, built-in Chromium H.264/MP3 decoding, and React/Vite/Tailwind parity with `web/`.
- **D-02:** Reuse `mobapp/src/utils/standaloneProtocol.cjs`, `standaloneQueue.cjs`, `standaloneRouter.cjs`, `midiTimeline.cjs`, and `midiBackground.cjs` directly.

### Open Questions

None. Ready for `/webkit-implement T00005`.

---

## 16. Change Log

| Version | Date | Type | Summary |
| --- | --- | --- | --- |
| 1.0 | 2026-12-21 | Initial | Created Electron Desktop Offline Host App specification from `context.md` v1. |
