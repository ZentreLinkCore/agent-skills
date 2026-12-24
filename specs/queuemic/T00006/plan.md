# Implementation Plan — Offline Karaoke Improvements and User Flow

## Metadata

| Field | Value |
| --- | --- |
| Project Name | queuemic |
| Ticket Number | T00006 |
| Feature Name | Offline Karaoke Improvements and User Flow |
| Specification | `.agents/specs/queuemic/T00006/spec.md` |
| Based on Spec Version | 1.1 |
| Plan Revision | 3 |
| Created Date | 2026-12-24 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `queuemic` (`d:\herd\queuemic`), resolved via `.agents/specs/queuemic/` and `.agents/config/queuemic.yml` |
| Components | `mobapp/` (Expo ~57, React Native 0.86, React 19, TypeScript 6, Zustand 5, Shopify Restyle, native Android module `modules/local-host-server/`); `backend/` (Laravel API — read-only reuse of `POST /api/v1/offline-library/cloud`) |
| Platform | Android native build (primary target; `runtimeVersion.policy: "appVersion"` in `mobapp/app.json`) |
| Interfaces | Standalone local HTTP/WS (`HostDispatch` + `LocalHttpWsServer.kt` + `LocalWsClient`), native MIDI bridge (`local-host-server/index.ts`), Cloud Library manifest (`POST /api/v1/offline-library/cloud`) |
| State | Zustand stores (`useOfflineStore`, `useOfflineLibraryStore`, `useAuthStore`, `usePlaybackStore`, `useQueueStore`, `useRoomStore`), persisted via `AsyncStorage` and `expo-file-system` JSON catalogs in `Paths.document` |
| Database conventions | Local JSON catalog files (`queuemic-offline-catalog.json` / `wifi-a.json` / `wifi-b.json`) + `AsyncStorage` keys (`queuemic_offline_library_meta_v1`, `queuemic_auth_store`); no relational DB migrations |
| Design system | `mobapp/src/theme/` + `mobapp/src/components/common/` (`GlassCard`, `NeonButton`, `HeaderBar`, `NicknameModal`) |
| Reference implementation | `mobapp/src/services/standaloneHost.ts`, `mobapp/src/store/useOfflineLibraryStore.ts`, `mobapp/src/utils/standaloneQueue.cjs` |
| Checks | From `mobapp/`: `npm run typecheck` (`tsc --noEmit`) and `npm run lint` (`expo lint`, or direct `eslint --config mobapp/eslint.config.js <files>` when sandbox blocks `~/.expo`) |
| Tests | From repo root: `node --test mobapp/__tests__/*.test.cjs`; real Android build manual walk (`MT-01`..`MT-14`) |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Centralized feature flags | `context.md v2` — `git -C mobapp ls-files src` + `Select-String EXPO_PUBLIC_` | NONE | CREATE — `mobapp/src/config/featureFlags.ts` **(new)**; no centralized flag module exists |
| Standalone playback & native MIDI | `context.md v2` — `graphify explain "MidiPlayer" --all`, `standaloneHost.ts` | `MidiPlayer.tsx`, `standaloneHost.ts`, `standaloneQueue.cjs`, `HostPlayerScreen.tsx` | EXTEND — `'buffering'` deadlock fixed in `investigation.md` v1.1 (`standaloneHost.ts:249`); complete idle transition and `teardown()` `stopNativeMidi()` |
| Offline session & auth stores | `context.md v2` — `graphify affected "useOfflineStore"`, `useAuthStore.ts` | `useOfflineStore.ts`, `useAuthStore.ts` | EXTEND — default to `'standalone'` when offline-only; preserve `nickname` on `clearAuth()` |
| Version checker & Echo hook | `context.md v2` — `Select-String checkAppVersion\|getEcho` | `versionChecker.ts`, `useEchoRoom.ts`, `SplashScreen.tsx` | EXTEND — guard online calls behind `ONLINE_MODE_ENABLED` |
| Cloud pack download & library store | `context.md v2` — `graphify affected "useOfflineLibraryStore"`, `wifiPacks.ts` | `wifiPacks.ts`, `useOfflineLibraryStore.ts`, `offlineLibrary.cjs`, `OfflineLibrarySetupScreen.tsx` | EXTEND — add song-level progress, hydration validation, entry gate update, and Direct Import UI |
| Nickname modal | `context.md v2` — `graphify affected "NicknameModal"` | `mobapp/src/components/common/NicknameModal.tsx` | REUSE — already validates 2–30 chars and persists to `useAuthStore` |
| SAF folder browser & portable catalog | `context.md v2` — `MidiFolderBrowser.tsx`, `portableCatalog.cjs` | `mobapp/src/components/MidiFolderBrowser.tsx`, `mobapp/src/utils/portableCatalog.cjs` | REUSE — wire into `OfflineLibrarySetupScreen` |
| Native Android bridge | `context.md v2` — `mobapp/modules/local-host-server/index.ts` | `mobapp/modules/local-host-server/index.ts`, `LocalHttpWsServer.kt` | EXTEND (v1.1) — reuse MIDI/SAF/foreground helpers; extend `LocalHttpWsServer.kt` `discoverLocalIpv4()` NIC ranking for Hotspot/Wi-Fi |
| Standalone router, protocol, WS & persistence (v1.1) | Direct source inspection — `mobapp/src/utils/standaloneRouter.cjs`, `standaloneProtocol.cjs`, `localWsClient.ts`, `offlinePersistence.ts` | Existing standalone router, WS client, and offline room persistence | EXTEND (v1.1) — add `/leave`, `/heartbeat`, `/transfer-host/*`, `deviceUuid` deduplication, `pongTimeoutMs`, and 5-minute Host/Guest recovery persistence |
| Party room modals & screens (v1.1) | Direct source inspection — `GuestRoomScreen.tsx`, `SettingsScreen.tsx`, `MemberListSheet.tsx`, `TransferHostModal.tsx` | Existing guest/settings screens and room modals | EXTEND (v1.1) — wire guest Next, live member status/counts, transfer loading/fast-exit, and ESLint `react-hooks/refs` fix |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `mobapp/src/config/featureFlags.ts` **(new)** | Create | TASK-01 | FR-02, NFR-04 |
| 2 | `mobapp/__tests__/featureFlags.test.cjs` **(new)** | Create | TASK-01 | FR-02, AC-07, AC-10 |
| 3 | `mobapp/src/navigation/types.ts` | Modify | TASK-02 | FR-03, FR-06 |
| 4 | `mobapp/src/utils/standaloneQueue.cjs` | Modify | TASK-03 | FR-01, AC-01..AC-06 |
| 5 | `mobapp/src/services/standaloneHost.ts` | Modify | TASK-03 | FR-01, FR-07, AC-01..AC-06, AC-25 |
| 6 | `mobapp/src/components/player/MidiPlayer.tsx` | Modify | TASK-03 | FR-01, AC-01..AC-06 |
| 7 | `mobapp/src/screens/HostPlayerScreen.tsx` | Modify | TASK-03 | FR-01, AC-03..AC-06 |
| 8 | `mobapp/__tests__/standaloneQueue.test.cjs` | Modify | TASK-03 | FR-01, AC-01..AC-06 |
| 9 | `mobapp/__tests__/standaloneHost.test.cjs` | Modify | TASK-03 | FR-01, FR-07, AC-01..AC-06, AC-25 |
| 10 | `mobapp/src/store/useOfflineStore.ts` | Modify | TASK-04 | FR-02, AC-07 |
| 11 | `mobapp/src/store/useAuthStore.ts` | Modify | TASK-04 | FR-06, AC-24 |
| 12 | `mobapp/__tests__/offlineSession.test.cjs` | Modify | TASK-04 | FR-02, FR-06, AC-07, AC-24 |
| 13 | `mobapp/src/services/versionChecker.ts` | Modify | TASK-05 | FR-02, AC-08 |
| 14 | `mobapp/src/hooks/useEchoRoom.ts` | Modify | TASK-05 | FR-02, AC-08 |
| 15 | `mobapp/src/screens/SplashScreen.tsx` | Modify | TASK-05 | FR-02, FR-07, AC-07, AC-08, AC-26 |
| 16 | `mobapp/src/services/wifiPacks.ts` | Modify | TASK-06 | FR-04, NFR-01, NFR-03, AC-14..AC-17, AC-27 |
| 17 | `mobapp/src/utils/offlineLibrary.cjs` | Modify | TASK-07 | FR-03, FR-05, AC-11, AC-12, AC-18..AC-21 |
| 18 | `mobapp/src/store/useOfflineLibraryStore.ts` | Modify | TASK-07 | FR-03, FR-04, FR-05, FR-07, AC-11..AC-21, AC-26 |
| 19 | `mobapp/__tests__/offlineLibrary.test.cjs` | Modify | TASK-07 | FR-03, FR-05, AC-11, AC-12, AC-18..AC-20 |
| 20 | `mobapp/__tests__/portableCatalog.test.cjs` | Modify | TASK-07 | FR-05, AC-18, AC-20, AC-21, AC-27 |
| 21 | `mobapp/src/screens/OfflineLibrarySetupScreen.tsx` | Modify | TASK-08 | FR-03, FR-04, FR-05, AC-11..AC-21 |
| 22 | `mobapp/src/screens/HomeScreen.tsx` | Modify | TASK-09 | FR-02, FR-03, FR-06, AC-07, AC-08, AC-11..AC-13, AC-22, AC-23 |
| 23 | `mobapp/src/screens/CreateRoomScreen.tsx` | Modify | TASK-10 | FR-02, AC-07, AC-08 |
| 24 | `mobapp/src/screens/JoinRoomScreen.tsx` | Modify | TASK-10, TASK-16 | FR-02, FR-12, AC-07, AC-08, AC-09, AC-33 |
| 25 | `mobapp/src/utils/standaloneRouter.cjs` | Modify | TASK-13, TASK-14 | FR-08, FR-09, FR-10, FR-11, AC-28..AC-31 |
| 26 | `mobapp/src/utils/standaloneProtocol.cjs` | Modify | TASK-14 | FR-11, AC-31, AC-32 |
| 27 | `mobapp/src/api/playbackApi.ts` | Modify | TASK-13 | FR-08, AC-28 |
| 28 | `mobapp/src/api/roomApi.ts` | Modify | TASK-13 | FR-09, FR-10, AC-29, AC-30 |
| 29 | `mobapp/src/services/localWsClient.ts` | Modify | TASK-14 | FR-11, AC-32 |
| 30 | `mobapp/__tests__/localWsClient.test.cjs` | Modify | TASK-14 | FR-11, AC-32 |
| 31 | `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/LocalHttpWsServer.kt` | Modify | TASK-14 | FR-11, AC-31, EC-08 |
| 32 | `mobapp/src/store/offlinePersistence.ts` | Modify | TASK-15 | FR-12, AC-33, AC-34 |
| 33 | `mobapp/src/navigation/navigationRef.ts` | Modify | TASK-14 | FR-11, AC-31, AC-32 |
| 34 | `mobapp/src/screens/GuestRoomScreen.tsx` | Modify | TASK-16 | FR-08, FR-12, AC-28, AC-33 |
| 35 | `mobapp/src/screens/SettingsScreen.tsx` | Modify | TASK-16 | FR-11, SC-05, AC-31 |
| 36 | `mobapp/src/components/room/MemberListSheet.tsx` | Modify | TASK-16 | FR-09, FR-11, AC-29, AC-31 |
| 37 | `mobapp/src/components/room/TransferHostModal.tsx` | Modify | TASK-16 | FR-11, AC-31 |
| 38 | `mobapp/app.json`, `mobapp/package.json`, `mobapp/CHANGELOG.md` | Modify | TASK-17 | FR-13, AC-35 |

---

## 4. Phase 1 — Preparation

- **Goal:** Establish the centralized Online Mode feature flag and navigation contract required by all downstream tasks.
- **Exit check:** `node --test mobapp/__tests__/featureFlags.test.cjs` passes and `npm run typecheck` in `mobapp/` exits `0`.

- [x] **TASK-01 — Create centralized Online Mode feature flag**
  - **Files:** `mobapp/src/config/featureFlags.ts` (Create), `mobapp/__tests__/featureFlags.test.cjs` (Create)
  - **Change:** Export `isOnlineModeEnabled(env?)` and `ONLINE_MODE_ENABLED` returning `true` solely when `EXPO_PUBLIC_ONLINE_MODE_ENABLED === 'true'` and `false` otherwise (`D-01`).
  - **Test:** `mobapp/__tests__/featureFlags.test.cjs` — asserts `false` when unset, empty, or `'false'`, and `true` when `'true'`.
  - **Covers:** FR-02, NFR-04, AC-07, AC-10
  - **Depends on:** None
  - **Done when:** `node --test mobapp/__tests__/featureFlags.test.cjs` passes with 0 failures.

- [x] **TASK-02 — Extend `OfflineLibrarySetup` navigation params for post-setup continuation**
  - **Files:** `mobapp/src/navigation/types.ts` (Modify)
  - **Change:** Add optional `nextAction?: 'CreateRoom' | 'JoinRoom'` to `RootStackParamList['OfflineLibrarySetup']` while keeping `returnToCreateRoom?: boolean` backward-compatible.
  - **Test:** None — TypeScript type definition only; verified by `npm run typecheck`.
  - **Covers:** FR-03, FR-06, AC-11, AC-13
  - **Depends on:** None
  - **Done when:** `npm run typecheck` in `mobapp/` passes with 0 errors.

---

## 5. Phase 2 — Component implementation

- **Goal:** Fix standalone playback lifecycle and room teardown, default stores to offline mode with nickname preservation, guard online background services, and extend library download/import/validation logic.
- **Exit check:** All unit and integration tests in `mobapp/__tests__/` pass.

- [x] **TASK-03 — Complete standalone automatic playback idle transitions and clean room teardown**
  - **Files:** `mobapp/src/components/player/MidiPlayer.tsx` (Modify), `mobapp/src/services/standaloneHost.ts` (Modify), `mobapp/src/utils/standaloneQueue.cjs` (Modify), `mobapp/src/screens/HostPlayerScreen.tsx` (Modify), `mobapp/__tests__/standaloneQueue.test.cjs` (Modify), `mobapp/__tests__/standaloneHost.test.cjs` (Modify)
  - **Change:**
    - Preserve the already-landed `investigation.md` v1.1 `'buffering'` fix in `standaloneHost.ts:249` (`st === 'playing' || st === 'paused'`).
    - In `standaloneHost.ts`, align empty-queue `song.started` (`item: null`) and `teardown()` playback state cleanly, invoke `stopNativeMidi()` during `teardown()`, and keep `mode: 'standalone'` and `catalog` intact for immediate room recreation.
    - In `MidiPlayer.tsx`, `standaloneQueue.cjs`, and `HostPlayerScreen.tsx`, confirm `stopNativeMidi()` runs cleanly on idle/unmount, `addQueueItem` on idle promotes and plays, append while playing is non-interruptive, `advanceStandalone('skipSong' | 'nextSong')` deduplicates rapid clicks via `advancing` ref + `409 STALE_ITEM`, and `resetPlayback()` never pauses newly started tracks.
  - **Test:** `mobapp/__tests__/standaloneQueue.test.cjs` and `mobapp/__tests__/standaloneHost.test.cjs` — keep `'buffering'` regression test and add assertions for empty-queue idle return, `stopNativeMidi()` on `teardown()`, and stop+recreate room yielding clean state.
  - **Covers:** FR-01, FR-07, NFR-02, NFR-05, AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-25
  - **Depends on:** None
  - **Done when:** `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` passes.

- [x] **TASK-04 — Default `useOfflineStore` to standalone mode and preserve nickname on `clearAuth`**
  - **Files:** `mobapp/src/store/useOfflineStore.ts` (Modify), `mobapp/src/store/useAuthStore.ts` (Modify), `mobapp/__tests__/offlineSession.test.cjs` (Modify)
  - **Change:**
    - In `useOfflineStore.ts`, initialize `mode` to `ONLINE_MODE_ENABLED ? null : 'standalone'` in `emptySession()` and keep `mode: 'standalone'` when `resetSession(null)` runs with `!ONLINE_MODE_ENABLED`.
    - In `useAuthStore.ts`, update `clearAuth()` to reset `token: null`, `memberId: null`, `role: 'guest'` without clearing `nickname`.
  - **Test:** `mobapp/__tests__/offlineSession.test.cjs` — assert default mode is `'standalone'` when `ONLINE_MODE_ENABLED` is `false`, and `clearAuth()` preserves `nickname`.
  - **Covers:** FR-02, FR-06, AC-07, AC-24
  - **Depends on:** TASK-01
  - **Done when:** `node --test mobapp/__tests__/offlineSession.test.cjs` passes.

- [x] **TASK-05 — Guard online startup version check, Echo/Reverb, and SplashScreen session check**
  - **Files:** `mobapp/src/services/versionChecker.ts` (Modify), `mobapp/src/hooks/useEchoRoom.ts` (Modify), `mobapp/src/screens/SplashScreen.tsx` (Modify)
  - **Change:**
    - In `versionChecker.ts`, return `null` immediately at the top of `checkAppVersion()` when `!ONLINE_MODE_ENABLED`.
    - In `useEchoRoom.ts`, return early before `getEcho()` when `!ONLINE_MODE_ENABLED` and `mode !== 'standalone'`.
    - In `SplashScreen.tsx`, skip `checkAppVersion()` and online `roomApi.getRoomDetails()` when `!ONLINE_MODE_ENABLED`, kick off `useOfflineLibraryStore.getState().hydrateLibrary()`, and replace route directly with `Home`.
  - **Test:** `mobapp/__tests__/offlineSession.test.cjs` — add guard assertions verifying online checks are skipped when `!ONLINE_MODE_ENABLED`.
  - **Covers:** FR-02, FR-07, AC-07, AC-08, AC-26
  - **Depends on:** TASK-01, TASK-04
  - **Done when:** `node --test mobapp/__tests__/offlineSession.test.cjs` and `npm run typecheck` pass.

- [x] **TASK-06 — Report per-song download progress (`totalSongs`, `completedSongs`, `remainingSongs`) in `wifiPacks.ts`**
  - **Files:** `mobapp/src/services/wifiPacks.ts` (Modify)
  - **Change:** Extend the `receivePacks` progress callback to pass structured song progress (`{ totalSongs, completedSongs, remainingSongs, packIndex, totalPacks }`) alongside `(progress, status)`. Count already-verified `.pack` files immediately into `completedSongs` so resumed downloads never duplicate packs and accurately reflect remaining songs.
  - **Test:** `mobapp/__tests__/offlineSession.test.cjs` — assert `validatePacks`, `packUrl` allowlist rejection, and song progress counters when skipping already-valid packs.
  - **Covers:** FR-04, NFR-01, NFR-03, AC-14, AC-15, AC-16, AC-17, AC-27
  - **Depends on:** None
  - **Done when:** `node --test mobapp/__tests__/offlineSession.test.cjs` and `npm run typecheck` pass.

- [x] **TASK-07 — Add library validation, updated entry gate, and Direct Import validation summary**
  - **Files:** `mobapp/src/utils/offlineLibrary.cjs` (Modify), `mobapp/src/store/useOfflineLibraryStore.ts` (Modify), `mobapp/__tests__/offlineLibrary.test.cjs` (Modify), `mobapp/__tests__/portableCatalog.test.cjs` (Modify)
  - **Change:**
    - In `offlineLibrary.cjs`, update `shouldPromptOfflineLibrarySetup()` so offline standalone mode gates both `'host'` and `'guest'` when `indexedCount <= 0 || !libraryValid` (`A-01`); add `buildLocalCatalogWithStats()` (or return stats alongside catalog) reporting `importedCount`, `duplicateCount`, and `invalidCount`.
    - In `useOfflineLibraryStore.ts`, add `libraryValid`, `totalSongs`, `completedSongs`, `remainingSongs`, `importSummary`, and `validateLibrary()` (verifying catalog JSON existence and spot-checking pack/file URIs on disk during `hydrateLibrary()` and before room entry); support detecting missing files during Direct Import (`catalog.json` or `.pack` directory) so `OfflineLibrarySetupScreen` can offer **Download Missing Files**.
  - **Test:** `mobapp/__tests__/offlineLibrary.test.cjs` and `mobapp/__tests__/portableCatalog.test.cjs` — assert entry gate for Host and Join, skip when valid, duplicate/invalid/missing counts, and path-traversal rejection.
  - **Covers:** FR-03, FR-04, FR-05, FR-07, NFR-01, NFR-02, NFR-03, AC-11, AC-12, AC-18, AC-19, AC-20, AC-21, AC-26, AC-27
  - **Depends on:** TASK-06
  - **Done when:** `node --test mobapp/__tests__/offlineLibrary.test.cjs mobapp/__tests__/portableCatalog.test.cjs` passes.

- [x] **TASK-13 — (v1.1) Implement standalone Guest Next sync, live Party Members tracking, and `deviceUuid` deduplication**
  - **Files:** `mobapp/src/utils/standaloneQueue.cjs` (Modify), `mobapp/src/utils/standaloneRouter.cjs` (Modify), `mobapp/src/services/standaloneHost.ts` (Modify), `mobapp/src/api/playbackApi.ts` (Modify), `mobapp/src/api/roomApi.ts` (Modify), `mobapp/__tests__/standaloneQueue.test.cjs` (Modify), `mobapp/__tests__/standaloneHost.test.cjs` (Modify)
  - **Change:** Register Host immediately on room creation and sync members to `useRoomStore`; add `/leave`, `/heartbeat`, and WS connect/disconnect tracking (`member.updated`, `member.left`); deduplicate rejoining guests by persistent `deviceUuid` and close stale WS sockets for `replacedToken`; ensure permitted guest Next passes `queue_item_id`, deduplicates stale skips, and auto-plays next song.
  - **Test:** `mobapp/__tests__/standaloneQueue.test.cjs` and `mobapp/__tests__/standaloneHost.test.cjs` — assert immediate host display, disconnect/reconnect tracking, zero duplicate members on rejoin, and permitted vs forbidden (`403 HOST_ONLY`) guest Next.
  - **Covers:** FR-08, FR-09, FR-10, AC-28, AC-29, AC-30
  - **Depends on:** TASK-03
  - **Done when:** `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` passes.

- [x] **TASK-14 — (v1.1) Implement standalone two-phase Host Transfer, Automatic Host Failover, and LAN NIC IP ranking**
  - **Files:** `mobapp/src/services/standaloneHost.ts` (Modify), `mobapp/src/utils/standaloneQueue.cjs` (Modify), `mobapp/src/utils/standaloneRouter.cjs` (Modify), `mobapp/src/utils/standaloneProtocol.cjs` (Modify), `mobapp/src/services/localWsClient.ts` (Modify), `mobapp/src/hooks/useEchoRoom.ts` (Modify), `mobapp/src/navigation/navigationRef.ts` (Modify), `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/LocalHttpWsServer.kt` (Modify), `mobapp/__tests__/standaloneHost.test.cjs` (Modify), `mobapp/__tests__/localWsClient.test.cjs` (Modify)
  - **Change:** Implement two-phase Host Transfer (`host.transfer_offer` → `prepareAdoptHostedRoom` → `/transfer-host/accept` with verified LAN `remoteIp` → `detachServerListeners()` → `host.migrated`) with timeout/reject rollback; implement `host.backup_sync`, `LocalWsClient` opt-in `pongTimeoutMs`, `promoteFromBackup()`, and `probeExistingFailoverHost()` split-brain check; guard `useEchoRoom` standalone `isHost` unmount by session generation; rank Hotspot > Wi-Fi and exclude P2P/virtual NICs in `LocalHttpWsServer.discoverLocalIpv4()`.
  - **Test:** `mobapp/__tests__/standaloneHost.test.cjs` and `mobapp/__tests__/localWsClient.test.cjs` — assert atomic two-device transfer, rollback on timeout/reject, `remoteIp` override, listener detachment, `pongTimeoutMs` stall detection, failover promotion, and returning old-host split-brain guard.
  - **Covers:** FR-11, EC-06, EC-07, EC-08, AC-31, AC-32
  - **Depends on:** TASK-13
  - **Done when:** `node --test mobapp/__tests__/standaloneHost.test.cjs mobapp/__tests__/localWsClient.test.cjs` passes.

- [x] **TASK-15 — (v1.1) Implement Offline Host & Guest Session Recovery with configurable 5-minute expiration**
  - **Files:** `mobapp/src/store/offlinePersistence.ts` (Modify), `mobapp/src/services/standaloneHost.ts` (Modify), `mobapp/__tests__/standaloneHost.test.cjs` (Modify)
  - **Change:** Persist `SavedStandaloneHostSession` (including `StandaloneRoomExportState`) and `SavedStandaloneGuestSession` (including `failoverCandidates`) with configurable `getOfflineSessionGracePeriodMs()` (default 5 min, `EXPO_PUBLIC_OFFLINE_SESSION_GRACE_MS`); add `resumeHostedRoom()`, `probeGuestFailoverCandidates()`, `markStandaloneHostTransferredAway()`, and expiration purge on `loadStandaloneSession()`.
  - **Test:** `mobapp/__tests__/standaloneHost.test.cjs` — assert recovery within grace period, purge after expiration or End Party, transferred-away reclaim block, and `failoverCandidates` guest rejoin fallback.
  - **Covers:** FR-12, EC-08, AC-33, AC-34
  - **Depends on:** TASK-14
  - **Done when:** `node --test mobapp/__tests__/standaloneHost.test.cjs` passes.

---

## 6. Phase 3 — Integration

- **Goal:** Wire the redesigned Song Library Setup + Direct Import UI, the HomeScreen library-then-nickname entry flow, and Offline-only CreateRoom/JoinRoom screens.
- **Exit check:** `npm run typecheck` and `npm run lint` in `mobapp/` pass with 0 errors.

- [x] **TASK-08 — Redesign `OfflineLibrarySetupScreen` with song progress, retry/resume, and Direct Song Import**
  - **Files:** `mobapp/src/screens/OfflineLibrarySetupScreen.tsx` (Modify)
  - **Change:**
    - Display total songs, completed songs, remaining songs, progress bar, and live status during Cloud Download, with Pause, Resume Download, and Retry Download controls.
    - Add the **Direct Song Import (Optional)** card reusing `selectMidiFolder()`, `MidiFolderBrowser`, and `generateLibrary()`, displaying import progress, `importSummary` (`importedCount`, `duplicateCount`, `invalidCount`, `missingCount`), and a **Download Missing Files** action when `missingCount > 0`.
    - Gate the Continue CTA on `indexedCount > 0 && libraryValid && !busy`; on Continue, route back to `Home` (triggering nickname check + `nextAction`) or directly to `CreateRoom`/`JoinRoom` if nickname is already set.
  - **Test:** `npm run typecheck` and `npm run lint` in `mobapp/`; verified manually in `MT-02`, `MT-03`, `MT-04`.
  - **Covers:** FR-03, FR-04, FR-05, AC-11, AC-12, AC-13, AC-14, AC-15, AC-16, AC-17, AC-18, AC-19, AC-20, AC-21
  - **Depends on:** TASK-02, TASK-07
  - **Done when:** `npm run typecheck` and `npm run lint` pass with 0 errors.

- [x] **TASK-09 — Wire library gate, post-setup nickname gate, and Online Mode toggle visibility in `HomeScreen`**
  - **Files:** `mobapp/src/screens/HomeScreen.tsx` (Modify)
  - **Change:**
    - Hide the Online/Offline switch when `!ONLINE_MODE_ENABLED` and skip online `roomApi.getRoomDetails()` and `EXPO_PUBLIC_LAN_ORIGIN` auto-restore when `!ONLINE_MODE_ENABLED`.
    - Remove the mount-time `useEffect` auto-opening `NicknameModal` (`D-05`).
    - On **Host a Party Room** or **Join as Singer**: await `hydrateLibrary()` + `validateLibrary()`; if `shouldPromptOfflineLibrarySetup()` is `true`, store pending action and navigate to `OfflineLibrarySetup` with `{ nextAction }`; otherwise check `useAuthStore.getState().nickname.trim()` — if missing/invalid, open `NicknameModal` (`isRequired: true`) and navigate directly to `pendingAction` in `handleNicknameSuccess`; if present, navigate directly to `CreateRoom` or `JoinRoom`.
    - Handle returning from `OfflineLibrarySetup` when library is now valid so the nickname gate and target navigation continue seamlessly.
  - **Test:** `npm run typecheck` and `npm run lint` in `mobapp/`; verified manually in `MT-01`, `MT-05`, `MT-06`.
  - **Covers:** FR-02, FR-03, FR-06, AC-07, AC-08, AC-11, AC-12, AC-13, AC-22, AC-23
  - **Depends on:** TASK-01, TASK-02, TASK-04, TASK-07, TASK-08
  - **Done when:** `npm run typecheck` and `npm run lint` pass with 0 errors.

- [x] **TASK-10 — Enforce Offline Standalone UI and guard online room checks in `CreateRoomScreen` and `JoinRoomScreen`**
  - **Files:** `mobapp/src/screens/CreateRoomScreen.tsx` (Modify), `mobapp/src/screens/JoinRoomScreen.tsx` (Modify)
  - **Change:**
    - In `CreateRoomScreen.tsx`, force `offlineHostType = 'standalone'` and hide Online/PC-LAN host mode options when `!ONLINE_MODE_ENABLED`; skip online `roomApi.getRoomDetails()` check when `!ONLINE_MODE_ENABLED`.
    - In `JoinRoomScreen.tsx`, skip online `roomApi.getRoomDetails(lastRoom.code)` on mount and hide online-only 6-character room-code join UI when `!ONLINE_MODE_ENABLED`, keeping local QR scanner and standalone Wi-Fi/hotspot join intact.
  - **Test:** `npm run typecheck` and `npm run lint` in `mobapp/`; verified manually in `MT-01`, `MT-07`, `MT-12`.
  - **Covers:** FR-02, AC-07, AC-08, AC-09
  - **Depends on:** TASK-01, TASK-04
  - **Done when:** `npm run typecheck` and `npm run lint` pass with 0 errors.

- [x] **TASK-16 — (v1.1) Integrate v1.1 UI flows (collapsible pack import, retained Room Code + Rejoin, Resume banners, Guest Next/Leave, Party Members, and `SettingsScreen` lint fix)**
  - **Files:** `mobapp/src/screens/OfflineLibrarySetupScreen.tsx` (Modify), `mobapp/src/screens/JoinRoomScreen.tsx` (Modify), `mobapp/src/screens/HomeScreen.tsx` (Modify), `mobapp/src/screens/GuestRoomScreen.tsx` (Modify), `mobapp/src/screens/SettingsScreen.tsx` (Modify), `mobapp/src/components/room/MemberListSheet.tsx` (Modify), `mobapp/src/components/room/TransferHostModal.tsx` (Modify)
  - **Change:** Collapse Direct Song Import behind a clickable toggle calling `importPackLibrary()` (`D-06`); retain 6-slot Room Code card + offline Rejoin card on `JoinRoomScreen` (`D-07`); render Resume/Rejoin banners & expired notices on `HomeScreen`; wire Guest Next (`advancingRef` + `currentPlaying.id`) and session-preserving Leave on `GuestRoomScreen`; update `MemberListSheet` / `TransferHostModal`; replace `useRef(new Animated.Value(0)).current` with `useState(() => new Animated.Value(0))[0]` in `SettingsScreen.tsx:60` to clear the 6 ESLint `react-hooks/refs` errors (`verify.md` Finding #3).
  - **Test:** `npm run typecheck` and ESLint on all modified files in `mobapp/src/` with 0 errors.
  - **Covers:** FR-02, FR-05, FR-08, FR-09, FR-11, FR-12, SC-05, AC-07, AC-18, AC-19, AC-28, AC-29, AC-31, AC-33, AC-34
  - **Depends on:** TASK-13, TASK-14, TASK-15
  - **Done when:** `npm run typecheck` and direct ESLint on all changed files exit `0` with 0 errors.

- [x] **TASK-17 — (v1.1) Set initial beta release version (`1.0.0`, `versionCode: 1`, `buildNumber: "1"`)**
  - **Files:** `mobapp/app.json` (Modify), `mobapp/package.json` (Modify), `mobapp/CHANGELOG.md` (Modify)
  - **Change:** Set `version` to `"1.0.0"`, `android.versionCode` to `1`, `ios.buildNumber` to `"1"`, and record `[1.0.0]` release notes in `CHANGELOG.md` (`D-09`).
  - **Test:** Inspect `app.json`, `package.json`, and `CHANGELOG.md` values against `AC-35`.
  - **Covers:** FR-13, AC-35
  - **Depends on:** TASK-16
  - **Done when:** `app.json`, `package.json`, and `CHANGELOG.md` match `1.0.0` / `versionCode: 1` / `buildNumber: "1"`.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and all automated checks and Android build scenarios pass.
- **Exit check:** Full Node test suite, `tsc --noEmit`, `expo lint`, and Android hardware verification checklist green.

- [x] **TASK-11 — Run full automated test suite, typecheck, and lint**
  - **Files:** `mobapp/__tests__/*.test.cjs` (Modify — if any cross-task regression assertions are needed)
  - **Change:** Run `node --test mobapp/__tests__/*.test.cjs`, `npm run typecheck`, and `npm run lint` in `mobapp/`.
  - **Test:** `node --test mobapp/__tests__/*.test.cjs` + `npm run typecheck` + `npm run lint`
  - **Covers:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-10, AC-11, AC-12, AC-15, AC-16, AC-18, AC-19, AC-20, AC-21, AC-24, AC-25, AC-27
  - **Depends on:** TASK-01..TASK-10
  - **Done when:** All Node tests pass with 0 failures, `tsc --noEmit` exits `0`, and `expo lint` exits `0`.

- [x] **TASK-12 — Verify complete offline karaoke flow on actual Android build**
  - **Files:** None — manual
  - **Change:** Build and install the Android app (`expo run:android` / EAS build) and execute manual scenarios `MT-01` through `MT-20` covering fresh install, Cloud Download, pack-based Direct Import, interrupted download resume, existing library detection, nickname setup, local Wi-Fi/hotspot Host+Guest join, auto-play (first song, Next from Host & Guest, song end, empty queue), airplane-mode offline playback, room end/recreate, cold app restart persistence, Party Members presence/deduplication, Host Transfer, Automatic Host Failover, and Host/Guest session recovery/expiration.
  - **Test:** Manual scenarios `MT-01`..`MT-20` in spec §12.
  - **Covers:** AC-01..AC-34
  - **Depends on:** TASK-18
  - **Done when:** All 20 Android build manual test scenarios (`MT-01`..`MT-20`) pass on hardware.

- [x] **TASK-18 — (v1.1) Run full v1.1 automated test suite, typecheck, and 0-error ESLint across all changed files**
  - **Files:** `mobapp/__tests__/*.test.cjs` (Verify)
  - **Change:** Run full Node test suite (`node --test mobapp/__tests__/*.test.cjs`), `npm --prefix mobapp run typecheck`, and ESLint across all changed files on branch `T00006` after `TASK-13`..`TASK-17`.
  - **Test:** Full automated suite + `tsc --noEmit` + ESLint.
  - **Covers:** SC-01..SC-06, AC-01..AC-35
  - **Depends on:** TASK-13, TASK-14, TASK-15, TASK-16, TASK-17
  - **Done when:** All Node tests pass with 0 failures, `tsc --noEmit` exits `0`, and ESLint reports `0` errors across all changed files.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated + Manual | `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` + `MT-08` | TASK-03, TASK-12 |
| AC-02 | Automated + Manual | `node --test mobapp/__tests__/standaloneQueue.test.cjs` + `MT-09` | TASK-03, TASK-12 |
| AC-03 | Automated + Manual | `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` + `MT-09` | TASK-03, TASK-12 |
| AC-04 | Automated + Manual | `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` + `MT-10` | TASK-03, TASK-12 |
| AC-05 | Automated + Manual | `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` + `MT-11` | TASK-03, TASK-12 |
| AC-06 | Automated + Manual | `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` + `MT-09` | TASK-03, TASK-12 |
| AC-07 | Automated + Manual | `node --test mobapp/__tests__/featureFlags.test.cjs mobapp/__tests__/offlineSession.test.cjs` + `MT-01` | TASK-01, TASK-04, TASK-12 |
| AC-08 | Automated + Manual | `node --test mobapp/__tests__/offlineSession.test.cjs` + `MT-01`, `MT-12` | TASK-05, TASK-09, TASK-10, TASK-12 |
| AC-09 | Manual | `MT-07`, `MT-12` on Android hardware (Wi-Fi/hotspot, no internet) | TASK-10, TASK-12 |
| AC-10 | Automated | `node --test mobapp/__tests__/featureFlags.test.cjs` | TASK-01 |
| AC-11 | Automated + Manual | `node --test mobapp/__tests__/offlineLibrary.test.cjs` + `MT-02` | TASK-07, TASK-08, TASK-09, TASK-12 |
| AC-12 | Automated + Manual | `node --test mobapp/__tests__/offlineLibrary.test.cjs` + `MT-05` | TASK-07, TASK-09, TASK-12 |
| AC-13 | Manual | `MT-06` on Android hardware | TASK-08, TASK-09, TASK-12 |
| AC-14 | Manual | `MT-02` on Android hardware | TASK-06, TASK-08, TASK-12 |
| AC-15 | Automated + Manual | `node --test mobapp/__tests__/offlineSession.test.cjs` + `MT-02`, `MT-04` | TASK-06, TASK-12 |
| AC-16 | Automated + Manual | `node --test mobapp/__tests__/offlineSession.test.cjs` + `MT-04` | TASK-06, TASK-08, TASK-12 |
| AC-17 | Automated + Manual | `node --test mobapp/__tests__/offlineSession.test.cjs` + `MT-02` | TASK-06, TASK-12 |
| AC-18 | Automated + Manual | `node --test mobapp/__tests__/offlineLibrary.test.cjs mobapp/__tests__/portableCatalog.test.cjs` + `MT-03` | TASK-07, TASK-08, TASK-12 |
| AC-19 | Automated + Manual | `node --test mobapp/__tests__/offlineLibrary.test.cjs` + `MT-03` | TASK-07, TASK-08, TASK-12 |
| AC-20 | Automated + Manual | `node --test mobapp/__tests__/offlineLibrary.test.cjs mobapp/__tests__/portableCatalog.test.cjs` + `MT-03` | TASK-07, TASK-08, TASK-12 |
| AC-21 | Automated + Manual | `node --test mobapp/__tests__/portableCatalog.test.cjs` + `MT-03` | TASK-07, TASK-08, TASK-12 |
| AC-22 | Manual | `MT-01`, `MT-06` on Android hardware | TASK-09, TASK-12 |
| AC-23 | Manual | `MT-06` on Android hardware | TASK-09, TASK-12 |
| AC-24 | Automated + Manual | `node --test mobapp/__tests__/offlineSession.test.cjs` + `MT-13` | TASK-04, TASK-12 |
| AC-25 | Automated + Manual | `node --test mobapp/__tests__/standaloneHost.test.cjs` + `MT-13` | TASK-03, TASK-12 |
| AC-26 | Manual | `MT-14` on Android hardware | TASK-05, TASK-07, TASK-12 |
| AC-27 | Automated | `node --test mobapp/__tests__/offlineSession.test.cjs mobapp/__tests__/portableCatalog.test.cjs` | TASK-06, TASK-07 |
| AC-28 | Automated + Manual | `node --test mobapp/__tests__/standaloneQueue.test.cjs` + `MT-15` | TASK-13, TASK-16, TASK-12 |
| AC-29 | Automated + Manual | `node --test mobapp/__tests__/standaloneHost.test.cjs` + `MT-16` | TASK-13, TASK-16, TASK-12 |
| AC-30 | Automated + Manual | `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` + `MT-16` | TASK-13, TASK-12 |
| AC-31 | Automated + Manual | `node --test mobapp/__tests__/standaloneHost.test.cjs` + `MT-17` | TASK-14, TASK-16, TASK-12 |
| AC-32 | Automated + Manual | `node --test mobapp/__tests__/standaloneHost.test.cjs mobapp/__tests__/localWsClient.test.cjs` + `MT-18` | TASK-14, TASK-12 |
| AC-33 | Automated + Manual | `node --test mobapp/__tests__/standaloneHost.test.cjs` + `MT-19` | TASK-15, TASK-16, TASK-12 |
| AC-34 | Automated + Manual | `node --test mobapp/__tests__/standaloneHost.test.cjs` + `MT-20` | TASK-15, TASK-16, TASK-12 |
| AC-35 | Automated / Check | Verify `app.json`, `package.json`, `CHANGELOG.md` (`1.0.0` / `versionCode: 1` / `buildNumber: "1"`) | TASK-17, TASK-18 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `cd mobapp && npx expo run:android` (or EAS Android build) | After TASK-11, to run `MT-01`..`MT-14` on an actual Android build | Reinstall previous APK |
| 2 | Set `EXPO_PUBLIC_ONLINE_MODE_ENABLED=true` in `mobapp/.env` and rebuild | Only when re-enabling Online Mode in a future release | Unset or set `EXPO_PUBLIC_ONLINE_MODE_ENABLED=false` and rebuild |

---

## 10. Plan Change Log

> - **Spec Minor change** that affects the plan: edit the affected tasks in place, bump **Plan Revision**, add a row. **Based on Spec Version** is unchanged.
> - **Spec Major change**: bring the plan to the new version, set **Based on Spec Version** to it, bump **Plan Revision**, add a row.
> - **Plan-only correction** (wrong path, missing task, wrong order; the spec is right): edit in place, bump **Plan Revision**, add a row.
> - A task already ticked `[x]` is never edited or unticked. A change to finished work is a new task appended to its phase.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-24 | 1.0 | Created plan | All |
| 2 | 2026-12-24 | 1.0 | Synced plan with `context.md` v2 and `investigation.md` v1.1 fix on branch `T00006` (`standaloneHost.ts:249`); documented direct ESLint check fallback | §1, §2, TASK-03 |
| 3 | 2026-12-24 | 1.1 | Brought plan to spec v1.1 (amended per `verify.md` Case 2): appended `TASK-13`..`TASK-18` for Guest Next, Party Members, `deviceUuid` deduplication, Host Transfer/Auto-Failover, Host/Guest 5-minute Session Recovery, v1.1 UI + `SettingsScreen` ESLint fix, and beta `1.0.0` versioning; updated `TASK-12` to `MT-01`..`MT-20` | §2, §3, §5–§8, TASK-12, TASK-13..TASK-18 |
