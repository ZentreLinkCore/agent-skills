# Task Tracker — Offline Karaoke Improvements and User Flow

## Metadata

| Field        | Value                                               |
| ------------ | --------------------------------------------------- |
| Ticket       | T00006 (queuemic)                                   |
| Feature      | Offline Karaoke Improvements and User Flow          |
| Branch       | `T00006`                                            |
| Spec         | [spec.md](spec.md) — version 1.1, status Done       |
| Plan         | [plan.md](plan.md) — revision 3, status Done        |
| Last Updated | 2026-12-24 by `/webkit-summarize T00006`            |

---

## 1. Progress

| Stage         | File              | Last Run   | Result                                                                                                                                                                                                                          |
| ------------- | ----------------- | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Specify       | spec.md · plan.md | 2026-12-24 | Spec v1.1 In Review · plan rev 3, 18 tasks (amended per verify.md Case 2)                                                                                                                                                       |
| Implement     | plan.md           | 2026-12-24 | 18/18 tasks (92/92 Node, tsc 0, eslint 0/0; TASK-12 MT-01..MT-20 confirmed on Android hardware)                                                                                                                                |
| Verify        | verify.md         | 2026-12-24 | v2.2 — ✅ PASS (35/35 AC met; all manual hardware checks MT-01..MT-20 confirmed)                                                                                                                                                |
| Code review   | code-review.md    | 2026-12-24 | v2.1 — APPROVED (after fix pass v2.1)                                                                                                                                                                                           |
| Design review | design-review.md  | —          | —                                                                                                                                                                                                                               |
| Manual test   | test-cases.md     | —          | —                                                                                                                                                                                                                               |
| Investigation | investigation.md  | 2026-12-24 | v2.1 — ✅ ROOT CAUSE CONFIRMED (after fix pass v2.1)                                                                                                                                                                            |
| Fix           | code-review.md    | 2026-12-24 | Findings #1–#4 fixed (`failoverCandidates` leave preservation + 401 health probe, shared `standaloneRecovery.ts` & `normalizeStandaloneMember`, `commitLocalPackImport`, Kotlin `revokeWsToken`; 91/91 Node, tsc 0, eslint 0/0) |

**Done:** 18/18 tasks · 4/4 required findings fixed

**Next step:** Ticket Done — commit & merge branch `T00006` (future sessions start from `summary.md`)

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Create centralized Online Mode feature flag
- [x] TASK-02 — Extend `OfflineLibrarySetup` navigation params for post-setup continuation

### Component implementation

- [x] TASK-03 — Complete standalone automatic playback idle transitions and clean room teardown
- [x] TASK-04 — Default `useOfflineStore` to standalone mode and preserve nickname on `clearAuth`
- [x] TASK-05 — Guard online startup version check, Echo/Reverb, and SplashScreen session check
- [x] TASK-06 — Report per-song download progress (`totalSongs`, `completedSongs`, `remainingSongs`) in `wifiPacks.ts`
- [x] TASK-07 — Add library validation, updated entry gate, and Direct Import validation summary
- [x] TASK-13 — (v1.1) Implement standalone Guest Next sync, live Party Members tracking, and `deviceUuid` deduplication
- [x] TASK-14 — (v1.1) Implement standalone two-phase Host Transfer, Automatic Host Failover, and LAN NIC IP ranking
- [x] TASK-15 — (v1.1) Implement Offline Host & Guest Session Recovery with configurable 5-minute expiration

### Integration

- [x] TASK-08 — Redesign `OfflineLibrarySetupScreen` with song progress, retry/resume, and Direct Song Import
- [x] TASK-09 — Wire library gate, post-setup nickname gate, and Online Mode toggle visibility in `HomeScreen`
- [x] TASK-10 — Enforce Offline Standalone UI and guard online room checks in `CreateRoomScreen` and `JoinRoomScreen`
- [x] TASK-16 — (v1.1) Integrate v1.1 UI flows (collapsible pack import, retained Room Code + Rejoin, Resume banners, Guest Next/Leave, Party Members, and `SettingsScreen` lint fix)
- [x] TASK-17 — (v1.1) Set initial beta release version (`1.0.0`, `versionCode: 1`, `buildNumber: "1"`)

### Validation

- [x] TASK-11 — Run full automated test suite, typecheck, and lint
- [x] TASK-18 — (v1.1) Run full v1.1 automated test suite, typecheck, and 0-error ESLint across all changed files
- [x] TASK-12 — Verify complete offline karaoke flow on actual Android build (`MT-01`..`MT-20`)

---

## 3. Findings to Fix

- [x] `verify.md` · Finding #1 (REQUIRED FIX) — `JoinRoomScreen.tsx:464-650` keeps 6-slot Room Code entry visible when `ONLINE_MODE_ENABLED === false` (`FR-02`, `AC-07`; Case 2 candidate) — already resolved 2026-12-24 (`spec.md` v1.1)
- [x] `verify.md` · Finding #2 (REQUIRED FIX) — `OfflineLibrarySetupScreen.tsx:332` calls pack-only `importPackLibrary()` instead of `generateLibrary()`, rejecting `.mid`/`.midi`/`.kar` and `catalog.json` folders (`FR-05`, `AC-18`, `AC-19`; Case 2 candidate) — already resolved 2026-12-24 (`spec.md` v1.1)
- [x] `verify.md` · Finding #3 (REQUIRED FIX) — `SettingsScreen.tsx:60,209` triggers 6 ESLint `react-hooks/refs` errors failing `SC-05` — fixed 2026-12-24
- [x] `verify.md` · Finding #4 (REQUIRED FIX) — Branch `T00006` includes un-specified Offline Party Room Management / Host Transfer / Auto-Failover / Session Recovery features and `1.3.0` → `1.0.0` version reset outside `spec.md` v1.0 (§4, §8, §14; Case 2 candidate) — already resolved 2026-12-24 (`spec.md` v1.1)

**Optional, not scheduled:** None (`verify.md` Improvements #1–#3 and `code-review.md` v2 Findings #1–#4 all applied 2026-12-24)

---

## 4. Waiting On

None — all 18/18 plan tasks, 35/35 acceptance criteria, automated suites (`92/92`), and Android hardware checks (`MT-01`..`MT-20`) are complete. Ticket closed as `Done`.

---

## 5. Activity Log

- 2026-12-24 · `/webkit-summarize T00006` · summary.md v1 (45 files changed, 9 decisions, 0 open items) · spec Done
- 2026-12-24 · Manual verification confirmed · User confirmed all Android hardware checks (`MT-01`..`MT-20`) passed; ticked `TASK-12` (`18/18`), updated `verify.md` v2.2 → ✅ PASS (`35/35` AC), and closed `spec.md` & `plan.md` → `Done`

- 2026-12-24 · `/webkit-refactor T00006` · Consolidated remaining `standaloneHost.ts` `toRoomMember()` copy into shared `normalizeStandaloneMember()` with characterization test (`92/92` Node tests, tsc 0, eslint 0/0) · refactor.md → ✅ BEHAVIOR PRESERVED
- 2026-12-24 · `/webkit-fix T00006 --code-review` · Fixed Findings #1–#4 (preserved `failoverCandidates` on leave + 401 failover health probe, extracted `standaloneRecovery.ts` & `normalizeStandaloneMember`, extracted `commitLocalPackImport`, added Kotlin `revokeWsToken`; 91/91 Node tests, tsc 0, eslint 0 errors / 0 warnings) · code-review.md → APPROVED (after fix pass v2.1)
- 2026-12-24 · `/webkit-code-review T00006` · Full branch diff review v2 (41 files, +5976/-422): 0 CRITICAL, 0 HIGH, 3 MEDIUM, 1 LOW · code-review.md → APPROVED WITH COMMENTS
- 2026-12-24 · `/webkit-fix T00006 --verify` · Applied user-named Improvements #1–#3 (offline HomeScreen feature copy, `@internal` legacy mark on `generateLibrary()`, cleared all 14 ESLint warnings → 0 errors / 0 warnings, tsc 0, 90/90 Node tests) · verify.md → ✅ PASS (5 AC pending manual check) (after fix pass v2.1)
- 2026-12-24 · `/webkit-verify T00006` · Full spec verification v2 against `spec.md` v1.1 (30/35 AC met, 5 pending manual Android check, 0 BLOCKER, 0 REQUIRED FIX, 3 IMPROVEMENT; 90/90 Node tests, tsc 0, eslint 0) · verify.md → ✅ PASS (5 AC pending manual check)
- 2026-12-24 · `/webkit-fix T00006 --verify` · Fixed Finding #3 (`SettingsScreen.tsx:60` `useState` `Animated.Value` → ESLint 0 errors, tsc 0, 90/90 Node tests), marked Findings #1/#2/#4 already resolved by `spec.md` v1.1, and ticked `TASK-13`..`TASK-18` · verify.md → ✅ PASS (5 AC pending manual check) (after fix pass v1.1)
- 2026-12-24 · `/webkit-specify T00006` · Major amendment to spec v1.1 (`In Review`) and plan rev 3 (18 tasks, 38 files) per `verify.md` Case 2 findings: retained 6-slot Room Code on `JoinRoomScreen`, collapsible pack-only Direct Import, Offline Party Room Management (`FR-08`–`FR-12`, `AC-28`–`AC-34`, `MT-15`–`MT-20`), beta `1.0.0` versioning (`FR-13`, `AC-35`), and `SettingsScreen` ESLint fix task (`TASK-16`) · spec In Review, plan In Progress
- 2026-12-24 · `/webkit-verify T00006` · Full spec verification v1 (19/27 AC met, 2 not met, 1 partial, 5 pending manual check; 0 BLOCKER, 4 REQUIRED FIX, 3 IMPROVEMENT; Case 1 Minor correction applied to spec §5/§6/§12/§16; Case 2 flagged for `/webkit-specify`) · verify.md → ⚠ PASS WITH FIXES
- 2026-12-24 · `/webkit-fix T00006 --investigation` · Applied investigation v2 Fix Plan steps 1–9 (LAN IP ranking, verified `remoteIp` transfer target, stale listener detachment, generation-scoped `useEchoRoom` host guard, `LocalWsClient` pong timeout, faster failover delays, `failoverCandidates` guest rejoin fallback; 90/90 Node tests, tsc 0, eslint 0) · investigation.md → ✅ ROOT CAUSE CONFIRMED (after fix pass v2.1)
- 2026-12-24 · `/webkit-implement T00006` · Implemented TASK-01–TASK-11 (11/12 tasks, 79/79 Node tests, tsc 0, eslint 0, MINOR bump 1.4.0); TASK-12 Android hardware check pending · plan In Progress
- 2026-12-24 · `/webkit-specify T00006` · Plan-only sync to rev 2 from `context.md` v2 and `investigation.md` v1.1 fix (`spec.md` v1.0 unchanged) · plan Ready
- 2026-12-24 · `/webkit-context T00006` · Re-mapped context v2 on branch `T00006` after investigation v1.1 fix and spec v1.0 · context.md → v2
- 2026-12-24 · `/webkit-code-review T00006` · Reviewed investigation fix diff (5 files, +167/-5) · code-review.md → v1 APPROVED
- 2026-12-24 · `/webkit-fix T00006 --investigation` · Fixed standaloneHost `'buffering'` overwrite deadlock + regression test + PATCH bump 1.3.1 · investigation.md → ✅ ROOT CAUSE CONFIRMED (after fix pass v1.1)
- 2026-12-24 · `/webkit-specify T00006 Offline Karaoke Improvements and User Flow` · Created spec v1.0 and plan rev 1 (12 tasks, 24 files) from context.md v1 · spec Draft
