# Feature Specification — Standalone phone-to-phone offline mode (Embedded Host Server)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | QueueMic |
| Ticket Number | T00004 (sub-spec: Standalone phone-to-phone offline, ex-T00006) |
| Feature Name | Standalone phone-to-phone offline mode (Embedded Host Server) |
| Created Date | 2026-12-21 |
| Specification Version | 1.2 |
| Status | In Review |

---

## 1. Overview

- **What is being built:** A standalone phone-to-phone offline mode where an installed Host mobile app runs an embedded local HTTP + WebSocket server, local SQLite song index, and on-device MIDI playback — allowing Guest phones on the same Wi-Fi / Hotspot to scan a QR code, browse/search the catalog, and queue songs without a PC, Laravel backend, Reverb, or internet.
- **Problem it solves:** T00004/T00005 offline mode still depends on a running PC (`backend/` with Herd PHP-FPM, Reverb on port `8082`, FluidSynth/FFmpeg, and Caddy/cloudflared). If the PC is turned off or unavailable, Guests cannot connect or queue songs.
- **Why this feature exists:** Users want a true portable KTV experience using only phones (Host TV/tablet/phone + Guest controller phones), with zero interruptions to the currently playing song when Guests connect, browse, or queue.

---

## 2. Objective

### Main Goals

1. Let the Host app create a standalone offline room backed by an embedded HTTP + WebSocket server on the phone (no PC, no Herd, no Reverb, no internet).
2. Let multiple Guest phones connect by scanning the Host's QR code over local Wi-Fi or the Host phone's Mobile Hotspot.
3. Guarantee **non-interruptive queueing**: Guests connecting, searching 47,000+ songs, or adding songs to the queue never pause, stutter, reset, or reload the Host's currently playing song.
4. Keep the existing mobile UI contracts (`songApi`, `queueApi`, `roomApi`, `playbackApi`, `useQueueStore`, `useRoomStore`) and online/PC-LAN modes working cleanly without touching `web/`.

### Expected Outcome

A Host opens QueueMic in Standalone Offline mode (using a development/production native build, not Expo Go), enables their Mobile Hotspot or joins a local Wi-Fi, imports a MIDI pack + SoundFont once into app storage, and starts a room. A QR code displays `qm-local://<host-ip>:<port>/<roomCode>?token=<pin>`. Any Guest phone on the same Wi-Fi scans the QR code, searches the Host's catalog in real time, adds songs to the queue, and receives live queue/now-playing updates over the embedded WebSocket — all while the Host's current song continues playing smoothly without interruption.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Zero PC / Reverb dependency | Full Host + 5 Guest room session works with Airplane Mode + local Wi-Fi/Hotspot only | MT-01 |
| SC-02 | Non-interruptive Guest actions | 0 playback pauses, 0 audio dropouts > 50 ms, and 0 song restarts during 10 concurrent Guest joins, searches, and queue additions | MT-02 + Automated load test |
| SC-03 | Real-time sync latency | Queue add/remove/reorder and song start propagate to Host and Guests in ≤ 500 ms over local Wi-Fi | MT-03 |
| SC-04 | Search responsiveness | Multi-word and song-number search over 47,870 SQLite rows returns p95 ≤ 250 ms without blocking the audio thread | Automated benchmark |
| SC-05 | Online & PC-LAN isolation | Zero changes to `web/`; online YouTube rooms and T00004/T00005 PC-LAN rooms remain 100% functional | Automated regression suite |

---

## 3. Background and Motivation

- **Current limitation:**
  - `mobapp/src/services/echo.ts` and `mobapp/src/hooks/useEchoRoom.ts` rely on Laravel Reverb (`pusher-js` protocol) for real-time room events.
  - `mobapp/src/api/roomTransport.ts` expects an external HTTPS origin pointing to `backend/` (Laravel Herd/Caddy/cloudflared).
  - Audio synthesis (`FluidSynth` + `FFmpeg`) runs on the PC via `backend/app/Services/KaraokeProvider/MidiRenderer.php`.
- **Why this solution is needed:** For true portable offline karaoke, the Host phone itself must replace Laravel + Reverb + FluidSynth with lightweight native embedded equivalents:
  - Embedded HTTP + WebSocket server running on a **background thread/service** (completely isolated from the UI and audio playback threads).
  - On-device SQLite FTS/indexed catalog (only metadata + relative `.mid` file paths — small footprint, no giant pre-rendered MP3 cache required).
  - Real-time native MIDI playback engine (FluidSynth/libfluidsynth or platform MIDI synth) or low-priority background pre-rendering to a tiny rolling cache.
- **Expo Go constraint:** Embedded native TCP/HTTP/WebSocket servers and native MIDI synthesis **cannot** run inside Play Store Expo Go; they require an EAS/local native build (`expo run:android` / `expo run:ios` / dev client).

---

## 4. Scope

### Included

- Native embedded **Host Server Module** (`mobapp/modules/local-host-server/` or equivalent Expo Module) providing:
  - HTTP/1.1 REST API matching the existing `/api/v1/*` contract needed by Guest clients.
  - Raw RFC 6455 WebSocket endpoint (`ws://<host-ip>:<port>/ws`) replacing Reverb for standalone offline rooms.
  - Local SQLite catalog storage with indexed exact song number, multi-word title/artist search, pagination, and `popular`/`ready` filters.
  - Room state machine (host auth token, guest join tokens, queue CRUD, sequential positions, idempotency keys, active playing song, member list).
  - Android Foreground Service / iOS background keep-alive notification while a Host room is active so the OS does not kill the server or audio when dimming/switching screens.
- Dedicated **Client Transport Adapter** (`mobapp/src/services/localWsClient.ts` + updates to `mobapp/src/api/roomTransport.ts` / `mobapp/src/hooks/useEchoRoom.ts`) so Guest and Host reuse the exact same Zustand stores and UI screens whether connected to Reverb (Online/PC-LAN) or the Embedded Host WebSocket (Standalone).
- **Non-interruptive concurrency contract**:
  - HTTP/WS server and SQLite queries execute on dedicated background worker threads.
  - Audio playback thread holds higher priority and never shares locks with queue mutations or search queries.
  - Adding a song when a song is already `playing` ONLY appends to the pending queue and broadcasts `queue.updated` — it **never** calls `startNextSong()` or re-initializes the audio/video player.
- **QR Code Pairing**: Host QR displays standalone LAN URL + room code + short session PIN; Guest QR scanner recognizes standalone mode automatically.
- **Node/Jest unit tests** for pure state/protocol/concurrency logic (queue state machine, non-interruptive add-while-playing, WebSocket event normalization, search query builder).

### Not Included

- Changes to `web/` — web remains online-only.
- Removing T00004/T00005 PC-LAN mode — PC-LAN remains supported for KTV bars/mini-PC setups.
- Internet STUN/TURN/relay servers or Bluetooth PAN/Wi-Fi Direct mesh (standard Wi-Fi router or Host Mobile Hotspot only).
- Bundling 47,870 copyrighted MIDI files inside the APK/IPA binary — users import their own `.mid`/`.sf2` folder onto the Host phone.
- Multi-host failover or Guest-to-Guest direct peer syncing — the Host phone is the single authoritative source of truth for the room.
- Streaming full HD background video packs to every Guest by default (see `Q-03`).

---

## 5. User Flow

### Entry & Offline Library Setup Gate (Host Offline Only — Guests Bypass)

```text
Open App → Home Screen
  ├─ Join Room (Guest) ───────────────► Scan QR → Search & Queue immediately (0 MB songs needed)
  ├─ Host Online Room ────────────────► Create Room immediately (YouTube)
  └─ Host Offline Room
       ├─ Songs indexed? (Yes) ───────► Create Room → Play immediately
       └─ No songs yet? (0) ──────────► "Setup Offline Library"
                                          ├─ 📂 Import Local Folder (.mid + .sf2)
                                          └─ ⬇️ Download Starter Pack (optional)
```

> Never hard-block the entire app on launch when no songs are downloaded. Guests and Online Hosts proceed immediately; only a Host starting a Standalone Offline room with `0` indexed songs is routed to **Setup Offline Library**.

### Flow 1 — Host starts a Standalone Offline Room

**Entry point:** Installed native app (`mobapp`) → Home → Offline Mode → **Host Standalone**

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Turn on phone Mobile Hotspot (or connect to shared Wi-Fi) and tap **Start Host Room** | App checks local IPv4 address (`wlan0`/`ap0`), opens local SQLite catalog, and starts the embedded HTTP + WebSocket server on a background thread (default port `8787`, auto-fallback if busy) | Server status badge shows `LIVE ON 192.168.x.x:8787` |
| 2 | Create room (name + nickname) | Host server creates in-memory/SQLite room record, generates 6-char room code and 6-char pairing PIN, and starts Foreground Service notification | `HostPlayerScreen` opens with QR button |
| 3 | Queue first song and tap Play | Host starts MIDI playback on the dedicated audio thread; background videos play from Host local storage | Stage plays song with lyrics and looping video |

**Failure paths:**

- Step 1, no active Wi-Fi or Hotspot IP found: show banner `"Turn on Wi-Fi or Mobile Hotspot so guests can connect"` — Host can still sing solo on the device.
- Step 1, no MIDI pack imported yet: prompt to select local MIDI folder + SoundFont `.sf2` file.

### Flow 2 — Guest connects without interrupting playback

**Entry point:** Guest installed app → **Join Room** → **Scan QR**

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Connect Guest phone to Host's Hotspot / same Wi-Fi | Standard OS Wi-Fi connection | Guest receives IP on same subnet |
| 2 | Scan QR code shown on Host TV/phone | `QRScannerModal` parses standalone payload (`host`, `port`, `roomCode`, `pin`) and stores session in `useOfflineStore` (`mode: 'standalone'`) | Navigates to `GuestRoomScreen` |
| 3 | Guest app connects to Host HTTP API + WebSocket | Host server registers Guest on a **background thread**, sends current room snapshot (`currentPlaying`, `queue`, `members`, `playbackState`), and broadcasts `member.joined` | Guest sees exact song currently playing + live member count; **Host audio & lyrics continue uninterrupted** |

**Failure paths:**

- Step 2, wrong Wi-Fi network / unreachable Host IP: HTTP probe times out in 5 s and shows `"Cannot reach Host phone. Make sure you are on the same Wi-Fi or Hotspot."`
- Step 3, invalid or expired pairing PIN: Host returns `401` (`INVALID_ROOM_PIN`); Guest stays on Join screen.

### Flow 3 — Guest searches & adds a song while Host is singing

**Entry point:** Guest `GuestRoomScreen` → **+ Add Song**

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Guest opens Search, types title / artist / song # | Guest sends `GET http://<host-ip>:<port>/api/v1/songs/search?q=...` → Host runs indexed SQLite query on a read-only pool thread | Results return in ≤ 250 ms; **Host playback thread is untouched** |
| 2 | Guest selects song and taps **Queue** | Guest sends `POST .../queue` with `Idempotency-Key`; Host appends row with `status = 'pending'`, computes next sequential position, and broadcasts `queue.updated` | Guest sees `✓ Queued`; Host queue badge/list updates silently; **currently playing song does NOT pause, restart, or flicker** |
| 3 | Current song finishes naturally (or Host taps **Next**) | Host advances to the next pending song in the queue and broadcasts `song.started` + `queue.updated` | Both Host and Guests smoothly transition to the queued song |

**Failure paths:**

- Step 2, Guest double-taps Queue or retries on flaky Wi-Fi: `Idempotency-Key` deduplicates the request and returns the existing queue item without creating a duplicate.
- Step 2, Guest loses Wi-Fi briefly and reconnects: WebSocket auto-reconnects with exponential backoff and fetches fresh snapshot without disrupting Host playback.

---

## 6. Functional Requirements

- **FR-01 — Embedded Host HTTP & WebSocket Server:** When Standalone Host mode is active, the Host app MUST bind an embedded HTTP/1.1 + WebSocket server to `0.0.0.0:<port>` (default `8787`, auto-selecting a free ephemeral port if occupied) on a background thread pool. No Laravel backend or Reverb process is required.
- **FR-02 — Room & Auth Lifecycle:** Host generates a room code and rotating session PIN encoded in the QR payload. Every Guest HTTP request and WebSocket handshake MUST include a valid member bearer token (issued on `POST /rooms/{code}/join` with the matching PIN). Host-only actions (`skip`, `reorder`, `remove` any item, `playback` control) reject Guest tokens with `403` (`HOST_ONLY`) by default; the Host MAY explicitly enable `allow_guest_playback_control` and/or `allow_guest_reorder` via `PATCH /rooms/{code}/settings` (Host-only, `403 HOST_ONLY` for Guests).
- **FR-03 — Non-Interruptive Queue Append:** When `POST /rooms/{code}/queue` runs while a queue item has `status = 'playing'`, the server MUST insert the new item with `status = 'pending'`, broadcast `queue.updated`, and NEVER modify, restart, pause, or lock the currently playing item or audio engine.
- **FR-04 — Real-Time WebSocket Events (No Reverb):** The embedded WebSocket server MUST emit JSON envelopes for `room.snapshot`, `queue.updated`, `song.started`, `playback.state_changed`, `member.joined`, `member.left`, `room.settings.updated`, and `room.closed`. Clients MUST reuse existing queue/room/playback Zustand stores without requiring `pusher-js` or Reverb.
- **FR-05 — Local SQLite Catalog & Search Parity:** Host stores song metadata (`id`, `song_number`, `title`, `artist`, `duration_seconds`, `file_rel_path`, `play_count`) in local SQLite. `GET /songs/search` MUST support `q`, `field` (`all|title|artist|number`), `filter` (`all|popular|ready`), `page`, and `limit` (matching T00005/search upgrade contract).
- **FR-06 — Background-Safe Playback & Pre-Warm:** MIDI playback runs on a dedicated high-priority audio engine on the Host phone. Adding a song to the pending queue MUST NOT invoke heavy synchronous rendering on the UI or audio thread. If audio is rendered to PCM/file, it runs on a low-priority background thread capped below 100 MB rolling cache.
- **FR-07 — Guest Thin-Client Transport:** Guests connecting in `standalone` mode MUST talk directly to `http://<host-ip>:<port>/api/v1/*` and `ws://<host-ip>:<port>/ws`, without requiring local MIDI files or local SQLite catalog on the Guest device.
- **FR-08 — Keep-Alive & Clean Shutdown:** On Android, an active Standalone Host room MUST run inside a Foreground Service with a persistent notification (`"QueueMic Host active • <roomCode>"`). Closing the room broadcasts `room.closed`, closes all WebSocket clients, stops the server socket cleanly, and releases the port.
- **FR-09 — Reconnect & Heartbeat:** Clients send WebSocket ping/pong every 15 s. On unexpected disconnect, Guest retries with exponential backoff (1 s → 2 s → 4 s → max 10 s) and requests `room.snapshot` on reconnect, leaving Host playback unaffected.
- **FR-10 — Solo Fallback:** If Host has no Wi-Fi/Hotspot enabled, the Host app still allows solo playback using the same local SQLite catalog and audio engine, with a non-blocking banner showing how to enable Hotspot for Guests.
- **FR-11 — Mode Isolation:** `useOfflineStore` tracks `mode: 'lan_pc' | 'standalone' | null`. Online mode, PC-LAN mode (`T00004`/`T00005`), and Standalone mode MUST NOT share tokens, sockets, or persisted session keys.
- **FR-12 — Guided Offline Library Setup Gate (Host Only):** Opening the app, joining a room as a Guest, or creating an Online room MUST NEVER require downloading or importing MIDI songs (`0 MB` required for Guests). Only when a Host taps **Host Offline Room** (Standalone) with `0` indexed local songs MUST the app present the **Setup Offline Library** screen offering: (a) **Import Local Folder (`.mid` + `.sf2`)** as the primary offline path (plus optional local Wi-Fi pack transfer via `wifiPacks.ts`), and (b) **Download Starter Pack (optional)** when online, which fetches a `queuemic-packs-v1` presigned Cloudflare R2 manifest from `POST /api/v1/offline-library/cloud` (`CloudLibraryController` + `R2SongLibrary`) with per-pack retry, manifest reuse, and NetInfo pause/resume. Once indexed, subsequent launches proceed straight to **Create Room**.
- **FR-13 — Optional Bundled SoundFont Asset Bootstrap:** An Expo config plugin (`mobapp/plugins/withBundledSoundfont.js`) MUST copy an optional user-provided, open-license `mobapp/assets/sf2/default.sf2` into Android native raw assets (`android/app/src/main/assets/sf2/default.sf2`) during native builds without bloating the Metro JS bundle, and MUST silently skip bundling when absent. Proprietary third-party SoundFonts MUST NOT be committed or bundled.
- **FR-14 — Native FluidSynth `.sf2` MIDI Synthesizer Engine:** On Android native builds, `LocalHostServerModule` MUST synthesize `.mid`/`.kar` playback through native `libfluidsynth` (`FluidSynthMidiPlayer.kt` + C++/JNI bridge) whenever a valid `.sf2`/`.sf3` SoundFont is available, following strict precedence: (1) user-selected `useOfflineLibraryStore.soundfontUri` (copied to app cache if SAF `content://`), (2) bundled APK asset `assets/sf2/default.sf2` (extracted once to `filesDir/sf2/default.sf2`). Synthesis MUST run on a dedicated high-priority native audio thread isolated from the HTTP/WS server and JS UI thread.
- **FR-15 — Graceful SoundFont Fallback & Synth Lifecycle:** If no `.sf2` SoundFont is configured or bundled, if the `.sf2` fails to load, or if `libfluidsynth` native binaries are unavailable for the device ABI, `LocalHostServerModule` MUST fall back automatically to `LocalMidiPlayer` (`android.media.MediaPlayer` / Sonivox EAS) without throwing or interrupting the room. `getNativeMidiStatus()` MUST report `engine: "fluidsynth" | "mediaplayer" | "none"`. The loaded SoundFont bank SHOULD stay resident in the active `fluid_synth` across consecutive songs with the same SoundFont path to avoid reload latency, while `fluid_player` is stopped and freed on every track change and `fluid_synth` is freed on `OnDestroy`.

---

## 7. Non-Functional Requirements

| Category | Budget / Requirement | Failure Condition |
| --- | --- | --- |
| **Performance — Playback isolation** | 0 pauses, 0 song restarts, < 50 ms audio jitter when 5 Guests join, search, and queue concurrently | Any mutex/lock shared between audio thread and HTTP/SQLite handlers |
| **Performance — Search latency** | p95 ≤ 250 ms for 47,870-row SQLite queries on mid-range Android (Snapdragon 6-series / 4 GB RAM) | Full table scan without index or running search on JS/UI thread |
| **Performance — WS broadcast** | ≤ 500 ms end-to-end event delivery over local Wi-Fi | Unbounded polling or blocking socket writes per client |
| **Memory** | Host app RSS delta for server + 10 connected Guests ≤ 64 MB | Buffering entire MIDI/video files in memory instead of streaming |
| **Battery / Lifecycle** | Server and audio stay alive when Host screen locks or dims | Missing Foreground Service / audio focus / WakeLock |
| **Network** | Plain HTTP/WS allowed **strictly** for RFC 1918 private LAN IPs (`10.*`, `172.16-31.*`, `192.168.*`) and `localhost` | Allowing plain HTTP/WS to public internet hosts |
| **Compatibility** | Requires native build (`expo run:android` / EAS dev client); gracefully shows notice if opened in Expo Go | Crashing on startup in Expo Go when native module is absent |

---

## 8. Technical Design

### 8.1 High-Level Architecture

```text
[ Guest Phone(s) — Thin Client ]            [ Host Phone — Standalone Server + TV Player ]
  QR Scanner (qm-local://...)       HTTP      Embedded HTTP Server (0.0.0.0:8787, bg thread)
  SongSearchModal  ───────────────► /api/v1/*  ├─ Read-only SQLite pool (47k song metadata)
  Queue / Controls ◄───────────────► /ws       ├─ Room & Queue State Machine (mutex-free cmd queue)
  useQueueStore / useRoomStore      WebSocket  └─ RFC 6455 WS Broadcaster (no Reverb!)
                                                        │ (read-only snapshot emit)
                                                        ▼
                                               Dedicated High-Priority Audio + Lyric Engine
                                               (MidiPlayer + Local Background Videos)
```

### 8.2 Reuse / Extend / Create Matrix

| Component / File | Status | Responsibility |
| --- | --- | --- |
| `mobapp/src/store/useOfflineStore.ts` | **Extended** | Add `mode: 'lan_pc' | 'standalone' | null`, `wsUrl`, `pin`, and clean teardown on mode switch. |
| `mobapp/src/api/roomTransport.ts` | **Extended** | Support `standalone` base URL (`http://<private-ip>:<port>/api/v1`) and private-IP validation (allow plain HTTP only for RFC 1918 LAN IPs). |
| `mobapp/src/hooks/useEchoRoom.ts` | **Extended** | When `mode === 'standalone'`, subscribe via `localWsClient.ts` instead of `getEcho()` (Reverb). |
| `mobapp/src/components/room/QRCodeModal.tsx` | **Extended** | Display `qm-local://<ip>:<port>/<code>?pin=<pin>` QR when Host is in `standalone` mode. |
| `mobapp/src/components/room/QRScannerModal.tsx` | **Extended** | Parse `qm-local://` payloads and route to `JoinRoomScreen` in `standalone` mode. |
| `mobapp/src/screens/CreateRoomScreen.tsx` | **Extended** | Add **Host Standalone (No PC)** toggle when native module is available; show Expo Go notice otherwise. |
| `mobapp/src/components/player/MidiPlayer.tsx` | **Reused / Extended** | Plays local host audio + cues directly in standalone Host mode without hitting remote HTTP endpoints. |
| `mobapp/src/services/localWsClient.ts` | **New** | Lightweight WebSocket client implementing reconnect, heartbeat, `room.snapshot`, and same event callbacks used by `useEchoRoom.ts`. |
| `mobapp/src/utils/standaloneProtocol.cjs` | **New** | Pure JS protocol parser/validator: RFC 1918 IP guard, `qm-local://` QR encoder/decoder, WS envelope validator. |
| `mobapp/src/utils/standaloneQueue.cjs` | **New** | Pure deterministic room/queue state machine (idempotency keys, sequential positions, non-interruptive append rule, role auth) testable with Node. |
| `mobapp/modules/local-host-server/` | **Extended** | Expo Native Module (Kotlin + C++/JNI): embedded HTTP/1.1 + RFC 6455 WS server, Android Foreground Service, `MidiEngine` abstraction, `FluidSynthMidiPlayer.kt` + `fluidsynth_jni.cpp` (`libfluidsynth` `.sf2` synth), `LocalMidiPlayer.kt` (`MediaPlayer` fallback), and local IPv4 discovery. |
| `mobapp/src/services/standaloneHost.ts` | **New** | JS orchestration layer bridging `local-host-server` native module ↔ `standaloneQueue.cjs` ↔ `useQueueStore`/`useRoomStore`/`usePlaybackStore` (including `room.settings.updated` and `playback.state_changed`). |
| `backend/routes/api.php`, `backend/app/Http/Controllers/Api/V1/CloudLibraryController.php`, `backend/app/Services/R2SongLibrary.php`, `backend/config/services.php` | **Extended / New** | Online-only starter-pack manifest endpoint `POST /api/v1/offline-library/cloud` (`throttle:30,1`, installed-app header checks, presigned R2 pack URLs). |
| `mobapp/src/services/wifiPacks.ts`, `mobapp/src/utils/portableCatalog.cjs` | **New** | Local Wi-Fi pack transfer and portable `catalog.json` indexing for offline library setup (`FR-12`). |
| `web/` | **Do Not Touch** | Web remains strictly online-only. |

### 8.3 API & WebSocket Contract (Standalone Host Server)

All endpoints served from `http://<host-ip>:<port>/api/v1` (matching existing Laravel JSON shape so `songApi`, `queueApi`, `roomApi`, and `playbackApi` work unchanged):

| Method | Path | Auth | Behavior |
| --- | --- | --- | --- |
| `GET` | `/health` | Public (LAN) | `{ ok: true, mode: "standalone", room_code, version }` |
| `POST` | `/rooms/{code}/join` | PIN | Validates pairing PIN, creates member, returns `{ member, token, room, snapshot }` |
| `GET` | `/rooms/{code}/snapshot` | Member | Returns `{ room, current_playing, queue, members, playback }` |
| `GET` | `/songs/search` | Member | Params: `q`, `field`, `filter`, `page`, `limit` → `{ success: true, data: [...], meta: { page, limit, has_more, total } }` |
| `POST` | `/rooms/{code}/queue` | Member | Header `Idempotency-Key`; appends `pending` item without disturbing `playing` song; broadcasts `queue.updated` |
| `DELETE` | `/rooms/{code}/queue/{id}` | Host or Owner | Removes pending item, re-sequences positions, broadcasts `queue.updated` |
| `POST` | `/rooms/{code}/queue/reorder` | Host | Reorders pending items, broadcasts `queue.updated` |
| `POST` | `/rooms/{code}/playback/next` | Host | Advances queue, broadcasts `song.started` + `queue.updated` |
| `POST` | `/rooms/{code}/playback/state` | Host (or Guest if `allow_guest_playback_control`) | Updates play/pause/seek, broadcasts `playback.state_changed` |
| `PATCH` | `/rooms/{code}/settings` | Host | Updates `allow_guest_playback_control`, `allow_guest_reorder`, `max_queue_per_user`; broadcasts `room.settings.updated` |
| `WS` | `/ws?token=<member_token>` | Member | Emits `{ event, seq, ts, payload }` envelopes |

**Online Starter-Pack Manifest Endpoint (Laravel `backend/routes/api.php`, when online):**

| Method | Path | Auth / Gate | Behavior |
| --- | --- | --- | --- |
| `POST` | `/api/v1/offline-library/cloud` | `X-Platform: android\|ios`, `!Origin`, UUID `X-QueueMic-Install`, `throttle:30,1` | Returns `queuemic-packs-v1` manifest with `+1 hour` presigned R2 pack URLs and `Cache-Control: private, no-store` (`403` on invalid client headers, `503` if R2 unavailable) |

**WebSocket Events:**
- `room.snapshot` — full initial state on connect/reconnect
- `queue.updated` — `{ queue: [...] }` (pending items with sequential `position: 1..N`)
- `song.started` — `{ item, started_at_ms }`
- `playback.state_changed` — `{ state: 'playing'|'paused'|'buffering', position_ms, item_id }`
- `member.joined` / `member.left` — `{ member, members_count }`
- `room.settings.updated` — `{ settings }`
- `room.closed` — `{ reason }`

---

## 9. Implementation Plan

Tasks, phases, file-level changes, dependencies, and tests live in [plan.md](plan.md).

---

## 10. Acceptance Criteria

- **AC-01:** Starting Standalone Host mode binds `0.0.0.0:<port>` and reports a valid private LAN IPv4 address (`192.168.*`, `10.*`, or `172.16-31.*`) with zero PC server or Reverb running.
- **AC-02:** `standaloneProtocol.cjs` accepts `http://` and `ws://` ONLY for RFC 1918 private LAN IPs or `localhost`, and rejects public hosts (e.g. `http://example.com`).
- **AC-03:** Guest scanning `qm-local://<ip>:<port>/<code>?pin=<pin>` joins with a valid PIN and receives `room.snapshot` with the active song, pending queue, and member list.
- **AC-04:** Invalid pairing PIN returns `401` with `code: "INVALID_ROOM_PIN"`.
- **AC-05:** Guest calling `POST /rooms/{code}/queue` while a song is `status = 'playing'` inserts the new song as `status = 'pending'`, leaves the `playing` item ID and playback timestamp completely unchanged, and broadcasts `queue.updated` with sequential `1..N` positions.
- **AC-06:** Repeating `POST /rooms/{code}/queue` with the same `Idempotency-Key` returns the existing row without inserting a duplicate.
- **AC-07:** Guest attempting a Host-only action (`next`, `reorder`, or deleting another member's song) receives `403` (`HOST_ONLY`).
- **AC-08:** `GET /songs/search` supports multi-word search, short song numbers (`2197`), `field` (`all|title|artist|number`), `filter` (`all|popular|ready`), and pagination (`page`, `limit`, `meta.has_more`, `meta.total`) with p95 ≤ 250 ms over 47,870 SQLite rows.
- **AC-09:** Guest WebSocket reconnects automatically after a temporary Wi-Fi drop with exponential backoff (1 s → 10 s cap) and syncs fresh `room.snapshot` without interrupting Host playback.
- **AC-10:** Closing the Host room emits `room.closed`, closes all Guest WebSockets, stops the Foreground Service, and releases the TCP port.
- **AC-11:** Running the app in Expo Go (where native module `local-host-server` is unavailable) does not crash; it gracefully disables **Host Standalone** with an informational message.
- **AC-12:** Online YouTube mode, PC-LAN mode (`T00004`/`T00005`), and `web/` remain unaffected (all existing tests pass).
- **AC-13:** With `0` local MIDI songs indexed, a user can still open the app, join any room as a Guest (`0 MB` song download), and host an Online YouTube room. Tapping **Host Offline Room** (Standalone) with `0` indexed songs routes to **Setup Offline Library** with **Import Local Folder (`.mid` + `.sf2`)** and optional **Download Starter Pack**; once ≥1 song is indexed, it proceeds directly to **Create Room**.
- **AC-14:** Running Expo prebuild/EAS build with `mobapp/assets/sf2/default.sf2` present copies it to `android/app/src/main/assets/sf2/default.sf2`; running without it succeeds cleanly with zero error.
- **AC-15:** With a valid `.sf2` SoundFont configured via `OfflineLibrarySetupScreen` or bundled at `assets/sf2/default.sf2`, calling `loadNativeMidi(filePath, soundfontPath)` starts native FluidSynth playback, `getNativeMidiStatus()` reports `engine: "fluidsynth"`, and play/pause/seek/completion stay synchronized with `ktvStage` lyrics.
- **AC-16:** With no `.sf2` configured/bundled — or with a corrupt `.sf2` file or missing native `.so` — `loadNativeMidi` automatically falls back to `LocalMidiPlayer` (`engine: "mediaplayer"`) and plays the track without displaying `"Local media unavailable."`.
- **AC-17:** Advancing from song 1 to song 2 with the same `.sf2` reuses the resident SoundFont without leaking native `fluid_player` handles, frees `fluid_synth` on module destroy, and maintains 0 audio dropouts > 50 ms under 5 concurrent Guest searches/queues (`SC-02`).
- **AC-18:** `POST /api/v1/offline-library/cloud` returns `403` when `Origin` is present, `X-Platform` is not `android`/`ios`, or `X-QueueMic-Install` is not a UUID; enforces `throttle:30,1`; returns `200` with `Cache-Control: private, no-store` and presigned R2 pack URLs (`queuemic-packs-v1`); and mobile cloud downloads retry transient pack failures, reuse cached manifests, and pause/resume cleanly across NetInfo connectivity changes.
- **AC-19:** `PATCH /api/v1/rooms/{code}/settings` rejects Guests with `403 HOST_ONLY`; when Host enables `allow_guest_playback_control` and/or `allow_guest_reorder`, the server broadcasts `room.settings.updated` and permits Guest playback/skip and reorder requests while preserving `403 HOST_ONLY` when disabled (default).
- **AC-20:** Standalone Guests may render locally bundled APK background clips (`1.mp4..5.mp4`) and toggle them via the local Hide/Show BG control with zero Hotspot media streaming traffic and zero impact on Host audio playback.

---

## 11. Edge Cases

- **Invalid input:** Malformed QR strings, non-numeric ports, public IP addresses in `qm-local://`, or > 50 limit in search return validation errors without crashing.
- **Empty data:** Empty queue, 0 imported songs, or Guest connecting before any song has played return clean empty states.
- **Permission / Role:** Guest token calling Host skip/reorder/delete returns `403`. Missing/revoked token returns `401`.
- **Network failure:** Host Hotspot turned off mid-song → Host keeps playing solo; Guests show reconnecting badge and auto-recover once Wi-Fi returns.
- **Concurrency:** 5 Guests tapping **+ Queue** at the exact same millisecond → serialized append produces unique sequential positions `#1..#5` with zero lost updates and zero audio interruption.
- **Port conflict:** Port `8787` already bound by another app → Host server retries next free port and encodes the actual port into the QR code.

---

## 12. Testing Strategy

- **Unit tests (Node, runs immediately without native build):**
  - `mobapp/__tests__/standaloneProtocol.test.cjs` — covers `AC-02`, `AC-03`, QR parse/encode, private-IP guard, WS envelope validation.
  - `mobapp/__tests__/standaloneQueue.test.cjs` — covers `AC-04`, `AC-05`, `AC-06`, `AC-07`, `AC-10`, concurrency & sequential positions, non-interruptive append while playing.
  - `mobapp/__tests__/localWsClient.test.cjs` — covers `AC-09`, exponential backoff, snapshot re-sync, duplicate message safety.
- **Existing regression tests:**
  - `node --test mobapp/__tests__/*.test.cjs`
  - `cd mobapp && npm run typecheck`
  - `cd backend && MIDI_ENABLED=false php artisan test --filter=Midi`
- **Manual device tests (requires native build on 2+ phones):**
  - **MT-01:** Host enables Mobile Hotspot, starts Standalone room with Airplane Mode on (no internet, no PC). Guest connects and verifies playback + lyrics (`AC-01`, `AC-03`).
  - **MT-02:** While Host plays a song with lyrics + background video, 2+ Guests join, search rapidly, and add 5 songs — verify **zero audio stutter, zero pause, zero restart** (`AC-05`, `SC-02`).
  - **MT-03:** Measure queue update delivery on Host screen after Guest taps Queue (`SC-03`).
  - **MT-04:** Toggle Guest Wi-Fi off for 5 s and back on — verify Guest auto-reconnects and syncs without touching Host playback (`AC-09`).
  - **MT-05:** Open app in Expo Go — verify no crash and Standalone Host shows native-build notice (`AC-11`).

---

## 13. Security Considerations

- **LAN-only binding & guard:** Plain HTTP/WS is strictly restricted to RFC 1918 private subnets (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) and `127.0.0.1` (`AC-02`).
- **Pairing PIN & bearer tokens:** Guests must present the rotating 6-char room PIN on `POST /rooms/{code}/join`. Subsequent requests and WS upgrades authenticate via a random 256-bit bearer token scoped to the active room.
- **Role enforcement:** Host-only actions (`PATCH /rooms/{code}/settings`, `DELETE /rooms/{code}`, and by default `next`/`skip`/`reorder`/`playback/state`) verify `member.role === 'host'` server-side on the Host device (`403 HOST_ONLY`), allowing Guest playback/reorder only when the Host explicitly enabled the corresponding room setting.
- **Cloud starter-pack manifest protection (`POST /api/v1/offline-library/cloud`):** Requires `X-Platform: android|ios`, rejects browser `Origin`, validates UUID `X-QueueMic-Install`, enforces `throttle:30,1`, validates 32-hex R2 account/pack IDs, caps manifest reads at 16 MB / 150 packs with 20 s timeout, and sends `Cache-Control: private, no-store`.
- **Path traversal protection:** File reads for `.mid`/video files canonicalize paths and reject any path escaping the user-selected root directory.
- **Rate limits & payload caps:** HTTP body cap of 64 KB; max 20 concurrent WebSocket connections; max 5 search requests/sec per Guest IP.

---

## 14. Implementation Notes

- **Android Network Security Config:** Allow cleartext traffic ONLY for local LAN subnets in the native Android build configuration (`android/app/src/main/res/xml/network_security_config.xml`) or handle requests inside the native module.
- **Thread safety rule:** Never touch React Native JS/UI thread or audio playback thread from inside an HTTP request handler; push mutations into a lightweight command queue and emit WS snapshots asynchronously.
- **Do not change:** `web/`, existing online room routes/controllers in `backend/` (only the standalone starter-pack `POST /api/v1/offline-library/cloud` endpoint is added; PC-LAN stays compatible), or existing online `useAuthStore`/`useRoomStore` persistence keys.
- **Pitfall:** Android kills background network sockets aggressively when the screen turns off — Foreground Service (`foregroundServiceType="mediaPlayback|connectedDevice"`) is mandatory for the Host phone.
- **Review findings:**
  - Investigation v2 #1 — idle enqueue starts once and preserves a paused or buffering item on append. Fixed 2026-12-22.
  - #2 — host actions use local dispatch even if guest networking fails. Fixed 2026-12-22.
  - #3 — guard advances and playback updates by item and scope native events to the loaded file. Fixed 2026-12-22.
  - #4 — submit pending IDs through the standalone reorder route. Fixed 2026-12-22.
  - #5 — end the room through one awaited shutdown and keep the library. Fixed 2026-12-22.
  - #6 — preserve unknown durations until local parsing supplies real timing. Fixed 2026-12-22.
  - #7 — the host uses bundled videos 1–5 and optional host-only offline MP4 copies, as selected by the user. Fixed in source 2026-12-22.
  - #8 — slice numbered pages and keep popular rankings stable while paging. Fixed 2026-12-22.
  - `verify v1 #1` — Standalone HTTP read routes and `/ws` handshake must require valid member bearer token → fixed 2026-12-22
  - `verify v1 #2` — Standalone QR join must read live `session()` state, store token only in `useOfflineStore`, and never pollute online `useAuthStore`/`lastRoom` → fixed 2026-12-22
  - `verify v1 #3` — Standalone Host `MidiPlayer` must parse local `.mid`/`.kar` cues and play local file URI directly without calling PC-LAN `/midi/{item}/cues|audio` → fixed 2026-12-22
  - `verify v1 #6` — Standalone Host mode must be reachable on `HomeScreen`/`CreateRoomScreen` even when `EXPO_PUBLIC_LAN_ORIGIN` is unset → fixed 2026-12-22
  - `verify v1 #7` — `playbackApi.updatePlaybackState` must not call `getEcho()` in `standalone` mode → fixed 2026-12-22
  - `investigation v1` — Standalone Host `.mid`/`.kar` playback must use Android `MediaPlayer` (`LocalMidiPlayer.kt` in `local-host-server`) with `.mid` temp extension rather than `expo-audio` (ExoPlayer lacks MIDI extractor) → fixed 2026-12-22
  - `code-review v1 #1–#2` — `useQueueStore.addToQueue` must promote only server-authoritative `status === 'playing'` items (never standalone `pending`); `SongThumbnail` must track `failedUri` instead of latching a boolean → fixed 2026-12-22
  - `code-review v2 #1` — `useOfflineLibraryStore.downloadPacks` must scope `isInternetReachable === false` checks to `source.kind === 'cloud'` so local Wi-Fi PC transfers work on offline LAN routers without internet → fixed 2026-12-23

---

## 15. Assumptions and Decisions

### Assumptions

- **A-01:** Standalone phone-to-phone mode ships as a **native build** (EAS Build / `expo run:android` / `expo run:ios`), because Expo Go cannot host embedded TCP/WebSocket servers.
- **A-02:** Guest phones are thin controllers; they do not need a copy of the MIDI library or SoundFont.
- **A-03:** Existing `mobapp` UI screens (`HostPlayerScreen`, `GuestRoomScreen`, `SongSearchModal`) are reused with minimal branching on `useOfflineStore().mode`.

### Technical Decisions

- **D-01:** Use a raw **RFC 6455 WebSocket** embedded in the Host phone instead of porting Laravel Reverb / Pusher server to mobile — zero external dependencies, tiny memory footprint, simpler reconnect semantics.
- **D-02:** Reuse the **same `/api/v1/*` JSON response shape** as `backend/` — lets existing `songApi`, `queueApi`, `roomApi`, and `normalizer.ts` work for both PC-LAN and Standalone modes with minimal duplication.
- **D-03:** Keep **non-interruptive append** enforced inside the pure `standaloneQueue.cjs` state machine so it can be unit-tested thoroughly in Node before writing native Kotlin/Swift code.

- **D-04 (Q-01 resolved):** **Android-first** native module (`expo run:android` Kotlin embedded server + Foreground Service). iOS native server support is deferred until Android standalone mode passes device validation.
- **D-05 (Q-02 resolved):** Host imports MIDI packs and SoundFont `.sf2` via **user-selected folder picker** (Android Storage Access Framework). App stores only metadata + relative paths in local SQLite (no copyrighted bundles in APK).
- **D-06 (Q-03 resolved, updated v1.2):** Guests in standalone mode act as **thin remote-control songbooks** (search, queue, live queue/now-playing status + synced lyrics text, plus optional Host-enabled playback/reorder controls). Audio plays exclusively on the Host TV/device to prevent Hotspot congestion and audio stutter; Guests may locally render the APK-bundled background clips (`1.mp4..5.mp4`, zero Hotspot traffic) with a local Hide/Show BG toggle while Host-uploaded MP4 copies remain Host-only.
- **D-07 (v1.1):** Integrate prebuilt Android `libfluidsynth.so` binaries (`arm64-v8a`, `armeabi-v7a`) via a thin CMake/JNI bridge (`fluidsynth_jni.cpp` + `FluidSynthMidiPlayer.kt`) inside `mobapp/modules/local-host-server/android/` rather than compiling GLib/FluidSynth from source inside Gradle, using FluidSynth's Android Oboe/OpenSL ES audio driver (or Android `AudioTrack`) on a dedicated native audio thread.
- **D-08 (v1.1):** Resolve SoundFonts in strict precedence (`user soundfontUri` → bundled `assets/sf2/default.sf2` extracted to `filesDir` → `LocalMidiPlayer` Android `MediaPlayer` fallback) behind a shared `MidiEngine` Kotlin interface so Standalone Host playback always works even without a SoundFont.

### Open Questions

None. All open questions (`Q-01`–`Q-03`) were resolved and locked on 2026-12-21.

---

## 16. Change Log

| Version | Date | Type | Summary |
| --- | --- | --- | --- |
| 1.0 | 2026-12-21 | Initial | Created specification for standalone phone-to-phone offline mode (embedded Host server + WebSocket, non-interruptive guest queueing). |
| 1.0 | 2026-12-22 | Minor | Added Entry & Offline Library Setup Gate (`FR-12`, `AC-13`): Guests & Online Hosts bypass with 0 MB; only Standalone Offline Hosts with 0 indexed songs see "Setup Offline Library". |
| 1.0 | 2026-12-22 | Minor | Added Optional Bundled SoundFont Asset Bootstrap (`FR-13`, `AC-14`) via `mobapp/plugins/withBundledSoundfont.js` and `mobapp/assets/sf2/README.md`. |
| 1.0 | 2026-12-22 | Minor | Review findings recorded — `/webkit-fix T00004 --verify` (run v1): #1, #2, #3, #6, #7 (§14). |
| 1.0 | 2026-12-22 | Minor | Investigation root cause recorded — `/webkit-fix T00004 --investigation` (run v1): native Android `LocalMidiPlayer` + `.mid` normalization (§14). |
| 1.1 | 2026-12-22 | Major | Added native Android FluidSynth `.sf2` MIDI synthesizer engine (`FR-14`, `FR-15`, `AC-15`–`AC-17`, `D-07`, `D-08`) with `user` → `bundled` → `MediaPlayer` fallback so Standalone Host uses user-selected or bundled SoundFonts instead of only Android's system GM bank. Changed sections: Metadata, §§6, 8, 10, 15, 16. |
| 1.1 | 2026-12-22 | Minor | Review findings recorded — `/webkit-fix T00004 --code-review` (run v1): #1–#6 (§14). |
| 1.1 | 2026-12-22 | Minor | Review findings recorded — /webkit-fix T00004 --investigation v2, #1–8 (§14). |
| 1.2 | 2026-12-23 | Major | Amended per `verify.md` v3 §7 (Case 2): (1) documented online R2 Cloud Library Starter Pack endpoint `POST /api/v1/offline-library/cloud` (`CloudLibraryController`, `R2SongLibrary`, `wifiPacks.ts`, `portableCatalog.cjs`, `AC-18`); (2) documented Host-toggled standalone Guest controls via `PATCH /rooms/{code}/settings` + `room.settings.updated` (`FR-02`, `FR-04`, `AC-19`); (3) updated `D-06` for Standalone Guest local APK-bundled background clips (`1.mp4..5.mp4`, zero Hotspot traffic, `AC-20`). Changed sections: Metadata, §§6, 8, 10, 13, 14, 15, 16. |
| 1.2 | 2026-12-23 | Minor | Review findings recorded — `/webkit-fix T00004 --code-review` (run v2): #1 (§14). |
