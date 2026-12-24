# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (queuemic) |
| Branch | `T00006` (base `main`, 41 files changed, +5976/-422 lines) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-12-24 |
| Review Run | v2.1 — fix pass 2026-12-24 by /webkit-fix: Findings #1–#4 fixed (user-named); not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v2.1)

### Summary

Fix pass v2.1 (2026-12-24): Findings #1–#4 fixed by `/webkit-fix` and verified (`tsc --noEmit` 0 errors, ESLint 0 errors / 0 warnings across all changed and new files, `91/91` Node tests passing including new regression test). The branch is well-structured, passes all static and automated checks (`tsc --noEmit` 0 errors, ESLint 0 errors / 0 warnings, 90/90 Node tests passing), and handles concurrency, listener cleanup, security boundaries, and atomic disk writes cleanly across the offline karaoke and host-migration lifecycle. No CRITICAL or HIGH defects were found; three MEDIUM findings (dropping `failoverCandidates` on explicit guest leave, duplicated guest rejoin/member-normalization logic across `HomeScreen`/`JoinRoomScreen`, and duplicated pack-commit logic inside `useOfflineLibraryStore`) plus one LOW cleanup (`allowedWsTokens` pruning in `LocalHttpWsServer.kt`) are recommended for follow-up.

---

## Changed Areas

- **Frontend:** Feature toggle (`featureFlags.ts`), offline defaults & persistence (`useOfflineStore.ts`, `useAuthStore.ts`, `offlinePersistence.ts`, `useOfflineLibraryStore.ts`, `wifiPacks.ts`, `offlineLibrary.cjs`), standalone playback & party room orchestration (`standaloneHost.ts`, `standaloneQueue.cjs`, `standaloneRouter.cjs`, `standaloneProtocol.cjs`, `localWsClient.ts`, `useEchoRoom.ts`, `MidiPlayer.tsx`, `playbackApi.ts`, `roomApi.ts`, `navigationRef.ts`, `navigation/types.ts`, `types/index.ts`), screens & modals (`SplashScreen.tsx`, `HomeScreen.tsx`, `OfflineLibrarySetupScreen.tsx`, `CreateRoomScreen.tsx`, `JoinRoomScreen.tsx`, `HostPlayerScreen.tsx`, `GuestRoomScreen.tsx`, `SettingsScreen.tsx`, `MemberListSheet.tsx`, `TransferHostModal.tsx`), and startup version guard (`versionChecker.ts`).
- **Backend:** None (`backend/` clean; reuses `POST /api/v1/offline-library/cloud`).
- **Database:** None (local JSON catalog + `AsyncStorage` persistence only).
- **Other:** Native Android server IP ranking (`LocalHttpWsServer.kt`), beta release versioning (`app.json`, `package.json`, `CHANGELOG.md`, `.gitignore`), and automated tests (`featureFlags.test.cjs`, `localWsClient.test.cjs`, `offlineLibrary.test.cjs`, `offlineSession.test.cjs`, `standaloneHost.test.cjs`, `standaloneQueue.test.cjs`).

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

#### Finding #1

- **Finding:** State persistence — `GuestRoomScreen.handleLeave()` overwrites saved guest session without preserving `failoverCandidates`
- **File:** [`mobapp/src/screens/GuestRoomScreen.tsx`](file:///d:/herd/queuemic/mobapp/src/screens/GuestRoomScreen.tsx#L254-L270)
- **Line:** 254–270
- **Issue:** While connected, `useEchoRoom` stores `failoverCandidates` into `queuemic_standalone_session_v1` via `updateStandaloneGuestFailoverCandidates()`. When the guest taps Leave, `handleLeave()` calls `saveStandaloneGuestSession(...)` without supplying `failoverCandidates`, overwriting the stored record and clearing the candidate list. Additionally, because `handleLeave()` calls `roomApi.leaveRoom(roomCode)` (which revokes `token` on the host), `probeGuestFailoverCandidates()` (`mobapp/src/services/standaloneHost.ts:908-928`) would also skip a migrated candidate on `401` (`if (!res.ok) continue`) rather than triggering PIN + `deviceUuid` rejoin. If the host transfers or fails over after the guest explicitly tapped Leave, **Rejoin Party Room** cannot discover the new host.
- **Recommendation:** Merge/preserve any existing `failoverCandidates` inside `saveStandaloneGuestSession()` when `input.failoverCandidates === undefined` (for matching `roomCode`), and in `probeGuestFailoverCandidates()` detect a `401` response from an active room candidate (or probe `/api/v1/health` matching `room_code`) so `HomeScreen`/`JoinRoomScreen` can transparently rejoin via saved `pin` + `deviceUuid`.
- **Resolution:** ✅ FIXED — 2026-12-24, `/webkit-fix`: Preserved existing `failoverCandidates` inside `saveStandaloneGuestSession()` (`mobapp/src/store/offlinePersistence.ts:128-156`) and updated `probeGuestFailoverCandidates()` (`mobapp/src/services/standaloneHost.ts:893-956`) + `rejoinStandaloneGuestSession()` (`mobapp/src/services/standaloneRecovery.ts:116-188`) to verify `/api/v1/health` `room_code` on `401` and transparently rejoin with saved PIN + `deviceUuid`. Test: `mobapp/__tests__/standaloneHost.test.cjs` ("saveStandaloneGuestSession preserves failoverCandidates on leave, probe flags 401 PIN rejoin, and revokeLocalWsToken prunes old tokens") passes (`91/91`).

#### Finding #2

- **Finding:** Maintainability / duplication — Standalone guest rejoin & member normalization logic duplicated across `HomeScreen` and `JoinRoomScreen`
- **File:** [`mobapp/src/screens/HomeScreen.tsx`](file:///d:/herd/queuemic/mobapp/src/screens/HomeScreen.tsx#L271-L415)
- **Line:** 271–415 (duplicated in [`mobapp/src/screens/JoinRoomScreen.tsx`](file:///d:/herd/queuemic/mobapp/src/screens/JoinRoomScreen.tsx#L235-L350))
- **Issue:** ~110 lines of standalone guest recovery (`startStandaloneSession` → `GET /snapshot` → queue/member/playback hydration → `401` PIN rejoin → `probeGuestFailoverCandidates` fallback) are duplicated between `HomeScreen.handleResumeStandalone()` and `JoinRoomScreen.handleRejoinStandalone()`, violating `.agents/rules/conditional/system-awareness.md §4` (No duplicate logic). Similarly, `RoomMember` camel/snake normalization is repeated inline in `HomeScreen.tsx`, `JoinRoomScreen.tsx`, `useEchoRoom.ts`, and `standaloneHost.ts`.
- **Recommendation:** Extract a single `rejoinStandaloneGuest(saved)` service helper (e.g., alongside `standaloneHost.ts` or in `offlinePersistence.ts`) and a shared `normalizeStandaloneMember()` helper in `mobapp/src/utils/normalizer.ts`, and call both from `HomeScreen` and `JoinRoomScreen`.
- **Resolution:** ✅ FIXED — 2026-12-24, `/webkit-fix`: Added shared `normalizeStandaloneMember()` in `mobapp/src/utils/normalizer.ts:4-17` and extracted `rejoinStandaloneGuestSession()` into `mobapp/src/services/standaloneRecovery.ts:1-188`; removed duplicated rejoin/member normalization blocks from `HomeScreen.tsx`, `JoinRoomScreen.tsx`, and `useEchoRoom.ts`. Check: `tsc --noEmit` exits `0`, ESLint exits `0` (`0` errors, `0` warnings), `91/91` Node tests pass.

#### Finding #3

- **Finding:** Maintainability / duplication — Pack import catalog-commit logic duplicated between `importPackLibrary()` and `@internal generateLibrary()`
- **File:** [`mobapp/src/store/useOfflineLibraryStore.ts`](file:///d:/herd/queuemic/mobapp/src/store/useOfflineLibraryStore.ts#L342-L565)
- **Line:** 342–455 and 476–565
- **Issue:** Both `importPackLibrary()` and the `importLocalPackFolder()` branch inside `@internal generateLibrary()` repeat ~85 lines of identical `importLocalPackFolder` validation, double-buffered `wifiSlot` chunked catalog writing, `saveMeta()`, and `importSummary` state updates, differing only in `midiFolderName` (`'Local Song Packs'` vs `'USB Packs'`). Violates `.agents/rules/conditional/system-awareness.md §4`.
- **Recommendation:** Extract a single private helper (e.g., `commitPackImportResult(...)`) inside `useOfflineLibraryStore.ts` used by both `importPackLibrary()` and `generateLibrary()`.
- **Resolution:** ✅ FIXED — 2026-12-24, `/webkit-fix`: Extracted `commitLocalPackImport()` in `mobapp/src/store/useOfflineLibraryStore.ts:183-256` and delegated both `importPackLibrary()` and `@internal generateLibrary()` to it. Check: `mobapp/__tests__/offlineSession.test.cjs` and full suite (`91/91`) pass, `tsc --noEmit` `0`, ESLint `0/0`.

### LOW

#### Finding #4

- **Finding:** Resource hygiene — Revoked/replaced guest tokens remain in Kotlin `allowedWsTokens` until server `stop()`
- **File:** [`mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/LocalHttpWsServer.kt`](file:///d:/herd/queuemic/mobapp/modules/local-host-server/android/src/main/java/expo/modules/localhostserver/LocalHttpWsServer.kt#L200-L265)
- **Line:** 200, 252–265
- **Issue:** When a guest leaves or reconnects with a rotated token, `standaloneQueue.cjs` revokes the old token and `standaloneHost.ts:388` rejects any subsequent `onWsConnected` call (`!this.room.verifyMember(client.token).ok`), preventing data access. However, `LocalHttpWsServer.allowedWsTokens` never removes revoked tokens until `stop()`, allowing an old token to pass the Kotlin 101 handshake before JS immediately closes it.
- **Suggestion:** Add a `revokeWsToken(token: String)` method on `LocalHttpWsServer` (and bridge function `revokeLocalWsToken`) called from `standaloneHost.closeClientsForToken()` so revoked tokens are rejected with HTTP `401` directly in Kotlin.
- **Resolution:** ✅ FIXED — 2026-12-24, `/webkit-fix`: Added `revokeWsToken(token: String)` in `LocalHttpWsServer.kt:258-262`, registered `Function("revokeWsToken")` in `LocalHostServerModule.kt:251-253`, exported `revokeLocalWsToken()` in `modules/local-host-server/index.ts:140-142`, and invoked it in `standaloneHost.closeClientsForToken()` (`mobapp/src/services/standaloneHost.ts:195`). Test: `mobapp/__tests__/standaloneHost.test.cjs` asserts replaced and left tokens are pruned from `allowedTokens` (`91/91` passing).

### INFO

- **Observation:** Reviewed all 31 changed `mobapp/src/` files, `LocalHttpWsServer.kt`, and manifest/version files (`app.json`, `package.json`, `CHANGELOG.md`). Test files (`mobapp/__tests__/*.test.cjs`, 6 files) and `mobapp/.gitignore` were validated via full execution (`90/90` passing, `0` TS errors, `0` ESLint errors / `0` warnings) rather than line-by-line style review.

---

## Positive Feedback

- **Atomic two-phase host migration & race prevention (`standaloneHost.ts:650-795,941-1215`, `useEchoRoom.ts:56-73`):** Separating `prepareAdoptHostedRoom()` (`activate` / `rollback`) from old-host commitment, preferring verified LAN `remoteIp` over client-reported NICs, resolving the HTTP transfer promise before bumping `session().generation`, detaching stale listeners via `detachServerListeners()`, and guarding `useEchoRoom` cleanup by `generation` cleanly eliminate split-brain and Axios abort races.
- **Native Hotspot/Wi-Fi NIC ranking (`LocalHttpWsServer.kt:48-90`):** Prioritizing hotspot (`swlan*`/`ap*`/`softap*`/`wlan1` = `110`) over Wi-Fi (`wlan0` = `100`) and excluding `p2p`/`dummy`/`tun`/`rmnet`/`ccmni` directly addresses Dual-STA/AP Android devices without requiring extra permissions.
- **Strict security boundaries (`wifiPacks.ts:62-77,132-140`, `standaloneProtocol.cjs:18-115`, `standaloneQueue.cjs:349-373,736-785`):** R2 HTTPS host allowlist + exact size/MD5 verification before atomic `.part` swap, RFC 1918 LAN IPv4 enforcement, owner-only queue deletion IDOR checks, and non-token public snapshots are cleanly isolated in pure, heavily tested modules.
- **Zero-warning static quality & fast unit coverage:** All 41 changed files pass `tsc --noEmit` (`0` errors), ESLint (`0` errors, `0` warnings), and `90/90` deterministic Node tests in `< 6s`.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings.

<!-- Run history -->
- v1 — 2026-12-24 — `investigation.md` v1 fix diff (5 files, +167/-5): 0 findings — APPROVED
- v2 — 2026-12-24 — full branch diff review (41 files, +5976/-422): 0 CRITICAL, 0 HIGH, 3 MEDIUM, 1 LOW — APPROVED WITH COMMENTS
