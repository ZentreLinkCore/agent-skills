# Implementation Plan — Offline MIDI karaoke for installed QueueMic apps

## Metadata

| Field | Value |
| --- | --- |
| Project Name | QueueMic |
| Ticket Number | T00004 |
| Feature Name | Offline MIDI karaoke for installed QueueMic apps |
| Specification | `.agents/specs/queuemic/T00004/spec.md` |
| Based on Spec Version | 1.1 |
| Plan Revision | 2 |
| Created Date | 2026-12-21 |
| Plan Status | In Progress |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | QueueMic T00004. Active branch T00004-midi from main. Earlier T00004 search fixes were already merged. User changed scope after approving v1.0. |
| Components | backend PHP 8.5, Laravel 13. mobapp Expo 57 and React Native 0.86.3. Existing web stays online-only and outside the change map. |
| Platform | Laptop/PC API and private media. Android and iOS installed apps handle both roles. No desktop client found. |
| Interfaces | Use §8 and §13 of spec 1.1. The v1 context web paths are obsolete. The native client interceptor always sets its public base URL, so isolate LAN transport in a separate adapter. |
| State | Transient LAN session and role, local private media cache, existing room stores cleared on mode changes. |
| Database conventions | Existing numeric IDs, playback_sessions.room_id and songs.metadata_payload. No new migration. |
| Design system | Existing mobapp/src/components and native screens. |
| Reference implementation | mobapp/src/hooks/useEchoRoom.ts:90–123 and HostPlayerScreen.tsx:247,390. QRCodeModal.tsx:35 currently builds a public link for online rooms. |
| Checks | Run php artisan route:list --path=api, php -l on PHP changes, npm run typecheck and npm run lint in mobapp. Baseline Expo lint had 71 errors. Compare changed lines. |
| Tests | php artisan test with disposable SQLite, Node tests from §12, MT-01 to MT-05. Use physical app builds. Online regression only for web. |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| backend/config/karaoke.php | Path check, context v1 and source inspection | karaoke.php | EXTEND |
| backend/docs/offline.md | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline support |
| backend/app/Console/Commands/ImportMidi.php | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline support |
| backend/app/Services/KaraokeProvider/MidiKaraokeProvider.php | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline support |
| backend/tests/Feature/MidiCatalogTest.php | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline coverage |
| backend/app/Queries/Song/SearchKaraokeSongsQuery.php | Path check, context v1 and source inspection | SearchKaraokeSongsQuery.php | EXTEND |
| backend/app/Actions/Room/CleanupInactiveRoomsAction.php | Path check, context v1 and source inspection | CleanupInactiveRoomsAction.php | EXTEND |
| backend/app/Http/Requests/V1/AddQueueRequest.php | Path check, context v1 and source inspection | AddQueueRequest.php | EXTEND |
| backend/app/Services/KaraokeProvider/MidiRenderer.php | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline support |
| backend/tests/Feature/MidiRenderTest.php | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline coverage |
| backend/bootstrap/app.php | Path check, context v1 and source inspection | app.php | EXTEND |
| backend/routes/midi.php | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline support |
| backend/app/Http/Controllers/Api/V1/MidiController.php | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline support |
| backend/tests/Feature/MidiMediaTest.php | Path check and MIDI search across app sources | No matching local implementation | CREATE — dedicated offline coverage |
| songs | Context v1 or targeted source lookup | 2026_10_05_000003_create_songs_table.php:13–21 | REUSE |
| rooms | Context v1 or targeted source lookup | GetCurrentPlayingQuery.php room lookup | REUSE |
| karaoke_queue | Context v1 or targeted source lookup | KaraokeQueue.php:13 | REUSE |
| playback_sessions | Context v1 or targeted source lookup | 2026_10_05_000005_create_playback_sessions_table.php:11–13 | REUSE |
| Song | Context v1 or targeted source lookup | Models/Song.php:13–26 | REUSE |
| RoomController | Context v1 or targeted source lookup | routes/api.php:32–33 | REUSE |
| SongController | Context v1 or targeted source lookup | SongController.php:22 | REUSE |
| PlaybackController | Context v1 or targeted source lookup | PlaybackController.php:56 | REUSE |
| QueueController | Context v1 or targeted source lookup | QueueController.php:45 | REUSE |
| AddSongToQueueAction | Context v1 or targeted source lookup | AddSongToQueueAction.php:45–50 | REUSE |
| UpdatePlaybackStateAction | Context v1 or targeted source lookup | UpdatePlaybackStateAction.php:50 | REUSE |
| EnsureRoomMember | Context v1 or targeted source lookup | EnsureRoomMember.php bearer check | REUSE |
| EnsurePlaybackControl | Context v1 or targeted source lookup | EnsurePlaybackControl.php guest flag | REUSE |
| GetCurrentPlayingQuery | Context v1 or targeted source lookup | GetCurrentPlayingQuery.php snapshot | REUSE |
| PlaybackStateChangedEvent | Context v1 or targeted source lookup | PlaybackStateChangedEvent.php:34–43 | REUSE |
| room routes | Context v1 or targeted source lookup | backend/routes/api.php:32–64 | REUSE |
| backend/app/Http/Middleware/RequireMidiApp.php | Middleware and feature tests | No existing lan client check | CREATE — LAN client check |
| backend/tests/Feature/MidiAppTest.php | Middleware and feature tests | No existing lan boundary regression tests | CREATE — LAN boundary regression tests |
| mobapp/src/screens/HomeScreen.tsx | App screens, hooks, SDK manifest and LAN search | HomeScreen.tsx | EXTEND — Select Online or Offline on native devices |
| mobapp/src/screens/CreateRoomScreen.tsx | App screens, hooks, SDK manifest and LAN search | CreateRoomScreen.tsx | EXTEND — Create a room in the chosen mode |
| mobapp/src/screens/JoinRoomScreen.tsx | App screens, hooks, SDK manifest and LAN search | JoinRoomScreen.tsx | EXTEND — Join in-app and preserve code on failure |
| mobapp/src/components/room/QRCodeModal.tsx | App screens, hooks, SDK manifest and LAN search | QRCodeModal.tsx | EXTEND — Show an app-only code payload |
| mobapp/src/components/room/QRScannerModal.tsx | App screens, hooks, SDK manifest and LAN search | QRScannerModal.tsx | EXTEND — Validate raw payload before extracting code |
| mobapp/src/utils/offlineRoom.cjs | App screens, hooks, SDK manifest and LAN search | No existing parse lan codes and reject urls | CREATE — Parse LAN codes and reject URLs |
| mobapp/__tests__/offlineRoom.test.cjs | App screens, hooks, SDK manifest and LAN search | No existing node tests for strict parsing and mode selection | CREATE — Node tests for strict parsing and mode selection |
| mobapp/src/store/useOfflineStore.ts | App screens, hooks, SDK manifest and LAN search | No existing isolate lan origin and in-memory membership | CREATE — Isolate LAN origin and in-memory membership |
| mobapp/src/api/roomTransport.ts | App screens, hooks, SDK manifest and LAN search | No existing select isolated lan or existing online client per room | CREATE — Select isolated LAN or existing online client per room |
| mobapp/src/api/roomApi.ts | App screens, hooks, SDK manifest and LAN search | roomApi.ts | EXTEND — Route create, join and membership to selected service |
| mobapp/src/services/echo.ts | App screens, hooks, SDK manifest and LAN search | echo.ts | EXTEND — Separate LAN broadcast configuration and channel authorization |
| mobapp/src/services/serverClock.ts | App screens, hooks, SDK manifest and LAN search | serverClock.ts | EXTEND — Measure selected PC clock and invalidate old offsets |
| mobapp/app.json | App screens, hooks, SDK manifest and LAN search | app.json | EXTEND — Local network and camera permissions |
| mobapp/src/types/index.ts | App screens, hooks, SDK manifest and LAN search | index.ts | EXTEND — Represent MIDI sources |
| mobapp/src/utils/normalizer.ts | App screens, hooks, SDK manifest and LAN search | normalizer.ts | EXTEND — Preserve song number without public image fallback |
| mobapp/src/screens/SongSearchScreen.tsx | App screens, hooks, SDK manifest and LAN search | SongSearchScreen.tsx | EXTEND — Search by number, title or artist |
| mobapp/src/api/songApi.ts | App screens, hooks, SDK manifest and LAN search | songApi.ts | EXTEND — Select local catalog in offline rooms |
| mobapp/src/api/queueApi.ts | App screens, hooks, SDK manifest and LAN search | queueApi.ts | EXTEND — Reuse queue intent keys with selected transport |
| mobapp/package.json | App screens, hooks, SDK manifest and LAN search | package.json | EXTEND — Declare Expo-compatible native audio playback dependency |
| mobapp/package-lock.json | App screens, hooks, SDK manifest and LAN search | package-lock.json | EXTEND — Lock native audio dependency |
| mobapp/src/api/midiApi.ts | App screens, hooks, SDK manifest and LAN search | No existing fetch authenticated cues and current audio only | CREATE — Fetch authenticated cues and current audio only |
| mobapp/src/components/player/MidiPlayer.tsx | App screens, hooks, SDK manifest and LAN search | No existing shared native host and guest transport and lyric view | CREATE — Shared native host and guest transport and lyric view |
| mobapp/src/utils/midiTimeline.cjs | App screens, hooks, SDK manifest and LAN search | No existing compute cue and drift from clock anchors | CREATE — Compute cue and drift from clock anchors |
| mobapp/__tests__/midiTimeline.test.cjs | App screens, hooks, SDK manifest and LAN search | No existing node timing and lifecycle tests | CREATE — Node timing and lifecycle tests |
| mobapp/src/api/playbackApi.ts | App screens, hooks, SDK manifest and LAN search | playbackApi.ts | EXTEND — Send transport reports to the active server |
| mobapp/src/hooks/useEchoRoom.ts | App screens, hooks, SDK manifest and LAN search | useEchoRoom.ts | EXTEND — Reject stale events and refresh on reconnect |
| mobapp/src/screens/HostPlayerScreen.tsx | App screens, hooks, SDK manifest and LAN search | HostPlayerScreen.tsx | EXTEND — Select native LAN player or existing online player |
| mobapp/src/screens/GuestRoomScreen.tsx | App screens, hooks, SDK manifest and LAN search | GuestRoomScreen.tsx | EXTEND — Muted lyric follower with local audio switch |
| mobapp/__tests__/offlineSession.test.cjs | App screens, hooks, SDK manifest and LAN search | No existing regression tests for mode changes, reconnect and isolated credentials | CREATE — Regression tests for mode changes, reconnect and isolated credentials |
| Native player and playback store | context v1, HostPlayerScreen:390 and GuestRoomScreen:392 | HostVideoPlayer and usePlaybackStore | REUSE for online and timeline respectively |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | backend/config/karaoke.php | Modify | TASK-01 | FR-01, FR-09 |
| 2 | backend/docs/offline.md | Create | TASK-01, TASK-12 | FR-01, FR-09 |
| 3 | backend/app/Console/Commands/ImportMidi.php | Create | TASK-02, TASK-04 | FR-02, FR-04 |
| 4 | backend/app/Services/KaraokeProvider/MidiKaraokeProvider.php | Create | TASK-02 | FR-02 |
| 5 | backend/tests/Feature/MidiCatalogTest.php | Create | TASK-02, TASK-03 | FR-02, FR-02, FR-03 |
| 6 | backend/app/Queries/Song/SearchKaraokeSongsQuery.php | Modify | TASK-03 | FR-02, FR-03 |
| 7 | backend/app/Actions/Room/CleanupInactiveRoomsAction.php | Modify | TASK-03 | FR-02, FR-03 |
| 8 | backend/app/Http/Requests/V1/AddQueueRequest.php | Modify | TASK-03 | FR-02, FR-03 |
| 9 | backend/app/Services/KaraokeProvider/MidiRenderer.php | Create | TASK-04 | FR-02, FR-04 |
| 10 | backend/tests/Feature/MidiRenderTest.php | Create | TASK-04 | FR-02, FR-04 |
| 11 | backend/bootstrap/app.php | Modify | TASK-05, TASK-12 | FR-04, FR-05 |
| 12 | backend/routes/midi.php | Create | TASK-05 | FR-04, FR-05 |
| 13 | backend/app/Http/Controllers/Api/V1/MidiController.php | Create | TASK-05 | FR-04, FR-05 |
| 14 | backend/tests/Feature/MidiMediaTest.php | Create | TASK-05 | FR-04, FR-05 |
| 15 | backend/app/Http/Middleware/RequireMidiApp.php | Create | TASK-12 | FR-01, FR-08, FR-09 |
| 16 | backend/tests/Feature/MidiAppTest.php | Create | TASK-12 | FR-01, FR-08, FR-09 |
| 17 | mobapp/src/screens/HomeScreen.tsx | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 18 | mobapp/src/screens/CreateRoomScreen.tsx | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 19 | mobapp/src/screens/JoinRoomScreen.tsx | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 20 | mobapp/src/components/room/QRCodeModal.tsx | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 21 | mobapp/src/components/room/QRScannerModal.tsx | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 22 | mobapp/src/utils/offlineRoom.cjs | Create | TASK-06 | FR-01, FR-07, FR-08 |
| 23 | mobapp/__tests__/offlineRoom.test.cjs | Create | TASK-06 | FR-01, FR-07, FR-08 |
| 24 | mobapp/src/store/useOfflineStore.ts | Create | TASK-06 | FR-01, FR-07, FR-08 |
| 25 | mobapp/src/api/roomTransport.ts | Create | TASK-06 | FR-01, FR-07, FR-08 |
| 26 | mobapp/src/api/roomApi.ts | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 27 | mobapp/src/services/echo.ts | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 28 | mobapp/src/services/serverClock.ts | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 29 | mobapp/app.json | Modify | TASK-06 | FR-01, FR-07, FR-08 |
| 30 | mobapp/src/types/index.ts | Modify | TASK-07 | FR-03 |
| 31 | mobapp/src/utils/normalizer.ts | Modify | TASK-07 | FR-03 |
| 32 | mobapp/src/screens/SongSearchScreen.tsx | Modify | TASK-07 | FR-03 |
| 33 | mobapp/src/api/songApi.ts | Modify | TASK-07 | FR-03 |
| 34 | mobapp/src/api/queueApi.ts | Modify | TASK-07 | FR-03 |
| 35 | mobapp/package.json | Modify | TASK-08 | FR-04, FR-05, FR-06 |
| 36 | mobapp/package-lock.json | Modify | TASK-08 | FR-04, FR-05, FR-06 |
| 37 | mobapp/src/api/midiApi.ts | Create | TASK-08 | FR-04, FR-05, FR-06 |
| 38 | mobapp/src/components/player/MidiPlayer.tsx | Create | TASK-08 | FR-04, FR-05, FR-06 |
| 39 | mobapp/src/utils/midiTimeline.cjs | Create | TASK-08 | FR-04, FR-05, FR-06 |
| 40 | mobapp/__tests__/midiTimeline.test.cjs | Create | TASK-08 | FR-04, FR-05, FR-06 |
| 41 | mobapp/src/api/playbackApi.ts | Modify | TASK-09 | FR-04, FR-05, FR-06, FR-07 |
| 42 | mobapp/src/hooks/useEchoRoom.ts | Modify | TASK-09 | FR-04, FR-05, FR-06, FR-07 |
| 43 | mobapp/src/screens/HostPlayerScreen.tsx | Modify | TASK-09 | FR-04, FR-05, FR-06, FR-07 |
| 44 | mobapp/src/screens/GuestRoomScreen.tsx | Modify | TASK-09 | FR-04, FR-05, FR-06, FR-07 |
| 45 | mobapp/__tests__/offlineSession.test.cjs | Create | TASK-10 | FR-08, FR-09 |

---

## 4. Phase 1 — Preparation

- **Goal:** Prepare an isolated PC installation.
- **Exit check:** Configuration review and initial smoke checks pass.

- [x] **TASK-01 — Prepare isolated LAN deployment**
  - **Files:** backend/config/karaoke.php (Modify), backend/docs/offline.md (Create)
  - **Change:** Document local DNS, TLS, DB, cache, binaries, build flags, Reverb and recovery in §14. Default MIDI off.
  - **Test:** Check missing settings fail closed and online defaults survive.
  - **Covers:** FR-01, FR-09, AC-01, AC-10
  - **Depends on:** None
  - **Done when:** LAN configuration checklist passes with flag on and off.

---

## 5. Phase 2 — Component implementation

- **Goal:** Prepare local catalog, media and scoped routes.
- **Exit check:** All MIDI feature tests pass with actual rendering verified.

- [x] **TASK-02 — Index private MIDI files**
  - **Files:** backend/app/Console/Commands/ImportMidi.php (Create), backend/app/Services/KaraokeProvider/MidiKaraokeProvider.php (Create), backend/tests/Feature/MidiCatalogTest.php (Create)
  - **Change:** Define the renderer interface in MidiKaraokeProvider with an injected test double until TASK-04. Implement §8 import, tempo map, private cue storage, atomic publication and dry run.
  - **Test:** Synthetic format 0/1, duplicate, tempo shift, malformed, missing cues and unchanged reimport.
  - **Covers:** FR-02, AC-02, AC-09, AC-11
  - **Depends on:** TASK-01
  - **Done when:** Import fixture checks pass using a renderer double.

- [x] **TASK-03 — Isolate search and queue**
  - **Files:** backend/app/Queries/Song/SearchKaraokeSongsQuery.php (Modify), backend/app/Actions/Room/CleanupInactiveRoomsAction.php (Modify), backend/app/Http/Requests/V1/AddQueueRequest.php (Modify), backend/tests/Feature/MidiCatalogTest.php (Create)
  - **Change:** Select available MIDI rows before online caching, filter IDs on enqueue and retain imported songs during cleanup.
  - **Test:** Check 000001 lookup, cleanup, stale ID rejection and one row per retry key.
  - **Covers:** FR-02, FR-03, AC-02, AC-03, AC-04, AC-09, AC-11
  - **Depends on:** TASK-02
  - **Done when:** Search, cleanup and queue tests pass.

- [x] **TASK-04 — Prepare local audio**
  - **Files:** backend/app/Console/Commands/ImportMidi.php (Modify), backend/app/Services/KaraokeProvider/MidiRenderer.php (Create), backend/tests/Feature/MidiRenderTest.php (Create)
  - **Change:** Wire the production renderer to the importer. Render §8 private MP3 assets using bounded worker processes and atomic publication. Integrate with import.
  - **Test:** Fake renderer timeout, escaping, cache hit and invalid output. Compare cue and sound on a real fixture.
  - **Covers:** FR-02, FR-04, AC-02, AC-05, AC-07, AC-09, AC-11
  - **Depends on:** TASK-02
  - **Done when:** Real backing track and fixture tests pass.

- [x] **TASK-05 — Serve current media**
  - **Files:** backend/bootstrap/app.php (Modify), backend/routes/midi.php (Create), backend/app/Http/Controllers/Api/V1/MidiController.php (Create), backend/tests/Feature/MidiMediaTest.php (Create)
  - **Change:** Register conditional routes in the routing callback. Scope cues and audio by current room item.
  - **Test:** Test valid member, absent token, wrong room, stale item, missing asset and throttle.
  - **Covers:** FR-04, FR-05, AC-05, AC-06, AC-07, AC-09, AC-11
  - **Depends on:** TASK-03, TASK-04
  - **Done when:** Scoped route list and authorization tests pass.

- [x] **TASK-12 — Restrict LAN service to installed clients**
  - **Files:** backend/app/Http/Middleware/RequireMidiApp.php (Create), backend/tests/Feature/MidiAppTest.php (Create), backend/bootstrap/app.php (Modify), backend/docs/offline.md (Modify)
  - **Change:** Apply the LAN-only platform check before API handlers, guard public routes at the server boundary and replace obsolete browser setup instructions.
  - **Test:** Verify missing, web, ios and android header cases and unchanged online behavior with MidiAppTest.
  - **Covers:** FR-01, FR-08, FR-09, AC-07, AC-10
  - **Depends on:** TASK-05
  - **Done when:** PC setup requires no web assets, app tokens and authorization still work, and ordinary browser requests fail.

---

## 6. Phase 3 — Integration

- **Goal:** Integrate installed Android and iOS apps only.
- **Exit check:** Native validation and isolated online regression pass.

- [x] **TASK-06 — Enter native offline rooms**
  - **Files:** mobapp/src/screens/HomeScreen.tsx (Modify), mobapp/src/screens/CreateRoomScreen.tsx (Modify), mobapp/src/screens/JoinRoomScreen.tsx (Modify), mobapp/src/components/room/QRCodeModal.tsx (Modify), mobapp/src/components/room/QRScannerModal.tsx (Modify), mobapp/src/utils/offlineRoom.cjs (Create), mobapp/__tests__/offlineRoom.test.cjs (Create), mobapp/src/store/useOfflineStore.ts (Create), mobapp/src/api/roomTransport.ts (Create), mobapp/src/api/roomApi.ts (Modify), mobapp/src/services/echo.ts (Modify), mobapp/src/services/serverClock.ts (Modify), mobapp/app.json (Modify)
  - **Change:** Add native mode selection, transient membership, trusted origin, QR validation and local Reverb and clock routing. Keep the online client untouched.
  - **Test:** offlineRoom.test.cjs covers code grammar, malformed links and manual entry. Exercise permission denial and a cold start without WAN.
  - **Covers:** FR-01, FR-07, FR-08, AC-01, AC-10
  - **Depends on:** TASK-12
  - **Done when:** Both roles can create or join on LAN without a browser or public API request.

- [x] **TASK-07 — Connect native local search and queue**
  - **Files:** mobapp/src/types/index.ts (Modify), mobapp/src/utils/normalizer.ts (Modify), mobapp/src/screens/SongSearchScreen.tsx (Modify), mobapp/src/api/songApi.ts (Modify), mobapp/src/api/queueApi.ts (Modify)
  - **Change:** Route native search and queue calls by mode, display MIDI numbers and preserve enqueue intent keys.
  - **Test:** Test exact number, artist, no results, offline retries, isolated artwork and queue order.
  - **Covers:** FR-03, AC-03, AC-04
  - **Depends on:** TASK-03, TASK-06
  - **Done when:** Local queries and concurrent requests meet AC-03 and AC-04.

- [x] **TASK-08 — Build one native player**
  - **Files:** mobapp/package.json (Modify), mobapp/package-lock.json (Modify), mobapp/src/api/midiApi.ts (Create), mobapp/src/components/player/MidiPlayer.tsx (Create), mobapp/src/utils/midiTimeline.cjs (Create), mobapp/__tests__/midiTimeline.test.cjs (Create)
  - **Change:** Use Expo-compatible audio and private temporary files. Render lyric lines in React Native and align the opted-in guest from the host anchor.
  - **Test:** midiTimeline.test.cjs checks lyrics, mute, pause, seeks and cleanup. Exercise blocked audio and retry on a device.
  - **Covers:** FR-04, FR-05, FR-06, AC-05, AC-06, AC-09
  - **Depends on:** TASK-04, TASK-05, TASK-06
  - **Done when:** One native player passes timeline tests and device playback checks.

- [x] **TASK-09 — Integrate native host and guest recovery**
  - **Files:** mobapp/src/api/playbackApi.ts (Modify), mobapp/src/hooks/useEchoRoom.ts (Modify), mobapp/src/screens/HostPlayerScreen.tsx (Modify), mobapp/src/screens/GuestRoomScreen.tsx (Modify)
  - **Change:** Use MIDI player only for LAN sessions, retain HostVideoPlayer for online playback and reject stale generation callbacks.
  - **Test:** Drop Wi-Fi, background and resume across a skip and an expired token. Confirm guests never advance the queue.
  - **Covers:** FR-04, FR-05, FR-06, FR-07, AC-05, AC-06, AC-07, AC-08
  - **Depends on:** TASK-07, TASK-08
  - **Done when:** Guest progress, lyric and audio recovery satisfy timing targets.

- [x] **TASK-10 — Verify session isolation and online regression**
  - **Files:** mobapp/__tests__/offlineSession.test.cjs (Create)
  - **Change:** Check cleanup and credential boundaries on app mode switch. Keep web unchanged.
  - **Test:** offlineSession.test.cjs plus MT-05. Check app and web YouTube rooms and rejection of a browser LAN request.
  - **Covers:** FR-08, FR-09, AC-01, AC-10
  - **Depends on:** TASK-09
  - **Done when:** No offline client artifacts in web and no token, audio or subscription carry-over.

---

## 7. Phase 4 — Validation

- **Goal:** Complete the acceptance walk.
- **Exit check:** All automated and device results recorded.

- [ ] **TASK-11 — Validate installed app rooms on Wi-Fi**
  - **Files:** None — manual
  - **Change:** Run MT-01 through MT-05 with the PC, installed Android and iOS apps, and online regression checks. Record the actual counts and device timings.
  - **Test:** Run all checks in §1 and the acceptance walk in §8.
  - **Covers:** FR-01 through FR-09, AC-01 through AC-11, NFR-01 through NFR-05
  - **Depends on:** TASK-10
  - **Done when:** All measured results, test commands and platforms are recorded and pass.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated and manual | MT-02 and §1 suites | TASK-06, TASK-10, TASK-11 |
| AC-02 | Automated and manual | MT-01 and §1 suites | TASK-02, TASK-03, TASK-04, TASK-11 |
| AC-03 | Automated and manual | MT-04 and §1 suites | TASK-03, TASK-07, TASK-11 |
| AC-04 | Automated and manual | MT-02 and §1 suites | TASK-03, TASK-07, TASK-11 |
| AC-05 | Automated and manual | MT-03 and §1 suites | TASK-08, TASK-09, TASK-11 |
| AC-06 | Automated and manual | MT-03 and §1 suites | TASK-08, TASK-09, TASK-11 |
| AC-07 | Automated and manual | MT-04 and §1 suites | TASK-05, TASK-09, TASK-11 |
| AC-08 | Automated and manual | MT-04 and §1 suites | TASK-09, TASK-10, TASK-11 |
| AC-09 | Automated and manual | MT-01 and §1 suites | TASK-04, TASK-05, TASK-08, TASK-11 |
| AC-10 | Automated and manual | MT-05 and MidiAppTest | TASK-12, TASK-10, TASK-11 |
| AC-11 | Automated and manual | MT-01, MT-05 and §1 suites | TASK-04, TASK-05, TASK-11 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | Prepare dedicated PC database, cache, HTTPS, WSS, offline DNS, private assets and renderer. Allow API and sockets only on LAN. | Before import | Restore original config and backup |
| 2 | Run php artisan midi:import --dry-run on PC. Inspect counts and space. | Before rendering | No writes |
| 3 | Run php artisan midi:import and start Laravel and Reverb. Do not deploy a LAN website. | After server provisioning | Stop local services and restore DB and private cache together |
| 4 | From mobapp use npx expo install expo-audio expo-file-system. Set EXPO_PUBLIC_LAN_ORIGIN before building the installed apps. | TASK-08 and device staging | Revert app build and matching dependency set |
| 5 | Test offline with Wi-Fi active and WAN disabled. Restore WAN for online regression. | TASK-11 | Close staging rooms and stop LAN services |

---

## 10. Plan Change Log

> - **Spec Minor change** that affects the plan: edit the affected tasks in place, bump **Plan Revision**, add a row. **Based on Spec Version** is unchanged.
> - **Spec Major change**: bring the plan to the new version, set **Based on Spec Version** to it, bump **Plan Revision**, add a row.
> - **Plan-only correction** (wrong path, missing task, wrong order; the spec is right): edit in place, bump **Plan Revision**, add a row.
> - A task already ticked `[x]` is never edited or unticked. A change to finished work is a new task appended to its phase.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-21 | 1.0 | Created plan | All |
| 2 | 2026-12-21 | 1.1 | Installed apps only. Existing backend work retained. | TASK-06 through TASK-11 revised, TASK-12 added |
| 2 | 2026-12-21 | 1.1 | Consolidated ex-T00005 and ex-T00006 sub-plans into T00004: [plan-background-video.md](plan-background-video.md) and [plan-standalone-offline.md](plan-standalone-offline.md) | Added sub-plan links |