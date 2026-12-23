# Webkit Refactor Record

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (queuemic) |
| Branch | `T00004-midi` (`mobapp/`) |
| Refactor Goal | Extract duplicated cancellable orientation lock/unlock lifecycle from `useAutoLandscapeFullscreen.ts` into a pure, unit-tested helper |
| Source | `code-review.md` Finding #3 |
| Refactor Date | 2026-12-22 |
| Refactor Run | v1 — initial extraction and characterization testing |

---

## 1. Summary

### Refactor Status

✅ BEHAVIOR PRESERVED

### Summary

Extracted the duplicated `ScreenOrientation.lockAsync(...).catch().finally(setTimeout(...))` branches in `mobapp/src/hooks/useAutoLandscapeFullscreen.ts` into a single pure, unit-tested helper `scheduleOrientationSync()` in `mobapp/src/utils/orientationLifecycle.cjs`, preserving identical enter/exit delays (2500 ms / 1500 ms), immediate unlock when already in target orientation, and async cancellation semantics. All 38 Node unit tests (including 4 new characterization tests), TypeScript typecheck (`tsc --noEmit`), and ESLint pass with 0 errors.

---

## 2. Scope

- **In scope:** `mobapp/src/hooks/useAutoLandscapeFullscreen.ts`, new pure helper `mobapp/src/utils/orientationLifecycle.cjs`, and characterization test suite `mobapp/__tests__/orientationLifecycle.test.cjs`.
- **Out of scope:** Callers (`HostPlayerScreen.tsx:103`, `GuestRoomScreen.tsx:93`) — hook signature and behavior are unchanged; all other files in `mobapp/` and `backend/`.

---

## 3. What Moved Where

| Before | After | Why |
| --- | --- | --- |
| `mobapp/src/hooks/useAutoLandscapeFullscreen.ts:36-78` duplicated `lockAsync` + `setTimeout` + `cancelled` branches | `mobapp/src/utils/orientationLifecycle.cjs` (`scheduleOrientationSync`) | Removes duplicated async timer cleanup logic (`system-awareness.md` §4) and matches the repo's pure `.cjs` testable-helper pattern (`midiTimeline.cjs`, `midiParser.cjs`, `offlineRoom.cjs`) |

---

## 4. Duplication Removed

| Removed Copy | Replaced By | Coverage Check |
| --- | --- | --- |
| Duplicated `lockAsync(LANDSCAPE)` (2500 ms) and `lockAsync(PORTRAIT_UP)` (1500 ms) `.catch().finally(setTimeout)` blocks in `useAutoLandscapeFullscreen.ts` | Single `lockThenUnlock(lockFn, delayMs)` inside `scheduleOrientationSync()` (`mobapp/src/utils/orientationLifecycle.cjs`) | 4 characterization tests in `mobapp/__tests__/orientationLifecycle.test.cjs` pin enter (2500 ms), exit (1500 ms), already-aligned unlock, and pre-settlement cancellation |

---

## 5. Regression Evidence

| Check | Command | Before | After |
| --- | --- | --- | --- |
| Characterization tests | `node --test __tests__/orientationLifecycle.test.cjs` | PASS (4/4) | PASS (4/4) |
| Full mobile Node suite | `node --test __tests__/*.test.cjs` | PASS (34/34) | PASS (38/38) |
| Frontend typecheck | `npm run typecheck` (`tsc --noEmit`) | PASS (0 errors) | PASS (0 errors) |
| ESLint on target | `npx eslint src/hooks/useAutoLandscapeFullscreen.ts` | PASS (0 errors, 0 warnings) | PASS (0 errors, 0 warnings) |

- **API payloads:** N/A — no endpoint touched.
- **Behavior change:** None — identical orientation lock targets, unlock delays (2500 ms / 1500 ms), and cancellation behavior; both callers (`HostPlayerScreen.tsx:103`, `GuestRoomScreen.tsx:93`) keep the exact same `useAutoLandscapeFullscreen()` signature.
- **Unverified areas:** Physical device rotation feel (verified as part of `TASK-11` / `SA-11` manual device pass).

---

## 6. Files Changed

- **Modified:** `mobapp/src/hooks/useAutoLandscapeFullscreen.ts`
- **Added:** `mobapp/src/utils/orientationLifecycle.cjs`, `mobapp/__tests__/orientationLifecycle.test.cjs`
- **Deleted:** None

---

## 7. Deliberately Not Done

- Did not alter `usePlaybackStore` fullscreen state or `HostPlayerScreen` / `GuestRoomScreen` rotation handlers — out of scope for `code-review.md` Finding #3.

<!-- Run history -->
