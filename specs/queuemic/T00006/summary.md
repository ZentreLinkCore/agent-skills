# Ticket Summary — Offline Karaoke Improvements and User Flow

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (queuemic) |
| Feature | Offline Karaoke Improvements and User Flow |
| Branch | `T00006` (base `main`) |
| Spec | `spec.md` v1.1 — Done |
| Plan | `plan.md` rev 3 — Done (18/18 tasks) |
| Summary Run | v1 — 2026-12-24 — initial |
| Sources | `spec.md` v1.1, `plan.md` rev 3, `task.md`, `context.md` v2, `investigation.md` v2.1, `verify.md` v2.2, `code-review.md` v2.1, `refactor.md` v1 |

---

## 1. Feature Purpose

Stabilized QueueMic mobile (`mobapp`, beta v1.0.0) for a reliable, zero-internet-after-setup Android offline standalone karaoke experience before re-enabling Online Mode (`spec §1–§3`). Fixed standalone MIDI auto-play deadlocks (`'buffering'` state echo pausing native MIDI), disabled Online Mode by default behind a single centralized feature toggle while preserving online code intact, gated Host and Singer entry behind validated Song Library Setup (Cloud Download with song-level progress/resume/retry plus collapsible pack-based Direct Song Import) and post-library Nickname Setup, and delivered full multi-device offline party room management—synchronized Guest Next, immediate Host presence in Party Members, persistent `deviceUuid` deduplication, two-phase standalone Host Authority Transfer, Automatic Host Failover with split-brain protection, and Host/Guest 5-minute session recovery (`spec §1–§2`, `investigation v1–v2`).

## 2. Status

- Specify: `spec.md` v1.1 (`Done`), `plan.md` rev 3 (`Done`, 18/18 tasks) (`spec.md`, `plan.md`)
- Implement: 18/18 tasks complete (`92/92` Node tests, `tsc --noEmit` 0 errors, ESLint 0 errors / 0 warnings, `TASK-12` Android hardware `MT-01`..`MT-20` confirmed PASS) (`plan.md`, `task.md`)
- Investigation: `✅ ROOT CAUSE CONFIRMED (after fix pass v2.1)` — standalone `'buffering'` deadlock (v1.1) and post-transfer reconnect stall / rejoin failure / slow auto-failover (v2.1) all resolved (`investigation.md`)
- Verify: `✅ PASS` (`v2.2`) — 35/35 acceptance criteria met, 0 blockers, 0 required fixes, Improvements #1–#3 applied, and `MT-01`..`MT-20` confirmed PASS on Android hardware (`verify.md`)
- Code review: `APPROVED (after fix pass v2.1)` — 0 CRITICAL, 0 HIGH, Findings #1–#4 (3 MEDIUM, 1 LOW) fixed with regression tests (`code-review.md`)
- Refactor: `✅ BEHAVIOR PRESERVED` (`v1`) — consolidated final `standaloneHost.toRoomMember()` copy into shared `normalizeStandaloneMember()` (`refactor.md`)
- Overall: **Done** — nothing pending (`task.md §4`)

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `mobapp/src/config/featureFlags.ts` | A | frontend | Centralized `ONLINE_MODE_ENABLED` toggle (`plan TASK-01`) | planned + changed |
| `mobapp/src/navigation/types.ts` | M | frontend | Add `nextAction` param on `OfflineLibrarySetup` (`plan TASK-02`) | planned + changed |
| `mobapp/src/navigation/navigationRef.ts` | M | frontend | Clean standalone session exit & `applyOwnRole` (`plan TASK-14`) | planned + changed |
| `mobapp/src/components/player/MidiPlayer.tsx` | M | frontend | Standalone auto-play & clean `stopNativeMidi()` (`plan TASK-03`) | planned + changed |
| `mobapp/src/services/standaloneHost.ts` | M | frontend | Ignore `'buffering'` echo, clean teardown, host transfer, failover, recovery, `revokeLocalWsToken` (`plan TASK-03`, `TASK-13`–`TASK-15`, `code-review v2 #1/#4`, `refactor v1`) | planned + changed |
| `mobapp/src/services/standaloneRecovery.ts` | A | frontend | Shared standalone guest rejoin + `401`/failover PIN rejoin (`code-review v2 #1/#2`) | changed, not planned |
| `mobapp/src/services/localWsClient.ts` | M | frontend | Opt-in `pongTimeoutMs` dead-host detection (`plan TASK-14`, `investigation v2`) | planned + changed |
| `mobapp/src/services/versionChecker.ts` | M | frontend | Short-circuit `/app/version` & OTA when offline-only (`plan TASK-05`) | planned + changed |
| `mobapp/src/services/wifiPacks.ts` | M | frontend | Song-level download progress & `importLocalPackFolder()` (`plan TASK-06`, `TASK-07`) | planned + changed |
| `mobapp/src/utils/standaloneQueue.cjs` | M | frontend | Auto-play transitions, Guest Next, Host presence, `deviceUuid` dedup, atomic `transferHost`, `exportState` (`plan TASK-03`, `TASK-13`, `TASK-14`) | planned + changed |
| `mobapp/src/utils/standaloneRouter.cjs` | M | frontend | Add `/leave`, `/heartbeat`, `/transfer-host/*`, forward `remoteIp` (`plan TASK-13`, `TASK-14`) | planned + changed |
| `mobapp/src/utils/standaloneProtocol.cjs` | M | frontend | Allow migration/failover/member WS event types (`plan TASK-14`) | planned + changed |
| `mobapp/src/utils/offlineLibrary.cjs` | M | frontend | Gate Host & Singer in standalone; duplicate/invalid stats (`plan TASK-07`) | planned + changed |
| `mobapp/src/utils/normalizer.ts` | M | frontend | Shared `normalizeStandaloneMember()` helper (`code-review v2 #2`, `refactor v1`) | changed, not planned |
| `mobapp/src/store/useOfflineStore.ts` | M | frontend | Default/reset to `'standalone'` when `!ONLINE_MODE_ENABLED` (`plan TASK-04`) | planned + changed |
| `mobapp/src/store/useAuthStore.ts` | M | frontend | Preserve `nickname` on `clearAuth()` (`plan TASK-04`) | planned + changed |
| `mobapp/src/store/useOfflineLibraryStore.ts` | M | frontend | Library validation, song progress, `importPackLibrary()`, shared `commitLocalPackImport()` (`plan TASK-07`, `code-review v2 #3`) | planned + changed |
| `mobapp/src/store/offlinePersistence.ts` | M | frontend | 5-min Host/Guest persistence, `failoverCandidates` merge, transfer-away guard (`plan TASK-15`, `code-review v2 #1`) | planned + changed |
| `mobapp/src/hooks/useEchoRoom.ts` | M | frontend | Offline Echo guard, generation-scoped `isHost` cleanup, transfer/failover watchdog (`plan TASK-05`, `TASK-14`) | planned + changed |
| `mobapp/src/api/playbackApi.ts` | M | frontend | Pass `queue_item_id` on standalone `/skip` and `/next` (`plan TASK-13`) | planned + changed |
| `mobapp/src/api/roomApi.ts` | M | frontend | Forward `avatar_color` on room create/join (`plan TASK-13`) | planned + changed |
| `mobapp/src/types/index.ts` | M | frontend | Add optional `avatarColor` on room create/join payloads (`plan TASK-13`) | changed, not planned |
| `mobapp/src/screens/SplashScreen.tsx` | M | frontend | Skip online version/room checks; hydrate offline library (`plan TASK-05`) | planned + changed |
| `mobapp/src/screens/HomeScreen.tsx` | M | frontend | Hide Online toggle, library→nickname entry flow, Resume/Rejoin banners, offline copy (`plan TASK-09`, `TASK-16`, `verify v2 Imp #1`) | planned + changed |
| `mobapp/src/screens/OfflineLibrarySetupScreen.tsx` | M | frontend | Song progress, retry/resume, collapsible pack Direct Import, gated Continue (`plan TASK-08`, `TASK-16`) | planned + changed |
| `mobapp/src/screens/CreateRoomScreen.tsx` | M | frontend | Standalone default, hide PC-LAN selector offline, keyboard scroll UX (`plan TASK-10`) | planned + changed |
| `mobapp/src/screens/JoinRoomScreen.tsx` | M | frontend | Skip online `lastRoom` check, retain 6-slot Room Code + Rejoin card (`plan TASK-10`, `TASK-16`) | planned + changed |
| `mobapp/src/screens/HostPlayerScreen.tsx` | M | frontend | Clean skip/end/PiP modal close & transfer adoption (`plan TASK-03`, `TASK-14`) | planned + changed |
| `mobapp/src/screens/GuestRoomScreen.tsx` | M | frontend | Guest Next `advancingRef` + `itemId`, session-preserving Leave, PiP modal close (`plan TASK-16`) | planned + changed |
| `mobapp/src/screens/SettingsScreen.tsx` | M | frontend | Fast-exit on transfer + `useState` `Animated.Value` ESLint fix (`plan TASK-16`, `verify v1 #3`) | planned + changed |
| `mobapp/src/components/room/MemberListSheet.tsx` | M | frontend | Connected/total counts, `"Reconnecting"` badge, disable offline transfer (`plan TASK-16`) | planned + changed |
| `mobapp/src/components/room/TransferHostModal.tsx` | M | frontend | Transfer loading state (`plan TASK-16`) | planned + changed |
| `mobapp/modules/local-host-server/android/.../LocalHttpWsServer.kt` | M | native | Hotspot > Wi-Fi NIC IP ranking, exclude `p2p`/virtual NICs, `revokeWsToken()` (`plan TASK-14`, `code-review v2 #4`) | planned + changed |
| `mobapp/modules/local-host-server/android/.../LocalHostServerModule.kt` | M | native | Bridge `Function("revokeWsToken")` (`code-review v2 #4`) | changed, not planned |
| `mobapp/modules/local-host-server/index.ts` | M | native | Export `revokeLocalWsToken()` (`code-review v2 #4`) | changed, not planned |
| `mobapp/app.json`, `mobapp/package.json`, `mobapp/CHANGELOG.md` | M | config | Beta v1.0.0 (`versionCode: 1`, `buildNumber: "1"`) (`plan TASK-17`) | planned + changed |
| `mobapp/.gitignore` | M | config | Ignore native module build artifacts | changed, not planned |
| `mobapp/__tests__/featureFlags.test.cjs` | A | test | `ONLINE_MODE_ENABLED` toggle tests (`plan TASK-01`) | planned + changed |
| `mobapp/__tests__/localWsClient.test.cjs` | M | test | `pongTimeoutMs` dead-host detection test (`plan TASK-14`) | planned + changed |
| `mobapp/__tests__/offlineLibrary.test.cjs` | M | test | Host/Singer gate & duplicate/invalid stats tests (`plan TASK-07`) | planned + changed |
| `mobapp/__tests__/offlineSession.test.cjs` | M | test | Offline default, `clearAuth`, `checkAppVersion`, `wifiPacks`, `importLocalPackFolder` tests (`plan TASK-04`–`TASK-07`) | planned + changed |
| `mobapp/__tests__/standaloneHost.test.cjs` | M | test | Buffering echo, teardown, members, transfer, failover, recovery, `revokeLocalWsToken`, `normalizeStandaloneMember` tests (`plan TASK-03`, `TASK-13`–`TASK-15`, `code-review v2 #1/#4`, `refactor v1`) | planned + changed |
| `mobapp/__tests__/standaloneQueue.test.cjs` | M | test | Auto-play, Guest Next permissions/dedup, `deviceUuid` dedup, atomic `transferHost` tests (`plan TASK-03`, `TASK-13`) | planned + changed |
| `mobapp/__tests__/portableCatalog.test.cjs` | — | test | Existing path-traversal & catalog tests already covered `AC-20`/`AC-27` without edits (`plan TASK-07`) | planned, not changed |

## 4. Architecture Decisions

- Centralize Online Mode toggle in `mobapp/src/config/featureFlags.ts` (`EXPO_PUBLIC_ONLINE_MODE_ENABLED === 'true'`, default `false`) rather than deleting online code (`spec §15 D-01`).
- Keep Cloud Song Library Download (`POST /api/v1/offline-library/cloud` + R2 `.pack`) enabled while Online Mode is disabled (`spec §15 D-02`, `A-02`).
- Gate both Host and Singer behind validated local song library readiness (`spec §15 A-01`); reuse hardened double-buffered JSON catalogs + `AsyncStorage` instead of introducing SQLite (`spec §15 D-04`).
- Run Nickname Setup strictly after library readiness on Host/Join press (removing launch-time popup) and preserve `nickname` on `clearAuth()` (`spec §15 D-05`).
- Scope Direct Song Import UI behind a collapsible `"Direct Song Import (Optional)"` row importing standardized `manifest.json` + `.pack` packages (`importPackLibrary()`), with **Download Missing Files** fetching only missing cloud packs (`spec §15 D-03`, `D-06`).
- Retain the 6-slot Room Code card above the QR scanner on `JoinRoomScreen` in offline mode while disabling online `roomApi.getRoomDetails()` checks (`spec §15 D-07`).
- Implement real two-phase local HTTP/WS server authority migration (`host.transfer_offer` → `prepareAdoptHostedRoom` → `/transfer-host/accept` → `host.migrated`) and `host.backup_sync` automatic failover with `LocalWsClient` pong timeout (`3s`/`2s`) and `probeExistingFailoverHost()` split-brain guard (`spec §15 D-08`).
- Pin initial public offline beta release version to `1.0.0` (`versionCode: 1`, `buildNumber: "1"`) (`spec §15 D-09`).
- Align host `usePlaybackStore.state` empty-queue/teardown wording to `'stopped'` (matching `PlaybackState` union type) while `standaloneQueue` uses `'idle'` (`verify v1 Case 1`).

## 5. Important Constraints

- **Playback buffering rule:** `standaloneHost.emitAndSyncHostStores()` must mirror only `'playing'` and `'paused'` (never `'buffering'`) into host `usePlaybackStore.state`, and `HostPlayerScreen` `resetPlayback()` must never pause newly started tracks (`spec §14 Review findings — investigation v1`).
- **Migration & failover invariants:** `useEchoRoom` standalone `isHost` branch must never fall through to guest WS or clear `isConnected` for a newer session generation; `attachServerListeners()` must detach prior listeners via `detachServerListeners()`; host transfer must prefer verified LAN `remoteIp` and rank Hotspot (`110`) > Wi-Fi (`100`) while excluding `p2p`/`dummy`/`tun`/`rmnet`/`ccmni`; `SettingsScreen` uses `useState` for `Animated.Value` (`react-hooks/refs`) and `isLeavingRef.current = true` on transfer (`spec §14 Review findings — investigation v2, verify v1 #3`).
- **Security boundaries:** PIN join auth (`401 INVALID_ROOM_PIN`), bearer token verification (`401 UNAUTHORIZED`) with Kotlin `revokeWsToken()`, `403 HOST_ONLY` & owner-only queue deletion IDOR checks, whitelisted `updateSettings` fields, `catalog.json` traversal rejection, HTTPS R2 allowlist + exact size/MD5 check before atomic `.part` swap, RFC 1918 LAN IPv4 validation, URL scrubbing via `sanitizeErrorReason()`, and non-token public snapshots (`spec §13`, `code-review v2 #4`).
- **Do-not-touch files preserved:** `mobapp/src/api/client.ts`, `mobapp/src/api/roomTransport.ts`, `mobapp/src/services/echo.ts`, `mobapp/src/components/player/HostVideoPlayer.tsx`, `backend/routes/api.php`, `mobapp/android/`, `mobapp/ios/`, `web/` (`spec §14`).
- **Beta install note:** Because `app.json` sets `runtimeVersion.policy: "appVersion"` and beta `1.0.0` uses `versionCode: 1` (lower than older internal dev `versionCode: 4`), uninstall prior dev APKs before installing the `1.0.0` beta APK (`spec §14`).

## 6. Open Items

None.

**Optional, not scheduled:** None

## 7. Future Improvements

- Re-enable Online Mode (set `EXPO_PUBLIC_ONLINE_MODE_ENABLED=true`) once offline beta stabilizes; existing online client/Reverb/YouTube code is preserved (`spec §4 Not Included`).
- Optional SQLite catalog migration if catalog size outgrows the 150,000-song JSON store (`spec §4 Not Included`).
- Online Echo presence member mapping in `useEchoRoom.ts:564,578,868` kept separate from standalone `normalizeStandaloneMember()` (`refactor §7 Deliberately Not Done`).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](spec.md) | v1.1 | Done | Full `FR-01`–`FR-13`, `AC-01`–`AC-35`, `EC-01`–`EC-08`, API contracts, security, decisions |
| [plan.md](plan.md) | rev 3 | Done | File-by-file build order (`TASK-01`–`TASK-18`) and acceptance walk |
| [task.md](task.md) | — | Done | Full chronological activity log and checklist |
| [context.md](context.md) | v2 | Current | Affected files, dependency map, and do-not-touch boundaries |
| [investigation.md](investigation.md) | v2.1 | ✅ ROOT CAUSE CONFIRMED | Root causes & fixes for buffering deadlock, transfer stall, rejoin, and failover timing |
| [verify.md](verify.md) | v2.2 | ✅ PASS | Adversarial conformance over `AC-01`..`AC-35` and `MT-01`..`MT-20` hardware pass record |
| [code-review.md](code-review.md) | v2.1 | APPROVED | Full 41+ file diff review and Findings #1–#4 resolution records |
| [refactor.md](refactor.md) | v1 | ✅ BEHAVIOR PRESERVED | `toRoomMember` → `normalizeStandaloneMember` consolidation and baseline/after checks |

<!-- Run history -->
