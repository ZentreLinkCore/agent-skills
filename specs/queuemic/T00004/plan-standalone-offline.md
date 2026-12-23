# Implementation Plan — Standalone phone-to-phone offline mode (Embedded Host Server)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | QueueMic |
| Ticket Number | T00004 (sub-plan: Standalone phone-to-phone offline, ex-T00006) |
| Feature Name | Standalone phone-to-phone offline mode (Embedded Host Server) |
| Specification | `.agents/specs/queuemic/T00004/spec-standalone-offline.md` |
| Based on Spec Version | 1.2 |
| Plan Revision | 5 |
| Created Date | 2026-12-21 |
| Plan Status | In Progress |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | QueueMic (`d:\herd\queuemic`) |
| Components | `mobapp/` (Expo ~57, React Native 0.86.3, TypeScript 6, Zustand 5, TanStack Query 5) + new native Expo module `mobapp/modules/local-host-server/` |
| Platform | Native builds (`expo run:android` / `expo run:ios` / EAS dev client); Expo Go gracefully disables Standalone Host mode |
| Interfaces | Embedded HTTP/1.1 (`/api/v1/*`) + RFC 6455 WebSocket (`/ws`) matching existing Laravel JSON envelopes |
| State | `useOfflineStore` (`mode: 'lan_pc' \| 'standalone' \| null`), `useQueueStore`, `useRoomStore`, `useAuthStore` |
| Database conventions | Host-local SQLite catalog (`songs` metadata + `play_count`) — zero backend DB migrations |
| Design system | `mobapp/src/theme` (`Box`, `Text`, Restyle tokens) |
| Reference implementation | `mobapp/src/api/roomTransport.ts`, `mobapp/src/hooks/useEchoRoom.ts`, `mobapp/src/utils/midiTimeline.cjs` |
| Checks | `cd mobapp && npm run typecheck && npx eslint --quiet <changed files>` |
| Tests | `node --test mobapp/__tests__/*.test.cjs` · `cd backend && MIDI_ENABLED=false php artisan test --filter=Midi` |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Offline session store | `mobapp/src/store/useOfflineStore.ts` | Exists | EXTEND — add `mode`, `wsUrl`, `pin` |
| Room transport guard | `mobapp/src/api/roomTransport.ts` | Exists | EXTEND — support `standalone` RFC 1918 HTTP base URL |
| Room WebSocket hook | `mobapp/src/hooks/useEchoRoom.ts` | Exists | EXTEND — delegate to `localWsClient.ts` when `mode === 'standalone'` |
| QR display / scanner | `mobapp/src/components/room/QRCodeModal.tsx`, `QRScannerModal.tsx` | Exists | EXTEND — encode/parse `qm-local://` payloads |
| Create Room screen | `mobapp/src/screens/CreateRoomScreen.tsx` | Exists | EXTEND — add Standalone Host toggle with Expo Go guard |
| Queue / Song API clients | `mobapp/src/api/songApi.ts`, `queueApi.ts`, `roomApi.ts`, `playbackApi.ts` | Exists | REUSE — contract parity removes need for parallel API clients |
| Pure protocol helpers | `mobapp/src/utils/standaloneProtocol.cjs` | NONE | CREATE — RFC 1918 guard, `qm-local://` parser, WS envelope validator |
| Pure room/queue state machine | `mobapp/src/utils/standaloneQueue.cjs` | NONE | CREATE — deterministic non-interruptive append, idempotency, roles |
| Lightweight WS client | `mobapp/src/services/localWsClient.ts` | NONE | CREATE — replaces `pusher-js`/Reverb in standalone mode |
| Embedded native host server | `mobapp/modules/local-host-server/` | NONE | CREATE — HTTP/1.1 + RFC 6455 WS server, Foreground Service, SQLite |
| Host JS bridge | `mobapp/src/services/standaloneHost.ts` | NONE | CREATE — bridges native module to `standaloneQueue.cjs` and stores |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `mobapp/src/utils/standaloneProtocol.cjs` | Create | TASK-01 | FR-02, FR-04, FR-11, AC-02, AC-03 |
| 2 | `mobapp/__tests__/standaloneProtocol.test.cjs` | Create | TASK-01 | AC-02, AC-03 |
| 3 | `mobapp/src/utils/standaloneQueue.cjs` | Create | TASK-02 | FR-02, FR-03, FR-08, AC-04, AC-05, AC-06, AC-07, AC-10 |
| 4 | `mobapp/__tests__/standaloneQueue.test.cjs` | Create | TASK-02 | AC-04, AC-05, AC-06, AC-07, AC-10 |
| 5 | `mobapp/src/services/localWsClient.ts` | Create | TASK-03 | FR-04, FR-09, AC-09 |
| 6 | `mobapp/__tests__/localWsClient.test.cjs` | Create | TASK-03 | AC-09 |
| 7 | `mobapp/src/store/useOfflineStore.ts` | Modify | TASK-04 | FR-11, AC-12 |
| 8 | `mobapp/src/api/roomTransport.ts` | Modify | TASK-04 | FR-07, FR-11, AC-02 |
| 9 | `mobapp/modules/local-host-server/` | Create | TASK-05 | FR-01, FR-04, FR-08, AC-01, AC-10, AC-11 *(BLOCKED Q-01)* |
| 10 | `mobapp/src/services/standaloneHost.ts` | Create | TASK-06 | FR-01, FR-05, FR-06, AC-01, AC-08 *(BLOCKED Q-01, Q-02)* |
| 11 | `mobapp/src/hooks/useEchoRoom.ts` | Modify | TASK-07 | FR-04, FR-09, AC-03, AC-09 |
| 12 | `mobapp/src/components/room/QRCodeModal.tsx` | Modify | TASK-08 | FR-02, AC-03 |
| 13 | `mobapp/src/components/room/QRScannerModal.tsx` | Modify | TASK-08 | FR-02, AC-03 |
| 14 | `mobapp/src/screens/CreateRoomScreen.tsx` | Modify | TASK-09 | FR-10, FR-11, AC-11 |
| 15 | `mobapp/src/components/player/MidiPlayer.tsx` | Modify | TASK-10 | FR-06, AC-05 *(BLOCKED Q-02, Q-03)* |
| 16 | `mobapp/src/utils/midiParser.cjs` | Modify | TASK-14 | FR-14, FR-15, AC-15, AC-16 |
| 17 | `mobapp/__tests__/midiParser.test.cjs` | Modify | TASK-14 | AC-15, AC-16 |
| 18 | `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/MidiEngine.kt` | Create | TASK-14 | FR-14, FR-15 |
| 19 | `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/LocalMidiPlayer.kt` | Modify | TASK-14 | FR-15, AC-16 |
| 20 | `mobapp/modules/local-host-server/android/src/main/cpp/CMakeLists.txt` | Create | TASK-15 | FR-14, D-07 |
| 21 | `mobapp/modules/local-host-server/android/src/main/cpp/fluidsynth_jni.cpp` | Create | TASK-15 | FR-14, FR-15, AC-15, AC-17 |
| 22 | `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/FluidSynthMidiPlayer.kt` | Create | TASK-15 | FR-14, FR-15, AC-15, AC-16, AC-17 |
| 23 | `mobapp/modules/local-host-server/android/build.gradle` | Modify | TASK-15 | FR-14, D-07 |
| 24 | `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/LocalHostServerModule.kt` | Modify | TASK-16 | FR-14, FR-15, AC-15, AC-16 |
| 25 | `mobapp/modules/local-host-server/index.ts` | Modify | TASK-16 | FR-14, FR-15, AC-15, AC-16 |
| 26 | `mobapp/src/api/midiApi.ts` | Modify | TASK-16 | FR-14, AC-15 |
| 27 | `mobapp/src/components/player/MidiPlayer.tsx` | Modify | TASK-16 | FR-14, FR-15, AC-15, AC-16 |

---

## 4. Phase 1 — Preparation & Pure Core Logic (No Native Build Required)

- **Goal:** Build and fully test the protocol, RFC 1918 guard, non-interruptive room/queue state machine, and WebSocket client in Node before writing native Kotlin/Swift code.
- **Exit check:** `node --test mobapp/__tests__/*.test.cjs` passes 100%.

- [x] **TASK-01 — Implement standalone protocol & QR parser**
  - **Files:** `mobapp/src/utils/standaloneProtocol.cjs` (Create), `mobapp/__tests__/standaloneProtocol.test.cjs` (Create)
  - **Change:** Add `isPrivateLanHost(ip)`, `encodeStandaloneQr({ host, port, roomCode, pin })`, `parseStandaloneQr(raw)`, and `validateWsEnvelope(msg)`.
  - **Test:** `mobapp/__tests__/standaloneProtocol.test.cjs` — asserts RFC 1918 acceptance (`192.168.1.5`, `10.0.0.2`, `172.16.0.4`, `127.0.0.1`), public host rejection (`example.com`, `8.8.8.8`), malformed QR rejection, and valid envelope parsing.
  - **Covers:** FR-02, FR-04, FR-11, AC-02, AC-03
  - **Depends on:** None
  - **Done when:** All unit tests in `standaloneProtocol.test.cjs` pass.

- [x] **TASK-02 — Implement deterministic non-interruptive room/queue state machine**
  - **Files:** `mobapp/src/utils/standaloneQueue.cjs` (Create), `mobapp/__tests__/standaloneQueue.test.cjs` (Create)
  - **Change:** Implement pure state machine handling `joinRoom(pin)`, `addQueueItem(token, song, idempotencyKey)`, `removeQueueItem(token, id)`, `reorderQueue(token, ids)`, `advanceNext(token)`, and `closeRoom(token)`. Enforce that `addQueueItem` while `currentPlaying !== null` never mutates `currentPlaying`.
  - **Test:** `mobapp/__tests__/standaloneQueue.test.cjs` — asserts invalid PIN `401`, guest adding while playing preserves `currentPlaying` & emits sequential `1..N` positions, idempotency replay deduplication, guest calling `next`/`reorder` returns `403`, and `closeRoom` emits `room.closed`.
  - **Covers:** FR-02, FR-03, FR-08, AC-04, AC-05, AC-06, AC-07, AC-10
  - **Depends on:** TASK-01
  - **Done when:** All unit tests in `standaloneQueue.test.cjs` pass.

- [x] **TASK-03 — Implement lightweight WebSocket client with backoff**
  - **Files:** `mobapp/src/services/localWsClient.ts` (Create), `mobapp/__tests__/localWsClient.test.cjs` (Create)
  - **Change:** Create `LocalWsClient` with 15 s heartbeat, exponential reconnect (1 s → 10 s cap), `room.snapshot` sync trigger on reconnect, and typed event listener registration.
  - **Test:** `mobapp/__tests__/localWsClient.test.cjs` — asserts backoff sequence, clean close cancels timers, reconnect triggers snapshot request, and malformed JSON is ignored safely.
  - **Covers:** FR-04, FR-09, AC-09
  - **Depends on:** TASK-01
  - **Done when:** Unit test passes and `npm run typecheck` succeeds.

---

## 5. Phase 2 — Offline Mode & Native Embedded Server

- **Goal:** Add `standalone` mode isolation and the native embedded HTTP + WebSocket server module.
- **Exit check:** Native build succeeds and `GET /health` responds from a second device on LAN.

- [x] **TASK-04 — Extend offline store and transport guard for `standalone` mode**
  - **Files:** `mobapp/src/store/useOfflineStore.ts` (Modify), `mobapp/src/api/roomTransport.ts` (Modify)
  - **Change:** Add `mode: 'lan_pc' | 'standalone' | null`, `wsUrl`, and `pin`; allow plain `http://` base URLs strictly when `mode === 'standalone'` and `isPrivateLanHost(host)` passes.
  - **Test:** `mobapp/__tests__/offlineRoom.test.cjs` — verify PC-LAN and online isolation regressions remain green.
  - **Covers:** FR-07, FR-11, AC-02, AC-12
  - **Depends on:** TASK-01
  - **Done when:** Typecheck + existing offline tests pass.

- [x] **TASK-05 — Scaffold native Expo module `local-host-server` (HTTP + WS + Foreground Service)**
  - **Files:** `mobapp/modules/local-host-server/` (Create)
  - **Change:** Build native HTTP/1.1 + RFC 6455 WebSocket server running on a background thread pool, port fallback from `8787`, local IPv4 discovery, and Android Foreground Service notification. Provide graceful JS fallback returning `isAvailable: false` in Expo Go.
  - **Test:** Native instrumentation / manual probe on device verifying `GET /health`, WS echo, clean stop, and Expo Go `isAvailable === false`.
  - **Covers:** FR-01, FR-04, FR-08, AC-01, AC-10, AC-11
  - **Depends on:** TASK-01, TASK-02
  - **Done when:** `GET /health` responds from Guest phone with no PC/Reverb running, and Expo Go does not crash.

- [x] **TASK-06 — Wire Host JS bridge & local SQLite catalog**
  - **Files:** `mobapp/src/services/standaloneHost.ts` (Create)
  - **Change:** Connect `local-host-server` HTTP/WS callbacks to `standaloneQueue.cjs` and indexed SQLite catalog queries (supporting `q`, `field`, `filter`, `page`, `limit`).
  - **Test:** Automated 47,870-row SQLite query benchmark verifying p95 ≤ 250 ms and search contract parity.
  - **Covers:** FR-01, FR-05, FR-06, AC-01, AC-08
  - **Depends on:** TASK-02, TASK-05
  - **Done when:** Host serves search, join, queue, and WS events locally with p95 ≤ 250 ms.

---

## 6. Phase 3 — UI Integration

- **Goal:** Connect existing rooms, QR pairing, and player screens to `standalone` mode.
- **Exit check:** Full Host + Guest flow works over Mobile Hotspot without interrupting playback.

- [x] **TASK-07 — Route `useEchoRoom` to `localWsClient` in standalone mode**
  - **Files:** `mobapp/src/hooks/useEchoRoom.ts` (Modify)
  - **Change:** Branch on `session().mode === 'standalone'` to connect `LocalWsClient` instead of `getEcho()` (Reverb), mapping events onto existing Zustand store actions.
  - **Test:** `node --test mobapp/__tests__/localWsClient.test.cjs` + manual MT-03/MT-04.
  - **Covers:** FR-04, FR-09, AC-03, AC-09
  - **Depends on:** TASK-03, TASK-04
  - **Done when:** Guests receive live queue/song updates without Reverb.

- [x] **TASK-08 — Support `qm-local://` in QRCodeModal and QRScannerModal**
  - **Files:** `mobapp/src/components/room/QRCodeModal.tsx` (Modify), `mobapp/src/components/room/QRScannerModal.tsx` (Modify)
  - **Change:** Render standalone QR payload on Host and parse it on Guest to configure `useOfflineStore`.
  - **Test:** `mobapp/__tests__/standaloneProtocol.test.cjs` + MT-01.
  - **Covers:** FR-02, AC-03
  - **Depends on:** TASK-01, TASK-04
  - **Done when:** Guest scans Host QR and enters `GuestRoomScreen`.

- [x] **TASK-09 — Add Host Standalone entry & Expo Go notice in CreateRoomScreen**
  - **Files:** `mobapp/src/screens/CreateRoomScreen.tsx` (Modify)
  - **Change:** Show **Host Standalone (No PC)** option when native module is present; show non-crashing info banner in Expo Go; show solo fallback notice when Wi-Fi/Hotspot is off.
  - **Test:** Manual MT-01 and MT-05.
  - **Covers:** FR-10, FR-11, AC-11
  - **Depends on:** TASK-04, TASK-05
  - **Done when:** Screen compiles cleanly and handles Expo Go / no-Wi-Fi states gracefully.

- [x] **TASK-10 — Connect `MidiPlayer` to direct local Host audio source**
  - **Files:** `mobapp/src/components/player/MidiPlayer.tsx` (Modify)
  - **Change:** When Host is in `standalone` mode, read cues/audio/background videos from local file URIs without making HTTP calls, running playback on a dedicated audio priority thread.
  - **Test:** Manual MT-02 verifying zero pauses/stutters under concurrent Guest joins and queueing.
  - **Covers:** FR-06, AC-05
  - **Depends on:** TASK-06
  - **Done when:** Host plays local MIDI smoothly while 2+ Guests search and queue.

- [x] **TASK-12 — Add Guided "Setup Offline Library" Gate (Host Offline Only)**
  - **Files:** `mobapp/src/screens/CreateRoomScreen.tsx` (Modify), `mobapp/src/screens/OfflineLibrarySetupScreen.tsx` (Create)
  - **Change:** Implement the entry gate per `FR-12` / `AC-13`: Guests (`Join Room`) and Online Hosts bypass with `0 MB` songs required; Standalone Offline Hosts with `0` indexed songs are routed to **Setup Offline Library** with **Import Local Folder (`.mid` + `.sf2`)** (primary offline SAF path) and optional **Download Starter Pack**. Once ≥1 song is indexed, proceed directly to **Create Room**.
  - **Test:** Verify Guest join & Online host work with 0 songs; verify Standalone Offline Host routes to Setup screen at 0 songs and proceeds to Create Room when ≥1 song is indexed.
  - **Covers:** FR-12, AC-13
  - **Depends on:** TASK-06, TASK-09
  - **Done when:** `npm run typecheck`, ESLint, and manual gate check pass.

- [x] **TASK-13 — Add Optional Bundled SoundFont Asset Bootstrap Plugin**
  - **Files:** `mobapp/plugins/withBundledSoundfont.js` (Create), `mobapp/assets/sf2/README.md` (Create), `mobapp/app.json` (Modify)
  - **Change:** Add Expo config plugin copying optional `mobapp/assets/sf2/default.sf2` into `android/app/src/main/assets/sf2/default.sf2` during prebuild/EAS build, silently skipping when absent.
  - **Test:** `node -c mobapp/plugins/withBundledSoundfont.js` and JSON validation of `mobapp/app.json`.
  - **Covers:** FR-13, AC-14
  - **Depends on:** TASK-05
  - **Done when:** Plugin syntax and `app.json` validation exit 0.

---

## 6b. Phase 3b — Native FluidSynth `.sf2` Synthesizer (Spec v1.1)

- **Goal:** Synthesize Standalone Host `.mid`/`.kar` playback through native Android `libfluidsynth` using user-selected or bundled `.sf2` SoundFonts, with automatic fallback to `LocalMidiPlayer` (`android.media.MediaPlayer`).
- **Exit check:** `node --test mobapp/__tests__/*.test.cjs` and `npm run typecheck` pass; Android APK compiles JNI bridge and plays `.sf2` audio with fallback verified.

- [x] **TASK-14 — Extract `MidiEngine` Kotlin interface & pure SoundFont precedence helper**
  - **Files:** `mobapp/src/utils/midiParser.cjs` (Modify), `mobapp/__tests__/midiParser.test.cjs` (Modify), `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/MidiEngine.kt` (Create), `LocalMidiPlayer.kt` (Modify)
  - **Change:** Add pure `selectSoundfontSource({ userSoundfontUri, bundledAvailable })` helper returning `'user' | 'bundled' | 'system_fallback'`; define `MidiEngine` Kotlin interface (`engineName`, `load`, `play`, `pause`, `seekTo`, `stop`, `getStatus`) and have `LocalMidiPlayer` implement it (`engineName = "mediaplayer"`).
  - **Test:** `mobapp/__tests__/midiParser.test.cjs` — asserts precedence (`user` over `bundled`, `bundled` when user unset, `system_fallback` when neither available).
  - **Covers:** FR-14, FR-15, AC-15, AC-16, D-08
  - **Depends on:** TASK-05, TASK-13
  - **Done when:** Node unit tests pass and `LocalMidiPlayer` implements `MidiEngine`.

- [x] **TASK-15 — Add Android CMake/JNI FluidSynth bridge & `FluidSynthMidiPlayer.kt`**
  - **Files:** `mobapp/modules/local-host-server/android/src/main/cpp/CMakeLists.txt` (Create), `fluidsynth_jni.cpp` (Create), `FluidSynthMidiPlayer.kt` (Create), `mobapp/modules/local-host-server/android/build.gradle` (Modify), `mobapp/modules/local-host-server/android/src/main/jniLibs/README.md` (Create)
  - **Change:** Configure `externalNativeBuild` CMake target `queuemic_fluidsynth` linking prebuilt `libfluidsynth.so` (`arm64-v8a`, `armeabi-v7a`) when present; implement JNI wrapper (`nativeCreate`, `nativeLoadSoundFont`, `nativeLoadMidi`, `nativePlay`, `nativePause`, `nativeSeekTo`, `nativeStop`, `nativeGetStatus`, `nativeDestroy`) keeping `fluid_synth` resident across tracks with the same `.sf2` and freeing `fluid_player` per track; implement `FluidSynthMidiPlayer` (`MidiEngine`, `engineName = "fluidsynth"`) with safe `UnsatisfiedLinkError` detection (`isNativeAvailable()`).
  - **Test:** Android Gradle CMake build when prebuilt `libfluidsynth.so` is placed in `jniLibs/`, plus graceful fallback when absent.
  - **Covers:** FR-14, FR-15, AC-15, AC-16, AC-17, D-07
  - **Depends on:** TASK-14
  - **Done when:** `FluidSynthMidiPlayer` compiles cleanly and safely reports `isNativeAvailable() == false` when `.so` is absent.

- [x] **TASK-16 — Wire SoundFont resolution & fallback into `LocalHostServerModule`, `midiApi`, and `MidiPlayer`**
  - **Files:** `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/LocalHostServerModule.kt` (Modify), `mobapp/modules/local-host-server/index.ts` (Modify), `mobapp/src/api/midiApi.ts` (Modify), `mobapp/src/components/player/MidiPlayer.tsx` (Modify)
  - **Change:** Extend `midiLoad(filePath, soundfontPath?)` to resolve SoundFont (`soundfontPath` → extract bundled `assets/sf2/default.sf2` to `filesDir/sf2/default.sf2` → fallback to `LocalMidiPlayer`), return `{ isLoaded, duration, engine }`, and expose `engine` in `NativeMidiStatus`. In `midiApi.ts` / `MidiPlayer.tsx`, resolve `useOfflineLibraryStore.getState().soundfontUri` (copying SAF `content://` to local cache once if needed) and pass it to `loadNativeMidi(uri, soundfontPath)`.
  - **Test:** `cd mobapp && npm run typecheck && node --test __tests__/*.test.cjs`.
  - **Covers:** FR-14, FR-15, AC-15, AC-16, AC-17
  - **Depends on:** TASK-14, TASK-15
  - **Done when:** Typecheck + Node tests pass with 0 errors and `StandaloneMidiSound` passes resolved SoundFont path.

- [ ] **TASK-17 — Validate FluidSynth `.sf2` playback, fallback, and reuse on Android device**
  - **Files:** None (validation only)
  - **Change:** Place prebuilt `libfluidsynth.so` (`arm64-v8a`, `armeabi-v7a`) and an open-license `.sf2`, build Android APK, and verify AC-15 (`.sf2` audible + `engine: "fluidsynth"`), AC-16 (fallback to `engine: "mediaplayer"` without `.sf2`), and AC-17 (song 1 → song 2 SoundFont reuse + 0 dropouts under 5 concurrent Guests).
  - **Test:** Physical Android APK validation (MT-01..MT-05 + AC-15..AC-17).
  - **Covers:** AC-15, AC-16, AC-17, SC-02
  - **Depends on:** TASK-15, TASK-16
  - **Done when:** AC-15, AC-16, and AC-17 are confirmed on a physical Android device.

---

### Phase 3c — v1.2 Amendments (R2 Cloud Library, Host-Toggled Guest Controls, & Guest Local Bundled BG)

- [x] **TASK-18 — Online R2 Cloud Library Starter Pack manifest, Wi-Fi pack transfer, and portable catalog**
  - **Files:** `backend/routes/api.php`, `backend/app/Http/Controllers/Api/V1/CloudLibraryController.php`, `backend/app/Services/R2SongLibrary.php`, `backend/config/services.php`, `backend/tests/Feature/CloudLibraryTest.php`, `mobapp/src/services/wifiPacks.ts`, `mobapp/src/utils/portableCatalog.cjs`, `mobapp/src/store/useOfflineLibraryStore.ts`, `mobapp/__tests__/offlineSession.test.cjs`, `mobapp/__tests__/portableCatalog.test.cjs`
  - **Change:** Add `POST /api/v1/offline-library/cloud` (`throttle:30,1`, installed-app header checks, presigned R2 `queuemic-packs-v1` manifest), per-pack retry/manifest reuse/NetInfo auto-resume, local Wi-Fi pack transfer, and portable `catalog.json` indexing.
  - **Test:** `php artisan test --filter=CloudLibraryTest` (3/3 passed), `node --test __tests__/offlineSession.test.cjs __tests__/portableCatalog.test.cjs` (passed).
  - **Covers:** FR-12, AC-18
  - **Depends on:** TASK-12
  - **Done when:** Cloud library manifest security/throttle tests and mobile download retry/NetInfo/portable catalog unit tests pass.

- [x] **TASK-19 — Host-toggled standalone Guest controls and Guest local APK-bundled background video**
  - **Files:** `mobapp/src/utils/standaloneQueue.cjs`, `mobapp/src/utils/standaloneRouter.cjs`, `mobapp/src/utils/standaloneProtocol.cjs`, `mobapp/src/services/localWsClient.ts`, `mobapp/src/hooks/useEchoRoom.ts`, `mobapp/src/services/standaloneHost.ts`, `mobapp/src/screens/GuestRoomScreen.tsx`, `mobapp/src/components/player/MidiPlayer.tsx`, `mobapp/__tests__/standaloneQueue.test.cjs`
  - **Change:** Add `PATCH /rooms/{code}/settings` (`requireHost`), `room.settings.updated` WS event, conditional Guest playback/skip/reorder authorization when enabled by Host, and allow Standalone Guests to render locally bundled APK clips (`1.mp4..5.mp4`) with local Hide/Show BG toggle.
  - **Test:** `node --test __tests__/standaloneQueue.test.cjs` (passed), `npm run typecheck` (0 errors), `npx eslint src/components/player/MidiPlayer.tsx` (0 errors).
  - **Covers:** FR-02, FR-04, D-06, AC-19, AC-20
  - **Depends on:** TASK-02, TASK-07, TASK-10
  - **Done when:** Standalone settings/guest-control unit tests, typecheck, and ESLint pass with 0 errors.

---

## 7. Phase 4 — Validation

- [ ] **TASK-11 — Run full regression & device validation**
  - **Files:** None (verification only)
  - **Change:** Run mobile typecheck, lint, Node unit tests, backend MIDI suite, and execute MT-01 through MT-05 on physical devices.
  - **Test:** `npm run typecheck`, `node --test __tests__/*.test.cjs`, `php artisan test --filter=Midi`, MT-01..MT-05.
  - **Covers:** AC-01..AC-12, SC-01..SC-05
  - **Depends on:** TASK-01..TASK-10
  - **Done when:** All automated suites pass and MT-01..MT-05 are confirmed.

---

## 8. Acceptance Walk

| AC | Verified By | Delivered By |
| --- | --- | --- |
| AC-01 | Native probe + MT-01 | TASK-05, TASK-06 |
| AC-02 | `standaloneProtocol.test.cjs` | TASK-01, TASK-04 |
| AC-03 | `standaloneProtocol.test.cjs` + MT-01 | TASK-01, TASK-07, TASK-08 |
| AC-04 | `standaloneQueue.test.cjs` | TASK-02 |
| AC-05 | `standaloneQueue.test.cjs` + MT-02 | TASK-02, TASK-10 |
| AC-06 | `standaloneQueue.test.cjs` | TASK-02 |
| AC-07 | `standaloneQueue.test.cjs` | TASK-02 |
| AC-08 | SQLite 47,870-row benchmark | TASK-06 |
| AC-09 | `localWsClient.test.cjs` + MT-04 | TASK-03, TASK-07 |
| AC-10 | `standaloneQueue.test.cjs` + native probe | TASK-02, TASK-05 |
| AC-11 | Expo Go smoke test + MT-05 | TASK-05, TASK-09 |
| AC-12 | Existing `mobapp` + `backend` suites | TASK-04, TASK-11 |
| AC-13 | Unit + manual entry flow check | TASK-12 |
| AC-14 | Plugin syntax check + EAS prebuild | TASK-13 |
| AC-15 | `midiParser.test.cjs` + Android device check | TASK-14, TASK-15, TASK-16, TASK-17 |
| AC-16 | `midiParser.test.cjs` + Android device fallback check | TASK-14, TASK-15, TASK-16, TASK-17 |
| AC-17 | Android device song transition + load check | TASK-15, TASK-16, TASK-17 |
| AC-18 | `CloudLibraryTest.php` + `offlineSession.test.cjs` + `portableCatalog.test.cjs` | TASK-18 |
| AC-19 | `standaloneQueue.test.cjs` + device check | TASK-19 |
| AC-20 | `MidiPlayer.tsx` + device check | TASK-19 |

---

## 9. Commands for the User

1. (Optional) Place a free/open-license GM SoundFont (`GeneralUser GS` or `TimGM6mb.sf2`) at `mobapp/assets/sf2/default.sf2` before building the APK.
2. Build an installable Android APK (`cd mobapp && npx eas-cli build -p android --profile preview`) to test the embedded Host server and Foreground Service on real devices (`TASK-11`).

---

## 10. Plan Change Log

| Revision | Date | Spec Version | Change | Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-21 | 1.0 | Created plan | All (TASK-01..TASK-11) |
| 2 | 2026-12-22 | 1.0 | Added TASK-12 for Guided Offline Library Setup Gate (Host Offline only, Guest bypass) | TASK-12 |
| 3 | 2026-12-22 | 1.0 | Added TASK-13 for Optional Bundled SoundFont Asset Bootstrap Plugin (`withBundledSoundfont.js`) | TASK-13 |
| 4 | 2026-12-22 | 1.1 | Added Phase 3b (TASK-14..TASK-17) for Native Android FluidSynth `.sf2` synthesizer (`FR-14`, `FR-15`, `AC-15`–`AC-17`) | TASK-14..TASK-17 |
| 5 | 2026-12-23 | 1.2 | Added Phase 3c (TASK-18..TASK-19) for R2 Cloud Library Starter Pack (`AC-18`), Host-toggled standalone Guest controls (`AC-19`), and Guest local bundled BG video (`AC-20`) per `verify.md` v3 §7 | TASK-18..TASK-19 |
