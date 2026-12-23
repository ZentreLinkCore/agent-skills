# Ticket Summary — Offline MIDI karaoke for installed QueueMic apps

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (queuemic) |
| Feature | Offline MIDI karaoke for installed QueueMic apps (Core PC-LAN + Background Video Stage + Standalone Phone-to-Phone + FluidSynth `.sf2` Synth + R2 Cloud Starter Pack & Guest Controls) |
| Branch | `T00004-midi` across `backend/` (2 commits, 35 files), `mobapp/` (4 commits + uncommitted code-review v2.1–v2.2 fixes, 103 files), `web/` (base `main`, 0 files — untouched) |
| Spec | [spec.md](spec.md) v1.1 (In Review) · [spec-background-video.md](spec-background-video.md) v1.0 (Draft) · [spec-standalone-offline.md](spec-standalone-offline.md) v1.2 (In Review) |
| Plan | [plan.md](plan.md) rev 2 (14/15 tasks) · [plan-background-video.md](plan-background-video.md) rev 1 (5/6 tasks) · [plan-standalone-offline.md](plan-standalone-offline.md) rev 5 (17/19 tasks) — 36/40 tasks total |
| Summary Run | v2 — 2026-12-23 — refreshed after investigation v2/v3 fixes, spec-standalone-offline v1.2 amendments, verify v5 PASS, and code-review v2.2 APPROVED |
| Sources | `context.md` v1, `touched-files.md` v1, `spec.md` v1.1, `spec-background-video.md` v1.0, `spec-standalone-offline.md` v1.2, `plan*.md`, `task.md`, `verify.md` v5, `code-review.md` v2.2, `investigation.md` v3.1, `refactor.md` v1 |

---

## 1. Feature Purpose

Enables installed Android and iOS QueueMic apps to host and join offline MIDI karaoke rooms without internet in two modes: (1) PC-LAN mode where a local PC runs Laravel, Reverb, on-demand FluidSynth/FFmpeg MIDI rendering (2 GB LRU cache), and optional muted looping background video themes (`spec.md` §1–§3, `spec-background-video.md` §1–§3); and (2) Standalone Phone-to-Phone mode where an Android Host phone runs an embedded HTTP/1.1 + RFC 6455 WebSocket server, Foreground Service, Guided Offline Library Setup Gate (local folder, local Wi-Fi transfer, or optional online R2 Cloud Starter Pack), native FluidSynth `.sf2` / Android `MediaPlayer` MIDI playback, and optional Host-toggled guest controls while thin Guest phones search, queue, and view lyrics/bundled backgrounds without interrupting active playback (`spec-standalone-offline.md` v1.2 §1–§3). Online YouTube rooms and `web/` remain strictly untouched (`spec.md` §4).

## 2. Status

- Specify: Complete & synced across 3 specs and 3 plans — 40 total tasks; `spec-standalone-offline.md` v1.2 In Review (`task.md` §1, `spec-standalone-offline.md`).
- Implement: 36/40 tasks done (14/15 core · 5/6 BG video · 17/19 standalone) (`task.md` §1, `plan*.md`).
- Verify: ✅ PASS (17 AC pending manual check) — READY FOR MERGE; 0 blockers, 0 required fixes; 55/55 PHPUnit (763 assertions), 68/68 Node at verify v5, `tsc` 0 errors, `eslint` 0 errors (`verify.md` v5).
- Investigation: v1 (`LocalMidiPlayer.kt`), v2 (#1–#8 fixed in source; #9 infinite-scroll hardware check pending), and v3.1 (cloud download retry, 45-min manifest reuse, sanitized errors, NetInfo debounce, `throttle:30,1` fixed in source) (`investigation.md` v3.1, `task.md` §1).
- Code review: APPROVED (after fix pass v2.2) — all v1 (#1–#6) and v2 (#1–#4) findings closed; 71/71 Node tests, `tsc` 0 errors, `eslint` 0 errors (`code-review.md` v2.2).
- Refactor: ✅ BEHAVIOR PRESERVED — extracted `orientationLifecycle.cjs` + 4 characterization tests (`refactor.md` v1).
- Waiting on: Physical device / Wi-Fi validation (`TASK-11`, `BG-05`, `SA-11`, `SA-17`), Android release checks (`investigation.md` §7 + #9 scrolling), and Android preview APK build (`task.md` §4).

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `backend/routes/midi.php`, `bootstrap/app.php`, `config/karaoke.php` | A / M | backend | Conditional LAN MIDI & background video routes + `RequireMidiApp` gate (`plan.md`, `plan-background-video.md`) | planned + changed |
| `backend/routes/api.php`, `app/Http/Controllers/Api/V1/CloudLibraryController.php`, `app/Services/R2SongLibrary.php`, `config/services.php`, `tests/Feature/CloudLibraryTest.php` | M / A | backend | Online R2 Cloud Library Starter Pack manifest endpoint `POST /api/v1/offline-library/cloud` (`throttle:30,1`, installed-app gate, presigned R2 URLs) (`plan-standalone-offline.md` TASK-18, `spec-standalone-offline.md` v1.2) | planned + changed |
| `backend/app/Http/Middleware/RequireMidiApp.php`, `MidiController.php`, `SongController.php` | A / M | backend | Installed-app LAN gate, cues/audio/background streaming, conditional online/MIDI search meta (`plan.md`, `verify.md` v1 #5) | planned + changed |
| `backend/app/Services/KaraokeProvider/{MidiKaraokeProvider,MidiRenderer}.php`, `Console/Commands/{ImportMidi,PrepareMidiSong}.php` | A | backend | SMF parser, on-demand FluidSynth/FFmpeg renderer with 2 GB LRU cache, index-only import + serialized prewarm (`plan.md` TASK-02/04/13) | planned + changed |
| `backend/app/Models/Song.php`, `Queries/Song/SearchKaraokeSongsQuery.php`, `Queries/Queue/GetRoomQueueQuery.php`, `Actions/Queue/AddSongToQueueAction.php`, `Actions/Room/CleanupInactiveRoomsAction.php`, `Requests/V1/{AddQueue,SearchSongs}Request.php` | M | backend | Hide `metadata_payload`, catalog search/pagination upgrade, sequential queue positions, idle-cleanup MIDI protection (`plan.md`, `verify.md` v1 #4) | planned + changed |
| `backend/phpunit.xml`, `backend/docs/offline.md`, `backend/tests/Feature/Midi*Test.php` | M / A | backend/tests | Isolate `MIDI_ENABLED=false` in PHPUnit, LAN docs, 5 MIDI feature suites (`plan.md`, `verify.md` v1 #8) | planned + changed |
| `mobapp/modules/local-host-server/` (`LocalHttpWsServer.kt`, `LocalHostForegroundService.kt`, `MidiEngine.kt`, `LocalMidiPlayer.kt`, `FluidSynthMidiPlayer.kt`, `LocalHostServerModule.kt`, `CMakeLists.txt`, `fluidsynth_jni.cpp`, `build.gradle`, `index.ts`) | A | native/android | Embedded HTTP/WS server + token auth, Foreground Service (host + download modes), SAF tree picker, track-URI-scoped `LocalMidiPlayer` + FluidSynth `.sf2` JNI engine (`plan-standalone-offline.md` SA-05/14/15/16, `investigation.md` v1/v2) | planned + changed |
| `mobapp/src/components/player/MidiPlayer.tsx`, `src/api/{midiApi,bundledBackgrounds,localBackgrounds,roomTransport,roomApi,songApi,queueApi,playbackApi}.ts` | A / M | frontend | Shared PC-LAN & Standalone MIDI player (`loadedUri` state), theme crossfade & APK-bundled/host-uploaded BG video stage, KTV lyrics, isolated transport & Echo skip (`plan*.md`, `verify.md` v3 #1) | planned + changed |
| `mobapp/src/hooks/{useEchoRoom,useAutoLandscapeFullscreen}.ts`, `src/services/{standaloneHost,localWsClient,wifiPacks,echo,serverClock}.ts` | A / M | frontend | Standalone WS client & Host bridge (`room.settings.updated`), R2 cloud & local Wi-Fi pack transfer (retry, manifest cache, 20 s timeout), Reverb isolation, two-way auto-landscape fullscreen (`plan*.md`, `refactor.md` v1, `code-review.md` v2 #4) | planned + changed |
| `mobapp/src/store/{useOfflineStore,useOfflineLibraryStore,offlinePersistence,useQueueStore,useRoomStore,useAuthStore,usePlaybackStore}.ts` | A / M | frontend | Isolated `lan_pc`/`standalone` session, double-slot atomic offline library persistence, NetInfo debounce/auto-resume (cloud-only WAN check), server-authoritative queue promotion (`plan*.md`, `code-review.md` v1 #1, v2 #1) | planned + changed |
| `mobapp/src/screens/{Home,CreateRoom,JoinRoom,HostPlayer,GuestRoom,SongSearch,OfflineLibrarySetup,Settings}Screen.tsx`, `src/components/{MidiFolderBrowser.tsx,room/QRCodeModal.tsx,room/QRScannerModal.tsx,common/SongThumbnail.tsx,search/SongSearchModal.tsx}` | A / M | frontend | Offline entry, `QM-LAN:` / `qm-local://` QR pairing, Guided Offline Library Setup Gate, guest reorder rollback, recycled thumbnail fix (`plan*.md`, `code-review.md` v1 #2, v2 #3) | planned + changed |
| `mobapp/src/utils/{offlineRoom,midiTimeline,midiBackground,midiParser,offlineLibrary,orientationLifecycle,portableCatalog,standaloneProtocol,standaloneQueue,standaloneRouter}.cjs`, `mobapp/__tests__/*.test.cjs` (12 files) | A | frontend/tests | Pure CommonJS protocol, state machine (`PATCH /settings`, `max_queue_per_user`), parser, portable catalog, SoundFont precedence, orientation lifecycle + 71 Node unit tests (`plan*.md`, `code-review.md` v2 #2) | planned + changed |
| `mobapp/assets/backgrounds/1.mp4..5.mp4`, `mobapp/plugins/{withLocalLanCleartext,withBundledSoundfont,withPictureInPicture}.js`, `mobapp/app.json`, `mobapp/package.json`, `mobapp/CHANGELOG.md` | A / M | config | Bundled standalone BG videos, LAN cleartext & optional `default.sf2` plugins, `expo-audio`/`expo-video`, version `1.3.0` build `4` (`plan*.md`) | planned + changed |
| `web/*` | — | frontend | Strictly online-only; 0 changes (`spec.md` §4, `verify.md` v5) | untouched (Do NOT touch) |

## 4. Architecture Decisions

- Installed mobile apps only for offline rooms; `web/` remains online-only and PC serves API/Reverb/media with no browser UI (`spec.md` §15 D-01, D-03).
- On-demand FluidSynth + FFmpeg MP3 rendering with 2 GB LRU cache and serialized `midi:prepare` worker supersedes eager full-library pre-render as default (`spec.md` §16 2026-12-22).
- Background videos stream via authenticated HTTP Range requests from `MIDI_VIDEO_ROOT` (1-level theme subfolders) with 900 ms A/B crossfade and local Guest toggle; Host **Next BG** button removed per user preference (`spec-background-video.md` §15 D-01–D-04, §16 Case 1).
- Standalone Phone-to-Phone mode uses an Android-first embedded HTTP/1.1 + raw RFC 6455 WebSocket server (`local-host-server`, no Reverb/Pusher), SAF folder picker + optional R2 Cloud Starter Pack (`POST /api/v1/offline-library/cloud`) / local Wi-Fi transfer, and thin-Guest remote-control songbooks with optional Host-toggled playback/reorder (`PATCH /rooms/{code}/settings`) and locally bundled APK background clips `1.mp4..5.mp4` (`spec-standalone-offline.md` v1.2 §15 D-01–D-06).
- Standalone Host MIDI audio uses native `FluidSynthMidiPlayer` (prebuilt `libfluidsynth.so` + CMake/JNI, Oboe → OpenSL ES) when a `.sf2` and native `.so` are present, resolving `user soundfontUri` → bundled `assets/sf2/default.sf2` → automatic `LocalMidiPlayer` (`android.media.MediaPlayer`) fallback (`spec-standalone-offline.md` v1.2 D-07, D-08; `investigation.md` v1).

## 5. Important Constraints

- **Do-Not-Touch preserved:** `web/`, existing online room routes in `backend/routes/api.php` (only `POST /api/v1/offline-library/cloud` added per `spec-standalone-offline.md` v1.2), historical migrations, `src/api/client.ts`, and `YouTubeKaraokeProvider.php` remain untouched (`spec.md` §14, `verify.md` v5).
- **Security & Auth:** `Song::$hidden` hides `metadata_payload` (`verify.md` v1 #4); standalone HTTP read routes and `/ws` handshake validate member bearer tokens (`verify.md` v1 #1); `PATCH /rooms/{code}/settings` requires Host auth and guest control routes default to `403 HOST_ONLY` (`spec-standalone-offline.md` v1.2 §13); `POST /api/v1/offline-library/cloud` enforces `X-Platform`, `!Origin`, UUID `X-QueueMic-Install`, `throttle:30,1`, and `Cache-Control: private, no-store` (`verify.md` v5); plain HTTP/WS is restricted to RFC 1918 LAN IPs and `localhost` (`spec-standalone-offline.md` §13).
- **Offline LAN & State Safety:** `useOfflineLibraryStore.downloadPacks` scopes `isInternetReachable === false` checks to `source.kind === 'cloud'` so local Wi-Fi transfers work on offline LAN routers (`code-review.md` v2 #1); `StandaloneMidiSound` derives `loaded` from `loadedUri === uri` (`verify.md` v3 #1); `useQueueStore.addToQueue` promotes only server-authoritative `status === 'playing'` items (`code-review.md` v1 #1); `SongThumbnail` tracks `failedUri` (`code-review.md` v1 #2); `standaloneQueue.addQueueItem` enforces `max_queue_per_user` for non-host members (`code-review.md` v2 #2); `GuestRoomScreen.handleMoveQueueItem` rolls back on error (`code-review.md` v2 #3).
- **Online Compatibility:** `SongController::search` omits `meta` when `MIDI_ENABLED=false` (`verify.md` v1 #5); `backend/phpunit.xml` pins `MIDI_ENABLED=false` (`verify.md` v1 #8); `playbackApi.updatePlaybackState` skips `getEcho()` in standalone mode (`verify.md` v1 #7).

## 6. Open Items

- Manual Wi-Fi validation for PC-LAN MIDI (`TASK-11` — Core `AC-01`, `AC-03`, `AC-05`, `AC-06`, `AC-08`, `AC-09`) (`task.md` §4, `verify.md` v5 §6).
- Manual Wi-Fi UI validation for Background Video Stage (`BG-05` — BG Video `AC-03`, `AC-04`, `AC-06`) (`task.md` §4, `verify.md` v5 §6).
- Android preview APK build (`cd mobapp && npx eas-cli build -p android --profile preview`) + physical device validation for Standalone mode (`SA-11` — `AC-01`, `AC-03`, `AC-10`, `AC-11`, `AC-20`), FluidSynth `.sf2` engine (`SA-17` — `AC-15`, `AC-16`, `AC-17`), and `investigation.md` §7 + #9 large-library infinite scroll (`task.md` §3–§4, `verify.md` v5 §6).
- Specs `spec.md` (`In Review`), `spec-background-video.md` (`Draft`), and `spec-standalone-offline.md` v1.2 (`In Review`) await formal approval before ticket auto-close (`ticket-numbering.md` §5).

**Optional, not scheduled:** `verify.md` v5: 3 IMPROVEMENT items (#1 `expo-secure-store` for PC-LAN bearer token, #2 exact PPQN/ms-to-tick seek in `fluidsynth_jni.cpp`, #3 `max_queue_per_user` — #3 already resolved in `code-review.md` v2.2 #2).

## 7. Future Improvements

- Persist PC-LAN offline bearer token in `expo-secure-store` instead of `AsyncStorage` (`verify.md` v5 Improvement #1).
- Pass exact PPQN / ms-to-tick target into `fluidsynth_jni.cpp:nativeSeekTo` for variable-tempo MIDI seeks (`verify.md` v5 Improvement #2).
- iOS native standalone host server support — deferred until Android standalone passes device validation (`spec-standalone-offline.md` §15 D-04).
- Desktop client, key changes, scoring, cloud replication, Bluetooth/Wi-Fi Direct mesh — excluded from T00004 scope (`spec.md` §4, `spec-standalone-offline.md` §4).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](spec.md) | v1.1 | In Review | Core PC-LAN API contracts, MIDI parser/renderer rules, AC-01–AC-11 |
| [spec-background-video.md](spec-background-video.md) | v1.0 | Draft | Background video Range stream, theme cycling, AC-01–AC-07 |
| [spec-standalone-offline.md](spec-standalone-offline.md) | v1.2 | In Review | Embedded Host server, Offline Library Gate, R2 Cloud Starter Pack, Host-toggled Guest controls, FluidSynth `.sf2` synth, AC-01–AC-20 |
| [plan.md](plan.md) · [plan-background-video.md](plan-background-video.md) · [plan-standalone-offline.md](plan-standalone-offline.md) | rev 2 · rev 1 · rev 5 | In Progress (36/40) | File-level task breakdown and remaining manual validation tasks |
| [task.md](task.md) | 2026-12-23 | Active | Live progress checklist and activity log |
| [verify.md](verify.md) | v5 | ✅ PASS (17 AC pending manual check) | Full spec conformance matrix and manual verification table |
| [investigation.md](investigation.md) | v3.1 | ✅ ROOT CAUSE CONFIRMED (after fix pass v3.1) | ExoPlayer MIDI gap, standalone v2 fixes, cloud download retry/NetInfo fixes, and §7 device checklist |
| [code-review.md](code-review.md) | v2.2 | APPROVED (after fix pass v2.2) | Diff review findings (v1 #1–#6, v2 #1–#4) and resolutions |
| [refactor.md](refactor.md) | v1 | ✅ BEHAVIOR PRESERVED | `orientationLifecycle.cjs` extraction and characterization tests |

<!-- Run history -->
- v1 — 2026-12-22 — initial compression after verify v2, code-review v1.1, investigation v1, and refactor v1 (34/38 tasks) — Active
