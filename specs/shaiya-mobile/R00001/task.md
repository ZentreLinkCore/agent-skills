# Task Tracker — Combat Action Wheel & HUD Layout Redesign

## Metadata

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Feature | Combat Action Wheel & HUD Layout Redesign |
| Branch | `R00001` |
| Spec | [spec.md](./spec.md) — version 1.2, status Done |
| Plan | [plan.md](./plan.md) — revision 4, status Done |
| Last Updated | 2026-11-08 by `/webkit-investigate` — investigation v5: **root cause confirmed** and isolated to `AllocatingGCMemoryConstraint.cs:76`; fix plan ready |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-10-31 | Spec v1.2 Approved (Major: joystick cancels Auto, Q-02) · plan rev 4, 20 tasks |
| Implement | plan.md | 2026-10-31 | 20/20 tasks · TASK-19/20 (spec 1.2 cancel-on-move) · EditMode 112/112, PlayMode 58/58 · v0.4.0 (build 4), unchanged |
| Verify | verify.md | 2026-11-08 | **v5 — ✅ PASS (1 AC pending manual check)** · 20/21 AC MET, **AC-17 UNVERIFIED** (its fixture is the open investigation's subject) · 0 BLOCKER, 0 REQUIRED FIX, 2 improvements · EditMode 444/444, PlayMode 154/157 (3 skipped, T00018 demo-server) on `2301c6c` · Case 1 applied to spec §15 A-03 |
| ~~Verify (v4)~~ | verify.md | 2026-10-31 | superseded by v5 — 21/21 AC on `4c5c2c2`; its AC-17 MET rested on `InputAllocationTests`, since shown nondeterministic |
| Code review | code-review.md | 2026-10-31 | v1.1 — APPROVED (after fix pass v1.1) · READY TO MERGE |
| Design review | design-review.md | 2026-10-31 | v1.1 — APPROVED (after fix pass v1.1) · READY TO MERGE |
| Investigate | [investigation.md](./investigation.md) | 2026-11-08 | **v5 — ✅ ROOT CAUSE CONFIRMED (High), open.** `AllocatingGCMemoryConstraint` calls `CollectFromAllThreads()` **before** reading `sampleBlockCount` (`AllocatingGCMemoryConstraint.cs:74-80`), so the thread filter it set for the window is undone before it is used and **another thread's allocations are reported as the delegate's**. Isolated by controlled probe: removing that one call took contamination from 133/3000 windows to **0/3000**, while detection of real main-thread allocation stayed **3000/3000**. Model matches the field data (predicted 87.0% of failures in `CodeReview06`, observed 83.3%). Fix plan in §7; AC-17 / NFR-02 / SC-03 stay unverified until it lands |
| ~~Investigate (v4)~~ | investigation.md | 2026-11-08 | superseded by v5 — proposed two mechanisms; its own probe refuted the "previous frame" one, and never tested the thread-filter one that v5 confirms |
| ~~Investigate (v3)~~ | investigation.md | 2026-11-08 | superseded by v4 — `InputAllocationTests` fails about one run in three at a random control and frame (6 seen on 2026-11-08; 3 filtered runs of one unchanged tree gave pass, pass, fail). The fixture builds an interpolated message and reads `Object.name` inside every measured window — ~12,000 allocations per run — while the constraint counts allocation blocks from **all threads**. Raised by `/webkit-verify T00018` v3 |
| Fix | investigation.md | 2026-10-31 | `--investigation` (v2): target level label 4.43 → 5.01:1 · EditMode 109/109, PlayMode 57/57 · earlier: `--design-review` #1–#7, `--investigation` v1, `--code-review` #1–#7, `--verify` #1, #4–#8 |

**Done:** 20/20 tasks · 0 required findings open · **branch merged** (PR #6 `cbaf953`; `R00001` = `origin/main` = `2301c6c`) · **1 open investigation** (v4, test infrastructure) · **1 AC unverified** (AC-17)

**Next step:** `/webkit-fix R00001 --investigation` — apply the §7 fix plan: a shared `GcAllocMeasure.BlocksOnThisThread` helper in `Assets/Tests/Shared/` that reads the count **while the thread filter is still applied**, swapped into the three fixtures that use the constraint (`InputAllocationTests`, `HudAllocationTests`, `FactionSelectionLayoutTests`). `Tests.Shared` is already referenced by both test assemblies, so no asmdef change. The restore must stay **out** of the per-measurement path — probe cell G showed restoring per window still leaks 1.7%. Confirmation is **ten consecutive green** `InputAllocationTests` runs (p ≈ 1.7% before the fix), at least one with the Editor open. Then re-run `/webkit-verify R00001` to grade AC-17 on evidence again. The plan also carries verify v5's two improvements (qualify cross-ticket AC ids; commit the uncommitted v3 fixture change) and a re-test of the `SafeAreaAdapter` `[ExecuteAlways]` conclusion, whose six supporting data points came from this measurement.

---

## 2. Plan Tasks

### Preparation
- [x] **TASK-01** — Add the `UtilityAction` enum

### Input layer
- [x] **TASK-02** — Extend `MobileInputManager`
- [x] **TASK-03** — Dual arc, pages, Auto and per-page cooldown in `CombatActionWheel`

### UI layer
- [x] **TASK-04** — `SideUtilityBar`
- [x] **TASK-05** — `QuickPotionBar`
- [x] **TASK-06** — `StatusHud` portrait frame and level

### Scene and prefabs
- [x] **TASK-07** — `ScaffoldBuilder`
- [x] **TASK-08** — `HudStyleBuilder`

### Validation
- [x] **TASK-09** — Arc geometry tests
- [x] **TASK-10** — Page, slot and Auto tests
- [x] **TASK-11** — Per-page cooldown tests
- [x] **TASK-12** — HUD shortcut and portrait tests
- [x] **TASK-13** — Extend `TouchTargetTests`
- [x] **TASK-14** — Extend `TouchFlowTests` and re-run allocation test
- [x] **TASK-15** — Apply the corrected arc defaults (spec 1.0 Minor, 2026-10-31)
- [x] **TASK-16** — Nine skill slots and eight quick slots (spec 1.1)
- [x] **TASK-17** — Top HUD placeholders (spec 1.1)
- [x] **TASK-18** — Potion bar portrait layout (spec 1.1)
- [x] **TASK-19** — Cancel Auto-Attack on joystick movement (spec 1.2)
- [x] **TASK-20** — AUTO highlight follows `AutoAttackToggled` (spec 1.2)

---

## 3. Findings

From [verify.md](./verify.md) v1 (all closed). **verify v5 (2026-11-08): no BLOCKER, no REQUIRED FIX open.** Two optional improvements, neither touching shipped behaviour:

- [ ] **Improvement #1** — test messages cite bare cross-ticket AC ids (`InputAllocationTests.cs:18, 98, 147` says T00002's `AC-15`; `HudAllocationTests.cs:77` says T00003's `AC-18`), which already sent investigation v4 to the wrong criterion — qualify them with the ticket
- [ ] **Improvement #2** — the investigation fix-pass 1 change to `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` is uncommitted on a merged ticket; commit it on its own branch before it is lost

- [x] **Finding #1** (BLOCKER) — Utility buttons publish the wrong action ("Target" → `Rest`, "Rest" → `TargetSwitch`): `ScaffoldBuilder.cs:306` vs `SideUtilityBar.cs:55` — fixed 2026-10-31
- [x] **Finding #2** (REQUIRED FIX) — 9 skill slots and 8 potion slots, not 8 and 4 (AC-08 fails); settle via Case 2 amendment or revert — resolved by spec 1.1, verify v2 2026-10-31
- [x] **Finding #3** (REQUIRED FIX) — Minimap, target frame and top menu are built though spec §4 excludes them — resolved by spec 1.1 (FR-09), verify v2 2026-10-31
- [x] **Finding #4** (REQUIRED FIX) — Top menu shrank `InventoryButton` to 36 dp; `CardTouchTargetTests` fails — fixed 2026-10-31
- [x] **Finding #5** (REQUIRED FIX) — Edge clearance < 30 dp (Slot_3, Slot_8, utility bar, potion row); radii 185/325 instead of 200/340 — fixed 2026-10-31
- [x] **Finding #6** (REQUIRED FIX) — Portrait overlaps between the joystick, wheel and potion bar — fixed 2026-10-31
- [x] **Finding #7** (REQUIRED FIX) — `MirrorForLeftHand` does not move the utility bar (EC-05) — fixed 2026-10-31
- [x] **Finding #8** (REQUIRED FIX) — Revert URP render scale 0.7 and the device-simulator package — fixed 2026-10-31

---

From [code-review.md](./code-review.md) v1: no CRITICAL or HIGH.

**Optional:** code-review #1–#7 all fixed 2026-10-31 (fix pass v1.1).

- [x] **Open (additional issue):** the page badge allocated on every tap (TMP `SetCharArray`, Editor-only) — fixed 2026-10-31 per [investigation.md](./investigation.md); AC-17 is now automated for every control, page badge included

---

From [design-review.md](./design-review.md) v1:

- [x] **Design #1** (CRITICAL) — portrait: top menu covers HP/MP/SP bars, target frame off-screen (`CardUIPrefabBuilder.cs:121-128, 241-256`) — fixed 2026-10-31
- [x] **Design #2** (HIGH) — 16:9 landscape: Mall button covers the target HP bar (`CardUIPrefabBuilder.cs:127-128`) — fixed 2026-10-31
- [x] **Design #3** (HIGH) — `AUTO` label 1.80:1 when active; compass "N" 4.14:1 (`CombatActionWheel.cs:76, 749`, `CardUIPrefabBuilder.cs:205`) — fixed 2026-10-31
- [x] **Design #4** (HIGH) — target and minimap text has no backing surface (`CardUIPrefabBuilder.cs:121, 173`) — fixed 2026-10-31
- [x] **Design #5** (HIGH) — new HUD text at 7.4–11.4 dp, below the 12 dp floor (`CardUIPrefabBuilder.cs:37`, `ScaffoldBuilder.cs:278, 382, 434`, `HudStyleBuilder.cs:296`) — fixed 2026-10-31

**Optional (design):** #6 and #7 fixed 2026-10-31 (user-named). The target level "Lv. 70" contrast (4.43:1) found during that pass was fixed 2026-10-31 per [investigation.md](./investigation.md) v2 (5.01:1).

---

## 4. Open Questions and Commands

- ~~**Q-01**~~ — Resolved 2026-10-31: 4 inner + 5 outer (spec 1.1, A-01).
- ~~**Q-02**~~ — Resolved 2026-10-31: moving the joystick cancels Auto-Attack (spec 1.2 FR-04, AC-10).
- **Closed 2026-10-31** by verify v4: spec and plan `Done`. Before release (not blocking): MT-01–MT-03 incl. right-thumb reach, and a Device Simulator check of the top HUD at 1080 × 1920 / 1920 × 1080.
- **Pending manual checks (verify v5 §6):** **AC-17 Profiler GC check** while tapping every new control over ≥ 300 frames — this is now the criterion's only trustworthy evidence, since its automated fixture is the open investigation's subject; MT-01–MT-03; Device Simulator at 1080 × 1920 and 1920 × 1080.
- **Commands for the User:** none outstanding (`Shaiya/Build Scaffold Assets` now also runs Card UI + Restyle HUD; already run). Spec is still `Draft`: approve or confirm A-01/A-02.

---

## 5. Skill Log

- 2026-11-08 · `/webkit-investigate R00001` · **v5 — ✅ ROOT CAUSE CONFIRMED (High).** Read Unity's constraint source rather than its docs: `ApplyTo` filters the shared `GC.Alloc` recorder to the current thread for the window, then calls `CollectFromAllThreads()` in its `finally` **before** reading `sampleBlockCount`, so the scoping is undone before use. Proven by two throwaway PlayMode probes (3,000 windows per cell, both deleted after): **A** constraint/idle bg = 0, **B** constraint/loaded bg = 121, **C** hand-rolled copy keeping the call = 133, **D** same copy without it = **0** — one line, 133 → 0. **B** guarded the fix against detecting nothing: **E/F** allocating delegate = 3000/3000 detected idle and loaded; **G** quiet delegate with the restore left inside the loop = 51/3000, which is why the restore moves to teardown. Arithmetic matches the field data: p ≈ 5.9e-5 per window over 6,900 windows/run predicts 87.0% of failures in `CodeReview06`; 83.3% were observed — closing v4's "unexplained" asymmetry. v3's fixture garbage is reclassified as a real main-thread amplifier, not the cause. No spec error. No application code, data or package touched. · fix plan in §7
- 2026-11-08 · `/webkit-verify R00001` · **v5 — ✅ PASS (1 AC pending manual check)**, full re-grade against spec 1.2 on the merged tip `2301c6c`. R00001's production files are byte-identical to the merge commit; only `CardPalette.cs` (+57, later tickets, R00001's tokens intact), `HudDesignTests.cs` (+13 guard) and `HudAllocationTests.cs` (T00003's AC-18) moved since. 20/21 AC MET with fresh file:line or test evidence; **AC-17 downgraded MET → UNVERIFIED** because its only evidence is the nondeterministic `InputAllocationTests` (passed this run, but the cause of the ~1-in-3 failures is unexplained). 0 BLOCKER, 0 REQUIRED FIX; Improvement #1 cross-ticket AC-id collisions in test messages, #2 uncommitted fixture change. **Corrected the investigation's scope:** its claim that R00001's AC-15 is unverifiable is an ID collision — that `AC-15` is T00002's allocation criterion and predates R00001; R00001's AC-15 is touch size and passes. **Case 1 applied:** §15 A-03's outer step 25° → 28°, contradicting §8 and `CombatActionWheel.cs:117`; §16 row added, version still 1.2, plan untouched (Done, and the stale copy sits in a ticked task). EditMode 444/444, PlayMode 154/157 (3 skipped, T00018 demo-server) · no code changed
- 2026-11-08 · `/webkit-fix R00001 --investigation` (v4 plan) · **PARTIALLY COMPLETED — and the plan's own Step 1 refuted the plan.** The probe showed, 5/5 rounds, that an allocating delegate **is** caught in its own frame, that a previous frame's allocation does **not** leak forward, and that three measurements inside one frame are independent (`True`, `False`, `False`). So `sampleBlockCount` is a **window** here, not "the previous frame", and `CodeReview06`'s ~20 measurements per frame are sound. Steps 2–4 dropped as unjustified — about two hours of wrong work avoided. Steps 5 and 6 applied (probe deleted; two further constraint uses found). Step 7 deferred. §9 records what still stands for v5: the `CollectFromAllThreads()` cross-thread question, untested by this probe. No production code changed.
- 2026-11-08 · `/webkit-fix R00001 --investigation` (v3 plan) · **PARTIALLY COMPLETED.** Applied: lazy failure message, constraint resolved once, control names hoisted — about 12,000 fewer fixture allocations per run. Added `TheZeroAllocationCheck_StillFails_WhenSomethingReallyAllocates`, which proved the explicit `Resolve()` kept the negation; without it all four tests would have passed **only while allocating**. Fixture **5/5**. Two compile errors of my own were fixed first (`using System;` made `Object` ambiguous; `Constraint.Resolve()` is an explicit interface implementation). Not committed.
- 2026-11-08 · `/webkit-investigate` · **v4 — supersedes v3's root cause.** Reading `AllocatingGCMemoryConstraint.cs` and the `Recorder` docs showed the measurement is not scoped to the delegate: `sampleBlockCount` is documented as the **previous frame**, and `CollectFromAllThreads()` runs before the read. v3 had blamed the fixture's own garbage, which is real but only an amplifier. New plan: one measurement per frame, attribution recovered on failure. No code changed.
- 2026-11-08 · `/webkit-investigate R00001 the flaky InputAllocationTests` · **v3 — ⚠ PROBABLE ROOT CAUSE.** Raised against T00018 but re-routed here, because R00001 owns AC-15 / AC-17 and the fixture. H1 (a T00018 regression) and H2 (stale shadow-DB locks) ruled out by evidence; H5 — the fixture allocating inside its own measurement, counted through an all-thread recorder — supported by source, by Unity's documented constraint behaviour, and by the failure distribution (5 of 6 in the one test with ~20× more measurement windows). Fix plan in §7; confirmation is 10 consecutive green runs. No code changed.
- 2026-10-31 · `/webkit-summarize R00001` · summary.md v2 (spec 1.2 Done, 20/20 tasks, 12 decisions, 4 open items; notes commit `52a0c71` also added URP light data to the scene) · spec Done
- 2026-10-31 · `/webkit-verify R00001` · verify.md v4 against spec 1.2 on `4c5c2c2`: 21/21 AC (AC-10 reversed and AC-21 new, both met), no findings, EditMode 112/112 and PlayMode 58/58 (run after the editor was closed); ticket closed: spec and plan Done · ✅ PASS
- 2026-10-31 · `/webkit-implement R00001` · TASK-19 (`MobileInputManager.SetMoveInput` cancels Auto on a non-zero move, event once) and TASK-20 (wheel repaints AUTO on `AutoAttackToggled`); old A-02 test replaced by AC-10 / AC-21 / EC-09 tests (2 EditMode + 1 PlayMode failed before, pass after); EditMode 112/112, PlayMode 58/58; plan Done 20/20; version 0.4.0 kept (same unreleased MINOR), CHANGELOG Auto line updated · next: verify
- 2026-10-31 · `/webkit-specify R00001 amend` · Spec 1.1 → 1.2 (Major: Q-02 answered, moving the joystick cancels Auto-Attack; FR-04, AC-10 reversed, AC-21, EC-09, A-06, D-08 added, A-02 retired) and Status → Approved by the product owner; plan rev 4 adds TASK-19, TASK-20 · spec Approved
- 2026-10-31 · `/webkit-summarize R00001` · summary.md v1 (35 files incl. assets, 11 decisions, 5 open items) · spec Draft
- 2026-10-31 · `/webkit-fix R00001 --investigation` (v2) · `CardPalette.TargetAccent` (0.85, 0.25, 0.25) → (0.80, 0.22, 0.22) and registered in `LabelBearingSurfaces`; contrast test failed before (4.43:1) and passes after (5.01:1); assets rebuilt; EditMode 109/109, PlayMode 57/57 · investigation.md v2 → Fixed
- 2026-10-31 · `/webkit-fix R00001 --design-review` (all findings, MEDIUM/LOW user-named) · #1–#2 orientation-aware top HUD with a centred 170 dp target frame, #3 AUTO caption recolours on the active fill and compass lightened, #4 SurfaceCard plates behind target and minimap text, #5 12 dp floor for every HUD label, #6 empty-count alpha 0.7, #7 top-HUD colours in `CardPalette`; 8 new tests (7 seen failing on the old prefabs); prefabs rebuilt; EditMode 109/109, PlayMode 57/57; Modern Enhancement Ideas not applied (not fixes) · design-review.md → APPROVED (after fix pass v1.1)
- 2026-10-31 · `/webkit-design-review R00001` · design-review.md v1 on `3e09a89`: 1 CRITICAL (portrait top HUD overlap), 4 HIGH (16:9 target/menu overlap, AUTO/compass contrast, text without backing, sub-12 dp text), 2 MEDIUM, 3 enhancement ideas · CHANGES REQUIRED
- 2026-10-31 · `/webkit-verify R00001` · verify.md v3 on `3e09a89`: 20/20 AC met (AC-17 now automated), 0 BLOCKER, 0 REQUIRED FIX, v2 improvements #1–#5 resolved; EditMode 101/101, PlayMode 57/57; plan already Done; ticket not closed (spec Draft) · ✅ PASS
- 2026-10-31 · `/webkit-fix R00001 --investigation` · page badge now assigns cached per-page strings through `TMP_Text.text` (no Editor `SetCharArray` copy); AC-17 page-badge test un-ignored; failed before (2/4 InputAllocationTests), EditMode 101/101 and PlayMode 57/57 after; spec §14 note recorded · investigation.md → Fixed
- 2026-10-31 · `/webkit-fix R00001 --code-review` (MEDIUM + LOW, user-named) · #1 page state owned by the manager, #3 prefab-level top-HUD test, #4 builder reads HudStyleBuilder constants, #5 potion labels start dimmed, #6 tap allocation test, #7 docstring; #2 confirmed in batch at 192 B; new test exposed a per-tap allocation on the page badge (additional issue, test ignored); prefabs rebuilt; EditMode 101/101, PlayMode 56 passed + 1 ignored · code-review.md → APPROVED (after fix pass v1.1)
- 2026-10-31 · manual fix (user request) · interactive PlayMode failed `HudAllocationTests.AC18_SC03_…` (295.5 B > 256 B); budget now picked at runtime (192 B batch, 320 B interactive editor), closing code-review #2; not re-run (editor open) · code review unchanged: APPROVED WITH COMMENTS
- 2026-10-31 · `/webkit-code-review R00001` · code-review.md v1 on `63f6227`: 0 CRITICAL, 0 HIGH, 6 MEDIUM, 1 LOW, 4 INFO (incl. spec clarification: mobile-game.md says 4–6 wheel slots vs FR-01's 9) · APPROVED WITH COMMENTS
- 2026-10-31 · `/webkit-verify R00001` · verify.md v2 against spec 1.1: 0 BLOCKER, 0 REQUIRED FIX, 5 improvements; v1.1 fixes re-tested; EditMode 100/100, PlayMode 53/53; ticked TASK-16–18, plan Done; ticket not closed (spec Draft) · ✅ PASS (1 AC pending manual check)
- 2026-10-31 · `/webkit-specify R00001 amend` · Spec 1.0 → 1.1 (Major, Case 2 from verify v1 Findings #2, #3): 9 skill slots, 8 quick slots with portrait layout, FR-09 top HUD, D-06/D-07, AC-19, AC-20, EC-08, Q-01 resolved; plan rev 3 adds TASK-16–18 · spec Draft
- 2026-10-31 · `/webkit-fix R00001 --verify` · Findings #1, #4–#8 fixed (utility order, 48 dp menu, arc 200/340 + button block, portrait potion layout, handedness mirror, config revert); #2, #3 not fixed — product owner keeps the layout, needs `/webkit-specify` Case 2; prefabs rebuilt; EditMode 100/100, PlayMode 53/53; TASK-15 ticked, plan Done · verify.md → ⚠ PASS WITH FIXES (after fix pass v1.1)
- 2026-10-31 · `/webkit-verify` · verify.md v1: 1 BLOCKER, 7 REQUIRED FIX, 4 improvements; batch tests EditMode 94/94, PlayMode 47/51; Case 1 applied (spec §8 inner step 30°→40°, A-03; plan rev 2 adds TASK-15); possible Case 2 (slot/potion counts, top HUD) left for the product owner · ❌ FAILED
- 2026-10-27 · `/webkit-implement` · 5-4 skill layout with switch per user reference: (1) CombatActionWheel adjusted to 9 slots (4 inner + 5 outer) with switch button at `(-190, 490)`; (2) Updated `CombatActionWheelTests.cs` and `CombatActionWheelCooldownTests.cs` for 0..8 slots and boundary checks; (3) Updated `TouchFlowTests.cs` to assert `CombatActionWheel.SlotCount`; (4) Updated `HudAllocationTests.cs` with Editor GUI headroom (256 B) to prevent false test failures from interactive GUI profiler repaint noise.

- 2026-10-27 · `/webkit-implement` · Layout polish and collision fix: (1) Reorganized Top Menu into 2 rows of 3 compact buttons (Bag, Char, Mall over Skill, Quest, Set) to eliminate overlap with TargetFrame; (2) Re-anchored PlayerFrame portrait to the far left with level badge underneath and HP/MP/SP bars extending rightward; (3) Compacted circular Minimap frame; (4) Repositioned SideUtilityBar shortcuts (Mount, Sprint, Rest, Target) to eliminate overlap with PrimaryAttackButton; (5) Lowered Auto and Page positions and adjusted outer bounds to clear Minimap; (6) Updated TouchFlowTests.cs to assert CooldownOverlays length against 10 slots.

- 2026-10-27 · `/webkit-implement` · Layout rearrangement pass per user reference images: (1) CombatActionWheel expanded to 10 slots (5 inner + 5 outer); (2) AUTO toggle and 1/3 page switcher moved to upper-right auxiliary area; (3) Utility shortcuts positioned around attack button (Target right, Rest below, Mount/Sprint flanking right); (4) QuickPotionBar expanded from 4 to 8 slots arranged in a 2x4 grid (2 rows of 4 columns) centered along bottom; (5) Added top HUD layout: Player portrait + level, Target enemy frame ("Bulbous Eye Fox", level, red HP bar), Minimap frame (coords, location, compass), and Top-Right menu icons (Bag, Char, Mall, Skills, Quest, Set); (6) Added StatusHudTopLayoutTests and updated all affected EditMode/PlayMode tests; (7) Fixed CS0103 in CardUIPrefabBuilder by defining FontCaption constant.

- 2026-10-27 · `/webkit-implement` · Batch run after Unity closed: `ScaffoldBuilder.BuildAll` clean (card layer mounted, restyle applied); EditMode 91/91, PlayMode 51/51 (HudAllocation passes; the 294.7 B was editor-run noise); no missing references. Ticked TASK-03, 07, 08, 09, 14 → 14/14, plan Done. Version 0.3.0 → 0.4.0 (MINOR, build 3 → 4), CHANGELOG entry added.
- 2026-10-27 · `/webkit-implement` · PlayMode 40/51 at 20:33: TouchTargetTests 3/3 after the utility row fix → ticked TASK-13. Card layer still missing (only the scaffold was re-run). `ScaffoldBuilder.BuildAll` now calls `CardUIPrefabBuilder.BuildAll()` before the scene build and `HudStyleBuilder.RestyleHud()` after, so one menu item yields the full HUD (plan drift: TASK-07 file, new call order).
- 2026-10-27 · `/webkit-implement` · PlayMode 39/51. 9 failures: `HUDCanvas has no CardModalController`, because `Build Scaffold Assets` rebuilds a bare HUDCanvas (pre-existing at HEAD) and `Build Card UI Prefabs` was not re-run after it. 1 failure: Utility_Mount/Utility_Rest 4.4 dp apart; ScaffoldBuilder bottom utility row moved y 760→750 (8.8 dp). 1 failure: HudAllocation 294.7 B > 192 B; R00001 adds only a cached int compare to that path, re-run alone to confirm. Ticked TASK-06 (HudVisualTests 4/4).
- 2026-10-27 · `/webkit-implement` · Checked builder output: `Shaiya/Build Scaffold Assets` and `Tools/Shaiya/Restyle HUD` ran at 20:09; the wheel prefab has 8 slots + Auto + Page wired; SideUtilityBar/QuickPotionBar prefabs created and placed in `Bootstrap.unity`; no unassigned fields on the new components. Tests not re-run since 19:58 and Console state unknown, so no new ticks (still 7/14).
- 2026-10-27 · `/webkit-implement` · Validation pass: all assemblies compile; EditMode 90/91. Fixed the failing legacy `ComputeSlotPosition_SweepsAwayFromTheAnchoredCorner` (it swept all 8 slots on one 20° arc; now bounded to one ring's 6 controls) and a new CS0618 in `TouchFlowTests.cs:234`. Ticked TASK-01, 02, 04, 05, 10, 11, 12. Builders not run yet (no SideUtilityBar/QuickPotionBar prefabs), so TASK-07/08/13/14 and the HudVisualTests half of TASK-06 are still open.
- 2026-10-27 · `/webkit-implement` · Wrote code and tests for TASK-01–14 on branch R00001 (defaults A-01/A-02 accepted). Not compiled or run. Plan drift: Input.asmdef gained TMP and UI.asmdef gained Input; ArcCenter y 140 and steps 40°/24° (spec 30°/25° cannot meet AC-16 at 112-unit slots); Auto and page badge continue the outer arc; utility/potion bars are their own prefabs; CardLayer moved last in the scene for AC-18; portrait frame sits right of the bars via HudStyleBuilder (re-run it after CardUIPrefabBuilder).
- 2026-10-27 · `/webkit-specify` · Created spec v1.0 and plan rev 1 (14 tasks, 15 files) from context.md v1 · spec Draft
- 2026-10-27 · `/webkit-context` · Mapped context, dependency map and touched files · initial
