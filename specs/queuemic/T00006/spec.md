# Feature Specification — Offline Karaoke Improvements and User Flow

## Metadata

| Field | Value |
| --- | --- |
| Project Name | queuemic |
| Ticket Number | T00006 |
| Feature Name | Offline Karaoke Improvements and User Flow |
| Created Date | 2026-12-24 |
| Specification Version | 1.1 |
| Status | Done |

---

## 1. Overview

- **What is being built:** A stabilized Offline Standalone Mode for QueueMic mobile (`mobapp`, beta v1.0.0) with automatic song playback transitions, a centralized Online Mode feature toggle (disabled by default), a required Song Library Setup gate with optional pack-based Direct Song Import, a post-library Nickname Setup entry flow, hardened room teardown/restart persistence, and full offline party room management (synchronized guest Next, immediate Party Members presence, persistent `deviceUuid` deduplication, two-phase standalone Host Transfer, automatic Host Failover, and Host/Guest session recovery with configurable 5-minute expiration).
- **Problem it solves:** Standalone MIDI playback stalled in `'buffering'` instead of auto-playing; Online Mode ran by default and triggered unwanted online network requests; Song Library Setup ran late inside Create Room without pack-package Direct Import; Nickname Setup fired on launch and was wiped by `clearAuth()`; and offline party rooms suffered from broken guest Next controls, empty Party Members before a guest joined, duplicate member entries on rejoin, non-functional host transfer, no automatic host failover on host shutdown, and no Host/Guest session recovery.
- **Why this feature exists:** Party hosts and singers need a reliable, zero-internet-after-setup Android karaoke experience—including multi-device room authority continuity and session recovery—before Online Mode is re-enabled.

---

## 2. Objective

### Main Goals

1. Make standalone MIDI playback start and advance automatically across first-song-added, Next/skip, natural song completion, and return-to-idle transitions without manual play taps.
2. Disable Online Mode by default via a single centralized feature flag while preserving existing online code intact for future activation.
3. Require a validated local offline song library before proceeding to **Host Party Room** or **Join as a Singer**, with full progress metrics, retry/resume, and an optional Direct Song Import path.
4. Enforce Nickname Setup once the song library is ready, persist the nickname reliably across room exits and app restarts, and continue directly to the user's selected room action.
5. Eliminate stale session data and playback delays across room teardown/recreation and app restarts, verified on an actual Android build.
6. Provide reliable multi-device offline party room management: synchronized guest Next controls, immediate Host display and live connection tracking in Party Members, persistent `deviceUuid` member deduplication, two-phase local Host Transfer and Automatic Host Failover, and Host/Guest session recovery within a configurable 5-minute grace period.

### Expected Outcome

On a fresh Android beta (`1.0.0`) install with Online Mode disabled by default, opening QueueMic launches directly into Offline Standalone Mode with zero online room, version-check, or Reverb/Pusher traffic. Tapping **Host a Party Room** or **Join as Singer** checks local song library readiness; if missing or invalid, the user completes Song Library Setup via Cloud Download (with total/completed/remaining song counts, pause/resume, retry, and validation) or optional collapsible Direct Song Import (extracted QueueMic song library packages containing `manifest.json` and `.pack` files). Once ready, users without a nickname complete the **Set Nickname** modal once and proceed straight to their chosen action. Adding the first song, tapping **Next** (from Host or permitted Guest), and finishing a song all auto-play seamlessly; Party Members immediately displays the Host with live connection updates and zero duplicates on rejoin; transferring Host ownership or suffering an unexpected Host shutdown smoothly migrates room authority to a connected guest; and reopening the app within 5 minutes offers **Resume Party Room** (Host) or **Rejoin Party Room** (Guest).

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Automatic playback on first song added, Next (Host & permitted Guest), and natural song end | 100% auto-play without manual play tap | `node --test mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/standaloneHost.test.cjs` + Android manual checks `MT-08`..`MT-11`, `MT-15` |
| SC-02 | Zero online room/version/Echo requests when `ONLINE_MODE_ENABLED` is `false` | 0 calls to `/app/version`, online `/rooms/*`, or Reverb/Echo | `node --test mobapp/__tests__/featureFlags.test.cjs mobapp/__tests__/offlineSession.test.cjs` + Android offline test `MT-12` |
| SC-03 | Required Song Library Setup and optional pack-based Direct Import validation | 100% of Host/Join attempts gated when library absent/invalid; 0 duplicate entries on import/download | `node --test mobapp/__tests__/offlineLibrary.test.cjs mobapp/__tests__/offlineSession.test.cjs mobapp/__tests__/portableCatalog.test.cjs` + `MT-01`..`MT-05` |
| SC-04 | Nickname persistence across room exits and app restarts | Saved nickname survives room close, `clearAuth()`, and cold restart | `node --test mobapp/__tests__/offlineSession.test.cjs` + `MT-06`, `MT-14` |
| SC-05 | Static quality gates | 0 TypeScript errors and 0 ESLint errors across all modified files | `npm run typecheck` and `npm run lint` (or direct `eslint`) in `mobapp/` |
| SC-06 | Offline party room authority, deduplication, and session recovery | 0 duplicate members across rejoins; atomic single-host transfer & failover; valid recovery within grace period and purge after expiration | `node --test mobapp/__tests__/standaloneHost.test.cjs mobapp/__tests__/standaloneQueue.test.cjs mobapp/__tests__/localWsClient.test.cjs` + `MT-15`..`MT-20` |

---

## 3. Background and Motivation

- **Current limitation:**
  - In `mobapp/src/components/player/MidiPlayer.tsx:441-447`, `Track` sends `playbackApi.updatePlaybackState(room, 'buffering', 0, item)` on mount; `mobapp/src/services/standaloneHost.ts:254-259` mirrors `'buffering'` into `usePlaybackStore.state`, causing `StandaloneMidiSound` (`MidiPlayer.tsx:743,789-793`) to call `pauseNativeMidi()` instead of `playNativeMidi()` after native load finishes.
  - `mobapp/src/store/useOfflineStore.ts:34-43` defaults `mode` to `null` (Online); `SplashScreen.tsx:31,41`, `HomeScreen.tsx:66-85,421-428`, `CreateRoomScreen.tsx:69-107`, and `JoinRoomScreen.tsx:53-75` execute online API requests and render online controls.
  - `OfflineLibrarySetupScreen.tsx:24-268` is only triggered from `CreateRoomScreen.tsx:161-168` after pressing Create, lacks completed/remaining song metrics, and omits the Direct Song Import UI even though `useOfflineLibraryStore.ts:218-343`, `portableCatalog.cjs`, and `MidiFolderBrowser.tsx` already exist.
  - `HomeScreen.tsx:59-63` opens `NicknameModal` on app launch before library setup, and `useAuthStore.ts:45-51` (`clearAuth`) wipes `nickname: ''`.
- **Business or technical reason:** Offline standalone karaoke is the immediate release priority for field/party reliability without internet dependency.
- **Why this solution is needed:** Reusing and fixing the existing standalone host, library store, portable catalog, and modal components resolves the root defects with minimal surface area while keeping Online Mode dormant and cleanly re-enableable.

---

## 4. Scope

### Included

- Automatic playback lifecycle fixes in `MidiPlayer.tsx`, `standaloneHost.ts`, `HostPlayerScreen.tsx`, and `standaloneQueue.cjs`.
- Centralized `mobapp/src/config/featureFlags.ts` **(new)** with `ONLINE_MODE_ENABLED` (default `false`) governing `useOfflineStore.ts`, `SplashScreen.tsx`, `HomeScreen.tsx`, `CreateRoomScreen.tsx`, `JoinRoomScreen.tsx`, `versionChecker.ts`, and `useEchoRoom.ts`.
- Required Song Library Setup entry gate from `HomeScreen.tsx` for both **Host a Party Room** and **Join as Singer**, with library file validation on hydration.
- Redesigned `OfflineLibrarySetupScreen.tsx`, `useOfflineLibraryStore.ts`, `wifiPacks.ts`, and `offlineLibrary.cjs` with total/completed/remaining song counts, pause/resume/retry, duplicate prevention, and a collapsible optional Direct Song Import UI for extracted QueueMic song library packages (`manifest.json` + `.pack` files, using `importLocalPackFolder()` and `MidiFolderBrowser.tsx`).
- Post-library Nickname Setup entry flow on `HomeScreen.tsx` and nickname preservation in `useAuthStore.ts`.
- Room teardown/recreation cleanup and restart persistence verification, plus automated Node tests and Android build manual verification.
- **(v1.1)** Offline Party Room Management & Session Recovery across `standaloneHost.ts`, `standaloneQueue.cjs`, `standaloneRouter.cjs`, `standaloneProtocol.cjs`, `localWsClient.ts`, `useEchoRoom.ts`, `offlinePersistence.ts`, `LocalHttpWsServer.kt`, `GuestRoomScreen.tsx`, `HomeScreen.tsx`, `JoinRoomScreen.tsx`, `SettingsScreen.tsx`, `MemberListSheet.tsx`, `TransferHostModal.tsx`, `playbackApi.ts`, `roomApi.ts`, and `navigationRef.ts`: synchronized guest Next, immediate host display and live connection status in Party Members, persistent `deviceUuid` member deduplication, two-phase standalone Host Transfer, automatic Host Failover on host shutdown/crash with split-brain prevention, and Host/Guest session recovery with a configurable 5-minute expiration grace period.
- **(v1.1)** Initial beta release versioning (`1.0.0`, Android `versionCode: 1`, iOS `buildNumber: "1"`) in `mobapp/app.json`, `mobapp/package.json`, and `mobapp/CHANGELOG.md`.

### Not Included

- Removing or deleting existing Online Mode implementation (`client.ts`, `echo.ts`, `HostVideoPlayer.tsx`, online backend endpoints) — explicitly preserved for future re-enablement.
- New backend API endpoints or database migrations in `backend/` — existing `POST /api/v1/offline-library/cloud` (`backend/routes/api.php:26`) already serves the cloud pack manifest.
- Migrating `mobapp` local catalog storage from JSON + `AsyncStorage` to SQLite — no SQLite package is installed (`mobapp/package.json`); existing JSON catalog + `AsyncStorage` persistence is hardened instead (see `D-04`).
- `web/` application changes — out of scope for mobile offline karaoke.
- **(v1.1)** Loose individual `.mid`/`.midi`/`.kar` folder import from the `OfflineLibrarySetupScreen` UI — superseded by standardized `manifest.json` + `.pack` package import (`D-06`), while `portableCatalog.cjs` and `offlineLibrary.cjs` helpers remain tested and reusable.

---

## 5. User Flow

### Flow 1 — First-Time App Launch & Entry to Host Party Room or Join as a Singer (Host / Singer)

**Entry point:** App launch (`SplashScreen` → `HomeScreen`)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Opens QueueMic app | `SplashScreen` waits for store hydration, skips `checkAppVersion()` and online room checks when `ONLINE_MODE_ENABLED` is `false`, ensures `useOfflineStore.mode` is `'standalone'`, hydrates `useOfflineLibraryStore`, and replaces route with `Home`. | `HomeScreen` renders in Offline Standalone Mode with Online toggle hidden and no automatic `NicknameModal` popup. |
| 2 | Taps **Host a Party Room** or **Join as Singer** | `HomeScreen` validates local offline library readiness via `useOfflineLibraryStore.validateLibrary()`. | If library is missing or invalid, navigates to `OfflineLibrarySetup` with `nextAction: 'CreateRoom' | 'JoinRoom'`. If library is valid, proceeds directly to Step 4. |
| 3 | Completes Song Library Setup (Cloud Download or Direct Import) and taps Continue (or auto-continues) | `OfflineLibrarySetupScreen` validates downloaded/imported files, persists catalog + metadata, marks library ready, and returns to the pending action. | User exits setup with verified song count; cannot proceed while `indexedCount === 0` or validation failed. |
| 4 | App checks saved nickname in `useAuthStore` | If `nickname.trim().length < 2`, opens `NicknameModal` (`isRequired: true`). If valid nickname exists, skips modal. | User enters a 2–30 character nickname (or skips if already saved). |
| 5 | Submits valid nickname (if prompted) | `useAuthStore.setNickname()` persists nickname + avatar color to `AsyncStorage`; `HomeScreen` navigates to the pending action (`CreateRoom` or `JoinRoom`). | User lands directly on `CreateRoom` (standalone host) or `JoinRoom` (6-slot Room Code card + QR Scanner + Rejoin card when a saved session exists) without re-clicking. |

**Failure paths:**

- Step 3, when internet is unavailable during Cloud Download: `downloadPacks()` pauses with status `"Paused (no internet). Will resume when online."` and keeps completed `.pack` files on disk → user can retry/resume when online or switch to Direct Song Import.
- Step 3, when free storage is insufficient: `wifiPacks.ts` throws `"Not enough free space. Completed packs are saved."` → setup displays error banner and blocks proceeding.
- Step 3, when Direct Import folder lacks a valid `manifest.json` (`queuemic-packs-v1`) or contains 0 valid `.pack` files: import reports validation error with invalid/missing counts → existing valid library (if any) stays untouched and user stays on setup screen.
- Step 4, when nickname is empty, `< 2` chars, or `> 30` chars: `NicknameModal` displays inline error and blocks submission.

### Flow 2 — Standalone Automatic Song Playback Lifecycle (Host)

**Entry point:** `HostPlayerScreen` (active standalone room)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Room starts with empty queue | `standaloneQueue` has `currentPlaying = null`, `playback.state = 'idle'`; host `usePlaybackStore.state` is `'stopped'` (matching `PlaybackState` union type) and guest displays standby. | `MidiPlayer` renders `"STAGE IS READY"` standby screen; no audio plays. |
| 2 | Host or Guest adds the first song | `standaloneQueue.addQueueItem()` promotes the song to `currentPlaying`, sets `playback.state = 'playing'`, emits `song.started` and `queue.updated`. `MidiPlayer` loads native MIDI without overwriting `usePlaybackStore.state` to `'buffering'`, then calls `playNativeMidi()`. | Song starts playing automatically with synced lyrics and playing UI state. |
| 3 | Host or Guest adds another song while playing | `standaloneQueue.addQueueItem()` appends to `pendingQueue` without mutating `currentPlaying` or `playback`, emits `queue.updated`. | Active song continues uninterrupted; new song appears in queue. |
| 4 | Host taps **Next** (`handleSkip`) OR current song finishes (`onNativeMidiEnded` → `handleSongEnd`) | `advanceStandalone('skipSong' | 'nextSong')` calls `standaloneQueue.advanceNext()`, promoting the next queued song with `playback.state = 'playing'`. Previous native MIDI stops cleanly before next loads and calls `playNativeMidi()`. | Next song begins playing automatically with zero extra user taps; queue and player UI stay synchronized. |
| 5 | Last song finishes or is skipped with empty queue | `standaloneQueue.promoteNext()` sets `currentPlaying = null`, `playback.state = 'idle'`, emits `song.started` (`item: null`) and `queue.updated` (`[]`). | Native MIDI stops; `MidiPlayer` returns to `"STAGE IS READY"` idle state waiting for the next song. |

**Failure paths:**

- Step 2 or 4, when native MIDI load fails for a corrupted/missing track: `MidiPlayer` shows `"Local media unavailable."` with **Retry** and **Skip** controls and updates playback state to `'paused'`.
- Step 4, when user taps **Next** rapidly twice: `advancing.current` ref guard and `standaloneQueue.staleItem(itemId)` (`409 STALE_ITEM`) ignore duplicate advance requests so no song is skipped twice.

### Flow 3 — End Room and Recreate Room (Host)

**Entry point:** `HostPlayerScreen` back button / `SettingsScreen` End Party

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Confirms **End Party** | `standaloneHost.stopHostedRoom()` broadcasts `room.closed`, closes all local WS clients, stops local HTTP/WS server, stops native MIDI engine (`stopNativeMidi()`), resets `useQueueStore`, `usePlaybackStore`, and `useRoomStore`, preserves `useAuthStore.nickname` and `useOfflineStore.mode = 'standalone'`. | Navigates to `HomeScreen` with clean state and saved nickname intact. |
| 2 | Taps **Host a Party Room** and creates a new room | `standaloneHost.startHostedRoom()` allocates fresh room code, PIN, host token, and local server; mounts `HostPlayerScreen`. | New room starts immediately with empty queue, zero stale session data, and no playback delay on the first added song. |

**Failure paths:**

- Step 1, when `stopLocalHostServer()` rejects: `teardown()` `finally` block still clears local room/queue/playback state and restores `mode: 'standalone'`.

### Flow 4 — Standalone Host Transfer & Automatic Host Failover (v1.1 — Host & Guests)

**Entry point:** `HostPlayerScreen` / `SettingsScreen` (`MemberListSheet` → `TransferHostModal`), or unexpected Host app termination/shutdown

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Host opens Party Members, selects a connected guest, and confirms **Yes, Transfer** | Host calls `POST /rooms/{code}/transfer-host`, emitting `host.transfer_offer` (with full authoritative `exportState()`) to target guest over WS. | Target guest runs `prepareAdoptHostedRoom()`, starts its local HTTP/WS server on LAN IP, and replies `POST /transfer-host/accept`. |
| 2 | Target guest accepts transfer | Old host resolves verified guest LAN IP (`remoteIp` fallback when advertised IP is loopback/P2P), detaches old server listeners, broadcasts `host.migrated`, stops old local server, calls `markStandaloneHostTransferredAway()`, demotes to `'guest'`, and connects to new host. | Target guest becomes the sole Host (`HostPlayerScreen`) preserving current song, playback position, queue, settings, and members; old host transitions smoothly to `GuestRoomScreen` and all other guests migrate automatically without stalling in `"Reconnecting…"`. |
| 3 | *(Failover path)* Active Host crashes or shuts down unexpectedly | Guests detect dead host via `LocalWsClient` pong timeout (`3s` ping / `2s` pong) or socket close, probe old host health (`600ms`), and the highest-priority connected backup guest promotes via `promoteFromBackup()` (`1.2s` / `3.0s` staggered failover). | Next eligible guest becomes Host seamlessly with preserved queue/playback; remaining guests switch to the new Host; if the old Host later reopens, `probeExistingFailoverHost()` detects takeover and rejoins as a regular Guest (zero split-brain). |

**Failure paths:**

- Step 1, when target guest is disconnected: `MemberListSheet` disables **Make Host** (`"Offline"`) and `standaloneQueue.transferHost()` returns `409 TARGET_DISCONNECTED`.
- Step 1, when target guest rejects or times out (`8s`): old host cancels pending transfer, restores original authority without corrupting room state, and displays an error alert.

### Flow 5 — Offline Host & Guest Session Recovery (v1.1 — Host / Guest)

**Entry point:** App reopen (`HomeScreen` or `JoinRoomScreen`) within the configured grace period (default 5 minutes)

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Host or Guest exits/force-closes app and reopens within 5 minutes | `HomeScreen` (and `JoinRoomScreen` for Guest) calls `loadStandaloneSession()` on focus. | Displays **Resume Party Room** (Host) or **Rejoin Party Room** (Guest) banner showing room name, code, and role. |
| 2 | Host taps **Resume Party Room** | Checks `probeExistingFailoverHost()` first (if taken over, rejoins as Guest); otherwise restores `SavedStandaloneHostSession` via `standaloneHost.resumeHostedRoom()` with preserved room code, PIN, queue, playback, settings, and members. | Host lands on `HostPlayerScreen` and existing guests can reconnect automatically. |
| 3 | Guest taps **Rejoin Party Room** (or taps Leave and later rejoins) | Restores standalone session from `SavedStandaloneGuestSession`, fetches `/snapshot` (or transparently rejoins with saved PIN + `deviceUuid` on `401` token rotation, or probes `failoverCandidates` if host migrated while away). | Guest lands directly on `GuestRoomScreen` with zero QR rescan and zero duplicate member entry. |

**Failure paths:**

- Step 1, when `now > expiresAtMs`: `loadStandaloneSession()` clears expired storage and displays `"Your previous ... expired after 5 minutes of inactivity."`
- Step 3, when Host explicitly ended the room (`404`/`410`/`ROOM_CLOSED`): saved guest session is cleared and `"This party room has ended or is no longer available."` is displayed.

---

## 6. Functional Requirements

### FR-01 — Automatic Song Playback Lifecycle

- **Requirement ID:** FR-01
- **Description:** Standalone host playback must automatically start and advance songs across first-song selection, Next button press, natural song completion, and empty-queue idle return while keeping playback state, queue state, and player UI synchronized.
- **Expected Behavior:**
  - When `currentPlaying` is `null` and `playback.state` is `'idle'`, adding a song via `standaloneQueue.addQueueItem()` promotes it to `currentPlaying` (`status: 'playing'`) and sets `playback.state = 'playing'`.
  - When `currentPlaying` is active, adding a song appends to `pendingQueue` only and does not interrupt, pause, or restart `currentPlaying`.
  - When the host clicks **Next** (`skipSong`) or the current song finishes (`nextSong` via `onNativeMidiEnded`), `standaloneQueue.advanceNext()` promotes the next pending song with `playback.state = 'playing'`.
  - During track preparation in `MidiPlayer.tsx` (`Track`), reporting `'buffering'` to guests/server MUST NOT overwrite the host's local `usePlaybackStore.state` from `'playing'` to `'buffering'` (or `StandaloneMidiSound` MUST treat `'playing'` intent as authoritative so `playNativeMidi()` executes immediately when `loadNativeMidi()` resolves).
  - When `pendingQueue` is empty on skip or completion, `currentPlaying` becomes `null`, `playback.state` becomes `'idle'`, `stopNativeMidi()` runs, and `MidiPlayer` renders `"STAGE IS READY"`.
  - Rapid double-taps on **Next** or concurrent end+skip events are deduplicated by `advancing` guard and `staleItem(itemId)`.
- **Verified by:** AC-01, AC-02, AC-03, AC-04, AC-05, AC-06

### FR-02 — Centralized Online Mode Feature Toggle

- **Requirement ID:** FR-02
- **Description:** Introduce a single centralized feature flag module `mobapp/src/config/featureFlags.ts` **(new)** controlling Online Mode, defaulting to disabled (`false`), while preserving existing online code for future re-enablement.
- **Expected Behavior:**
  - `ONLINE_MODE_ENABLED` evaluates to `true` only when `process.env.EXPO_PUBLIC_ONLINE_MODE_ENABLED === 'true'`; otherwise `false`.
  - When `ONLINE_MODE_ENABLED` is `false`:
    - `useOfflineStore` initializes and resets to `mode: 'standalone'` instead of `mode: null`.
    - `HomeScreen` hides the Online/Offline mode switch (`HomeScreen.tsx:421-428`) and skips online `roomApi.getRoomDetails()` checks.
    - `SplashScreen` skips `checkAppVersion()` and online `roomApi.getRoomDetails()` session restoration.
    - `versionChecker.ts` (`checkAppVersion`) returns `null` immediately without calling `/app/version` or Expo OTA `Updates.checkForUpdateAsync()`.
    - `useEchoRoom.ts` returns early without calling `getEcho()` when `mode !== 'standalone'`.
    - `CreateRoomScreen` hides the PC-LAN / Online host selector and defaults to `offlineHostType = 'standalone'`; skips online `roomApi.getRoomDetails()`.
    - `JoinRoomScreen` skips online `roomApi.getRoomDetails(lastRoom.code)` and hides the online-only `lastRoom` rejoin banner when `ONLINE_MODE_ENABLED` is `false`, while retaining the 6-slot **Enter Room Code** card above the QR scanner (allowing camera-less entry for a saved standalone session or guiding users without an origin to scan the Host QR) alongside the offline **Rejoin Party Room** card and local QR/Wi-Fi join **(v1.1)**.
    - Local Wi-Fi/hotspot hosting, guest joining, offline song search, queue management, and MIDI playback operate with zero internet access.
    - Cloud Song Library Download (`POST /api/v1/offline-library/cloud` + R2 `.pack` downloads) remains functional when the user explicitly triggers download in `OfflineLibrarySetupScreen`.
  - Setting `EXPO_PUBLIC_ONLINE_MODE_ENABLED=true` restores Online Mode UI and connections without code changes.
- **Verified by:** AC-07, AC-08, AC-09, AC-10

### FR-03 — Required Offline Song Library Setup Gate

- **Requirement ID:** FR-03
- **Description:** Before proceeding to **Host a Party Room** or **Join as Singer**, verify that a valid offline song library is available locally; gate entry behind `OfflineLibrarySetupScreen` until prepared, and skip setup entirely when already valid.
- **Expected Behavior:**
  - `useOfflineLibraryStore.validateLibrary()` checks that `indexedCount > 0`, the active catalog JSON file exists and is non-empty, and (for cloud/wifi pack libraries) referenced `.pack` files exist on disk with matching sizes, or (for local folder imports) a spot-check of sample track URIs exists.
  - `shouldPromptOfflineLibrarySetup()` returns `true` whenever `ONLINE_MODE_ENABLED` is `false` (or in offline standalone mode) and the library is not valid (`indexedCount <= 0` or `libraryValid === false`), for both `'host'` (`CreateRoom`) and `'guest'` (`JoinRoom`) entry actions.
  - Tapping **Host a Party Room** or **Join as Singer** on `HomeScreen` when the library is missing/invalid navigates to `OfflineLibrarySetup` with `{ nextAction: 'CreateRoom' | 'JoinRoom' }`.
  - `OfflineLibrarySetupScreen` disables/hides the Continue action until `indexedCount > 0 && libraryValid === true && !busy`.
  - When the library is already valid on disk, tapping **Host a Party Room** or **Join as Singer** skips `OfflineLibrarySetup` completely.
- **Verified by:** AC-11, AC-12, AC-13

### FR-04 — Redesigned Song Library Download, Progress, Retry, and Resume

- **Requirement ID:** FR-04
- **Description:** Enhance Cloud Song Library Download in `OfflineLibrarySetupScreen`, `useOfflineLibraryStore`, and `wifiPacks.ts` with detailed song-level progress, pause/resume, retry of failed packs, validation, and duplicate prevention.
- **Expected Behavior:**
  - Progress state exposes `totalSongs`, `completedSongs`, `remainingSongs`, `downloadProgress` (0..1), and `wifiStatus` text.
  - `wifiPacks.ts` skips already-downloaded `.pack` files whose `file.exists && file.size === pack.size && file.md5 === pack.id` (zero duplicate downloads, counts their songs immediately toward `completedSongs`).
  - Every newly downloaded `.pack` file is written to `.part`, verified for exact `size` and `md5 === pack.id`, and atomically moved to `<id>.pack` before its songs count as completed.
  - Interrupted downloads (manual pause, network loss, or app restart) resume from the first missing/invalid pack without re-downloading verified packs.
  - Failed downloads display a clear error reason and a **Retry Download** / **Resume Download** button.
  - Insufficient storage fails before downloading with `"Not enough free space. Completed packs are saved."`.
- **Verified by:** AC-14, AC-15, AC-16, AC-17

### FR-05 — Optional Direct Song Import and Validation (Updated in v1.1)

- **Requirement ID:** FR-05
- **Description:** Provide a collapsible optional Direct Song Import workflow inside `OfflineLibrarySetupScreen` so users who already have a QueueMic offline song library package (`manifest.json` + `.pack` archives) on their device can import it directly without downloading.
- **Expected Behavior:**
  - `OfflineLibrarySetupScreen` renders a clean clickable `"Direct Song Import (Optional)"` toggle row (collapsed by default; auto-expanded while importing or when `importSummary` is present) that reveals folder selection (`selectMidiFolder()`), subfolder browsing (`MidiFolderBrowser`), and **Import Song Library** (`importPackLibrary()`), without exposing hardcoded internal folder names in user-facing copy.
  - `importLocalPackFolder()` locates `manifest.json` (`format: "queuemic-packs-v1"`) in the selected directory or standard extracted subfolder layouts, validates the manifest and every `.pack` file's exact `size` and `md5 === pack.id`, copies valid missing packs atomically via `.part` into `Paths.document/queuemic-wifi/`, skips already-saved verified packs without duplication, and indexes the catalog into the atomic double-buffered `wifi-a.json` / `wifi-b.json` store.
  - Displays import progress (`importPercent`, `importStatus`) and a structured validation summary (`importSummary`): `importedCount` (indexed songs), `duplicateCount` (already-saved verified packs skipped), `invalidCount` (corrupted/unreadable packs), and `missingCount` (packs listed in `manifest.json` absent from disk).
  - Rejects folders without a valid `queuemic-packs-v1` manifest or with 0 valid `.pack` files without overwriting an existing valid library.
  - When `missingCount > 0`, marks `libraryValid = false` and displays a **Download Missing Files** action that triggers `downloadPacks()` to fetch only the missing required cloud packs without duplicating already valid packs.
  - Core path validation (`portableCatalog.cjs`) and filename/deduplication helpers (`offlineLibrary.cjs`) remain preserved and tested for catalog integrity.
- **Verified by:** AC-18, AC-19, AC-20, AC-21

### FR-06 — Nickname Setup and Room Entry Flow

- **Requirement ID:** FR-06
- **Description:** Run Nickname Setup after offline song library readiness is confirmed, persist the nickname locally, skip it when already set, and continue directly into the originally selected Host or Join action.
- **Expected Behavior:**
  - `HomeScreen` does NOT automatically open `NicknameModal` on initial mount.
  - When the user taps **Host a Party Room** (`CreateRoom`) or **Join as Singer** (`JoinRoom`):
    1. First verify song library readiness (`FR-03`). If not ready, navigate to `OfflineLibrarySetup` with `nextAction`.
    2. Once the library is ready (either immediately or upon returning from `OfflineLibrarySetup`), check `useAuthStore.getState().nickname.trim()`.
    3. If empty or `< 2` characters, open `NicknameModal` (`isRequired: true`) and store `pendingAction`.
    4. On valid nickname save (2–30 characters), persist to `AsyncStorage` via `useAuthStore.setNickname()` and navigate directly to `pendingAction` (`CreateRoom` or `JoinRoom`).
    5. If a valid nickname already exists, skip `NicknameModal` and navigate immediately to `CreateRoom` or `JoinRoom`.
  - `useAuthStore.clearAuth()` clears `token: null`, `memberId: null`, `role: 'guest'` while preserving `nickname`, `avatarColor`, and `deviceUuid`.
- **Verified by:** AC-22, AC-23, AC-24

### FR-07 — Room Teardown, Recreation, and Restart Persistence

- **Requirement ID:** FR-07
- **Description:** Ensure ending and recreating rooms clears all transient session/player state with zero stale data or playback delay, and that downloaded/imported songs and nickname survive application restarts.
- **Expected Behavior:**
  - `standaloneHost.stopHostedRoom()` calls `stopNativeMidi()`, closes local WS/HTTP servers, resets `useQueueStore`, `usePlaybackStore` (to `state: 'stopped'`, `currentTimeSeconds: 0`, `seekTarget: null`), and `useRoomStore`, while keeping `useOfflineStore.mode = 'standalone'` and `standaloneHost.catalog` intact.
  - Recreating a room immediately after ending one produces a fresh room code, PIN, and host token with zero leftover queue items, lyrics, or pending native MIDI loads.
  - Cold-restarting the app hydrates `useOfflineLibraryStore` (catalog + metadata) and `useAuthStore` (nickname + avatarColor) from disk so previously downloaded/imported songs and nickname are immediately available offline.
- **Verified by:** AC-25, AC-26

### FR-08 — Guest Next Button & Synchronized Playback Controls (v1.1)

- **Requirement ID:** FR-08
- **Description:** Ensure the **Next** button on `GuestRoomScreen` works reliably in Offline Standalone Mode, respects room playback permissions, prevents duplicate skip requests, and automatically starts playback of the next song across all connected devices.
- **Expected Behavior:**
  - `GuestRoomScreen.handleSkip()` checks `canControlPlayback` (`allow_guest_playback_control`), guards rapid taps via `advancingRef`, passes `currentPlaying.id` to `playbackApi.skipSong(roomCode, itemId)`, and invokes `POST /rooms/{code}/playback/skip`.
  - `standaloneQueue.advanceNext()` enforces `requireHostOrSetting(token, 'allow_guest_playback_control')` (returning `403 HOST_ONLY` when disabled) and `staleItem(itemId)` (`409 STALE_ITEM` on duplicate skip).
  - When permitted, promotes the next queued song with `playback.state = 'playing'` (or `'idle'` if queue is empty), broadcasts `song.started` and `queue.updated`, and auto-plays on the Host without additional interaction.
- **Verified by:** AC-28

### FR-09 — Party Members Display & Live Connection Tracking (v1.1)

- **Requirement ID:** FR-09
- **Description:** Display the Host immediately in Party Members upon room creation and keep member lists, badges, counts, and connection statuses synchronized across all devices in real time.
- **Expected Behavior:**
  - Creating a standalone room registers the Host member immediately in `standaloneQueue` and syncs `useRoomStore.members` so Party Members shows the Host even with 0 guests.
  - `standaloneHost` tracks WebSocket connect/disconnect events (`onLocalWsConnected`, `onLocalWsDisconnected`), `POST /rooms/{code}/heartbeat`, and `POST /rooms/{code}/leave`, broadcasting `member.joined`, `member.updated`, and `member.left`.
  - `MemberListSheet` renders Host badge (`👑 Current Host`), nickname, connected/total member count, `"Reconnecting"` status for disconnected members, and disables **Make Host** (`"Offline"`) for disconnected guests.
- **Verified by:** AC-29

### FR-10 — Persistent Member Identity & Duplicate Prevention (v1.1)

- **Requirement ID:** FR-10
- **Description:** Prevent duplicate Party Members entries when guests disconnect and rejoin via QR code, room code, or saved session.
- **Expected Behavior:**
  - `JoinRoomScreen` and `HomeScreen` send persistent `useAuthStore.deviceUuid` on every `POST /rooms/{code}/join`.
  - `standaloneQueue.joinRoom()` looks up `memberIdByDeviceUuid`: if found, restores and updates the existing member record (nickname, avatarColor, `isConnected: true`, new token), returns `replacedToken` so `standaloneHost` closes any stale WebSocket socket for that member, and never creates a duplicate entry or inflates member count.
- **Verified by:** AC-30

### FR-11 — Standalone Host Authority Transfer & Automatic Host Failover (v1.1)

- **Requirement ID:** FR-11
- **Description:** Transfer full local HTTP/WS room hosting authority to an eligible connected guest on manual Host Transfer or automatically fail over to a connected guest when the Host crashes/shuts down.
- **Expected Behavior:**
  - **Manual Transfer:** Host invokes `POST /rooms/{code}/transfer-host` → `standaloneHost` sends `host.transfer_offer` (carrying authoritative `exportState()`) to target guest → target adopts via `prepareAdoptHostedRoom()` and calls `POST /transfer-host/accept` → old host prefers verified LAN `remoteIp` over loopback/P2P addresses, calls `detachServerListeners()`, broadcasts `host.migrated`, stops old local server, calls `markStandaloneHostTransferredAway()`, demotes itself to `'guest'`, and connects to the new host. `SettingsScreen` sets `isLeavingRef.current = true` to bypass exit delay. Failed or timed-out transfers roll back cleanly with zero corruption.
  - **Automatic Failover:** Host broadcasts `host.backup_sync` to top connected failover candidates and exposes `failover_candidates` in snapshots. `LocalWsClient` supports opt-in `pongTimeoutMs` (`3_000 ms` ping / `2_000 ms` pong in standalone guest mode) to detect silent host death rapidly; backup guests probe old host health (`600 ms`) and promote via `promoteFromBackup()` (`1_200 ms` / `3_000 ms` staggered). Returning old hosts call `probeExistingFailoverHost()` before resuming to avoid split-brain.
  - **Session/UI Continuity:** `useEchoRoom` standalone `isHost` branch guards cleanup by session `generation` so outgoing host unmounts never open a competing guest WS or clear the new connection's `isConnected` state. Native Android `LocalHttpWsServer.discoverLocalIpv4()` ranks Hotspot (`110`) > Wi-Fi (`100`) and excludes `p2p`/`dummy`/`tun`/`rmnet`/`ccmni`.
- **Verified by:** AC-31, AC-32

### FR-12 — Offline Host & Guest Session Recovery with Configurable Expiration (v1.1)

- **Requirement ID:** FR-12
- **Description:** Persist active offline Host and Guest sessions locally with a configurable expiration grace period (default 5 minutes) so users can recover their room after backgrounding, disconnection, or app restart.
- **Expected Behavior:**
  - `offlinePersistence.ts` saves `SavedStandaloneHostSession` (with full `StandaloneRoomExportState`) and `SavedStandaloneGuestSession` (with `failoverCandidates`), expiring after `getOfflineSessionGracePeriodMs()` (default `300_000 ms`, configurable via `EXPO_PUBLIC_OFFLINE_SESSION_GRACE_MS` or `setOfflineSessionGracePeriodMs()`).
  - Within the grace period, `HomeScreen` displays **Resume Party Room** (Host) or **Rejoin Party Room** (Guest), and `JoinRoomScreen` displays **Rejoin Party Room** (Guest).
  - Guest `handleLeave()` preserves `SavedStandaloneGuestSession` and awaits `leaveRoom()` (capped at `600 ms`) before `resetSession(null)` so guests can still tap **Rejoin Party Room**; Guest rejoin falls back to `probeGuestFailoverCandidates()` if the host migrated while the guest was away.
  - Explicit Host **End Party** invalidates the room immediately; transferred-away hosts are blocked from reclaiming ownership via `markStandaloneHostTransferredAway()`; expired sessions are purged on load with a clear user notice.
- **Verified by:** AC-33, AC-34

### FR-13 — Initial Beta Release Versioning (v1.1)

- **Requirement ID:** FR-13
- **Description:** Set the initial public offline beta release version of `mobapp` to `1.0.0` (`versionCode: 1`, `buildNumber: "1"`).
- **Expected Behavior:**
  - `mobapp/app.json` sets `expo.version = "1.0.0"`, `expo.android.versionCode = 1`, `expo.ios.buildNumber = "1"`.
  - `mobapp/package.json` sets `version = "1.0.0"` and `mobapp/CHANGELOG.md` records `## [1.0.0] - 2026-12-24`.
- **Verified by:** AC-35

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Validate imported paths against path traversal and enforce private LAN IPv4 / R2 HTTPS host allowlists | 100% rejection of `..`, control chars, non-HTTPS R2 URLs, and non-private LAN hosts (`AC-20`, `AC-27`) |
| NFR-02 | Performance | UI remains responsive during large library indexing/validation and track transitions | Yield to event loop every `<= 16 ms` during indexing; song start/Next transition begins audio load within `<= 500 ms` of action (`AC-01`, `AC-18`) |
| NFR-03 | Scalability | Support full offline karaoke catalog without OOM or duplicate storage | Up to 150,000 catalog paths / 150 packs (`<= 128 MB` each); 0 duplicate `.pack` or catalog entries (`AC-15`, `AC-19`) |
| NFR-04 | Maintainability | Centralize Online Mode toggle and reuse existing stores/components/utilities | 1 feature flag module (`src/config/featureFlags.ts`); 0 duplicated queue, catalog, or modal implementations (`AC-07`) |
| NFR-05 | Reliability | Guard against double-submit on Next/skip, interrupted downloads, insufficient disk space, and rapid room recreate | 0 duplicate song skips; resume preserves 100% of verified packs; room recreate succeeds with 0 stale state (`AC-06`, `AC-16`, `AC-25`) |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Mobile app (`mobapp/src/`) — config, stores, services, screens, and player components; pure CJS logic helpers under `mobapp/src/utils/` tested by Node `node:test`.
- **Pattern followed:** Zustand stores (`useOfflineStore`, `useOfflineLibraryStore`, `useAuthStore`, `usePlaybackStore`, `useQueueStore`) + CJS pure state/utility modules (`standaloneQueue.cjs`, `offlineLibrary.cjs`, `portableCatalog.cjs`) + Restyle UI components (`GlassCard`, `NeonButton`, `HeaderBar`, `NicknameModal`) — reference: `mobapp/src/services/standaloneHost.ts` and `mobapp/src/store/useOfflineLibraryStore.ts`.

| Component | Status | Path |
| --- | --- | --- |
| Feature Flags | New | `mobapp/src/config/featureFlags.ts` **(new)** |
| Playback & Native MIDI Player | Extended | `mobapp/src/components/player/MidiPlayer.tsx` |
| Standalone Host Service | Extended | `mobapp/src/services/standaloneHost.ts` |
| Standalone Queue State Machine | Extended | `mobapp/src/utils/standaloneQueue.cjs` |
| Host Player Screen | Extended | `mobapp/src/screens/HostPlayerScreen.tsx` |
| Offline Session Store | Extended | `mobapp/src/store/useOfflineStore.ts` |
| Auth Store | Extended | `mobapp/src/store/useAuthStore.ts` |
| Offline Library Store | Extended | `mobapp/src/store/useOfflineLibraryStore.ts` |
| Pack Download Service | Extended | `mobapp/src/services/wifiPacks.ts` |
| Offline Library Helpers | Extended | `mobapp/src/utils/offlineLibrary.cjs` |
| Version Checker & Echo Hook | Extended | `mobapp/src/services/versionChecker.ts`, `mobapp/src/hooks/useEchoRoom.ts` |
| Navigation & Screens | Extended | `mobapp/src/navigation/types.ts`, `navigationRef.ts`, `SplashScreen.tsx`, `HomeScreen.tsx`, `OfflineLibrarySetupScreen.tsx`, `CreateRoomScreen.tsx`, `JoinRoomScreen.tsx`, `GuestRoomScreen.tsx`, `SettingsScreen.tsx` |
| Party Room & Migration Modules (v1.1) | Extended | `mobapp/src/utils/standaloneRouter.cjs`, `mobapp/src/utils/standaloneProtocol.cjs`, `mobapp/src/services/localWsClient.ts`, `mobapp/src/store/offlinePersistence.ts`, `mobapp/src/api/playbackApi.ts`, `mobapp/src/api/roomApi.ts`, `mobapp/src/components/room/MemberListSheet.tsx`, `mobapp/src/components/room/TransferHostModal.tsx`, `mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/LocalHttpWsServer.kt` |
| Existing Modals & Utilities | Reused | `NicknameModal.tsx`, `MidiFolderBrowser.tsx`, `portableCatalog.cjs`, `local-host-server/index.ts`, `usePlaybackStore.ts`, `useQueueStore.ts` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `SplashScreen` | `mobapp/src/screens/SplashScreen.tsx` | Extended | Hydrate auth/room/offline-library stores; skip online version check and online room check when `ONLINE_MODE_ENABLED` is `false`. |
| `HomeScreen` | `mobapp/src/screens/HomeScreen.tsx` | Extended | Hide Online toggle when disabled; remove mount-time `NicknameModal` popup; gate Host/Join through library validation → `OfflineLibrarySetup` → `NicknameModal` → target screen; show **Resume/Rejoin Party Room** and expired-session notices **(v1.1)**. |
| `OfflineLibrarySetupScreen` | `mobapp/src/screens/OfflineLibrarySetupScreen.tsx` | Extended | Show library status, Cloud Download with total/completed/remaining song counts + pause/resume/retry, collapsible optional Direct Song Import (`importPackLibrary()` + `MidiFolderBrowser` + validation summary + download missing) **(v1.1)**, and gated Continue button routing to `nextAction`. |
| `CreateRoomScreen` | `mobapp/src/screens/CreateRoomScreen.tsx` | Extended | Default to `standalone` when `ONLINE_MODE_ENABLED` is `false`; hide online/PC-LAN options; skip online `roomApi.getRoomDetails()`. |
| `JoinRoomScreen` | `mobapp/src/screens/JoinRoomScreen.tsx` | Extended | Skip online `roomApi.getRoomDetails(lastRoom.code)` and hide online `lastRoom` card when `ONLINE_MODE_ENABLED` is `false`; retain 6-slot Room Code card, offline **Rejoin Party Room** card (with `failoverCandidates` fallback), and local QR/Wi-Fi join **(v1.1)**. |
| `GuestRoomScreen` | `mobapp/src/screens/GuestRoomScreen.tsx` | Extended | **(v1.1)** Pass `currentPlaying.id` with `advancingRef` guard on Guest Next; preserve saved standalone session and await `leaveRoom()` (600ms cap) on Leave; close modals cleanly on Android PiP. |
| `SettingsScreen` | `mobapp/src/screens/SettingsScreen.tsx` | Extended | **(v1.1)** Apply pending outgoing host migration, bypass 260ms exit delay (`isLeavingRef.current = true`), and fix `slide` `Animated.Value` state to pass ESLint `react-hooks/refs`. |
| `MemberListSheet` & `TransferHostModal` | `mobapp/src/components/room/MemberListSheet.tsx`, `TransferHostModal.tsx` | Extended | **(v1.1)** Display connected/total counts, `"Reconnecting"` badge, disable transfer for offline guests, and show transferring loading state. |
| `HostPlayerScreen` | `mobapp/src/screens/HostPlayerScreen.tsx` | Extended | Synchronize skip/end/idle transitions without conflicting playback state resets. |
| `MidiPlayer` | `mobapp/src/components/player/MidiPlayer.tsx` | Extended | Prevent `'buffering'` update from pausing standalone host auto-play; ensure clean `stopNativeMidi()` on unmount/idle. |
| `NicknameModal` | `mobapp/src/components/common/NicknameModal.tsx` | Reused | Required 2–30 char nickname & avatar color entry modal. |
| `MidiFolderBrowser` | `mobapp/src/components/MidiFolderBrowser.tsx` | Reused | SAF subfolder browser for Direct Song Import. |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `ONLINE_MODE_ENABLED` | `mobapp/src/config/featureFlags.ts` **(new)** | `boolean` (default `false`) | Build/env configuration (`EXPO_PUBLIC_ONLINE_MODE_ENABLED === 'true'`) |
| `useOfflineStore.mode` | `mobapp/src/store/useOfflineStore.ts` | `'lan_pc' \| 'standalone' \| null` | Defaults to `'standalone'` when `!ONLINE_MODE_ENABLED`; reset keeps `'standalone'` |
| `useOfflineLibraryStore` | `mobapp/src/store/useOfflineLibraryStore.ts` | Adds `libraryValid: boolean`, `totalSongs: number`, `completedSongs: number`, `remainingSongs: number`, `importSummary: { importedCount: number; duplicateCount: number; invalidCount: number; missingCount: number } \| null` | Updated on `hydrateLibrary()`, `validateLibrary()`, `downloadPacks()`, and `generateLibrary()` |
| `useAuthStore.nickname` | `mobapp/src/store/useAuthStore.ts` | `string` (persisted in `AsyncStorage`) | Updated only by `setNickname()` / `setAuth()`; preserved on `clearAuth()` |
| `RootStackParamList.OfflineLibrarySetup` | `mobapp/src/navigation/types.ts` | `{ returnToCreateRoom?: boolean; nextAction?: 'CreateRoom' \| 'JoinRoom' } \| undefined` | Passed by `HomeScreen` / `CreateRoomScreen` |
| `queuemic_standalone_session_v1` **(v1.1)** | `mobapp/src/store/offlinePersistence.ts` | `SavedStandaloneHostSession \| SavedStandaloneGuestSession` (`expiresAtMs`, `failoverCandidates`, `snapshot`) | Updated on room create/join/heartbeat/backup sync/leave; cleared on End Party, transfer-away, or expiration |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| User taps Download All Songs / Resume / Download Missing | `POST /api/v1/offline-library/cloud` + HTTPS R2 `.pack` URLs | `isDownloading = true`, progress bar + `completedSongs / totalSongs` + `remainingSongs` | Atomic catalog swap (`wifi-a.json` / `wifi-b.json`), `libraryValid = true`, `indexedCount = songs.length` | Keeps completed packs on disk; shows sanitized error banner + **Retry / Resume Download** button |
| Host/Guest room actions (standalone) | Local in-process `HostDispatch` / `http://<hostIp>:8787/api/v1/*` (`join`, `snapshot`, `members`, `leave`, `heartbeat`, `transfer-host`, `transfer-host/accept`, `transfer-host/reject`, `playback/skip`, `playback/next`, `playback/state`, `queue`, `settings`, `health`) + `ws://<hostIp>:8787/ws` | Action button loading / player preparing pill | Real-time state sync via `standaloneHost` + `LocalWsClient` (`host.transfer_offer`, `host.migrated`, `host.backup_sync`, `member.updated`, `member.left`) | Inline error message; queue rollback via `standaloneHost.restoreQueue()`; transfer rollback on reject/timeout |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| `POST` | `/api/v1/offline-library/cloud` | `—` (unnamed in `backend/routes/api.php:26`) | `CloudLibraryController@__invoke` | Public, throttled `30,1` (Reused, read-only) |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `CloudLibraryController` | `backend/app/Http/Controllers/Api/V1/CloudLibraryController.php` | Reused | Returns signed R2 pack manifest (`queuemic-packs-v1`). No changes required. |

**Request / response contract** — `POST /api/v1/offline-library/cloud` (Reused, unchanged)

```jsonc
// Request Headers
{ "Accept": "application/json", "X-Platform": "android", "X-QueueMic-Install": "<uuid>" }
```

```jsonc
// 200 Success
{ "format": "queuemic-packs-v1", "packs": [{ "id": "<32-hex-md5>", "size": 123456, "url": "https://<account>.r2.cloudflarestorage.com/queuemic-songs/packs/<id>.pack", "files": [["000001 - Song - Artist.mid", 45678]] }] }
```

```jsonc
// 429 Error
{ "message": "Too Many Attempts." }
```

**Processing logic**

1. `mobapp` posts installation UUID and platform to `POST /api/v1/offline-library/cloud`, validates the `queuemic-packs-v1` manifest, skips packs already present with matching size and MD5, downloads missing/invalid packs to `.part`, verifies size + MD5, atomically moves to `<id>.pack`, and indexes the catalog.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `queuemic-offline-catalog.json` / `wifi-a.json` / `wifi-b.json` (local JSON store) | Extended | Persists indexed `StandaloneCatalogSong[]` entries in `Paths.document` |
| `queuemic_offline_library_meta_v1` (`AsyncStorage`) | Extended | Persists library source metadata (`wifiSlot`, `midiFolderUri`, `indexedCount`, `lastIndexedAt`, `soundfontUri`) |
| `queuemic_auth_store` (`AsyncStorage`) | Reused | Persists `nickname`, `avatarColor`, `deviceUuid` across room exits and app restarts |
| `queuemic_standalone_session_v1` (`AsyncStorage`) **(v1.1)** | New | Persists active standalone Host or Guest recovery session (`expiresAtMs`, `snapshot` / `failoverCandidates`) locally with configurable grace period |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `queuemic_offline_library_meta_v1.wifiSlot` | `'a' \| 'b' \| null` | Yes | `null` | — | Reused (atomic double-buffered catalog pointer) |
| `queuemic_offline_library_meta_v1.indexedCount` | `number` | No | `0` | `>= 0` | Reused |
| `queuemic_auth_store.nickname` | `string` | No | `""` | Length 2..30 when set | Reused; preserved on `clearAuth()` |

**Relationships:** `queuemic_offline_library_meta_v1.wifiSlot` selects the active catalog JSON file (`wifi-a.json` / `wifi-b.json` or `queuemic-offline-catalog.json`), whose `local_file_uri` references `qm-pack:<md5>:<offset>:<size>` in `Paths.document/queuemic-wifi/` or a SAF `content://` URI.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| N/A — no relational DB migrations | Local JSON + `AsyncStorage` schema is backward-compatible with existing installs | N/A — no schema change |

**Data backfill / seed:** N/A — local library is populated per device via Cloud Download or Direct Song Import.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| QueueMic Cloud Library API + Cloudflare R2 | Fetch signed `queuemic-packs-v1` manifest and download `.pack` archives | HTTPS `fetch` + `File.createDownloadTask` | `X-QueueMic-Install` UUID header + presigned R2 URL | Manifest `20000 ms`; pack retries `[1500, 3000]` ms | Preserve completed packs on disk; display actionable error + Retry/Resume button; auto-resume on NetInfo reconnect (up to 5 attempts) |

---

## 9. Implementation Plan

Defined in [`plan.md`](plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01, NFR-02 | Active standalone room with empty queue and `playback.state === 'idle'` | Host or Guest adds the first song | `standaloneQueue` promotes the song to `currentPlaying`, sets `playback.state = 'playing'`, `usePlaybackStore.state` remains `'playing'` (not overwritten by `'buffering'`), and `playNativeMidi()` is invoked automatically upon native load. |
| AC-02 | FR-01 | Active standalone room with Song A currently playing | Host or Guest adds Song B | Song A continues playing uninterrupted; Song B is appended to `pendingQueue` at position `1`. |
| AC-03 | FR-01 | Active standalone room with Song A playing (or paused) and Song B queued | Host taps **Next** (`handleSkip`) | `standaloneQueue.advanceNext()` promotes Song B with `playback.state = 'playing'`, Song A stops, and Song B automatically calls `playNativeMidi()` without an additional Play tap. |
| AC-04 | FR-01 | Active standalone room with Song A playing and Song B queued | Native MIDI emits `onNativeMidiEnded` for Song A | `handleSongEnd` promotes Song B with `playback.state = 'playing'`, and Song B automatically starts playing. |
| AC-05 | FR-01 | Active standalone room with Song A playing and empty `pendingQueue` | Song A finishes or Host taps **Next** | `currentPlaying` becomes `null`, `playback.state` becomes `'idle'`, `stopNativeMidi()` runs, and `MidiPlayer` renders `"STAGE IS READY"`. |
| AC-06 | FR-01, NFR-05 | Active standalone room with Song A playing and Song B, C queued | **Next** is tapped twice rapidly (or `onNativeMidiEnded` races with **Next**) | `advancing` guard and `409 STALE_ITEM` prevent double-advance; Song B plays and Song C remains queued at position `1`. |
| AC-07 | FR-02, NFR-04 | `EXPO_PUBLIC_ONLINE_MODE_ENABLED` is unset or `'false'` | App starts (`SplashScreen` → `HomeScreen` → `CreateRoom` / `JoinRoom`) | `ONLINE_MODE_ENABLED === false`, `useOfflineStore.mode === 'standalone'`, Online/Offline toggle is hidden on `HomeScreen`, PC-LAN/Online host selector is hidden on `CreateRoomScreen`, online `lastRoom` card is hidden on `JoinRoomScreen`, and `JoinRoomScreen` retains the 6-slot Room Code card + QR Scanner without triggering online requests **(v1.1)**. |
| AC-08 | FR-02 | `ONLINE_MODE_ENABLED === false` | App starts and navigates across `SplashScreen`, `HomeScreen`, `CreateRoomScreen`, `JoinRoomScreen`, `HostPlayerScreen` | 0 HTTP requests are made to `/app/version` or online `/rooms/*`, and `getEcho()` is never invoked. |
| AC-09 | FR-02 | `ONLINE_MODE_ENABLED === false` and device has no internet (Wi-Fi/hotspot LAN only) | Host creates room, Guest scans QR, searches catalog, queues song, plays song | Room creation, guest join, offline search, queue sync, and MIDI playback all succeed without internet access. |
| AC-10 | FR-02 | `EXPO_PUBLIC_ONLINE_MODE_ENABLED === 'true'` | `isOnlineModeEnabled()` is evaluated | Returns `true`, re-enabling Online Mode UI and online services without code edits. |
| AC-11 | FR-03 | Fresh install (`indexedCount === 0`) or missing/corrupted local pack files (`libraryValid === false`) | User taps **Host a Party Room** or **Join as Singer** on `HomeScreen` | App navigates to `OfflineLibrarySetup` with `nextAction` set to `'CreateRoom'` or `'JoinRoom'`; Continue button is disabled/hidden until a valid library is prepared. |
| AC-12 | FR-03 | Valid offline song library already exists on disk (`indexedCount > 0 && libraryValid === true`) | User taps **Host a Party Room** or **Join as Singer** | App skips `OfflineLibrarySetup` completely and proceeds to nickname check / room entry. |
| AC-13 | FR-03 | User completes Song Library Setup from `HomeScreen` with `nextAction: 'JoinRoom'` | User taps Continue on `OfflineLibrarySetupScreen` | App proceeds directly to the nickname check and then to `JoinRoom` (or `CreateRoom` when `nextAction: 'CreateRoom'`). |
| AC-14 | FR-04 | User starts Cloud Download on `OfflineLibrarySetupScreen` | Download is in progress | UI displays `totalSongs`, `completedSongs`, `remainingSongs`, percentage, and active status text. |
| AC-15 | FR-04, NFR-03 | 50 of 150 `.pack` files already exist on disk with valid size and MD5 | User starts/resumes Cloud Download | `wifiPacks.ts` skips the 50 valid packs (0 duplicate downloads), immediately counts their songs in `completedSongs`, and downloads only the remaining 100 packs. |
| AC-16 | FR-04, NFR-05 | Cloud Download is interrupted by Pause, network drop, or transient pack error | User taps **Resume Download** / **Retry Download** (or network reconnects) | Completed packs remain intact on disk; download resumes from the first incomplete pack and validates each pack's exact size + MD5 before committing. |
| AC-17 | FR-04 | Device free disk space is below required pack + catalog overhead | Cloud Download starts a pack | Download stops with `"Not enough free space. Completed packs are saved."` and preserves already completed packs. |
| AC-18 | FR-05, NFR-02 | User expands `"Direct Song Import (Optional)"` and selects an extracted QueueMic song library folder containing `manifest.json` (`queuemic-packs-v1`) and `.pack` files **(v1.1)** | User taps **Import Song Library** in `OfflineLibrarySetupScreen` | Progress bar and status advance without blocking UI; valid `.pack` files are verified by size + MD5, copied atomically into `queuemic-wifi/`, indexed in the local catalog, and `indexedCount` updates. |
| AC-19 | FR-05, NFR-03 | Selected pack folder includes packs already verified on disk and/or corrupted `.pack` files **(v1.1)** | Pack import runs | Already-saved verified packs are skipped without duplication, corrupted `.pack` files are rejected without corrupting catalog, and `importSummary` displays `importedCount`, `duplicateCount`, `invalidCount`, `missingCount` (and `offlineLibrary.cjs` deduplication helpers remain passing). |
| AC-20 | FR-05, NFR-01 | Selected folder contains invalid/corrupted `catalog.json`, traversal path `../bad.mid`, or 0 valid MIDI files | Import runs | Invalid paths are rejected; validation error is shown; existing valid library (if any) is not overwritten; user cannot proceed until library is valid. |
| AC-21 | FR-05 | Direct Import detects missing files (`missingCount > 0` or partial cloud `.pack` set) | Validation finishes | Screen identifies missing files and provides **Download Missing Files**, which fetches only missing required cloud packs without duplicating valid packs. |
| AC-22 | FR-06 | Fresh install with valid library and empty nickname | User opens app, then taps **Host a Party Room** or **Join as Singer** | `NicknameModal` does NOT open on app launch; it opens only after library readiness is verified, rejects `< 2` or `> 30` char input, saves valid nickname to `AsyncStorage`, and navigates directly to the originally selected action. |
| AC-23 | FR-06 | User already has a saved nickname (`"Alex"`) and valid library | User taps **Host a Party Room** or **Join as Singer** | `NicknameModal` is skipped and user lands directly on `CreateRoom` or `JoinRoom`. |
| AC-24 | FR-06 | User has saved nickname `"Alex"` and exits/dismisses a room (`clearAuth()`) | `clearAuth()` executes | `token` is `null`, `memberId` is `null`, `role` is `'guest'`, and `nickname` remains `"Alex"`. |
| AC-25 | FR-07, NFR-05 | Host ends an active standalone room with a playing song and queued tracks, then immediately creates a new room | Host adds first song in the new room | Previous native MIDI and server are fully torn down; new room has fresh code/PIN, empty queue, and first song auto-plays immediately with no stale lyrics or playback delay. |
| AC-26 | FR-07 | User has downloaded/imported songs and set nickname `"Alex"`, then force-closes and relaunches app offline | App cold-starts without internet | `useOfflineLibraryStore` hydrates with `indexedCount > 0 && libraryValid === true` and `useAuthStore.nickname === "Alex"`; user can host/join and play songs immediately. |
| AC-27 | NFR-01 | Cloud manifest contains a non-R2 URL or HTTP URL, or QR contains a non-private IP | `packUrl()` or `standaloneOrigin()` validates input | Throws validation error and refuses the untrusted URL/origin. |
| AC-28 | FR-08, NFR-05 | Active standalone room with Song A playing and Song B queued | Permitted Guest taps **Next** (or taps twice rapidly); unpermitted Guest attempts **Next** | Permitted Guest advances Song B with `playback.state = 'playing'` and auto-play across Host and Guests (`409 STALE_ITEM` + `advancingRef` block duplicate skip); unpermitted Guest is rejected with `403 HOST_ONLY`. |
| AC-29 | FR-09 | Host creates a standalone room with 0 guests; later a guest joins, disconnects, reconnects, and leaves | Host/Guest inspects Party Members sheet | Host appears immediately with `👑 Current Host` badge and count `1`; guest join/disconnect/reconnect/leave updates list, connected count, and `"Reconnecting"` badge live across all devices; **Make Host** is disabled for offline guests. |
| AC-30 | FR-10 | Guest joins a standalone room, disconnects or leaves, and rejoins via QR, room code, or saved session | `POST /rooms/{code}/join` runs with persistent `deviceUuid` | Existing member record is restored/updated with zero duplicate entries, stale WS socket for `replacedToken` is closed, and member count equals unique participants. |
| AC-31 | FR-11 | Active standalone room with Host and connected Guest(s) while a song is playing | Host transfers ownership to an eligible connected Guest (or transfer times out / is rejected) | Accepted transfer migrates local HTTP/WS server authority using verified LAN `remoteIp`, preserves song/position/queue/settings/members, transitions target to Host and old Host to Guest without stalling in `"Reconnecting…"`, and blocks old Host from reclaiming; failed/timed-out transfer rolls back cleanly. |
| AC-32 | FR-11 | Active standalone room with Host and backup-synced connected Guest(s) | Host app crashes/shuts down unexpectedly, and old Host later reopens app | `LocalWsClient` pong timeout detects dead host rapidly, top backup guest promotes via `promoteFromBackup()` preserving room state, remaining guests migrate, and returning old Host detects takeover via `probeExistingFailoverHost()` and rejoins as Guest (zero split-brain). |
| AC-33 | FR-12 | Host or Guest exits/force-closes app while in an active standalone room and reopens within 5-minute grace period | User taps **Resume Party Room** (Host) or **Rejoin Party Room** (Guest) on `HomeScreen` / `JoinRoomScreen` | Host recovers room code/PIN/queue/playback/members; Guest reconnects without QR rescan (falling back to `failoverCandidates` if host migrated while away); leaving Guest room retains saved session for quick rejoin. |
| AC-34 | FR-12 | Saved standalone session exceeds configured grace period OR Host explicitly taps **End Party** | User reopens app or attempts recovery | Expired session is purged on load with expiration notice; explicit **End Party** invalidates room immediately (`404`/`410`/`ROOM_CLOSED`) and clears saved session. |
| AC-35 | FR-13 | Beta release build configuration inspected | `mobapp/app.json`, `mobapp/package.json`, and `mobapp/CHANGELOG.md` are checked | Version is `"1.0.0"`, Android `versionCode` is `1`, iOS `buildNumber` is `"1"`, and `CHANGELOG.md` documents `[1.0.0]`. |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | Empty, 1-char, or 31-char nickname in `NicknameModal`; invalid/non-MIDI files or path traversal (`../`) in Direct Import | `NicknameModal` blocks save with inline message; `portableCatalog.cjs` / `offlineLibrary.cjs` rejects invalid paths and reports `invalidCount` without corrupting catalog | AC-19, AC-20, AC-22 |
| EC-02 | Empty data | Empty queue after last song ends; empty folder selected for Direct Import; fresh install with 0 songs | Player returns to `idle` (`"STAGE IS READY"`); empty folder shows error and blocks Continue; fresh install gates Host/Join to `OfflineLibrarySetup` | AC-05, AC-11, AC-20 |
| EC-03 | Permission | SAF folder access revoked or folder deleted externally between app restarts; Guest attempts host-only skip when `allow_guest_playback_control` is `false` | `validateLibrary()` detects missing files and sets `libraryValid = false` (prompts setup); `standaloneQueue` returns `403 HOST_ONLY` | AC-11, AC-26 |
| EC-04 | Failure | Network drops mid-download; insufficient disk space; corrupted `.pack` checksum; native MIDI load failure on a single song | NetInfo auto-pauses and preserves completed packs; disk check aborts cleanly with message; MD5 mismatch deletes `.part` and retries; `MidiPlayer` shows Retry/Skip controls | AC-16, AC-17 |
| EC-05 | Unexpected behavior | Rapid double-tap on **Next**; `onNativeMidiEnded` racing with manual **Next**; rapid End Party followed immediately by Create Room | `advancing` ref + `409 STALE_ITEM` deduplicate advances; `stopHostedRoom()` awaits teardown and stops native MIDI before new room starts | AC-06, AC-25 |
| EC-06 | Failure (v1.1) | Host transfer target guest rejects, disconnects mid-handoff, or times out (`8s`); or target advertises loopback/P2P IP while reachable via `remoteIp` | Pending transfer rolls back cleanly keeping original Host authority; `remoteIp` fallback overrides loopback/P2P IP in `onTransferHostReply` | AC-31 |
| EC-07 | Concurrency (v1.1) | Crashed old Host reopens app after a guest already promoted via automatic failover (split-brain risk); or old Host `HostPlayerScreen` unmounts during outgoing transfer | `probeExistingFailoverHost()` detects active failover host and transitions returning old host to Guest; `useEchoRoom` generation guard avoids clearing new session `isConnected` | AC-31, AC-32 |
| EC-08 | Expiration / Network (v1.1) | Saved session exceeds 5-minute grace period; Host device runs Mobile Hotspot + Wi-Fi simultaneously (Dual-STA/AP) | `loadStandaloneSession()` purges expired record and shows notice; `LocalHttpWsServer.discoverLocalIpv4()` prioritizes hotspot NIC (`110`) > Wi-Fi (`100`) and excludes `p2p`/`dummy`/`tun`/`rmnet`/`ccmni` | AC-31, AC-34 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `mobapp/src/config/featureFlags.ts` (`featureFlags.test.cjs`) | Default `false` when unset/empty/`'false'`; `true` only when `EXPO_PUBLIC_ONLINE_MODE_ENABLED === 'true'` | AC-07, AC-10 |
| `mobapp/src/utils/standaloneQueue.cjs` (`standaloneQueue.test.cjs`) | First song added on idle promotes & plays; append while playing is non-interruptive; Next/skip promotes & plays; natural end promotes & plays; empty queue returns to `idle`; stale item ID returns `409 STALE_ITEM` | AC-01, AC-02, AC-03, AC-04, AC-05, AC-06 |
| `mobapp/src/utils/offlineLibrary.cjs` (`offlineLibrary.test.cjs`) | Entry gate for both Host & Join when offline + invalid/empty library; skip when valid; duplicate song number counting; invalid file counting | AC-11, AC-12, AC-18, AC-19, AC-20 |
| `mobapp/src/utils/portableCatalog.cjs` (`portableCatalog.test.cjs`) | Valid `catalog.json` import; missing file detection; path traversal rejection | AC-18, AC-20, AC-21, AC-27 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `standaloneHost` + `usePlaybackStore` + `useQueueStore` (`standaloneHost.test.cjs`) | Start hosted room, add song, emit `'buffering'` update, skip, end, stop & recreate room | Host `usePlaybackStore.state` stays `'playing'` (not paused by `'buffering'`), returns `standaloneQueue.playback.state` to `'idle'` and host `usePlaybackStore.state` to `'stopped'` when empty, and recreated room has zero stale state | AC-01..AC-06, AC-25 |
| `offlineSession` (`offlineSession.test.cjs`) | Default session with `ONLINE_MODE_ENABLED=false`; `clearAuth()` after setting nickname; pack resume skipping valid packs | Default mode is `'standalone'`; `clearAuth()` preserves `nickname`; valid packs are not re-downloaded | AC-07, AC-08, AC-15, AC-16, AC-24, AC-27 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Fresh Android build install (no local songs, no nickname) | Open app, verify Home screen | App opens in Offline Standalone Mode; no Online switch; no automatic Nickname modal; no online API requests | AC-07, AC-08, AC-22 |
| MT-02 | Fresh install | Tap **Host a Party Room**, complete **Download All Songs** | Progress displays total/completed/remaining songs; files validate; Continue enables only after completion | AC-11, AC-14, AC-15 |
| MT-03 | Fresh install with extracted QueueMic song library package (`manifest.json` + `.pack` files) on device **(v1.1)** | Tap **Host a Party Room** → expand Direct Song Import → select folder → Import Song Library | Progress and validation summary (imported/duplicates/invalid/missing) display; Download Missing Files appears if partial; library becomes ready | AC-18, AC-19, AC-20, AC-21 |
| MT-04 | Cloud download at ~30% | Disable Wi-Fi or tap Pause, then re-enable / tap Resume | Download resumes from next incomplete pack without re-downloading completed packs | AC-15, AC-16 |
| MT-05 | Valid library already on device | Tap **Host a Party Room** and **Join as Singer** | Song Library Setup screen is skipped completely | AC-12 |
| MT-06 | Valid library, no nickname yet | Tap **Host a Party Room** (or **Join as Singer**), submit valid nickname | Set Nickname modal appears once, persists nickname, and navigates directly to Create Room (or Join Room) | AC-13, AC-22, AC-23 |
| MT-07 | Two Android devices on same Wi-Fi / mobile hotspot with no internet | Host creates room; Guest scans QR to join | Guest connects via local WS without internet access | AC-09 |
| MT-08 | Active standalone room, empty queue | Add first song from Host or Guest | Song auto-plays immediately without tapping Play | AC-01 |
| MT-09 | Active standalone room, Song A playing | Add Song B, then tap **Next** | Song B stays queued until Next, then auto-plays immediately on Next | AC-02, AC-03, AC-06 |
| MT-10 | Active standalone room, Song A near end, Song B queued | Seek near end of Song A and let it finish | Song B auto-plays when Song A finishes | AC-04 |
| MT-11 | Active standalone room, last song playing, empty queue | Let song finish (and also test clicking Next) | Player stops audio and returns to `"STAGE IS READY"` idle screen | AC-05 |
| MT-12 | Airplane mode + local Wi-Fi/hotspot (zero internet) | Search songs, queue, play, skip | All offline search, queue, and playback operations work with 0 internet | AC-09 |
| MT-13 | Active room with playing song and queued items | End Party, then immediately Host a new room and add a song | No stale queue/lyrics, saved nickname intact, first song auto-plays with no delay | AC-24, AC-25 |
| MT-14 | Library prepared and nickname saved | Force-close app, turn off internet, relaunch app | Library remains valid, nickname persists, Host/Join works immediately | AC-26 |
| MT-15 | **(v1.1)** Host + Guest on offline Wi-Fi/hotspot; `allow_guest_playback_control` toggled off then on | Guest taps **Next** while disabled, then after Host enables permission | Disabled rejects (`403 HOST_ONLY`); enabled advances and auto-plays next song across Host and Guest with no duplicate skips | AC-28 |
| MT-16 | **(v1.1)** Host creates room with 0 guests, then Guest joins, disconnects, rejoins via QR/code/rejoin | Open Party Members after each step | Host appears immediately at count `1`; Guest disconnect shows `"Reconnecting"`; repeated rejoins never create duplicate members | AC-29, AC-30 |
| MT-17 | **(v1.1)** Host + 2 Guests on offline Wi-Fi/hotspot while a song is playing | Host transfers ownership to Guest A from Party Members or Settings | Guest A becomes Host with preserved song/queue/members; old Host transitions cleanly to Guest and Guest B reconnects automatically without stalling in `"Reconnecting…"` | AC-31 |
| MT-18 | **(v1.1)** Host + 2 Guests on offline Wi-Fi/hotspot | Force-close/shutdown Host device, then reopen old Host app | Connected backup Guest auto-promotes rapidly to Host; other Guest migrates; reopening old Host detects takeover and rejoins as Guest | AC-32 |
| MT-19 | **(v1.1)** Active room on offline Wi-Fi/hotspot | Guest taps Leave (or force-closes) and reopens within 5 min; Host force-closes (with no failover) and reopens within 5 min | **Rejoin Party Room** (Guest) and **Resume Party Room** (Host) restore room without QR rescan | AC-33 |
| MT-20 | **(v1.1)** Saved offline session older than grace period, and separately after Host taps **End Party** | Reopen app and check Home/Join | Expired session clears with expiration notice; ended room clears saved session and blocks reconnection | AC-34 |

**Test command:** `node --test mobapp/__tests__/*.test.cjs` and (from `mobapp/`) `npm run typecheck` and `npm run lint`

---

## 13. Security Considerations

### Authentication

- Standalone local host rooms authenticate members with per-room rotating 6-char PIN on join (`401 INVALID_ROOM_PIN`) and per-member bearer token on HTTP/WS requests (`401 UNAUTHORIZED`).
- Cloud Library manifest endpoint uses per-install UUID header (`X-QueueMic-Install`) and platform header (`X-Platform`).

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Host | Create/close room, update settings, play/pause/seek/skip/next, reorder/remove any queue item | N/A — full room control |
| Guest | Join with valid PIN, search catalog, add song (subject to `max_queue_per_user`), remove own queued song, playback/reorder only when enabled in room settings | `403 {"success":false,"code":"HOST_ONLY","message":"Only the host can perform this action."}` |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `nickname` | Required, trimmed string, length `2..30` | Inline modal error: `"Please enter a nickname to proceed"` / `"Nickname must be at least 2 characters"` / `"Nickname must be less than 30 characters"` |
| `catalog.json` paths | Relative paths, `<= 4096` chars, no `..`, `\`, `:`, control chars, `.mid`/`.midi`/`.kar` extension | Throws `"Invalid MIDI path in catalog."` |
| Cloud `.pack` URL & integrity | HTTPS `^[a-f0-9]{32}\.r2\.cloudflarestorage\.com$`, exact `size` and `md5 === pack.id` | Throws `"Unexpected cloud download link."` / `"Incomplete pack (checksum/size mismatch)."` |

### Data Protection

- **Sensitive fields:** Room PIN, host token, member token.
- **Exposure rules:** Never persisted to online storage; `sanitizeErrorReason()` strips URLs from error logs (`mobapp/src/services/wifiPacks.ts:27-33`).
- **Write protection:** Atomic `.part` → move writes for `.pack` files and catalog JSON; double-buffered `wifi-a.json` / `wifi-b.json` pointer switches only after write completes.

### API Security

- **Object access (IDOR):** Standalone queue removal verifies `member.role === 'host' || target.requested_by_member_id === member.id` (`mobapp/src/utils/standaloneQueue.cjs:255-261`).
- **Mass assignment:** `updateSettings` whitelists `allow_guest_playback_control`, `allow_guest_reorder`, and `max_queue_per_user` (`mobapp/src/utils/standaloneQueue.cjs:290-303`).
- **Rate limits:** Backend `POST /api/v1/offline-library/cloud` enforces `throttle:30,1` (`backend/routes/api.php:26`).

---

## 14. Implementation Notes

- **Conventions to follow:** `.agents/resources/profiles/mobile.md`, `.agents/rules/conditional/system-awareness.md`, `.agents/rules/conditional/testing.md`, and `.agents/rules/conditional/versioning.md` (bump `mobapp` version/build number at completion since `runtimeVersion.policy` is `"appVersion"`).
- **Do not change:** `mobapp/src/api/client.ts`, `mobapp/src/api/roomTransport.ts`, `mobapp/src/services/echo.ts`, `mobapp/src/components/player/HostVideoPlayer.tsx`, `backend/routes/api.php`, `mobapp/android/`, `mobapp/ios/`, `web/`.
- **Known pitfalls:**
  - `MidiPlayer.tsx:441-447` calling `playbackApi.updatePlaybackState(room, 'buffering', 0, item)` synchronously mutates `usePlaybackStore.state` to `'buffering'` in standalone mode via `standaloneHost.ts:254-259`, which causes `StandaloneMidiSound` (`playing = playbackState === 'playing'`) to call `pauseNativeMidi()`. Keep host local playback intent `'playing'` while reporting `'buffering'` to guests, or treat `'buffering'` as active load intent in `StandaloneMidiSound` and transition cleanly to `'playing'` on load ready.
  - `HostPlayerScreen.tsx:163-165` calls `resetPlayback()` on `currentPlaying?.id` change; keep `resetPlayback()` resetting only `currentTimeSeconds`, `durationSeconds`, and `seekTarget` (never `state`).
  - `useAuthStore.ts:45-51` `clearAuth()` currently clears `nickname: ''`; preserve `nickname` so room exits do not force re-entry.
- **Config / environment:** `EXPO_PUBLIC_ONLINE_MODE_ENABLED` (optional env var, default `'false'`, read only by `mobapp/src/config/featureFlags.ts`); `EXPO_PUBLIC_OFFLINE_SESSION_GRACE_MS` **(v1.1)** (optional env var, default `300000` ms = 5 minutes, read by `mobapp/src/store/offlinePersistence.ts`).
- **Deployment / rollback:** Build and install a new Android APK/AAB (`eas build` or `expo run:android`) because `mobapp/app.json` uses `runtimeVersion.policy: "appVersion"`. Because beta v1.0.0 sets `versionCode: 1` (lower than prior internal dev `versionCode: 4`), uninstall prior dev APKs before installing the `1.0.0` beta APK. Rollback to Online Mode by setting `EXPO_PUBLIC_ONLINE_MODE_ENABLED=true` and rebuilding.
- **Review findings:**
  - `investigation v1` — `standaloneHost.emitAndSyncHostStores()` must mirror only `'playing'` and `'paused'` (never `'buffering'`) into host `usePlaybackStore.state` so `StandaloneMidiSound` auto-plays when native MIDI load completes → fixed 2026-12-24.
  - `investigation v2` — `useEchoRoom` standalone `isHost` branch must never fall through to guest WS or clear `isConnected` for a newer session generation; `attachServerListeners()` must detach prior listeners before re-subscribing; host transfer must prefer verified LAN `remoteIp` and exclude `p2p`/virtual NICs in `discoverLocalIpv4()`; `LocalWsClient` requires pong timeout detection for fast shutdown failover; guest rejoin must fall back to saved `failoverCandidates` → fixed 2026-12-24.
  - `verify v1 #3` — `Animated.Value` in `SettingsScreen` must be held in state (`useState(() => new Animated.Value(0))[0]`) rather than reading `useRef().current` during render so `react-hooks/refs` ESLint passes with 0 errors → fixed 2026-12-24.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | Both **Host a Party Room** and **Join as Singer** require a validated offline song library before proceeding, as explicitly stated in the T00006 request §3 (superseding T00004's 0-MB guest exemption). | If guests are meant to remain 0-MB exempt, revert `shouldPromptOfflineLibrarySetup()` to check `role === 'host'` only (Minor change). | Request §3 |
| A-02 | Cloud Song Library Download (`POST /api/v1/offline-library/cloud` + R2 `.pack` fetches) remains permitted when `ONLINE_MODE_ENABLED` is `false` so users can prepare their offline library on first install. | If library download must also be disabled offline, users could only use Direct Song Import. | Request §3 & §4 |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Implement centralized Online Mode toggle as `mobapp/src/config/featureFlags.ts` reading `EXPO_PUBLIC_ONLINE_MODE_ENABLED === 'true'` (default `false`). | Runtime AsyncStorage toggle; deleting online code | Matches existing `EXPO_PUBLIC_*` env convention (`client.ts`, `echo.ts`), guarantees zero accidental online traffic by default, and makes future re-enablement a single env flag flip. |
| D-02 | Keep Cloud Song Library Download enabled while `ONLINE_MODE_ENABLED` is `false`; disable online rooms, Reverb/Echo, YouTube playback, and app version/OTA checks. | Blocking all `fetch`/`axios` calls globally | Song Library Setup (§3) requires downloading packs from R2; isolating online room/version/Echo flows preserves setup while eliminating unwanted online traffic. |
| D-03 | For Direct Song Import "download only missing required files", validate imported `.pack` files and `catalog.json` entries and invoke `downloadPacks()` to fetch only missing/invalid `.pack` archives against the cloud manifest. | Adding a new per-song `.mid` download endpoint in `backend/` | Existing backend (`backend/routes/api.php:26`) distributes signed `.pack` bundles and `wifiPacks.ts:187` already skips verified `.pack` files by size + MD5 with zero backend changes. |
| D-04 | Reuse and harden the existing JSON catalog (`queuemic-offline-catalog.json` / `wifi-a.json` / `wifi-b.json`) + `AsyncStorage` persistence as the local song database. | Introducing `expo-sqlite` | `mobapp/package.json` has no SQLite dependency; existing catalog/pack indexing and tests (`offlineLibrary.test.cjs`, `portableCatalog.test.cjs`) already handle 150k songs reliably. |
| D-05 | Remove the mount-time `NicknameModal` auto-popup on `HomeScreen.tsx:59-63` and run the strict sequence: tap Host/Join → verify/complete Song Library Setup → prompt `NicknameModal` if missing → navigate to pending action. | Keeping launch-time popup | Directly matches Request §5 ("Once the offline song library is successfully prepared: check whether the user has already configured a nickname..."). |
| D-06 | **(v1.1)** Scope Direct Song Import UI in `OfflineLibrarySetupScreen` to extracted QueueMic song library packages (`manifest.json` + `.pack` files) behind a collapsible `"Direct Song Import (Optional)"` row, without hardcoding internal folder names in copy. | Exposing loose `.mid` folder scanning in primary setup UI | Stakeholder decision: users share the standardized packed song library archive (`queuemic-songs.zip`), which enables exact MD5 verification and fast zero-duplicate partial-missing downloads. |
| D-07 | **(v1.1)** Retain the 6-slot Room Code entry card above the QR scanner on `JoinRoomScreen` when `ONLINE_MODE_ENABLED === false` (while disabling online `roomApi.getRoomDetails()` calls). | Hiding Room Code card completely offline | Stakeholder decision: supports camera-less entry for saved rooms and preserves familiar layout above the QR scanner. |
| D-08 | **(v1.1)** Implement real two-phase local HTTP/WS server authority migration (`host.transfer_offer` → `prepareAdoptHostedRoom` → `/transfer-host/accept` → `host.migrated`) and `host.backup_sync` automatic failover with `LocalWsClient` pong timeout (`3s`/`2s`) and `probeExistingFailoverHost()` split-brain check. | Badge-only host swap without migrating local server | A badge-only swap leaves room authority and MIDI playback trapped on the old host device; full authority migration keeps the room alive even if the old host leaves or crashes. |
| D-09 | **(v1.1)** Reset `mobapp` beta release version to `1.0.0` (`versionCode: 1`, `buildNumber: "1"`) for initial public beta distribution. | Continuing internal `1.3.0` → `1.4.0` numbering | Stakeholder decision for first public GitHub beta release. |

### Open Questions

None.

---

## 16. Change Log

> **Versioning**
>
> - **Minor** (UI adjustment, naming correction, validation improvement, bug fix, missing edge case, spec error correction): edit the affected sections in place and add a row under the **current** version. No new version.
> - **Major** (different feature behavior, new user flow, database redesign, breaking API change, different business requirement): increment the version (`1.0` → `1.1`), update **Specification Version** in Metadata, and record the reason, impact, and changed sections.
> - Implementation review never creates a version on its own. Findings go to §14 as a Minor change.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-12-24 | Initial | Created specification | — | All |
| 1.0 | 2026-12-24 | Minor | Review findings recorded — `/webkit-fix T00006 --investigation` (run v1) | Root cause rule captured in §14 | §14 |
| 1.0 | 2026-12-24 | Minor | Review findings recorded — `/webkit-fix T00006 --investigation` (run v2) | Post-transfer reconnect, rejoin, and fast failover rules captured in §14 | §14 |
| 1.0 | 2026-12-24 | Minor | Aligned host `usePlaybackStore.state` empty-queue/teardown wording from `'idle'` to `'stopped'` to match `PlaybackState` type | Spec error found by verify run v1 (Case 1) | §5, §6, §12 |
| 1.1 | 2026-12-24 | Major | Amended spec per `verify.md` Case 2 stakeholder changes: retained 6-slot Room Code card on `JoinRoomScreen` (`FR-02`, `AC-07`), scoped Direct Song Import UI to collapsible `manifest.json` + `.pack` library packages (`FR-05`, `AC-18`–`AC-19`), added Offline Party Room Management / Guest Next / Party Members / `deviceUuid` Deduplication / Two-Phase Host Transfer & Auto-Failover / Host & Guest 5-Minute Session Recovery (`FR-08`–`FR-12`, `AC-28`–`AC-34`, `EC-06`–`EC-08`, `MT-15`–`MT-20`), and set initial beta release version `1.0.0` (`FR-13`, `AC-35`). | Aligns specification with stakeholder-approved offline workflow and multi-device party room authority requirements identified in `verify.md` v1 Findings #1, #2, #4 | Metadata, §1, §2, §4, §5, §6, §8, §10, §11, §12, §14, §15 |
| 1.1 | 2026-12-24 | Minor | Review findings recorded — `/webkit-fix T00006 --verify` (run v1): #1–#4 | `SettingsScreen.tsx:60` `react-hooks/refs` rule captured in §14 | §14 |
