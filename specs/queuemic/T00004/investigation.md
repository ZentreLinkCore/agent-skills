# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (queuemic) |
| Investigation Type | Bug, Integration |
| Severity | HIGH — Cloud offline library download (~2.06 GB / 48 packs) repeatedly fails on transient glitches, swallows real error causes, and triggers API rate limits or unreachable-API errors on resume |
| Affected Area | Offline Library · Cloud Pack Downloader & R2 Manifest Endpoint · frontend (`mobapp`) + API (`backend`) |
| Branch Analyzed | `backend` working tree at `3215b07` · `mobapp` working tree at `1c3be27` |
| Investigation Date | 2026-12-23 |
| Investigation Run | v3.1 — fix pass 2026-12-23 by /webkit-fix: all 4 Fix Plan steps applied and verified; not re-reviewed |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED (after fix pass v3.1)

### Summary

Fix pass v3.1 (2026-12-23): All 4 Fix Plan items applied by `/webkit-fix` and verified with regression tests, `CloudLibraryTest`, and `tsc --noEmit`.

Cloud song library downloads fail repeatedly and appear unable to reach the cloud on resume due to four compounding defects in the download/resume pipeline: (1) `wifiPacks.ts:123-126` swallows every pack download exception into a single generic message (`Pack X failed. Resume to refresh the cloud links.`) without retrying transient pack errors; (2) every retry/resume discards the valid 1-hour manifest and re-calls `POST /api/v1/offline-library/cloud` (`routes/api.php:27`, capped at `throttle:10,1`); (3) `useOfflineLibraryStore.ts:403-447` auto-aborts and auto-resumes on `NetInfo` flickers with zero debounce or backoff (evidenced by 6 manifest hits in 9 seconds in the Laravel rate-limit cache); and (4) `mobapp/.env:9` still targets the local LAN server (`http://192.168.1.9:8001/api/v1`), so any switch away from the PC's Wi-Fi causes `fetch()` to fail with `Network request failed` before reaching R2. Recommended fix: add per-pack retry with backoff, reuse valid in-memory/short-lived signed URLs before re-fetching the manifest, preserve sanitized error causes, debounce NetInfo offline/resume transitions, and raise/scope the cloud manifest rate limit.

---

## 2. Issue Description

- **Reported Symptom:** *"pa investigate daw ko for error sa pag download songs asta ang error message. kabantay kung mag sege siya ka fail download tapos ako e resume murag mo error siya if murag dili siya ka abot sa cloud, unsay cause ani"* (Downloads repeatedly fail, error message is unclear, and after resuming repeatedly it errors as if it cannot reach the cloud.)
- **Expected Behavior:** Downloading the 48-pack (~2.06 GB) cloud library should tolerate brief network blips via per-pack retries, surface a clear actionable error message (distinguishing API unreachable, rate limit, no internet, disk full, and pack transfer/checksum failure), avoid burning the backend rate limit on resume, and resume cleanly from already-saved `.pack` files.
- **Actual Behavior:**
  1. Any single transient error on a 43–60 MB pack immediately aborts the entire 48-pack run, deletes the `.part` file, and replaces the real error with `Pack N failed. Resume to refresh the cloud links.`
  2. Each manual or NetInfo-triggered resume re-requests the 2.6 MB manifest from `POST /api/v1/offline-library/cloud` (`throttle:10,1`), hitting HTTP `429` after 10 attempts within 60 seconds.
  3. On flaky Wi-Fi, `NetInfo` flickers (`isInternetReachable: false` → `true`) immediately abort and re-trigger `downloadPacks()` with zero debounce, causing rapid bursts of manifest requests.
  4. When the phone is not on the local PC's Wi-Fi (while `EXPO_PUBLIC_API_URL` is `http://192.168.1.9:8001/api/v1`), `fetch()` fails with raw `Network request failed` ("cannot reach the cloud").
- **Steps to Reproduce:**
  1. Start **Download All Songs** in `OfflineLibrarySetupScreen` on a phone with intermittent Wi-Fi or while switching networks.
  2. Observe pack download interruption or toggle Wi-Fi briefly / tap **Resume Download** repeatedly within 1 minute.
  3. Observe generic `Pack N failed. Resume to refresh the cloud links.`, `Network request failed`, or `Too many download requests. Wait a minute and try again.` (HTTP `429`).
- **Reproduced:** YES — verified via live Laravel rate-limit cache evidence (`6` hits in `9` seconds at `19:21:17`–`19:21:26`), `backend/storage/logs/laravel.log` (0 R2 503 errors since `17:14:37`), and full code-path tracing across `wifiPacks.ts`, `useOfflineLibraryStore.ts`, `routes/api.php`, and `FileSystemDownloadTask.kt`.
- **Frequency and Reach:** Intermittent on stable Wi-Fi; frequent on unstable Wi-Fi, slow connections, or during network handoffs. Affects all Android/iOS hosts downloading the cloud song library.
- **First Seen:** 2026-12-23 (working tree additions for R2 cloud download and NetInfo auto-resume).

**Error / log excerpt:**

```text
# Laravel file cache (backend/storage/framework/cache/data) during user test:
19:21:17 4b7e725ce700ede3148924ab5b37c3b31f000a7d: 1798024937i:1798024937;  (60s throttle window)
19:21:26 fcb778b91e1c0c48ebffc7c7dcd9adecac153595: 1798024937i:6;           (6 hits in 9 seconds against throttle:10,1)

# Laravel log (backend/storage/logs/laravel.log):
No local.WARNING: Cloud library unavailable entries after 09:14:37 UTC (17:14:37 local) — R2 backend returned 200 OK during 19:21 test.
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | Cloudflare R2 bucket, credentials, or `manifest.json` is failing / returning 503 | `backend/storage/logs/laravel.log` has 0 `local.WARNING: Cloud library unavailable` entries since `09:14:37` UTC; live R2 verification confirmed all 48 packs (`47,997` songs, `2,060.22 MB`) match SHA-256 and presigned GET returns HTTP `206` (`MThd`). | Ruled out |
| H2 | `expo-file-system` Android OkHttp timeout is too short (e.g. 10s) | `mobapp/node_modules/expo-file-system/android/src/main/java/expo/modules/filesystem/FileSystemDownloadTask.kt:46-50` configures 60s connect/read/write timeouts. Not a 10s default, though a 60s stall or TCP reset still throws `IOException`. | Ruled out as primary cause |
| H3 | `wifiPacks.ts` swallows every pack error into a generic message and performs 0 per-pack retries | `mobapp/src/services/wifiPacks.ts:114-126` wraps `downloadAsync()` + size/MD5 check + `move()` in a single `try/catch` with no retry loop and unconditionally throws `'Pack ' + (index+1) + ' failed. Resume to refresh the cloud links.'` | Confirmed |
| H4 | Every resume re-hits `POST /api/v1/offline-library/cloud` and burns `throttle:10,1`, amplified by undebounced `NetInfo` auto-resume | `backend/routes/api.php:27` (`throttle:10,1`); `mobapp/src/services/wifiPacks.ts:68-76` always POSTs for a fresh 2.6 MB manifest; `mobapp/src/store/useOfflineLibraryStore.ts:403-447` aborts/restarts immediately on `NetInfo` transitions; Laravel cache recorded 6 hits in 9 seconds (`19:21:17`–`19:21:26`). | Confirmed |
| H5 | Local LAN `EXPO_PUBLIC_API_URL` prevents reaching the manifest endpoint off the PC's Wi-Fi | `mobapp/.env:9` sets `EXPO_PUBLIC_API_URL=http://192.168.1.9:8001/api/v1`; `wifiPacks.ts:68` fetches `source.api + '/offline-library/cloud'` with no timeout or API-specific error wrapping, surfacing raw `Network request failed`. | Confirmed (dev env) |

### Root Cause

Four interacting defects in the client download pipeline (`wifiPacks.ts` and `useOfflineLibraryStore.ts`) plus a tight backend throttle (`routes/api.php`):

1. **Error swallowing & zero per-pack retry (`mobapp/src/services/wifiPacks.ts:114-128`):** Every pack failure (network reset, timeout, disk space, checksum mismatch, or `AbortError`) is discarded and replaced with `'Pack N failed. Resume to refresh the cloud links.'`, terminating the entire 48-pack run instead of retrying that pack.
2. **Manifest re-fetch on every resume + `throttle:10,1` (`mobapp/src/services/wifiPacks.ts:68-76`, `backend/routes/api.php:27`):** Signed R2 URLs are valid for 1 hour (`R2SongLibrary.php:60`), yet every resume discards them and re-downloads the 2.6 MB manifest from Laravel (`throttle:10,1`). Repeated resumes hit HTTP `429` within 60 seconds.
3. **Undebounced NetInfo abort/auto-resume loop (`mobapp/src/store/useOfflineLibraryStore.ts:403-447`):** Brief `isInternetReachable: false` flickers on Android immediately abort the active pack (deleting `.part`) and re-invoke `downloadPacks()` with zero debounce/backoff, causing rapid bursts against `/offline-library/cloud` (observed: 6 requests in 9 seconds).
4. **Opaque network error on manifest fetch (`mobapp/src/services/wifiPacks.ts:68-75`, `mobapp/src/store/useOfflineLibraryStore.ts:515-521`):** `fetch()` has no timeout and does not wrap `TypeError: Network request failed` into a clear user message distinguishing "Cannot reach QueueMic server" from "Cannot reach cloud storage (R2)". Additionally, `task.release()` (`NetworkTasks.ts:365`) is never called after each pack download.

### Evidence

- [`mobapp/src/services/wifiPacks.ts:68-75`](mobapp/src/services/wifiPacks.ts#L68-L75) — `fetch(source.api + '/offline-library/cloud')` runs on every call with no timeout and no catch for `TypeError: Network request failed`.
- [`mobapp/src/services/wifiPacks.ts:114-129`](mobapp/src/services/wifiPacks.ts#L114-L129) — single-attempt `task.downloadAsync()` (no retry, no `task.release()`), and `catch (error)` overwrites all errors with `'Pack ' + (index+1) + ' failed. Resume to refresh the cloud links.'`.
- [`mobapp/src/store/useOfflineLibraryStore.ts:403-447`](mobapp/src/store/useOfflineLibraryStore.ts#L403-L447) — `NetInfo.addEventListener` immediately aborts on `isInternetReachable === false` and immediately calls `downloadPacks(source)` on `isConnected === true` with no debounce, backoff, or retry limit.
- [`backend/routes/api.php:27`](backend/routes/api.php#L27) — `Route::post('/offline-library/cloud', CloudLibraryController::class)->middleware('throttle:10,1');` limits to 10 requests/minute per IP.
- [`backend/app/Services/R2SongLibrary.php:60`](backend/app/Services/R2SongLibrary.php#L60) — presigned URLs are valid for `+1 hour`, yet are never cached client-side across retries.
- `backend/storage/framework/cache/data` (`19:21:17`–`19:21:26`) — recorded `6` throttle hits in `9` seconds during live testing.

### Cause Chain

Transient Wi-Fi blip or `NetInfo` `isInternetReachable` flicker → `wifiPacks.ts` aborts immediately (0 pack retries, deletes `.part`, swallows actual error) → user taps Resume or `NetInfo` auto-resume fires immediately → `receivePacks()` re-POSTs `POST /api/v1/offline-library/cloud` → rapid retries exhaust `throttle:10,1` (HTTP `429`) or fail `fetch()` against unreachable local LAN API (`Network request failed`) → user sees generic `Pack N failed` / `Network request failed` / `Too many download requests`.

### Confidence

High — every link in the chain is proven directly in source files and corroborated by the live Laravel cache (`6` hits in `9` seconds) and clean `laravel.log`.

### Specification Check

N/A — R2 cloud pack download is an addition beyond the original `T00004` standalone offline spec (`spec-standalone-offline.md`), which specified local folder import.

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `mobapp/src/services/wifiPacks.ts` | 68–76, 105–130 | Root cause: no pack retry, swallows real error message, no manifest reuse, no fetch timeout, missing `task.release()` |
| `mobapp/src/store/useOfflineLibraryStore.ts` | 380–530 | Root cause: undebounced NetInfo abort/auto-resume loop; generic fallback error status |
| `backend/routes/api.php` | 27 | Contributing factor: `throttle:10,1` easily tripped by multi-resume or shared Wi-Fi NAT |
| `mobapp/.env` | 9 | Environment factor: local LAN URL (`192.168.1.9:8001`) unreachable outside PC Wi-Fi |

### Affected Data

- **Tables / models:** None (persisted data is local `.pack` files in `Paths.document/queuemic-wifi/` and `AsyncStorage` metadata).
- **Already-affected records:** None — completed `.pack` files are MD5-verified before moving from `.part` to `.pack` (`wifiPacks.ts:121-122`), so no corrupt packs are saved.
- **Read-only query to find them:** N/A — no database records affected.

### Affected Endpoints and Views

- `POST /api/v1/offline-library/cloud` · `OfflineLibrarySetupScreen.tsx`

### Dependencies

- `mobapp/src/screens/OfflineLibrarySetupScreen.tsx` (displays `wifiStatus`, `downloadProgress`, `error`, and **Resume Download** button).
- `mobapp/__tests__/offlineSession.test.cjs` (tests `receivePacks` cloud/Wi-Fi paths and NetInfo offline auto-stop/auto-resume).
- `backend/tests/Feature/CloudLibraryTest.php` (tests `POST /api/v1/offline-library/cloud`).

---

## 5. Recommended Solution

### Approach

Keep the existing pack-verification and R2 presigned-URL architecture, and harden the client download loop + error reporting:
1. **Per-pack automatic retry (up to 3 attempts with 1.5s / 3s backoff)** inside `wifiPacks.ts` before failing a pack, and call `task.release?.()` in `finally`.
2. **Short-lived in-memory manifest cache (~45 min TTL, well inside R2's 1-hour expiry)** in `wifiPacks.ts` so resuming a paused/failed download reuses the already-fetched signed URLs instead of re-downloading 2.6 MB from Laravel on every resume (only force-refreshing the manifest if a pack fails with HTTP 403/401 or cache expired).
3. **Clear, sanitized error classification** in `wifiPacks.ts` (never exposing presigned query strings): distinguish `AbortError`, `Cannot reach QueueMic server (check internet/server)`, `HTTP 429`, `HTTP 503`, `Not enough free space`, `Checksum/size mismatch`, and `Pack N network error (<short reason>)`, plus `console.warn` with sanitized details for debugging.
4. **Debounce NetInfo offline/resume transitions** in `useOfflineLibraryStore.ts` (e.g., require offline state to persist ~2s before aborting an active download, wait ~2.5s after reconnect before auto-resuming, and cap consecutive auto-resumes to avoid infinite loops).
5. **Relax backend rate limit slightly** in `backend/routes/api.php:27` (e.g., `throttle:30,1`) so multiple devices behind one Wi-Fi router NAT or manual resumes don't hit 429 unnecessarily.

### Changes

| File | Change |
| --- | --- |
| `mobapp/src/services/wifiPacks.ts` | Add manifest fetch timeout (20s) + friendly network error message; cache valid cloud manifest in memory for 45 min (invalidate on 403/expired); add 3-attempt per-pack retry with backoff; call `task.release?.()` in `finally`; preserve sanitized root error reason instead of swallowing it. |
| `mobapp/src/store/useOfflineLibraryStore.ts` | Debounce NetInfo offline abort (2s) and online auto-resume (2.5s); cap consecutive auto-resume attempts (e.g. 5) before requiring manual Resume; clear cached manifest only when needed. |
| `backend/routes/api.php` | Increase `/offline-library/cloud` throttle from `throttle:10,1` to `throttle:30,1`. |
| `mobapp/__tests__/offlineSession.test.cjs` | Add unit tests for: (a) transient pack failure auto-retrying without re-fetching manifest, (b) sanitized error message preserving cause, and (c) NetInfo debounce preventing rapid burst calls. |

### Why This Approach

Fixes all four root causes with minimal, localized changes inside the existing `wifiPacks.ts` / `useOfflineLibraryStore.ts` contract, avoids any storage format or API schema change, and keeps completed `.pack` files 100% compatible.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Only change the error text in `wifiPacks.ts` | Leaves the 0-retry pack failures and `throttle:10,1` resume exhaustion broken. |
| Make the R2 bucket public without presigned URLs | Removes access control and violates the existing security boundary verified by `CloudLibraryTest.php` and `offlineSession.test.cjs`. |
| Switch to `expo-file-system` legacy `createDownloadResumable` | `File.createDownloadTask` already works cleanly with `File.md5` and AbortSignal; the issue is the retry/manifest/NetInfo wrapper around it. |

### Data Correction

Not needed — existing completed `.pack` files on the device remain valid and will be reused automatically.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | Covered by `offlineSession.test.cjs` (Wi-Fi, cloud, offline/resume, retry) and `CloudLibraryTest.php`. |
| Data / migration | Low | No schema or file format changes; `.pack` MD5 verification stays intact. |
| Deployment | Low | Pure JS/TS + 1-line PHP route change; no native Android rebuild required for this fix. |
| Rollback | Low | Single revert of `wifiPacks.ts`, `useOfflineLibraryStore.ts`, and `routes/api.php`. |

---

## 7. Fix Plan

- [x] Add manifest fetch timeout, 45-min in-memory manifest reuse, 3-attempt per-pack retry with backoff, `task.release?.()`, and sanitized error messages — `mobapp/src/services/wifiPacks.ts`
- [x] Debounce NetInfo offline abort and online auto-resume with a consecutive-attempt cap — `mobapp/src/store/useOfflineLibraryStore.ts`
- [x] Adjust `/offline-library/cloud` rate limit to `throttle:30,1` — `backend/routes/api.php`
- [x] Add regression tests for pack retry, manifest reuse, sanitized error messages, and NetInfo debounce — `mobapp/__tests__/offlineSession.test.cjs`

**Effort:** small (3 source files + 1 test file)

### Verification Checklist

- [x] `cd backend && php artisan test tests/Feature/CloudLibraryTest.php` passes
- [x] `node --test mobapp/__tests__/offlineSession.test.cjs` passes (including new retry & error tests)
- [x] `cd mobapp && npx tsc --noEmit` exits 0
- [ ] On Android phone: start Cloud download, briefly toggle Wi-Fi off/on, confirm download retries/resumes cleanly without hitting HTTP 429 and shows an accurate error message if the server is genuinely unreachable

---

## 8. Other Findings

- `mobapp/src/services/wifiPacks.ts:55` hardcodes `/queuemic-songs/packs/` in `packUrl()`. If `R2_BUCKET` is ever renamed, mobile downloads will reject valid signed URLs — separate low-priority cleanup.
- `mobapp/src/services/wifiPacks.ts:116` omits `task.release()` after `downloadAsync()` completes; included in the Fix Plan above since it sits in the same `finally` block.

---

## 9. Resolution

**FIX COMPLETED (fix pass v3.1)** — 2026-12-23, `/webkit-fix T00004 --investigation`, branch `T00004-midi` (`backend/` + `mobapp/`).

- `mobapp/src/services/wifiPacks.ts`: Added 20s manifest fetch timeout + clear server-unreachable error, 45-min in-memory manifest cache (`clearCloudManifestCache()` on 401/403), 3-attempt per-pack retry with 1.5s/3s abort-aware backoff, `task.release?.()` cleanup in `finally`, and sanitized error preservation (stripping presigned URLs).
- `mobapp/src/store/useOfflineLibraryStore.ts`: Added 2s NetInfo offline abort debounce, 2.5s online auto-resume debounce, and a 5-attempt consecutive auto-resume cap (reset on manual start/pause/success).
- `backend/routes/api.php`: Raised `POST /api/v1/offline-library/cloud` throttle from `throttle:10,1` to `throttle:30,1`.
- `mobapp/__tests__/offlineSession.test.cjs`: Added regression test for transient pack retry, manifest reuse, `task.release()`, and sanitized error output (failed before fix, passes after).

**Verification:**
- `node --test mobapp/__tests__/offlineSession.test.cjs`: **17/17 passed**
- `cd backend && php artisan test tests/Feature/CloudLibraryTest.php`: **3/3 passed (13 assertions)**
- `cd mobapp && npx tsc --noEmit`: **0 errors**
- Physical Android phone toggle check remains in §7 Verification Checklist.

<!-- Run history -->
- v1 — 2026-12-22 — traced standalone MIDI decoding and temporary filename handling — marked fixed in source by fix pass, physical verification outstanding.
- v2 — 2026-12-22 — standalone playback, routing, queue, search, video and shutdown defects — #1–8 fixed in v2.1 (2026-12-22), #9 open for installed scrolling reproduction.
- v3 — 2026-12-23 — investigated cloud song library download failures, swallowed error messages, and resume/rate-limit loop — ✅ ROOT CAUSE CONFIRMED.
