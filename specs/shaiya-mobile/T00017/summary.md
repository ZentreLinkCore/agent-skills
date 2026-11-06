# Ticket Summary — Character Select Redesign (Figma 35:21)

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00017 (shaiya-mobile) |
| Feature | Character Select Redesign (Figma 35:21) |
| Branch | `T00017` (base `origin/main`), pushed at `3450a06`; PR #10 open, to merge after #9 (T00005). T00017's own part is measured over `origin/T00005` (merge base `104121f`), since the branch contains T00005 merged at `9ab2cf5` |
| Spec | spec.md v1.2 — Done |
| Plan | plan.md rev 7 — Done (12/12 tasks; TASK-06, TASK-09 retired) |
| Summary Run | v1 — 2026-11-06 — initial |
| Sources | spec v1.2, plan rev 7, task.md, verify v2.1, code-review v1.1, `git diff --stat origin/T00005...origin/T00017` |

---

## 1. Feature Purpose

Re-lays the Character Select roster out to the stakeholder's Figma frames (`62:21`, `66:85`, `48:3`), as the authored prefabs. The screen has:

- a ten-slot roster shown five per page;
- the TP / DP bar and the name panel, with Change Name / Title / Name Color in its header;
- the selected character's own 3D body, holding its weapon on a dais;
- a gold "ENTER REALM" plate once a character is selected (spec §1, §2).

Every value shown is live: no art paints a sample value (spec §1 goal 4, FR-09).

## 2. Status

- Specify: spec v1.2 (Major D-15 – D-22; Minors D-23 – D-25 and several wording fixes), owner-approved, now Done (spec §16, Metadata).
- Implement: 12/12 tasks; TASK-06 retired by verify v1 Case 1, TASK-09 retired by D-24 (plan rev 7, §10).
- Verify: ✅ PASS (after fix pass v2.1), 28/28 AC, READY FOR MERGE (verify.md).
- Code review: APPROVED (after fix pass v1.1), all 5 findings fixed, READY TO MERGE (code-review.md).
- Suites on the pushed head: EditMode 448/448 (`-nographics`), PlayMode 121/121 (task.md §5).
- **Done.** Merge waits on PR #9; after #9, the version moves to 0.8.0 (task.md §4; PR #10).

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `Assets/Scripts/UI/Screens/CharacterDaisPreview.cs` | M | client | Body by race / sex / class group, weapon hand rule, no-GPU guard (TASK-02, D-17, D-23; verify v1 #3) | planned + changed |
| `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | M | client | Nothing selected on arrival, `PlateButton.Sync` after every `ready.interactable` write, empty account on the roster (TASK-08; verify v1 #1, #2) | planned + changed |
| `Assets/Scripts/UI/Screens/PlateButton.cs` | M | client | Optional label with idle / active colours (TASK-13, D-22) | planned + changed |
| `Assets/Scripts/UI/Screens/WeaponMount.cs` | M | client | `Show(mesh, material, mirrored)`: a bow / crossbow is carried unmirrored (D-23, plan rev 5; code-review v1 #4 doc) | changed, not planned (in TASK-02 rev 5, not in §3) |
| `Assets/Scripts/UI/Screens/AssemblyInfo.cs` | M | client | `InternalsVisibleTo("Tests.EditMode")` for the GPU seam (verify v1 #3) | changed, not planned |
| `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | M | client | Editor demo roster carries kills / weapon / sex; legal Elf Mage (branch commit `dcc1ce2`) | changed, not planned |
| `Assets/Prefabs/UI/CharacterSelect/CharacterActions.prefab` | M | prefab | ReadyButton "ENTER REALM" + `PlateButton` (TASK-07, TASK-14) | planned + changed |
| `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | M | prefab | `EmptyRosterPopup` after `CharacterSelection` (verify v2 #1); the paged layout itself came with T00005 | planned + changed |
| `Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs` (+ `AssemblyInfo.cs`) | A | editor | Rebuilds the dais rig from the git-ignored art; save prompt and validate-first (TASK-03 rev 5; code-review v1 #1 – #3) | changed, not planned in §3 (TASK-03 rev 5) |
| `Assets/Tests/EditMode/UI/PlateButtonTests.cs` | A | test | Plate and label colour per state (TASK-13) | planned + changed |
| `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs`, `CharacterDaisPreviewTests.cs` | M | test | Enter Realm plate, banned sprites, popup order, GPU stand-in, hand rule (TASK-02, TASK-04, TASK-07) | planned + changed |
| `Assets/Tests/PlayMode/UI/ScreenPrefabRuntimeTests.cs`, `PlayMode/Network/CharacterEditTests.cs` | M | test | Bronze → gold, empty roster popup, paging AC-24 / AC-31, lock while entering (TASK-08) | planned + changed |
| `Assets/Tests/EditMode/UI/CharacterSelectionLayoutTests.cs`, `Art/DaisControllerTests.cs` | M | test | GPU stand-in (verify v1 #3, v2 #2) | changed, not planned |
| `Assets/Tests/EditMode/Art/CharacterSelectDaisBuilderTests.cs` | A | test | 26 tests: save prompt, failed rebuild untouched, body codes (code-review v1 #1 – #3) | changed, not planned |
| `Assets/Tests/EditMode/Art/ArtPipelineBuild.cs`, `CharacterPrefabBudgetTests.cs` + 13 art fixtures | M | test | Eager art build in `OneTimeSetUp`, 66-bone ceiling, `[Category("ArtPipeline")]` (merge, task.md §5) | changed, not planned |
| `tools/run-tests.ps1`, `tools/DevServer/*` (6 files) | A / M | tooling | Shadow-project test runner; local SQL Server dev server and seed scripts (branch commits) | changed, not planned |
| `CHANGELOG.md` | M | docs | [0.7.0] lines (versioning) | changed, not planned |
| `ProjectSettings/TagManager.asset`, `Assets/UI/Screens/CharacterPreview.renderTexture`, `Assets/Scenes/CharacterSelect.unity`, `Assets/Editor/AssetPipeline/DaisBodyWiring.cs`, `CharacterSidePanel.prefab`, `CharacterSidePanelTests.cs` | A / M | mixed | Layer 8, 1920 × 1280 texture, dais rig, slim bodies, side panel (TASK-01, TASK-03 – TASK-05, TASK-11, TASK-12) | planned; changed on T00005 (PR #9), merged here |
| `Assets/Prefabs/UI/CharacterSelect/CharacterSlot.prefab`, `Assets/Resources/UI/CharacterSelect/` | — | prefab / art | Text-free art swap | planned, not changed (TASK-09 retired, D-24) |

## 4. Architecture Decisions

- The dais is a preview camera rendering into a `RenderTexture` shown by a `RawImage`; the overlay canvas draws over all 3D (spec §15 D-04).
- A dedicated `CharacterPreview` layer (8) isolates the rig (D-08). The class is `CharacterDaisPreview`, never `CharacterPreviewStage`, because T00007 owns that name (D-10).
- Ten slots, five per page with Prev / Next; nothing selected on arrival (D-15, D-16).
- Each character's own body, by race, sex and class group (jobs 0–1 Fighter, 2–3 Ranger, 4–5 Mage), from 16 slim `_Dais` prefabs (D-17).
- A bow and a crossbow are carried in the left hand, unmirrored; only a dual weapon's second copy is mirrored. Checked against the game's ranger clips (D-23).
- The header actions act through T00005 FR-11's popups (D-18). The owner's design-size controls are exempt from the 48 dp floor (D-19, `OwnerTouchExceptions.CharacterSelect`).
- The empty account keeps `EmptyRosterPopup` as its way back to server selection (D-20).
- Unknown TP / DP read "0", the only exception to "values or placeholder" (D-21).
- "ENTER REALM" is gold only with a selection, its label in `CardPalette.LoginAccentBright` (5.16:1 on the plate); bronze with the dark-brown label otherwise (D-22; verify v2 Case 1 for the text's case).
- Art that paints values is banned. Q-01 was answered by the label-only art already in place, so no designer export is needed (D-03, D-24).
- The roster's `_busy` lock covers server entry and entering the world. An FR-11 edit is guarded by its popup's full-screen backdrop and locked CANCEL instead (D-25).
- The no-GPU path is an `internal static Func<bool> GraphicsAvailable` seam, so `-nographics` runs cover both paths (verify v1 #3; spec §14).

## 5. Important Constraints

- Every write to `ReadyButton.interactable` is followed by `PlateButton.Sync`, or the plate and label colour go stale (spec §14 Known pitfalls; verify v1 #2).
- `PlateButton` colours the TMP label's `color`. A vertex gradient or colour override on the label would mask it (spec §14).
- Every Character Select popup comes after `CharacterSelection` among the screen's children (spec §14 Review findings, verify v2 #1; `ScreenPrefabTests.EveryCharacterSelectPopup_DrawsOverTheRoster`).
- An EditMode test that needs the dais shown stands in for a GPU through `GraphicsAvailable` and restores it (spec §14, verify v1 #3 / v2 #2).
- An Editor menu that opens a scene in Single mode first offers to save, and a failed rebuild changes nothing (spec §14, code-review v1 #1; code-review v1 #2).
- No Character Select prefab references a banned sprite (`TA_2D_Currency_Bar`, `…_IconsOnly`, `Roster_Card_Fighter1/2`, `CharacterStats_Panel_Full`, `CharacterSlot_Card_Blank_HD`) (FR-09, AC-20, NFR-01).
- Do not change: `Assets/Scripts/Network/**`, server selection, `LoginScreen`, T00007's creation scene and packets, the banned sprites' files, `ROADMAP.md` (spec §14).
- The layout is authored in prefabs and the scene, with only server-driven content spawned; Editor values the owner set are kept (spec §14, T00005 D-16).
- T00015 edits the same prefab and script: build it after this ticket, never as a parallel branch (spec §14, plan §9 step 2).
- The dais bodies are git-ignored generated art. After an art build, run Shaiya > Rebuild Character Select Dais (`CharacterSelectDaisBuilder` doc; task.md §4).

## 6. Open Items

- Merge order: PR #10 merges after #9 (T00005). Once #9 is on `main`, T00017 moves from [0.7.0] to its own version, 0.8.0 (task.md §4; PR #10).
- MT-03, a notched phone in landscape, has not been run (no device); AC-17's automated check is green (verify v2 §6; task.md §4).
- Source mismatch: task.md §4 still says "`CharacterSelectDaisBuilder` has no test". code-review v1 #3 is ✅ FIXED with `CharacterSelectDaisBuilderTests` (26), and code-review.md wins.

**Optional, not scheduled:** verify v2 Improvement #1 (literal tests for AC-13's 20 cycles, AC-15's no-enter, AC-22's 120 frames, AC-28's clicks), Improvement #2 ("white on gold" comments at `PlateButton.cs:12`, `PlateButtonTests.cs:13`) (verify.md).

## 7. Future Improvements

- Create / Delete actions: T00007, through this ticket's buttons (spec §4 Not Included; D-02).
- Change Faction: T00018. Settings: no server call yet (spec §4 Not Included).
- Server values for TP, DP, combat stats and guild need a stats packet (spec §4 Not Included; D-21).
- Rotating the model by drag, or swapping its animation (spec §4 Not Included).
- Moving failures into toasts: T00015 (spec §4 Not Included).
- Pixel-identical Figma art, if the designer exports it later, is a sprite swap with no code change (spec §4 Not Included; D-24; NFR-04).
- Settle the server's real per-realm character limit (verify v2 Suggestion #1; A-02; T00007 Q-05).
- Investigate the intermittent HUD test `InputAllocationTests.CodeReview06_…`, which is not this ticket's (verify v2 Suggestion #2).
- verify v2 Improvements #1 and #2 (§6 above).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.2 | Done | Exact ACs (AC-01 – AC-31), the FR-05 dais rules, the D-xx rationale, §16 change history |
| [plan.md](./plan.md) | rev 7 | Done | Per-task files and Done When, the §8 AC walk, §9 user commands |
| [task.md](./task.md) | — | Next step `/webkit-summarize` (this run) | The run-by-run log (§5) and what waits (§4) |
| [verify.md](./verify.md) | v2.1 | ✅ PASS (after fix pass v2.1) | Per-AC evidence, the rig check, the Case 1 corrections, v1's findings in its run history |
| [code-review.md](./code-review.md) | v1.1 | APPROVED (after fix pass v1.1) | The dais builder findings and their fixes; what not to regress |

<!-- Run history -->
