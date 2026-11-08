# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Investigation Type | Bug — test infrastructure |
| Severity | **MEDIUM** — no shipped behaviour is wrong, but AC-17 / NFR-02 / SC-03 cannot be verified while the measurement counts other threads' allocations |
| Affected Area | test infrastructure · `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` · `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` · `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` · Unity's `AllocatingGCMemoryConstraint` |
| Branch Analyzed | `R00001`, at `main`'s tip `2301c6c` (R00001 merged in PR #6), carrying the v3 partial fix (uncommitted) |
| Investigation Date | 2026-11-08 |
| Investigation Run | v5 — **root cause confirmed by controlled experiment.** Completes v4: of its two proposed mechanisms, the "previous frame" one stays refuted and the thread-filter one is now proven, isolated to a single line |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED

### Summary

`AllocatingGCMemoryConstraint` reports allocations made by **any thread** while the measured delegate ran, not allocations made by the delegate.

The constraint filters the shared `GC.Alloc` recorder to the current thread for the window, but then calls **`CollectFromAllThreads()` in its `finally`, before reading `sampleBlockCount`** (`AllocatingGCMemoryConstraint.cs:74-80`). Re-widening the filter before the read brings the other threads' samples into the number. A measurement taken on the main thread therefore fails whenever a worker thread — the job system, the asset pipeline, the Editor — happened to allocate during it.

This was proven by a controlled probe, not inferred. Holding everything else constant and changing only that one call took contamination from 133/3000 windows to **0/3000**.

### What this explains

- **A random control on a random frame, about one run in three.** The hit rate per window is tiny; the number of windows is not.
- **Five of six failures in `CodeReview06`.** Purely its window count. At the per-window probability implied by "one run in three" (p ≈ 5.9 × 10⁻⁵ over 6,900 windows per run), `CodeReview06`'s 6,000 windows should take **87.0%** of all failures; **83.3%** (5 of 6) were observed. v4 listed this asymmetry as unexplained; it is just arithmetic.
- **Why the v3 fixture fix helped but did not cure.** Its ~12,000 strings per run were allocated on the **main thread, inside the window**, so they were counted correctly. Removing them removed a real source; it could not remove the cross-thread one.
- **Why `SafeAreaAdapter`'s `[ExecuteAlways]` A/B "failed twice and passed 4/4".** Six samples from a measurement with a ~10⁻⁴-per-window false-positive rate and thousands of windows per run. The attribute's justification does not follow from that evidence (§8).

### What this means for the ACs

AC-17, NFR-02 and SC-03 are **not verified today** — the instrument is wrong, in the direction of false failures. No evidence of a real allocation regression was found in R00001's tap path. R00001's **AC-15 is unaffected**: it is touch size, and the `AC-15` named in this fixture is T00002's allocation criterion (corrected in verify v5; earlier runs of this report had the wider claim).

---

## 2. Issue Description

### Reported Symptom

`InputAllocationTests` fails with `Tapping <Control> allocated GC memory on frame <N>; AC-17 requires 0 B.` — a different control and frame every time. Six occurrences on 2026-11-08: `Slot_7` f97, `Potion_5` f226, `AutoButton` f8, joystick alpha fade f52, `Potion_7` f112, `Utility_Rest` f82.

### Expected vs Actual

- **Expected** (spec AC-17 / NFR-02 / SC-03): the new controls allocate 0 B per frame, and the test returns the same verdict on the same code.
- **Actual:** the verdict varies run to run on identical code, because the number it reads includes allocations from threads the test does not control.

### Steps to Reproduce

The intermittent symptom:

1. `cd shaiya-mobile`
2. `.\tools\run-tests.ps1 -Platform PlayMode -Filter '.*InputAllocationTests.*'`
3. Repeat. Roughly one run in three failed before the v3 fix.

The mechanism, deterministically (§3 Evidence): measure a delegate that cannot allocate, on the main thread, while a background thread allocates in a loop. The constraint reports allocations.

### When It Started

Not a regression. The constraint has always behaved this way; the suite passed whenever no worker thread allocated inside a sampled window. Adding R00001's `CodeReview06` — 20 windows per frame against the previous 1 — raised the windows per run from ~900 to ~6,900 and made a long-standing flaw visible.

### Investigation Type and Area

Bug (test infrastructure). PlayMode and EditMode fixtures plus Unity's test-framework constraint; no shipped code path.

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Result |
| --- | --- | --- |
| H1 | A regression from T00018's branch | **Ruled out** (v3). Nothing on that branch touches the input, joystick or HUD path |
| H2 | Stale `SourceAssetDB` / `ArtifactDB` locks in the shadow mirror | **Ruled out** (v3). Cleared; the next run failed anyway, at a different test |
| H3 | A genuine rare allocation in R00001's input code | **Ruled out as the cause of these failures.** The contamination is reproducible with a delegate that provably cannot allocate (cells B, C). Reading the tap path finds no allocating call. Not positively excluded for all time — that is what the fixed measurement is for |
| H4 | Ambient load from the owner's open Unity Editor | **Contributing, now explained.** It is one source of the worker-thread allocations H6 lets through |
| H5 | The fixture's own per-iteration allocations | **Real, fixed, not the cause** (v3). Main-thread garbage inside the window, correctly counted. An amplifier |
| H6 | The constraint's "previous frame" aggregation | **Refuted** (v4's own probe). `enabled = false` flushes, so the count is a window; measurements inside one frame are independent |
| H7 | **`CollectFromAllThreads()` before the read widens the count to every thread** | **CONFIRMED** (v5). Isolated to one line by controlled experiment |

### Root Cause

`AllocatingGCMemoryConstraint.ApplyTo` (`Library/PackageCache/com.unity.test-framework@ee3fe9477490/UnityEngine.TestRunner/Assertions/AllocatingGCMemoryConstraint.cs:53-81`) does this:

```csharp
recorder.enabled = false;            // :60  flush
recorder.FilterToCurrentThread();    // :63  scope the window to this thread
recorder.enabled = true;             // :66
try     { action(); }                // :70  the measured window
finally { recorder.enabled = false;  // :74  flush
          recorder.CollectFromAllThreads(); }   // :76  re-widen to every thread
return new AllocatingGCMemoryResult(this, original, recorder.sampleBlockCount);  // :80  read
```

`CollectFromAllThreads()` at `:76` executes **before** `sampleBlockCount` is read at `:80`, and the value read is no longer confined to the thread the filter at `:63` selected. The thread scoping is therefore undone before it is ever used.

### Evidence

Two probes, each 3,000 measurement windows per cell, run in PlayMode through `tools\run-tests.ps1` and deleted afterwards. The measured delegate in cells A–D and G is an empty static method that cannot allocate.

**Probe A — does another thread's allocation reach the measurement, and which line lets it in?** (2,916,517 background allocations)

| Cell | Measurement | Background thread | Windows flagged |
| --- | --- | --- | --- |
| A | the real constraint | idle | **0** / 3000 |
| B | the real constraint | allocating | **121** / 3000 (4.0%) |
| C | hand-rolled copy of `ApplyTo`, `CollectFromAllThreads()` **kept** | allocating | **133** / 3000 (4.4%) |
| D | the same copy, `CollectFromAllThreads()` **removed** — the only difference from C | allocating | **0** / 3000 |

A vs B isolates the background thread: a delegate that cannot allocate is reported as allocating only when another thread is busy. C vs D isolates the single call at `:76`: removing it, and nothing else, removes the contamination entirely.

**Probe B — does a measurement that keeps the filter still detect real allocation?** (1,773,693 background allocations). This guards against a "fix" that reports zero because it detects nothing — the silent failure mode fix pass 1 already had to defend against.

| Cell | Measurement | Delegate | Background | Detected |
| --- | --- | --- | --- | --- |
| E | read while filtered, restore **after** each read | allocates 64 B | idle | **3000** / 3000 |
| F | the same | allocates 64 B | allocating | **3000** / 3000 |
| G | the same | **quiet** | allocating | **51** / 3000 (1.7%) |

E and F: reading `sampleBlockCount` while the filter is still applied detects a real main-thread allocation in **every** window, with or without background load. Detection is not weakened.

G is the finding that shapes the fix: restoring the filter **once per measurement** still leaks 1.7%, against 0% in cell D, which never re-widens inside the loop. The restore must live outside the measured path, not in its `finally`.

**Unity's own API documentation** (`UnityEngine.CoreModule.xml`, 6000.6.7f1) — `FilterToCurrentThread`: "Configures the recorder to only collect data from the current thread." `CollectFromAllThreads`: "Configures the recorder to collect samples from all threads." `sampleBlockCount`: "Number of time Begin/End pairs was called during the previous frame."

### Cause Chain

1. A fixture measures a delegate with `Is.Not.AllocatingGCMemory()`.
2. `ApplyTo` scopes the shared `GC.Alloc` recorder to the main thread (`:63`) and opens the window (`:66`).
3. While the delegate runs, a worker thread — job system, asset pipeline, Editor — allocates. The recorder is filtered, so this is not the test's concern yet.
4. The `finally` calls `CollectFromAllThreads()` (`:76`), re-widening the recorder before anything has been read.
5. `sampleBlockCount` is read (`:80`) and now includes the worker thread's blocks.
6. The constraint reports that the delegate allocated. The fixture fails at whichever control the window belonged to.
7. With ~6,900 windows per run and p ≈ 5.9 × 10⁻⁵, about one run in three hits at least one, concentrated in the test with the most windows.

### Confidence

**High.** Reproduced deterministically and isolated to one line by a controlled A/B (cells C and D differ only in that call). The quantitative model independently reproduces the observed failure distribution: predicted 87.0% of failures in `CodeReview06`, observed 83.3%.

### Specification Check

No specification error. AC-17, NFR-02 and SC-03 state the right requirement; the instrument used to check them is wrong. No `/webkit-specify` run is needed.

One wording note, carried from v4 and still true: the spec says "0 B" while the API counts Begin/End **blocks**. At a budget of zero the two agree, so nothing is blocked today; a future non-zero budget would need the spec to say which it means.

---

## 4. Scope & Impact

### Affected Files

| File | Lines | Role |
| --- | --- | --- |
| `…/com.unity.test-framework@ee3fe9477490/UnityEngine.TestRunner/Assertions/AllocatingGCMemoryConstraint.cs` | 74-80 | **Root cause.** Third-party package code — read only, never edited or patched in place |
| `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` | 29-30, 98, 147, 216, 244 | Symptom surface. 6,900 of the project's measurement windows |
| `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` | ~183 | Second user of the constraint (`AC18_ResourceBarFormatting_AllocatesNothing`) |
| `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs` | — | Third user. EditMode, fewer windows, so least exposed |
| `Assets/Scripts/UI/SafeAreaAdapter.cs` | 9-13 | Carries a comment justifying `[ExecuteAlways]` with evidence from this measurement (§8) |

### Affected Data

None. No table, model or record is involved; the defect is confined to test measurement.

### Affected Endpoints and Views

None. No shipped code path changes behaviour, and no user-facing surface is affected.

### Dependencies

- All three fixtures above share the single process-wide recorder returned by `Recorder.Get("GC.Alloc")`. A shared helper changes all three at once, which is the intent.
- `Assets/Tests/Shared/` (`Tests.Shared.asmdef`) is already referenced by **both** `Tests.PlayMode.asmdef` and `Tests.EditMode.asmdef`, so a helper placed there reaches every user with no assembly change.
- `Tests.Shared` has no NUnit reference. Keeping the helper's signature `int BlocksOnThisThread(System.Action)` — returning a count, leaving assertions to each fixture — keeps it that way.

**Severity: MEDIUM.** No shipped behaviour is wrong and no user is affected. It costs a re-run roughly one time in three, it leaves AC-17 / NFR-02 / SC-03 unverified, and it has already produced one false engineering conclusion (§8).

---

## 5. Recommended Solution

### Approach

Stop using `AllocatingGCMemoryConstraint`, and measure through a small shared helper that keeps the thread filter applied **through the read**, restoring the shared recorder outside the measured path.

Cell D is the proven arrangement (0/3000 under 2.9M background allocations); cells E and F prove the read still detects real main-thread allocation 3000/3000. Cell G proves the restore must not sit in the per-measurement `finally`.

### Changes

**1. New `Assets/Tests/Shared/GcAllocMeasure.cs`** (namespace `ShaiyaMobile.Tests.Shared`):

```csharp
/// Number of GC.Alloc blocks <paramref name="action"/> caused ON THIS THREAD.
/// Unity's AllocatingGCMemoryConstraint cannot be used: it calls CollectFromAllThreads()
/// before reading the count, so another thread's allocations are reported as the
/// delegate's (R00001 investigation v5). Read while the filter is still applied.
public static int BlocksOnThisThread(System.Action action)
{
    Recorder recorder = Recorder.Get("GC.Alloc");
    recorder.enabled = false;
    recorder.FilterToCurrentThread();
    recorder.enabled = true;
    int blocks;
    try      { action(); }
    finally  { recorder.enabled = false; blocks = recorder.sampleBlockCount; }
    return blocks;      // NO CollectFromAllThreads() here — cell G: that alone leaks 1.7%
}

/// Call once from the fixture's TearDown, never between measurements.
public static void RestoreSharedRecorder() => Recorder.Get("GC.Alloc").CollectFromAllThreads();
```

**2. `Assets/Tests/PlayMode/Input/InputAllocationTests.cs`** — `AssertNoAlloc` calls `GcAllocMeasure.BlocksOnThisThread` instead of the resolved constraint; drop the `NoGcAlloc` field and the `NUnit.Framework.Constraints` / `UnityEngine.TestTools.Constraints` usings. Add a `[TearDown]` calling `RestoreSharedRecorder()`. Repoint `TheZeroAllocationCheck_StillFails_WhenSomethingReallyAllocates` at the new helper — it is the guard that the measurement still detects.

**3. `Assets/Tests/PlayMode/UI/HudAllocationTests.cs`** and **4. `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs`** — same substitution at their single call sites, each with the teardown restore.

### Why This Approach

- It fixes the cause: the count is read while it still means what the test wants.
- It is the smallest change that does so — no retries, no tolerance, no budget loosened, no sampling heuristics.
- It keeps the zero-allocation guarantee strict: cells E and F detect every real allocation.
- It is contained to test code. The Unity package is never patched.

### Alternatives Considered

| Alternative | Why not |
| --- | --- |
| Retry a failed window N times | Hides a real regression as readily as it hides the noise, and leaves the number meaningless. |
| Allow a small non-zero budget | Same objection, and it would need a spec change to define bytes vs blocks. |
| One measurement per frame instead of ~20 | v4's plan, written for the refuted "previous frame" mechanism. It would cut the failure rate by ~20× without fixing anything, and cost 20× the frames. |
| Quiesce the job system / asset pipeline during measurement | Not controllable from a test, and the Editor would still allocate. |
| Patch the Unity package | Lost on every package resolve, and it changes behaviour for all users of the constraint. |

### Data Correction

None required. No data was written or corrupted.

---

## 6. Risk Assessment

| Risk | Rating | Mitigation |
| --- | --- | --- |
| Regression: the new helper stops detecting real allocations | **Low** | Exactly what cells E and F measured (3000/3000, loaded and idle). `TheZeroAllocationCheck_StillFails_WhenSomethingReallyAllocates`, repointed at the helper, keeps it guarded in CI |
| The shared `GC.Alloc` recorder is left filtered to one thread | **Low** | Restored in each fixture's teardown. The constraint itself calls `FilterToCurrentThread()` on entry, so any later user re-scopes anyway |
| Tests that currently pass start failing, having been measured loosely | **Low–Medium** | The change makes the measurement *stricter about attribution* but *narrower in scope*, so false failures fall. A new failure is a real main-thread allocation and should be investigated, not tuned away |
| Data / migration | **None** | No data involved |
| Deployment | **None** | Test-only; no config, queue, cache or build-order concern |
| Rollback | **Low** | Revert the helper and the four call sites; no other code depends on them |

---

## 7. Fix Plan

- [ ] **1.** Add `Assets/Tests/Shared/GcAllocMeasure.cs` with `BlocksOnThisThread` and `RestoreSharedRecorder` as in §5. No asmdef change: `Tests.Shared` is already referenced by both test assemblies, and the helper needs no NUnit reference.
- [ ] **2.** `Assets/Tests/PlayMode/Input/InputAllocationTests.cs`: route `AssertNoAlloc` through the helper, delete the `NoGcAlloc` field and the two now-unused usings, add the teardown restore.
- [ ] **3.** Repoint `TheZeroAllocationCheck_StillFails_WhenSomethingReallyAllocates` at the helper, and confirm it still fails on an allocating delegate **before** moving on.
- [ ] **4.** `Assets/Tests/PlayMode/UI/HudAllocationTests.cs`: same substitution at `AC18_ResourceBarFormatting_AllocatesNothing`, plus the teardown restore.
- [ ] **5.** `Assets/Tests/EditMode/UI/FactionSelectionLayoutTests.cs`: same substitution, plus the teardown restore.
- [ ] **6.** While fixing the messages, qualify the cross-ticket AC ids they cite (verify v5 Improvement #1): `T00002 AC-15` in the two joystick tests, `R00001 AC-17` in the others, `T00003 AC-18` in `HudAllocationTests`.
- [ ] **7.** Commit the uncommitted v3 fixture improvements together with this change (verify v5 Improvement #2) — they are currently only in the working tree.
- [ ] **8.** Re-test the `SafeAreaAdapter` `[ExecuteAlways]` A/B on the fixed measurement and correct or remove the comment at `SafeAreaAdapter.cs:9-13` (§8). If the attribute proves unnecessary, that is **a separate ticket**, not part of this fix.

**Effort:** ~1–1.5 hours, most of it in step 9's repeat runs.

### Verification Checklist

- [ ] `.\tools\run-tests.ps1 -Platform Both -Fast` passes (baseline before this change: EditMode 444/444, PlayMode 154/157 with 3 T00018 demo-server tests skipped).
- [ ] `TheZeroAllocationCheck_StillFails_WhenSomethingReallyAllocates` fails on a genuinely allocating delegate — the measurement still detects.
- [ ] **9. Ten consecutive green runs** of `.\tools\run-tests.ps1 -Platform PlayMode -Filter '.*InputAllocationTests.*'`. This is the confirmation: at the pre-fix rate, ten clean runs in a row had a probability of about 1.7%.
- [ ] At least one of those ten run with the Unity Editor open and busy, the condition H4 describes.
- [ ] `HudAllocationTests` and `FactionSelectionLayoutTests` still pass.
- [ ] AC-17 can then be graded on evidence again: re-run `/webkit-verify R00001`, whose v5 report has it UNVERIFIED.

---

## 8. Other Findings

- **`SafeAreaAdapter`'s `[ExecuteAlways]` justification is unsupported and must be re-tested.** `SafeAreaAdapter.cs:9-13` keeps the attribute because removing it (T00018 code-review v1 #2) "failed R00001's AC-17 twice and passed 4/4 when restored". Six samples from a measurement with a false-positive rate of ~10⁻⁴ per window and thousands of windows per run do not support that conclusion; the two failures are as likely to have been worker-thread noise. Step 8 re-runs the A/B. If the attribute turns out to be unnecessary, that is its own ticket — this investigation does not change shipped code.
- **The same defect affects every other user of the constraint**, in this project and in general. `HudAllocationTests` and `FactionSelectionLayoutTests` are in scope of the fix above; any new zero-allocation test should use the helper rather than `Is.Not.AllocatingGCMemory()`.
- **Worth reporting upstream.** The constraint's thread scoping is undone before it is read, which makes it unreliable in any project with background-thread allocation. Not actionable here beyond avoiding it.

---

## 9. Resolution

**Open — not fixed yet.** The root cause is confirmed and the fix plan in §7 is ready to apply with `/webkit-fix R00001 --investigation`. No application code, data or package was changed by this investigation; both probes were deleted after their runs and `git status` is as it was before.

<!-- Run history -->
- v1 — 2026-10-31 — page badge label allocated on every tap (AC-17). Root cause: Editor-only `char[]` + `string` copy inside `TMP_Text.SetCharArray` (`TMP_Text.cs:3053-3055`). Fixed by `/webkit-fix R00001 --investigation` (committed in `3e09a89`): cached per-page strings assigned through `TMP_Text.text`, and the page-badge AC-17 test un-ignored; 2/4 `InputAllocationTests` failing before, EditMode 101/101 and PlayMode 57/57 after. — ✅ ROOT CAUSE CONFIRMED, Fixed
- v2 — 2026-10-31 — target level label contrast: `CardPalette.TargetAccent` was 4.43:1 against its white label and was never in `LabelBearingSurfaces`. Fixed by darkening the token to `(0.80, 0.22, 0.22)` (5.01:1) and registering it. — ✅ ROOT CAUSE CONFIRMED, Fixed
- v3 — 2026-11-08 — the fixture is nondeterministic (6 random control/frame failures; pass, pass, fail on one unchanged tree). Blamed the fixture's own ~12,000 per-run allocations inside the measurement loop. That fix was applied and is kept; v5 confirms it was a real amplifier on the main thread, not the cause. — ⚠ PROBABLE ROOT CAUSE, partially fixed
- v4 — 2026-11-08 — proposed two mechanisms: (1) `sampleBlockCount` reporting the previous frame, and (2) `CollectFromAllThreads()` defeating the thread filter. Its own Step 1 probe refuted (1) and never tested (2). — ⚠ PROBABLE ROOT CAUSE, superseded
