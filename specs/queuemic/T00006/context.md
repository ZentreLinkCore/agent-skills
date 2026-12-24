# Ticket Context — Offline Karaoke Improvements and User Flow

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (queuemic) |
| Feature | Offline Karaoke Improvements and User Flow |
| Request | Stabilize QueueMic offline standalone karaoke: fix automatic song playback, disable Online Mode behind a centralized toggle (default offline), enforce required Song Library Setup before Host/Join, expose optional Direct Song Import, gate Nickname Setup after library setup, and harden stability/persistence on Android builds. |
| Context Run | v2 — 2026-12-24 — re-mapped on branch `T00006` after `investigation.md` v1.1 buffering fix (`standaloneHost.ts:249`), `code-review.md` v1 APPROVED, and `spec.md` v1.0 / `plan.md` rev 1 |
| Graphify | used — `graphify-out/graph.json` refreshed (`2133 nodes, 5489 edges`) · commands: `explain ×9`, `affected ×4`, `update` |

---

## 1. Purpose (as requested)

QueueMic's offline standalone karaoke mode needs to be stabilized and made production-ready before Online Mode is enabled. The user wants automatic playback fixed across Next, first-song-added on idle, already-playing queue append, natural song completion, and empty-queue idle transitions; Online Mode disabled by default via a centralized feature toggle while preserving existing online code for future re-enablement; a required Song Library Setup gate before proceeding to Host Party Room or Join as a Singer with detailed progress, validation, retry, and resume; an optional Direct Song Import path supporting MIDI files, existing libraries, cloud packages, and `catalog.json` with validation and duplicate prevention; a Nickname Setup modal triggered after library readiness before entering the chosen room action; and end-to-end stability, persistence across restarts, clean room teardown/recreation, and verification on an actual Android build.

## 2. Project Facts That Matter

- Mobile app stack: Expo ~57, React Native 0.86, React 19, TypeScript 6, Zustand 5, TanStack Query 5, Shopify Restyle, `expo-file-system`, `@react-native-community/netinfo`, `@react-native-async-storage/async-storage` — `mobapp/package.json:12-50`.
- Native Android standalone module: `mobapp/modules/local-host-server/` (Kotlin `LocalHostServerModule.kt`, embedded HTTP/WS server `LocalHttpWsServer.kt`, FluidSynth/MediaPlayer MIDI engines, SAF folder picker, download foreground service) — `mobapp/modules/local-host-server/index.ts:33-65`.
- Backend API (`backend/`): Laravel API serving `POST /api/v1/offline-library/cloud` (`CloudLibraryController`), `GET /api/v1/app/version`, and online room/queue/playback routes — `backend/routes/api.php:22-82`.
- Repo & versioning: `mobapp` is now on branch `T00006` (branched from `main` at `f56f9a6`, currently bumped to `1.3.1` / `versionCode 5` after the investigation fix pass); `backend` remains on `main` (read-only); `mobapp` is auto-versioned (`mobapp/app.json`, `mobapp/package.json`, `mobapp/CHANGELOG.md`, `runtimeVersion.policy: "appVersion"`) — `.agents/config/queuemic.yml:4-40`.
- Local persistence: no SQLite package is installed; offline library catalog is stored as JSON (`queuemic-offline-catalog.json` or `wifi-a.json` / `wifi-b.json` in `Paths.document`) with metadata in `AsyncStorage` (`queuemic_offline_library_meta_v1`), and auth/nickname in `AsyncStorage` (`queuemic_auth_store`) — `mobapp/src/store/useOfflineLibraryStore.ts:21-22,113-131`, `mobapp/src/store/useAuthStore.ts:53-59`.
- Test runner: Node test suite under `mobapp/__tests__/*.test.cjs` (`72/72` passing) plus `npm run typecheck` (`tsc --noEmit`) and `eslint` (`mobapp/eslint.config.js`) — `mobapp/package.json:6-11`.

## 3. Key Findings

- **Entry point:** `mobapp/src/screens/SplashScreen.tsx:16-90` → `mobapp/src/screens/HomeScreen.tsx:44-460` → `OfflineLibrarySetupScreen.tsx` / `CreateRoomScreen.tsx` / `JoinRoomScreen.tsx` → `HostPlayerScreen.tsx` / `GuestRoomScreen.tsx` (registered in `mobapp/src/navigation/RootNavigator.tsx:16-48`).
- **Playback auto-play buffering deadlock (FIXED on `T00006`):** `standaloneHost.ts:249` was fixed in `investigation.md` v1.1 (`if (st === 'playing' || st === 'paused')`) and covered by `mobapp/__tests__/standaloneHost.test.cjs:246-382` (`code-review.md` v1 APPROVED). Remaining playback/teardown work in `TASK-03`: align empty-queue idle state (`standaloneHost.ts:244-245` currently sets `'paused'`, `standaloneQueue.cjs:358` sets `'idle'`) and ensure explicit `stopNativeMidi()` during `standaloneHost.teardown()` (`standaloneHost.ts:276-306`).
- **Online Mode currently default:** `useOfflineStore.ts:34-43` initializes `mode: null` (Online). `SplashScreen.tsx:31,36-74` unconditionally calls `checkAppVersion()` and `roomApi.getRoomDetails()` against the online API. `HomeScreen.tsx:66-85,421-428` runs online room checks and renders the Online/Offline mode switch. `JoinRoomScreen.tsx:53-75` and `CreateRoomScreen.tsx:69-107` also query `roomApi.getRoomDetails()` on mount.
- **Song Library Setup gate gap:** `shouldPromptOfflineLibrarySetup()` (`mobapp/src/utils/offlineLibrary.cjs:165-170`) only gates Standalone Hosts inside `CreateRoomScreen.tsx:160-170` (after clicking Create), not on `HomeScreen.tsx:222-238` before Host/Join. `OfflineLibrarySetupScreen.tsx:96-267` only renders Cloud Download, SoundFont picker, and Background Videos; progress shows pack count/MB/total song count (`mobapp/src/services/wifiPacks.ts:183-185`) rather than completed vs. remaining songs, and does not verify pack file integrity on screen hydration.
- **Direct Song Import already exists in store/utils but is not wired into `OfflineLibrarySetupScreen`:** `useOfflineLibraryStore.ts:218-343` already implements `selectMidiFolder()`, `selectSubfolder()`, `generateLibrary()`, SAF persistence (`pickMidiTree`/`retainMidiTree`/`listMidiFolder`), `portableCatalog.cjs` (`catalog.json` fast-load + spot check), `offlineLibrary.cjs` (`scanMidiFolder`, `indexLocalCatalog`, deduplication by 6-digit song number), and `mobapp/src/components/MidiFolderBrowser.tsx:48-87` provides subfolder navigation — none of these are rendered in `OfflineLibrarySetupScreen.tsx`.
- **Nickname setup flow & persistence bug:** `HomeScreen.tsx:59-63` auto-opens `NicknameModal` on app launch instead of after Song Library Setup on Host/Join action. Additionally, `useAuthStore.clearAuth()` (`mobapp/src/store/useAuthStore.ts:45-51`), called in `HomeScreen.tsx:75,82,115,138`, resets `nickname: ''`, wiping the locally saved nickname whenever a stale/dismissed room is cleared.

## 4. Rules That Apply

- `rules/core/project-gate.md`, `rules/core/authority-boundary.md`, `rules/core/git-workflow.md`, `rules/core/security-baseline.md`
- `resources/profiles/mobile.md` — React Native / Expo lifecycle, offline API conventions, Android native bridge boundaries
- `rules/conditional/system-awareness.md` — reuse existing stores/components/utilities before creating new ones
- `rules/conditional/testing.md` — Node tests in `mobapp/__tests__/`, `tsc --noEmit`, `eslint`, plus real Android build verification
- `rules/conditional/branch-gate.md` & `rules/conditional/versioning.md` — branch `T00006` in `mobapp` (recompute version from base `main` `1.3.0` → MINOR `1.4.0` once feature tasks land; never double-bump)

## 5. Risks

- **Online-mode disablement accidentally blocking Cloud Library Download** — `wifiPacks.ts:118` posts to `API_BASE_URL + '/offline-library/cloud'` and downloads packs from R2; overly broad network blocking in `client.ts` or feature flag guards could break Song Library Setup — `mobapp/src/services/wifiPacks.ts:118-137`.
- **Native MIDI engine / server teardown race on rapid end-and-recreate room** — `MidiPlayer.tsx:730` chains `nativeLoad` globally and `standaloneHost.ts:276-306` tears down HTTP/WS server asynchronously without explicitly calling `stopNativeMidi()`; overlapping teardown/re-creation can leave stale listeners or delayed playback — `mobapp/src/components/player/MidiPlayer.tsx:730-776`, `mobapp/src/services/standaloneHost.ts:91-101,276-306`.
- **Stale catalog pointer when downloaded packs are deleted externally** — `hydrateLibrary()` (`mobapp/src/store/useOfflineLibraryStore.ts:160-182`) trusts `catalogFile(meta.wifiSlot)` without checking whether referenced `.pack` or `content://` files still exist on disk.
- **Version recomputation on branch `T00006`** — branch `T00006` currently carries a PATCH bump (`1.3.0 → 1.3.1`) from the investigation fix; when `/webkit-implement T00006` completes feature work, versioning must recompute from base `main` (`1.3.0 → 1.4.0`, `versionCode 4 → 5`) rather than bumping on top of `1.3.1` — `.agents/rules/conditional/versioning.md` §3.

## 6. Open Questions

None. (All 6 questions from v1 were resolved into `spec.md` §15 as `A-01`–`A-02` and `D-01`–`D-05`.)

<!-- Run history -->
- v1 — 2026-12-24 — initial — mapped before spec v1.0 and investigation v1.1 fix
