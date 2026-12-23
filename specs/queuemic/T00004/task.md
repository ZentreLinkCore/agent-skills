# Task Tracker — Offline MIDI karaoke for installed QueueMic apps

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (queuemic) |
| Feature | Offline MIDI karaoke for installed QueueMic apps (Core + Background Video + Standalone Phone-to-Phone) |
| Branch | `T00004-midi` |
| Spec | [spec.md](spec.md) v1.1 · [spec-background-video.md](spec-background-video.md) v1.0 · [spec-standalone-offline.md](spec-standalone-offline.md) v1.2 |
| Plan | [plan.md](plan.md) rev 2 · [plan-background-video.md](plan-background-video.md) rev 1 · [plan-standalone-offline.md](plan-standalone-offline.md) rev 5 |
| Last Updated | 2026-12-23 by /webkit-fix T00004 --code-review |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · spec-background-video.md · spec-standalone-offline.md | 2026-12-23 | Complete & synced (40 total tasks; standalone v1.2 In Review) |
| Implement | plan.md · plan-background-video.md · plan-standalone-offline.md | 2026-12-23 | 36/40 tasks (14/15 core · 5/6 BG video · 17/19 standalone) |
| Verify | verify.md | 2026-12-23 | v5 — ✅ PASS (17 AC pending manual check) |
| Code review | code-review.md | 2026-12-23 | v2.2 — APPROVED (after fix pass v2.2) |
| Design review | design-review.md | — | — |
| Manual test | test-cases.md | — | — |
| Investigation | investigation.md | 2026-12-23 | v3.1 — Cloud download retry/manifest/debounce fixed in source (after fix pass v3.1) |
| Fix | verify.md · investigation.md · code-review.md | 2026-12-23 | code-review v2 Findings #1–#4 fixed (offline LAN Wi-Fi transfer, `max_queue_per_user`, guest reorder rollback, Wi-Fi `/library` timeout); 71/71 Node, `tsc` 0 errors, ESLint 0 errors; hardware checks pending. |

**Done:** 36/40 plan tasks. Investigation v2 addressed 8 of 9 primary findings; verify v3 Finding #1 fixed; specs amended to standalone v1.2.

**Next step:** `/webkit-summarize T00004`

---

## 2. Plan Tasks

### Core PC-LAN Offline MIDI (`plan.md` — 14/15 done)

- [x] TASK-01 — Prepare isolated LAN deployment
- [x] TASK-02 — Index private MIDI files
- [x] TASK-03 — Isolate search and queue
- [x] TASK-04 — Prepare local audio
- [x] TASK-05 — Serve current media
- [x] TASK-12 — Restrict LAN service to installed clients
- [x] TASK-06 — Enter native offline rooms
- [x] TASK-07 — Connect native local search and queue
- [x] TASK-08 — Build one native player
- [x] TASK-09 — Integrate native host and guest recovery
- [x] TASK-10 — Verify session isolation and online regression
- [x] TASK-13 — On-demand MIDI rendering + 2 GB LRU cache + serialized `midi:prepare` pre-warm
- [x] TASK-14 — Search Karaoke Catalog upgrade (multi-word, song #, tabs, filters, pagination) + 4 Queue fixes + FlatList memoization
- [x] TASK-15 — Offline room reload persistence, two-way auto-landscape fullscreen, Online-parity HUD, & `SongThumbnail` badges
- [ ] TASK-11 — Validate installed app rooms on Wi-Fi

### Background Video Stage (`plan-background-video.md`, ex-T00005 — 5/6 done)

- [x] BG-01 (TASK-01) — Configure optional LAN background video folder
- [x] BG-02 (TASK-02) — Serve authenticated LAN background catalog and Range stream
- [x] BG-03 (TASK-03) — Add `expo-video` dependency and clip-cycling helper
- [x] BG-04 (TASK-04) — Integrate background video stage into `midiApi` and `MidiPlayer`
- [x] BG-06 — Theme-per-song subfolders, 900 ms A/B crossfade, intro title card, 3-2-1 countdown, & 2-line alternating KTV lyrics
- [ ] BG-05 (TASK-05) — Run full MIDI regression suite and device validation

### Standalone Phone-to-Phone Offline Mode (`plan-standalone-offline.md`, ex-T00006 — 17/19 done)

- [x] SA-01 (TASK-01) — Implement standalone protocol & QR parser
- [x] SA-02 (TASK-02) — Implement deterministic non-interruptive room/queue state machine
- [x] SA-03 (TASK-03) — Implement lightweight WebSocket client with backoff
- [x] SA-04 (TASK-04) — Extend offline store and transport guard for `standalone` mode
- [x] SA-05 (TASK-05) — Scaffold native Expo module `local-host-server` (HTTP + WS + Foreground Service)
- [x] SA-06 (TASK-06) — Wire Host JS bridge & local SQLite catalog
- [x] SA-07 (TASK-07) — Route `useEchoRoom` to `localWsClient` in standalone mode
- [x] SA-08 (TASK-08) — Support `qm-local://` in QRCodeModal and QRScannerModal
- [x] SA-09 (TASK-09) — Add Host Standalone entry & Expo Go notice in CreateRoomScreen
- [x] SA-10 (TASK-10) — Connect `MidiPlayer` to direct local Host audio source
- [x] SA-12 (TASK-12) — Add Guided "Setup Offline Library" Gate (Host Offline Only)
- [x] SA-13 (TASK-13) — Add Optional Bundled SoundFont Asset Bootstrap Plugin (`withBundledSoundfont.js`)
- [x] SA-14 (TASK-14) — Extract `MidiEngine` interface & pure SoundFont precedence helper
- [x] SA-15 (TASK-15) — Add Android CMake/JNI FluidSynth bridge & `FluidSynthMidiPlayer.kt`
- [x] SA-16 (TASK-16) — Wire SoundFont resolution & fallback into `LocalHostServerModule`, `midiApi`, and `MidiPlayer`
- [x] SA-18 (TASK-18) — Online R2 Cloud Library Starter Pack manifest, Wi-Fi pack transfer, and portable catalog
- [x] SA-19 (TASK-19) — Host-toggled standalone Guest controls and Guest local APK-bundled background video
- [ ] SA-17 (TASK-17) — Validate FluidSynth `.sf2` playback, fallback, and reuse on Android device
- [ ] SA-11 (TASK-11) — Run full regression & device validation

---

## 3. Findings to Fix

- [x] [verify.md] Finding #1 (BLOCKER) — Enforce member bearer token auth on standalone HTTP read endpoints (`standaloneRouter.cjs`) and `/ws` handshake (`LocalHttpWsServer.kt`, `standaloneHost.ts`) — fixed 2026-12-22
- [x] [verify.md] Finding #2 (BLOCKER) — Fix stale `offline` closure in `JoinRoomScreen.tsx:joinRoom` so standalone QR join saves token in `useOfflineStore`, isolates `useAuthStore`/`lastRoom`, and connects `LocalWsClient` — fixed 2026-12-22
- [x] [verify.md] Finding #3 (BLOCKER) — Implement direct local Host audio & cue playback for standalone Host mode in `MidiPlayer.tsx` — fixed 2026-12-22
- [x] [verify.md] Finding #4 (BLOCKER) — Hide `metadata_payload` on `backend/app/Models/Song.php` so `POST /api/v1/rooms/{code}/queue` omits `source_file` and `asset_key` — fixed 2026-12-22
- [x] [verify.md] Finding #5 (REQUIRED FIX) — Omit `meta` from `SongController::search` when `MIDI_ENABLED=false` so `SongSearchTest` passes — fixed 2026-12-22
- [x] [verify.md] Finding #6 (REQUIRED FIX) — Allow entering Standalone Offline Host mode on `HomeScreen`/`CreateRoomScreen` when `EXPO_PUBLIC_LAN_ORIGIN` is unset — fixed 2026-12-22
- [x] [verify.md] Finding #7 (REQUIRED FIX) — Skip `getEcho()` in `playbackApi.updatePlaybackState` when `session().mode === 'standalone'` — fixed 2026-12-22
- [x] [verify.md] Finding #8 (REQUIRED FIX) — Add `<env name="MIDI_ENABLED" value="false"/>` to `backend/phpunit.xml` — fixed 2026-12-22
- [x] [code-review.md] Finding #1 (HIGH) — Remove `|| !state.currentPlaying` in `useQueueStore.addToQueue` so standalone `pending` songs are not promoted to `currentPlaying` — fixed 2026-12-22
- [x] [code-review.md] Finding #2 (HIGH) — Track `failedUri` instead of boolean `imgFailed` in `SongThumbnail.tsx` — fixed 2026-12-22

- [x] [investigation.md v2] #1–8 — standalone playback, transport, queue, teardown, timing, MP4 support and ranking fixed in source 2026-12-22
- [ ] [investigation.md v2] #9 — verify installed infinite scroll with a large library and capture any remaining failure.
- [x] [investigation.md v3] Cloud library download retry, 45-min manifest reuse, sanitized error messages, NetInfo debounce, and `throttle:30,1` — fixed 2026-12-23
- [x] [verify.md] Finding #1 (REQUIRED FIX) — Remove synchronous `setLoaded(false)` inside `useEffect` in `mobapp/src/components/player/MidiPlayer.tsx:749` so ESLint (`react-hooks/set-state-in-effect`) passes with 0 errors — fixed 2026-12-23
- [x] [code-review.md] Finding #1 (HIGH) — Scope `isInternetReachable === false` check in `useOfflineLibraryStore.downloadPacks` (`isOfflineNetState`, `scheduleAutoResume`) to `source.kind === 'cloud'` so local Wi-Fi (`source.kind === 'wifi'`) transfers work on offline LAN routers without internet — fixed 2026-12-23

**Optional, not scheduled:**

- [verify.md] Improvement #1 — Store PC-LAN offline bearer token in `expo-secure-store` instead of `AsyncStorage` (`offlinePersistence.ts`)

---

## 4. Waiting On

- Android release checks for solo mode, repeated rooms, uploaded MP4s, clip playback and #9 scrolling (investigation.md §7).

- Manual Wi-Fi validation for PC-LAN MIDI (`TASK-11`) and background video (`BG-05`)
- Android APK build (`cd mobapp && npx eas-cli build -p android --profile preview`) + physical device validation for Standalone Phone-to-Phone mode (`SA-11`) and FluidSynth `.sf2` engine (`SA-17`)

---

## 5. Activity Log

- 2026-12-23 · `/webkit-summarize T00004` · Updated `summary.md` to v2 (compressed specs v1.1/v1.0/v1.2, plans rev 2/1/5, verify v5 PASS, code-review v2.2 APPROVED, investigation v3.1, refactor v1; 36/40 tasks, 4 manual device tasks pending) · Active
- 2026-12-23 · `/webkit-fix T00004 --code-review` · Fixed code-review v2 Findings #2–#4 (`max_queue_per_user` enforcement in `standaloneQueue.cjs`, optimistic reorder rollback in `GuestRoomScreen.tsx`, Wi-Fi `/library` fetch timeout in `wifiPacks.ts` + 2 regression tests); 71/71 Node, `tsc` 0 errors, ESLint 0 errors · `code-review.md` → APPROVED (after fix pass v2.2)
- 2026-12-23 · `/webkit-fix T00004 --code-review` · Fixed code-review v2 Finding #1 (scoped `isInternetReachable === false` checks to `source.kind === 'cloud'` in `useOfflineLibraryStore.ts` + added offline LAN Wi-Fi regression test in `offlineSession.test.cjs`); 69/69 Node, `tsc` 0 errors, ESLint 0 errors · `code-review.md` → APPROVED WITH COMMENTS (after fix pass v2.1)
- 2026-12-23 · `/webkit-code-review T00004` · Ran v2 diff review of post-v1.1 commits (`backend` `c9d5a31`, `mobapp` `1c3be27`..`4a6f6f1`; `web/` untouched); found 0 critical, 1 high (#1 `useOfflineLibraryStore.downloadPacks` blocks local Wi-Fi transfers when `isInternetReachable === false`), 3 medium (#2–#4) · `code-review.md` → CHANGES REQUIRED
- 2026-12-23 · `/webkit-verify T00004` · Full v5 verification across all 3 specs (`spec.md` v1.1, `spec-background-video.md` v1.0, `spec-standalone-offline.md` v1.2) on clean working trees (`mobapp` `4a6f6f1`): 0 blockers, 0 required fixes, 21/38 ACs met automatically, 17 pending physical device/Wi-Fi validation; 55/55 PHPUnit, 68/68 Node, `tsc` 0 errors, `eslint` 0 errors · `verify.md` → ✅ PASS (17 AC pending manual check) (READY FOR MERGE)
- 2026-12-23 · `/webkit-verify T00004 AC-18,AC-19,AC-20` · Scoped v4 verification on standalone v1.2 amendments: `AC-18` MET, `AC-19` MET, `AC-20` UNVERIFIED (code & unit test verified; physical Guest device check pending); 0 new findings; 55/55 PHPUnit, 68/68 Node, `tsc` 0 errors, `eslint` 0 errors · `verify.md` → ✅ PASS (17 AC pending manual check) (scoped: AC-18, AC-19, AC-20)
- 2026-12-23 · `/webkit-specify T00004` · Amended T00004 specs per `verify.md` v3 §7 (Case 2): `spec.md` v1.1 Minor (§14 `routes/api.php` carve-out), `spec-background-video.md` v1.0 Minor (§14 Guest local bundled clips), `spec-standalone-offline.md` Major `v1.1` → `v1.2` (`In Review`; `FR-02`/`FR-04`/`FR-12`, §8.2–§8.3, `AC-18`–`AC-20`, §13, §14, `D-06`), and `plan-standalone-offline.md` rev 5 (`SA-18`, `SA-19`) · 36/40 tasks done · standalone spec v1.2 In Review
- 2026-12-23 · `/webkit-fix T00004 --verify` · Fixed verify v3 Finding #1 (replaced synchronous `setLoaded(false)` with `loadedUri === uri` in `MidiPlayer.tsx:741-772`); ESLint 0 errors, `tsc --noEmit` 0 errors, 68/68 Node tests · `verify.md` → ✅ PASS (16 AC pending manual check) (after fix pass v3.1)
- 2026-12-23 · `/webkit-verify T00004` · Full v3 re-verification across all 3 specs after investigation v2/v3 fixes and uncommitted standalone guest-control/BG changes; found 0 blockers, 1 required fix (#1 `MidiPlayer.tsx:749` ESLint `react-hooks/set-state-in-effect`), and Case 2 spec update needed for R2 cloud library (`routes/api.php`), standalone `PATCH /rooms/{code}/settings`, and guest bundled BG video; 55/55 PHPUnit, 68/68 Node, `tsc --noEmit` 0 errors · `verify.md` → ⚠ PASS WITH FIXES
- 2026-12-23 · `/webkit-fix T00004 --investigation` · Fixed v3 cloud download failures (3-attempt pack retry, 45-min manifest reuse, 20s fetch timeout, sanitized error messages, `task.release()`, NetInfo 2s/2.5s debounce + 5-retry cap, `throttle:30,1`); 17/17 `offlineSession` tests, 3/3 `CloudLibraryTest`, `tsc --noEmit` 0 errors · `investigation.md` → ✅ ROOT CAUSE CONFIRMED (after fix pass v3.1)
- 2026-12-22 · /webkit-fix T00004 --investigation · v2.1 partial. 49 Node tests and typecheck passed. Android export included only five background MP4s. Lint baseline remains. Physical checks pending.

- 2026-12-22 · `/webkit-summarize T00004` · Created `summary.md` v1 (compressed 3 specs, 3 plans, verify v2, investigation v1, code-review v1.1, refactor v1; 34/38 tasks, 4 manual device tasks pending) · Active
- 2026-12-22 · `/webkit-fix T00004 --code-review` · Fixed all 6 code-review findings (#1–#6: `useQueueStore`, `SongThumbnail`, `useAutoLandscapeFullscreen`, `LocalHostServerModule.kt`, `build.gradle`, unused vars); 34/34 Node tests, `tsc --noEmit` 0 errors · `code-review.md` → APPROVED (after fix pass v1.1)
- 2026-12-22 · `/webkit-code-review T00004` · Ran v1 diff code review across `backend/` and `mobapp/` (48 modified + 34 new files; `web/` untouched); found 0 critical, 2 high, 3 medium, 1 low · CHANGES REQUIRED
- 2026-12-22 · `/webkit-verify T00004` · Full v2 re-verification across all 3 specs (including standalone v1.1 FluidSynth `SA-14`–`SA-16`): 0 blockers, 0 required fixes; 52/52 PHPUnit, 34/34 Node tests, `tsc --noEmit` 0 errors · ✅ PASS (16 AC pending manual check)
- 2026-12-22 · `/webkit-implement T00004` · Implemented `SA-14`–`SA-16` (Native Android FluidSynth `.sf2` MIDI synthesizer: `MidiEngine.kt`, `CMakeLists.txt`, `fluidsynth_jni.cpp`, `FluidSynthMidiPlayer.kt`, conditional Gradle CMake build, SoundFont precedence `user` → `assets/sf2/default.sf2` → `LocalMidiPlayer` fallback, `resolveStandaloneSoundfontPath` in `midiApi.ts`, `MidiPlayer.tsx` wiring) · `node --test` 34/34 passed, `tsc --noEmit` 0 errors · 34/38 tasks done
- 2026-12-22 · `/webkit-specify T00004` · Major revision `v1.1` of `spec-standalone-offline.md` + `plan-standalone-offline.md` rev 4 (`SA-14`–`SA-17`): Native Android FluidSynth `.sf2` MIDI synthesizer (`FR-14`, `FR-15`, `AC-15`–`AC-17`, `D-07`, `D-08`) with automatic fallback to `LocalMidiPlayer` · 31/38 tasks done · spec v1.1 In Review
- 2026-12-22 · `/webkit-fix T00004 --investigation` · Implemented native Android `LocalMidiPlayer.kt` (`android.media.MediaPlayer`), JS bridge, `.mid` temp normalization, and `StandaloneMidiSound` in `MidiPlayer.tsx` (33/33 Node tests, `tsc --noEmit` 0 errors) · `investigation.md` §7 ticked & §9 resolved
- 2026-12-22 · `/webkit-fix T00004 --verify` · Fixed all 8 required findings (Findings #1–#8); 52/52 PHPUnit, 32/32 Node tests, `tsc --noEmit` 0 errors · `verify.md` → ✅ PASS (pending manual device validation) (after fix pass v1.1)
- 2026-12-22 · `/webkit-verify T00004` · Ran full v1 verification across Core PC-LAN, Background Video, and Standalone specs; found 4 blockers and 4 required fixes; applied Case 1 spec correction in `spec-background-video.md` · ❌ FAILED
- 2026-12-22 · `/webkit-specify T00004` · Audited and synced all remaining shipped enhancements into `T00004` specs, plans, and tracker: on-demand MIDI rendering + 2 GB LRU cache (`TASK-13`), Search Karaoke Catalog upgrade + Queue fixes + FlatList memoization (`TASK-14`), offline room persistence & auto-landscape KTV UX (`TASK-15`), theme-per-song crossfade & 2-line alternating lyrics (`BG-06`), and optional bundled SoundFont plugin (`FR-13`, `AC-14`, `SA-13`) · 31/34 tasks done
- 2026-12-22 · `/webkit-implement T00004` · Implemented `SA-12` (`TASK-12`) Guided Offline Library Setup Gate (`offlineLibrary.cjs`, `useOfflineLibraryStore.ts`, `OfflineLibrarySetupScreen.tsx`, `CreateRoomScreen.tsx`, `RootNavigator.tsx`) · `tsc` 0 errors, `eslint` 0 errors, 30/30 Node tests passed · 26/29 tasks done
- 2026-12-22 · `/webkit-specify T00004` · Added Entry & Offline Library Setup Gate (`FR-12`, `AC-13`, `SA-12` / `TASK-12`) to `spec-standalone-offline.md`, `plan-standalone-offline.md`, and `task.md` · 25/29 tasks done
- 2026-12-21 · `/webkit-implement T00004` · Implemented standalone `SA-05`–`SA-10` (Android native Expo module `local-host-server` with embedded HTTP/1.1 + RFC 6455 WS server & Foreground Service, `withLocalLanCleartext` plugin, `standaloneRouter.cjs` + `standaloneHost.ts`, `useEchoRoom` standalone WS, `qm-local://` QR pairing, `CreateRoomScreen` mode toggle with Expo Go guard, thin-Guest `MidiPlayer`) · `tsc` 0 errors, `eslint` 0 errors, 27/27 Node tests passed · 25/28 tasks done
- 2026-12-21 · `/webkit-implement T00004` · Locked standalone Q-01 (Android-first), Q-02 (folder picker SAF), Q-03 (thin Guest songbook); implemented Phase 1 `SA-01`–`SA-04` (`standaloneProtocol`, `standaloneQueue`, `localWsClient`, `useOfflineStore`, `roomTransport`) · 25/25 Node tests passed · 19/28 tasks done
- 2026-12-21 · consolidation · Moved ex-T00005 (`spec-background-video.md`, `plan-background-video.md`) and ex-T00006 (`spec-standalone-offline.md`, `plan-standalone-offline.md`) into `T00004` and removed `T00005/` and `T00006/` folders · 15/28 tasks done
- 2026-12-21 · `/webkit-implement T00004` · Verified `mobapp` TASK-06–TASK-10 implementation (`offlineRoom`, `midiTimeline`, `offlineSession` 8/8 Node tests pass; `tsc --noEmit` passes), bumped `mobapp` to `1.3.0` (build `4`), updated `plan.md` and `task.md` · 11/12 tasks done (`TASK-11` manual Wi-Fi validation pending)
- 2026-12-21 · `/webkit-specify T00004` · Created spec v1.0 and plan rev 1 (11 tasks, 39 files) · spec Draft
- 2026-12-21 · Codex /webkit-implement T00004 · User approved v1.0. LAN config, parser, importer, catalog, renderer implemented · 4 MIDI tests passed with renderer doubles. 2 playback tests passed.
- 2026-12-21 · /webkit-specify T00004 · Major scope correction from context v1 to spec v1.1 and plan rev 2 (12 tasks, 45 files). User confirmed PC server and installed apps only. Removed superseded offline web and WebView changes. Backend suite passed 47 tests before the new platform requirement. TASK-05 needs revalidation with TASK-12.
- 2026-12-21 · Codex /webkit-implement T00004 · User approved v1.1. PC platform gate and private media ready. One-song render 000001 with 299 cues and 253.02 seconds of non-silent MP3. Expo dependencies added. · 48 backend tests passed, 379 assertions. MIDI routes registered.
