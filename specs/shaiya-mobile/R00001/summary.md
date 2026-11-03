# Ticket Summary — Combat Action Wheel & HUD Layout Redesign

## Metadata

| Field | Value |
| --- | --- |
| Ticket | R00001 (shaiya-mobile) |
| Feature | Combat Action Wheel & HUD Layout Redesign |
| Branch | `R00001` (base `origin/main`; pushed, 5 commits `63f6227` … `52a0c71`) |
| Spec | spec.md v1.2 — Done |
| Plan | plan.md rev 4 — Done (20/20 tasks) |
| Summary Run | v2 — 2026-10-31 — spec 1.2 (joystick cancels Auto-Attack, Q-02 resolved), TASK-19/20, verify v4, ticket closed |
| Sources | context.md v1.0, spec v1.2, plan rev 4, task.md, verify v4, code-review v1.1, design-review v1.1, investigation v2 (v1 in its run history) |

---

## 1. Feature Purpose

- **What it is:** a right-thumb combat cluster redesign for the Unity mobile client (spec §1):
  - a dual concentric skill arc of 9 slots (4 inner + 5 outer) across 3 pages, 27 skills in all;
  - an Auto-Attack toggle that moving the joystick cancels;
  - a utility bar (Mount, Sprint, Rest, Target);
  - an 8-slot potion grid with a portrait layout;
  - a classic-Shaiya top HUD: portrait, level, target frame, minimap, top-right menu (spec §1, §4; 1.1 and 1.2 Major).
- **Why:** the T00002 wheel had only 6 slots and no paging, auto-attack or shortcuts (spec §3).
- **Scope of behaviour:** the client only publishes intents through `MobileInputManager` events; executing them is T00006 (spec §4 Not Included, §8).

---

## 2. Status

- **Specify:** spec v1.2 — Approved by the product owner, then `Done` (spec §16); plan rev 4 (task.md §1)
- **Implement:** 20/20 tasks; version 0.4.0, build 4 (plan, CHANGELOG)
- **Verify:** ✅ PASS, 21/21 AC, no findings, READY FOR MERGE (verify v4 on `4c5c2c2`; EditMode 112/112, PlayMode 58/58)
- **Code review:** APPROVED (after fix pass v1.1), #1–#7 fixed (code-review.md)
- **Design review:** APPROVED (after fix pass v1.1), #1–#7 fixed (design-review.md)
- **Investigation:** v1 page-badge allocation fixed; v2 target-level contrast fixed (investigation.md)
- **Done:** closed 2026-10-31 by verify v4 (task.md §4). Remaining: merge, and the manual checks in §6.
- **Mismatch noted:** commit `52a0c71` says every value matches the previous commit. It also adds URP's default `UniversalAdditionalLightData` component (`UsePipelineSettings: 1`) to the scene's Directional Light. That component is editor-generated, and URP adds it at runtime when it is missing. This was found after the push; the commit was left as is (git log; task.md §5).

---

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `Assets/Scripts/Input/UtilityAction.cs` | A | input | utility intent enum (plan TASK-01, FR-05) | planned + changed |
| `Assets/Scripts/Input/MobileInputManager.cs` | M | input | page, Auto, utility, quick-slot and handedness events; owns the page; cancels Auto on a non-zero move (TASK-02, TASK-19; code-review #1) | planned + changed |
| `Assets/Scripts/Input/CombatActionWheel.cs` | M | input | dual arc, pages, per-page cooldowns, Auto, cached badge strings, AUTO label that follows `AutoAttackToggled` (TASK-03, TASK-20; investigation v1; design #3) | planned + changed |
| `Assets/Scripts/Input/Input.asmdef` | M | input | + TextMeshPro reference (task.md §5 plan drift) | changed, not planned |
| `Assets/Scripts/UI/UI.asmdef` | M | ui | + Input reference (D-03) | changed, not planned |
| `Assets/Scripts/UI/Hud/SideUtilityBar.cs` | A | ui | utility bar, handedness mirror (TASK-04; verify v1 #7) | planned + changed |
| `Assets/Scripts/UI/Hud/QuickPotionBar.cs` | A | ui | potion bar, portrait positions, dimmed zero count (TASK-05/18; design #6) | planned + changed |
| `Assets/Scripts/UI/Hud/StatusHud.cs` | M | ui | portrait, level, top-HUD fields, orientation poses (TASK-06/17; design #1–#2) | planned + changed |
| `Assets/Scripts/UI/CardPalette.cs` | M | ui | top-HUD tokens and label surfaces (design #7; investigation v2) | changed, not planned |
| `Assets/Editor/ScaffoldBuilder.cs` | M | editor | builds wheel, utility and potion prefabs and the scene (TASK-07) | planned + changed |
| `Assets/Editor/HudStyleBuilder.cs` | M | editor | single source of the arc layout; restyle (TASK-08; verify v1 #5; code-review #4) | planned + changed |
| `Assets/Editor/CardUIPrefabBuilder.cs` | M | editor | top HUD build, orientation poses, plates, type floor (TASK-17; design #1–#7) | planned + changed |
| `Assets/Tests/EditMode/Input/CombatActionWheel{Arc,,Cooldown}Tests.cs` | M | tests | geometry, page, Auto, cancel-on-move and cooldown tests (TASK-09–11, TASK-19) | planned + changed |
| `Assets/Tests/EditMode/UI/HudShortcutTests.cs` | A | tests | utility/potion events, prefab wiring, mirror, layout (TASK-12) | planned + changed |
| `Assets/Tests/EditMode/UI/StatusHudPortraitTests.cs` | A | tests | level label (TASK-12) | planned + changed |
| `Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs` | A | tests | top HUD wiring, prefab-level (TASK-17; code-review #3) | planned + changed |
| `Assets/Tests/EditMode/UI/HudDesignTests.cs` | A | tests | layout, contrast and 12 dp regression tests (design #1–#6) | changed, not planned |
| `Assets/Tests/PlayMode/Input/TouchTargetTests.cs` | M | tests | size, clearance and portrait audits (TASK-13) | planned + changed |
| `Assets/Tests/PlayMode/Input/TouchFlowTests.cs` | M | tests | events, modal blocking, page sync, potion dim, AUTO reset on joystick cancel (TASK-14, TASK-20) | planned + changed |
| `Assets/Tests/PlayMode/Input/InputAllocationTests.cs` | M | tests | per-tap 0 B for every control, page badge included (code-review #6; investigation v1) | changed, not planned |
| `Assets/Tests/PlayMode/UI/HudAllocationTests.cs` | M | tests | runtime budget 192 B batch / 320 B editor (code-review #2) | changed, not planned |
| `Assets/Prefabs/UI/**` (12 prefabs, 2 new) and `Assets/Scenes/Bootstrap.unity` | A / M | assets | builder output; card and joystick prefabs re-serialized only; scene gained URP light data (§2) | changed, not planned |
| `CHANGELOG.md`, `ProjectSettings/ProjectSettings.asset` | M | config | 0.4.0, build 4; the Auto line notes cancel-on-move (versioning) | changed, not planned |
| 9 `.meta` files | A | assets | companions of the new scripts, tests and prefabs | changed, not planned |

---

## 4. Architecture Decisions

- Extend `CombatActionWheel` and `MobileInputManager` rather than add a second wheel (spec §15 D-01).
- `ActionSlot` stays page-local; consumers add `page * CombatActionWheel.SlotCount` (spec §15 D-02, 1.1).
- Utility and potion widgets live in `UI/Hud`; the enum lives in `Input`, because `UI` references `Input`, never the reverse (spec §15 D-03).
- Cooldowns are stored per (page, slot) (spec §15 D-04).
- Auto state and the skill page live in `MobileInputManager`; the wheel follows `SkillPageChanged` (spec §15 D-05; code-review v1 #1).
- Handedness reaches the utility bar via `MobileInputManager.HandednessChanged` (spec §15 D-06; verify v1 #7).
- The top HUD is built as placeholders and bound to data later (spec §15 D-07).
- The cancel-on-move lives in `MobileInputManager.SetMoveInput`; the wheel repaints AUTO from `AutoAttackToggled`; `VirtualJoystick` stays unaware of combat (spec §15 D-08, 1.2).
- Inner-arc step corrected from 30° to 40° (verify v1 Case 1; spec §16 Minor).
- The potion bar and `StatusHud` switch between serialized landscape and portrait positions (verify v1 #6; design-review v1 #1).
- The page badge assigns cached per-page strings through `TMP_Text.text`, never `SetCharArray` (investigation v1; spec §14).
- `HudStyleBuilder` constants are the single source of the wheel layout; `ScaffoldBuilder` reads them (code-review v1 #4).

---

## 5. Important Constraints

- Moving the joystick (any `MoveInput != Vector2.zero`) cancels Auto-Attack with exactly one `AutoAttackToggled(false)`; a zero move (dead zone or release) never does (spec 1.2 FR-04, AC-10, AC-21).
- Each utility button publishes the `UtilityAction` its caption names; prefab order follows the enum (spec §14, verify v1 #1).
- Top-menu and card buttons stay ≥ 48 dp with ≥ 8 dp between neighbours (spec §14, verify v1 #4).
- Every control is ≥ 30 dp from each safe-area edge and ≥ 8 dp from every other control, in landscape and portrait (spec §14, verify v1 #5–#6).
- Every HUD label is ≥ 12 dp on the worst-case device, 1080 × 1920 @ 420 dpi (spec §14, design #5; `CanvasMetrics.cs:36`).
- Every colour carrying a white label is in `CardPalette.LabelBearingSurfaces` and clears 4.5:1 opaque; no HUD text sits directly on the 3D scene (spec §14, design #3–#4; investigation v2).
- The top HUD uses its portrait poses whenever its container is taller than wide (spec §14, design #1–#2).
- No per-frame or per-tap allocation for any new control (spec NFR-02, AC-17; `InputAllocationTests`).
- No rendering-quality or package changes ride on this ticket (spec §14, verify v1 #8).
- Do not change `Assets/Scripts/Data/**`, `Assets/Scripts/UI/Cards/**`, `Assets/Scripts/Core/**`, `VirtualJoystick.cs` or `SafeAreaAdapter.cs` (spec §14; touched-files.md §4).
- The prefabs are builder output: change the builders and re-run `Shaiya/Build Scaffold Assets`, never hand-edit (spec §14 Pitfalls).

---

## 6. Open Items

- Merge `R00001` (task.md §4; verify v4 §8 READY FOR MERGE).
- Before release, not blocking: MT-01–MT-03 Play Mode walkthroughs, including turning AUTO on and dragging, and right-thumb reach to the Auto / Page / utility block (verify v4 §6).
- Before release, not blocking: a Device Simulator check of the top HUD at 1080 × 1920 and 1920 × 1080; the geometry is test-computed (verify v4 §6; design-review v1 INFO).
- A-06 is unconfirmed: Auto enabled mid-drag is cancelled on the next moving frame ("moving always wins"). Changing it would be a `/webkit-specify` amendment (spec §15 A-06; verify v4 §7).

**Optional, not scheduled:** None — every verify, code-review and design-review finding is fixed (verify v4, code-review v1.1, design-review v1.1).

---

## 7. Future Improvements

- Live data in the target frame and minimap, and the Skill / Quest / Settings cards (spec §4 Not Included; verify v4 Suggestion #1).
- Executing attacks, skills, potions and utilities, the auto-attack loop, and skill icons from data (spec §4 Not Included → T00006).
- EXP bar, once experience data exists (spec §4 Not Included → T00005).
- Real Shaiya textures instead of placeholder sprites (spec §4 Not Included → T00004).
- An HP / MP / SP identity for the 8 identical potion buttons (design-review v1 INFO, specification clarification).
- Hide the target frame until a target exists instead of showing the placeholder (design-review v1 INFO, specification clarification).
- An SDF underlay preset for HUD text over the 3D scene (design-review v1 Idea #1, not applied).
- A shared `OrientationLayout` component replacing the per-widget pose arrays (design-review v1 Idea #2, not applied).
- A non-colour "Auto running" ring (design-review v1 Idea #3, not applied).
- Move the palette to `Core` so `Input` (the wheel) can use it (design-review v1 Design-System Drift).
- Reconcile `mobile-game.md`'s "4–6 wheel slots" with FR-01's 9 (code-review v1 INFO).
- The same Editor-only `SetCharArray` allocation in `QuickPotionBar.SetCount` and `StatusHud.UpdateLevel`, if they ever run per frame (investigation v1 §8, now in its run history).

---

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.2 | Done | exact FR / AC / EC text, event contract, layout defaults, §14 review-finding rules, §15 A-06 / D-08 |
| [plan.md](./plan.md) | rev 4 | Done (20/20) | per-task Done-when and the Acceptance Walk |
| [task.md](./task.md) | — | live | the run-by-run log (§5) and the closing note (§4) |
| [context.md](./context.md) | v1.0 | — | the original request and do-not-touch list (with touched-files.md, dependency-map.md) |
| [verify.md](./verify.md) | v4 | ✅ PASS | AC evidence per test, including AC-10 / AC-21; v1–v3 history |
| [code-review.md](./code-review.md) | v1.1 | APPROVED | the 7 code findings and their fix evidence |
| [design-review.md](./design-review.md) | v1.1 | APPROVED | contrast and size measurements, layout math, Modern Enhancement Ideas |
| [investigation.md](./investigation.md) | v2 | Fixed | target-label contrast root cause; v1 page-badge allocation in its run history |

<!-- Run history -->
- v1 — 2026-10-31 — initial summary: spec 1.1 Draft, plan rev 3 (18/18), verify v3 ✅ PASS on `3e09a89`, reviews approved; open: spec approval, Q-02, manual checks
