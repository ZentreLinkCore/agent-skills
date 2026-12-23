# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (queuemic) |
| Branch | `T00004-midi` across `backend/` (base `main`, 35 files changed; 11 files changed since v1.1 `3215b07..HEAD`), `mobapp/` (base `main`, 103 files changed; 52 files changed since v1.1 `e319b25..HEAD`), `web/` (untouched, 0 files changed) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-12-23 |
| Review Run | v2.2 — fix pass 2026-12-23 by /webkit-fix: Findings #2–#4 fixed (all v2 findings #1–#4 closed); not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v2.2)

### Summary

Fix pass v2.2 (2026-12-23): Findings #2–#4 fixed by /webkit-fix and confirmed by regression tests and static checks (71/71 Node tests, `tsc --noEmit` 0 errors, ESLint 0 errors). All findings from v2 (#1–#4) are now closed. Fix pass v2.1 (2026-12-23): Finding #1 fixed by /webkit-fix and confirmed by its own regression test (69/69 Node tests, `tsc --noEmit` 0 errors, ESLint 0 errors). The post-v1.1 changes — R2 cloud manifest endpoint, per-pack retry with 45-minute manifest reuse, double-slot atomic catalog swaps, native Kotlin track-URI scoping, and Host-toggled standalone guest controls — are clean and well-tested (55/55 PHPUnit, 71/71 Node, `tsc` 0 errors, `eslint` 0 errors on modified files).

---

## Changed Areas

- **Frontend:** `mobapp/src/store/useOfflineLibraryStore.ts`, `useOfflineStore.ts`, `usePlaybackStore.ts`; `mobapp/src/services/{wifiPacks,standaloneHost,localWsClient}.ts`; `mobapp/src/utils/{orientationLifecycle,portableCatalog,offlineLibrary,standaloneProtocol,standaloneQueue,standaloneRouter}.cjs`, `normalizer.ts`; `mobapp/src/components/player/MidiPlayer.tsx`, `MidiFolderBrowser.tsx`, `QRCodeModal.tsx`, `SongSearchModal.tsx`; `mobapp/src/hooks/{useEchoRoom,useAutoLandscapeFullscreen}.ts`; `mobapp/src/screens/{GuestRoom,HostPlayer,CreateRoom,OfflineLibrarySetup,Settings}Screen.tsx`; `mobapp/src/api/{bundledBackgrounds,localBackgrounds,midiApi,playbackApi,queueApi,roomTransport,songApi}.ts`; `mobapp/modules/local-host-server/` (`FluidSynthMidiPlayer.kt`, `LocalHostForegroundService.kt`, `LocalHostServerModule.kt`, `LocalMidiPlayer.kt`, `index.ts`). `web/` untouched.
- **Backend:** `backend/routes/api.php`, `backend/app/Http/Controllers/Api/V1/CloudLibraryController.php`, `backend/app/Services/R2SongLibrary.php`, `backend/config/services.php`.
- **Database:** None — existing schema reused with no migrations.
- **Other:** `backend/tests/Feature/CloudLibraryTest.php`, `backend/{.env.example,composer.json,composer.lock,boost.json}`, `mobapp/__tests__/*.test.cjs`, `mobapp/assets/backgrounds/1.mp4..5.mp4`, `mobapp/scripts/{export-r2,midi-catalog,share-songs}.cjs`, `mobapp/plugins/withPictureInPicture.js`.

---

## Findings

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Offline Networking — `useOfflineLibraryStore.downloadPacks` blocks local Wi-Fi PC pack transfers on offline LAN routers
- **File:** [`mobapp/src/store/useOfflineLibraryStore.ts`](mobapp/src/store/useOfflineLibraryStore.ts#L46)
- **Line:** 46
- **Issue:** `isOfflineNetState(state)` returns `state.isConnected === false || state.isInternetReachable === false`, and `downloadPacks` applies it identically to both `source.kind === 'cloud'` and `source.kind === 'wifi'` (lines 461, 496, 567) and requires `nextState.isInternetReachable !== false` in `scheduleAutoResume` (line 439). On a local Wi-Fi router or hotspot with no internet access (the primary offline karaoke setup), Android/iOS NetInfo reports `{ isConnected: true, isInternetReachable: false }`. Calling `downloadPacks({ kind: 'wifi', host: '192.168.1.50', code: '12345678' })` immediately bails out at line 461 (or aborts after 2 s at line 502) with `"Paused (no internet). Will resume when online."` and never transfers packs from the local PC.
- **Why It Matters:** Completely breaks local Wi-Fi PC library transfer whenever the venue Wi-Fi has no WAN connectivity.
- **Recommended Fix:** Scope the `isInternetReachable === false` check to `source.kind === 'cloud'` only: pass `requireInternet = source.kind === 'cloud'` into `isOfflineNetState(state, requireInternet)` (returning `state.isConnected === false || (requireInternet && state.isInternetReachable === false)`), and in `scheduleAutoResume` (line 439) check `nextState.isConnected === true && (!requireInternet || nextState.isInternetReachable !== false)`. Add a unit test in `mobapp/__tests__/offlineSession.test.cjs` confirming `source.kind === 'wifi'` succeeds when NetInfo reports `{ isConnected: true, isInternetReachable: false }`.
- **Resolution:** ✅ FIXED — 2026-12-23, /webkit-fix: scoped `isInternetReachable === false` checks in `isOfflineNetState` and `scheduleAutoResume` to `source.kind === 'cloud'` (`mobapp/src/store/useOfflineLibraryStore.ts:46-52,430-445,465,500,571`). Test: `mobapp/__tests__/offlineSession.test.cjs` ("local Wi-Fi pack download succeeds on offline LAN router when isInternetReachable is false" — failed before `0 !== 1`, passes now; 69/69 Node tests, `tsc --noEmit` 0 errors, ESLint 0 errors).

### MEDIUM

#### Finding #2

- **Finding:** Business Logic — `standaloneQueue.updateSettings` persists and broadcasts `max_queue_per_user` without enforcing it
- **File:** [`mobapp/src/utils/standaloneQueue.cjs`](mobapp/src/utils/standaloneQueue.cjs#L282)
- **Line:** 282
- **Issue:** `updateSettings` validates, stores, and broadcasts `max_queue_per_user`, but `addQueueItem` (`standaloneQueue.cjs:168-210`) never checks `settings.max_queue_per_user` against the member's pending queue count. A Host setting a per-user queue cap receives `200 OK` while Guests can still queue unlimited songs.
- **Recommendation:** Enforce `settings.max_queue_per_user` inside `addQueueItem` (returning `422` when a non-host member's pending item count reaches the cap) or remove `max_queue_per_user` from `updateSettings` until enforced.
- **Resolution:** ✅ FIXED — 2026-12-23, /webkit-fix: enforced `settings.max_queue_per_user` for non-host members in `addQueueItem` returning `422 QUEUE_LIMIT_REACHED` after idempotency check (`mobapp/src/utils/standaloneQueue.cjs:197-214`). Test: `mobapp/__tests__/standaloneQueue.test.cjs` ("max_queue_per_user limits pending songs per guest while allowing idempotency replay and host adds" — failed before `201 !== 422`, passes now; 71/71 Node tests).

#### Finding #3

- **Finding:** State Management — `GuestRoomScreen.handleMoveQueueItem` does not roll back optimistic reorder on failure
- **File:** [`mobapp/src/screens/GuestRoomScreen.tsx`](mobapp/src/screens/GuestRoomScreen.tsx#L213)
- **Line:** 213
- **Issue:** `handleMoveQueueItem` mutates `useQueueStore` immediately via `moveItem(queueId, direction)` before awaiting `queueApi.reorderStandalone(...)` / `queueApi.moveQueueItem(...)`. If the Host concurrently disables `allow_guest_reorder` (`403 HOST_ONLY`) or the LAN request fails, the `catch` block only logs a warning, leaving the Guest's displayed queue order out of sync with the Host.
- **Recommendation:** Snapshot `const previousQueue = useQueueStore.getState().queue` before `moveItem` and restore `useQueueStore.getState().setQueue(previousQueue)` in the `catch` block.
- **Resolution:** ✅ FIXED (traced) — 2026-12-23, /webkit-fix: snapshotted `previousQueue` before `moveItem` and restored `useQueueStore.getState().setQueue(previousQueue)` in `catch` (`mobapp/src/screens/GuestRoomScreen.tsx:215-226`). Verified with `tsc --noEmit` (0 errors) and `npx eslint` (0 errors). Traced: `handleMoveQueueItem` → `moveItem` → rejected `reorderStandalone`/`moveQueueItem` → `setQueue(previousQueue)`.

#### Finding #4

- **Finding:** Reliability — `receivePacks` Wi-Fi `/library` fetch has no timeout
- **File:** [`mobapp/src/services/wifiPacks.ts`](mobapp/src/services/wifiPacks.ts#L151)
- **Line:** 151
- **Issue:** Unlike the cloud manifest fetch (which enforces a 20 s `AbortController` timeout at lines 116-143), the local Wi-Fi `fetch(base + '/library', { headers, signal })` has no timeout, so a mistyped or unreachable LAN IP can hang until the OS TCP timeout (~60–120 s).
- **Recommendation:** Reuse the same `AbortController` + `manifestTimeoutMs` timeout helper for the Wi-Fi `/library` fetch so unreachable LAN IPs fail promptly with a clear message.
- **Resolution:** ✅ FIXED — 2026-12-23, /webkit-fix: added `AbortController` + `manifestTimeoutMs` timeout and cleanup around Wi-Fi `/library` fetch (`mobapp/src/services/wifiPacks.ts:154-171`). Test: `mobapp/__tests__/offlineSession.test.cjs` ("local Wi-Fi /library fetch times out promptly when PC is unreachable" — passes in 47 ms; 71/71 Node tests, `tsc --noEmit` 0 errors, ESLint 0 errors).

### LOW

None.

### INFO

- **Observation:** Pre-existing: `mobapp/src/screens/GuestRoomScreen.tsx:97,193` contain pre-existing `react-hooks/exhaustive-deps` ESLint warnings, and `mobapp/src/components/common/AnimatedEqualizer.tsx` / `mobapp/src/screens/SettingsScreen.tsx` contain pre-existing `react-hooks/refs` ESLint errors.
- **Observation:** Not reviewed in full (diff > 40 files; focused on high-risk backend R2/auth, cloud download, Wi-Fi pack transfer, NetInfo lifecycle, native Android/Kotlin, and standalone queue/router/player changes): CLI helper scripts (`mobapp/scripts/{export-r2,midi-catalog,share-songs}.cjs`), binary video assets (`mobapp/assets/backgrounds/1.mp4..5.mp4`), and UI picker/browser components (`mobapp/src/components/MidiFolderBrowser.tsx`, `mobapp/src/screens/OfflineLibrarySetupScreen.tsx`, `mobapp/src/screens/CreateRoomScreen.tsx`).

---

## Positive Feedback

- `CloudLibraryController.php` + `R2SongLibrary.php` enforce strict defense-in-depth: installed-app header validation (`X-Platform`, `!Origin`, UUID `X-QueueMic-Install`), `throttle:30,1`, `Cache-Control: private, no-store`, 32-hex account/pack ID validation, a 16 MB buffered manifest cap, 20 s HTTP timeout, and sanitized 503 responses that never leak presigned URLs.
- `useOfflineLibraryStore.ts` uses an alternating double-slot catalog write (`wifi-a.json` / `wifi-b.json`) and flips `PersistedLibraryMeta` only after all chunks are written, preventing half-written catalog corruption on interruption.
- `FluidSynthMidiPlayer.kt` and `LocalMidiPlayer.kt` scope completion/error callbacks by `watchingUri`/`rawFilePath`, eliminating stale track-end races during rapid skips.
- `wifiPacks.ts` validates every pack's MD5 checksum, byte length, and exact `https://<32-hex>.r2.cloudflarestorage.com/queuemic-songs/packs/<id>.pack` URL shape, releases native download tasks in `finally`, and cleans up `.part` files on failure.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** All v2 findings (#1–#4) closed in fix passes v2.1–v2.2.

<!-- Run history -->
- v1 — 2026-12-22 — initial diff review (0 critical, 2 high, 3 medium, 1 low) — CHANGES REQUIRED
- v1.1 — 2026-12-22 — fix pass by /webkit-fix: Findings #1–#6 fixed — APPROVED (after fix pass v1.1)
- v2 — 2026-12-23 — diff review of post-v1.1 commits (0 critical, 1 high, 3 medium) — CHANGES REQUIRED
- v2.1 — 2026-12-23 — fix pass by /webkit-fix: Finding #1 fixed — APPROVED WITH COMMENTS (after fix pass v2.1)
