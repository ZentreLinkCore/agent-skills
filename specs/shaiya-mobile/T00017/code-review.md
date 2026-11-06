# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00017 (shaiya-mobile) |
| Branch | `T00017` in worktree `../shaiya-mobile-T00017`: T00017's own part only, the merge `9ab2cf5` over `origin/T00005` (merge base `104121f`) plus the uncommitted work (base `origin/T00005`, 40 files changed, +1,695/-76 lines) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-11-06 |
| Review Run | v1.1 — fix pass 2026-11-06 by /webkit-fix: Findings #1–#5 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-11-06): Findings #1–#5 fixed by /webkit-fix (#2–#5 named by the user) and confirmed by their own scenarios (EditMode 448/448 under `-nographics`, PlayMode 121/121).

The runtime changes are sound and well tested:

- the bow and crossbow hand rule;
- the `PlateButton` label colours with a `Sync` after every `interactable` write;
- the empty account's roster;
- the no-GPU guard and the popup order.

The one problem to fix before merge is in the new Editor tool. **Shaiya > Rebuild Character Select Dais** opens `CharacterSelect.unity` without offering to save the open scene, so unsaved Editor work is silently thrown away (Finding #1). Its sibling tool already guards against this. The same tool also saves a half-rebuilt scene on failure, and it has no test (Findings #2, #3).

---

## Changed Areas

- **Frontend:**
  - `CharacterDaisPreview`: bow and crossbow carried in the left hand, unmirrored; tunable bow rotation and offset; the `GraphicsAvailable` guard.
  - `WeaponMount`: `Show(mesh, material, mirrored)` and `MirroredScale`.
  - `CharacterSelectScreen`: the empty account gets the roster; `PlateButton.Sync` after every `ready.interactable` write.
  - `PlateButton`: optional label and two label colours.
  - `CharacterActions.prefab`: `ENTER REALM` and a `PlateButton`.
  - `CharacterSelectionUI.prefab`: `EmptyRosterPopup` after `CharacterSelection`.
  - `NetworkSessionManager`: the Editor demo roster now carries kills, weapons and sex, with a legal Elf Mage.
- **Backend:** None. Nothing under `Assets/Scripts/Network/**`.
- **Database:** None in the app. The dev-only SQL Server scripts are under Other.
- **Other:**
  - Editor tool `CharacterSelectDaisBuilder` (new, 295 lines).
  - `ArtPipelineBuild` builds eagerly in `OneTimeSetUp`; `[Category("ArtPipeline")]` on 13 art fixtures; `CharacterPrefabBudgetTests` raised to 66 bones.
  - Test changes: `PlateButtonTests` (new), and `CharacterDaisPreviewTests`, `CharacterSelectionLayoutTests`, `ScreenPrefabTests`, `ScreenPrefabRuntimeTests`, `CharacterEditTests`, `DaisControllerTests`.
  - Tooling: `tools/run-tests.ps1` (new: runs the suites in robocopy-mirrored shadow projects); `dev_server.py` reads the local SQL Server through `sqlcmd -E` by default; 4 new dev SQL / PowerShell scripts.
  - `CHANGELOG.md`.

---

## Findings

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Bug prevention — the dais rebuild menu silently discards the open scene's unsaved changes
- **File:** [`Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs`](../../../../shaiya-mobile-T00017/Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs#L100)
- **Line:** 100 (`ExecuteMenuRebuild`) → 127 (`EditorSceneManager.OpenScene(ScenePath, OpenSceneMode.Single)`)
- **Issue:**
  - The menu path calls `Rebuild()`, which opens `CharacterSelect.unity` in `Single` mode. That closes every open scene without asking to save.
  - Failure scenario: the owner has unsaved edits in any open scene (Login, CharacterSelect, Bootstrap) and runs **Shaiya > Rebuild Character Select Dais**. The edits are gone, with no prompt and no log.
  - The sibling tool in the same folder guards exactly this: `DaisBodyWiring.cs:24`, `if (!Application.isBatchMode && !EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;`.
- **Why It Matters:**
  - The tool is meant for the owner's Editor sessions ("Run this after Shaiya > Build Character Prefabs"), and those sessions are where this project's layout is authored.
  - Lost Editor work can't be recovered, and nothing tells the user it happened.
- **Recommended Fix:** At the top of `ExecuteMenuRebuild` (`:100`), before `Rebuild()`, add `if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;`. The batch path (`ExecuteBatchRebuild`) needs no prompt.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: the menu asks to save the open scenes first and stops when the user cancels (`CharacterSelectDaisBuilder.cs:114`, through the `MayCloseOpenScenes` seam at `:103`: batch mode, or `SaveCurrentModifiedScenesIfUserWantsTo`). Test: `Assets/Tests/EditMode/Art/CharacterSelectDaisBuilderTests.cs:55` `TheMenu_LeavesTheUsersSceneOpen_WhenTheyCancelTheSavePrompt` (failed before: the user's scene was replaced by the dais scene; passes now).

### MEDIUM

#### Finding #2

- **Finding:** Error handling — a failed rebuild still destroys the bodies and saves the scene
- **File:** [`Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs`](../../../../shaiya-mobile-T00017/Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs#L160)
- **Line:** 160–163 (destroy), 221–226 (write and save)
- **Issue:**
  - Every body under `Models` is destroyed before any prerequisite is checked. A race whose prefab is missing (`:175-179`), or whose body code fails to parse (`:181-185`), is then skipped.
  - Yet the scene is saved unconditionally (`:223-224`) with the shortened body table, even though `report.Ok` is false.
  - Example: after a partial art build that lost the Deatheye prefabs, the rebuild deletes the 4 working Deatheye bodies from `CharacterSelect.unity` and saves. Selecting a Deatheye then hides the dais.
  - The menu does `Debug.LogError` the summary, but the damage is already on disk.
- **Recommendation:**
  - Validate before destroying. First resolve every race's prefab path and body code, and the layer. If `MissingPrefabs` or `Problems` is non-empty, return the report without touching or saving the scene.
  - Only then destroy, instantiate, `WriteBodies` and save.
  - At minimum, skip `EditorSceneManager.SaveScene` when `!report.Ok`.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: every race's prefab, body code and `_Dais` prefab, the layer and the weapon table are resolved first; any problem returns the report before the old bodies are destroyed or the scene is saved (`CharacterSelectDaisBuilder.cs:213`, destroy now at `:225`). Test: `Assets/Tests/EditMode/Art/CharacterSelectDaisBuilderTests.cs:85` `ARebuildWithMissingPrefabs_LeavesTheSceneAsItWas` (failed before: the probe's file was rewritten without its old body; passes now).

#### Finding #3

- **Finding:** Test coverage — the new Editor tool ships without a test
- **File:** [`Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs`](../../../../shaiya-mobile-T00017/Assets/Editor/AssetPipeline/CharacterSelectDaisBuilder.cs#L233)
- **Line:** 233 (`TryReadBodyCode`), 123 (`Rebuild`)
- **Issue:**
  - `testing.md` "Every Code Change Ships With a Test (MANDATORY)". No test references `CharacterSelectDaisBuilder` (`grep -rl CharacterSelectDaisBuilder Assets/Tests` is empty), and `task.md` §4 records it as untested.
  - Its body-code parsing decides each body's race, sex and class group: `humf`, `elwr`, `viwm`. A wrong letter mapping would silently mis-wire the dais, for example the female body for a male character, and no suite would notice.
  - Findings #1 and #2 would also have been caught by a test of `Rebuild`.
- **Recommendation:**
  - Add an EditMode test for `TryReadBodyCode` (make it `internal`; `Tests.EditMode` is not yet admitted to the Editor assembly, so either add `InternalsVisibleTo` there or test it through a public wrapper). Cover the 16 shipped codes, plus the rejects: a short code, an unknown race, an unknown sex letter, an unknown group letter.
  - Add a `Rebuild` test on a probe scene that asserts a missing prefab leaves the scene unsaved (Finding #2).
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: `TryReadBodyCode` is `internal` (`:261`) and the Editor assembly admits `Tests.EditMode` (`Assets/Editor/AssetPipeline/AssemblyInfo.cs`); `Rebuild` / the menu take a probe scene and prefab folder. Test: `Assets/Tests/EditMode/Art/CharacterSelectDaisBuilderTests.cs` — 16 shipped codes (`:107`), 6 rejects (`:115`), every playable body's code (`:121`), plus the #1 / #2 scenarios on a probe scene; 26/26 green.

### LOW

#### Finding #4

- **Finding:** Stale documentation — `WeaponMount` says the left mount holds only a dual weapon's copy
- **File:** [`Assets/Scripts/UI/Screens/WeaponMount.cs`](../../../../shaiya-mobile-T00017/Assets/Scripts/UI/Screens/WeaponMount.cs#L9)
- **Line:** 9–10 (class summary), 15 (`[Tooltip]` on `offHand`)
- **Suggestion:**
  - Both say "the left (off-hand) mount holds only a dual weapon's second copy". But `CharacterDaisPreview.Arm` puts a bow and a crossbow on that mount (`CharacterDaisPreview.cs:159`, `:171-187`, spec D-23), and this file's own `MirroredScale` doc says so (`:24-28`).
  - The tooltip is what a designer reads in the Inspector.
  - Restore the D-23 wording, for example: "the left mount holds a bow or crossbow, unmirrored, or a dual weapon's mirrored second copy".
  - `code-quality.md` §5: keep documentation in step with the behaviour it describes.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: the class summary and the `offHand` tooltip say the left mount holds a bow or crossbow, unmirrored, or a dual weapon's mirrored second copy (`WeaponMount.cs:9-11`, `:16`). Test: None — documentation only; the behaviour it describes is `CharacterDaisPreviewTests` `Show_ABow_…` / `Show_ACrossbow_…` / `Show_ADualWeapon_…` (green).

#### Finding #5

- **Finding:** Misleading tooltip and unused API — the bow hold does not "apply live"
- **File:** [`Assets/Scripts/UI/Screens/CharacterDaisPreview.cs`](../../../../shaiya-mobile-T00017/Assets/Scripts/UI/Screens/CharacterDaisPreview.cs#L52)
- **Line:** 52–55 (tooltip), 62, 65 (`BowRotation`, `BowOffset`)
- **Suggestion:**
  - The tooltip tells the owner to "turn these until the grip looks right; the values apply live". But `bowRotation` and `bowOffset` are applied only inside `Arm` (`:186-187`), which runs on `Show`, that is on a card tap. There is no `OnValidate` and no per-frame code (by design, AC-22), so an Inspector change shows nothing until the Archer's card is tapped again.
  - Either say "apply on the next card tap", or re-arm the shown model from an `OnValidate` (Editor-only).
  - The public getters `BowRotation` and `BowOffset` have no caller in `Assets/` (grep), so drop them unless a test is meant to read them.
- **Resolution:** ✅ FIXED — 2026-11-06, /webkit-fix: the tooltip now says a change shows the next time the Archer's card is tapped (`CharacterDaisPreview.cs:53-56`); the unused `BowRotation` / `BowOffset` getters are removed (no caller in `Assets/`). Test: None — tooltip text and dead getters; the suites compile and pass (EditMode 448/448, PlayMode 121/121).

### INFO

- **Observation:** Pre-existing: `dev_server.py` builds its SQL by interpolation; its docstring says "Callers only ever interpolate validated account names and integers". This diff changes only the transport (`sqlcmd -E` as an argv list, no shell; the docker path unchanged). Dev-only, local database.
- **Observation:** Already tracked, not re-listed: the "white on gold" doc comments at `PlateButton.cs:12` and `PlateButtonTests.cs:13` are `verify.md` Improvement #2.
- **Observation:** `tools/run-tests.ps1` is Windows-only (robocopy, junctions, `Win32_Process`). Its `/MIR` only ever targets the shadow folders (`<ShadowRoot>\<Platform>`), never the project. On macOS the suites run through the Unity CLI directly, as this ticket's runs did.
- **Observation:** Not reviewed: T00005's merged files (≈ 600, reviewed under T00005 / PR #9). The dev SQL scripts were read for secrets and scope only: no password, and every write is keyed by `@CharID`.

---

## Positive Feedback

- `CharacterDaisPreview.Arm` separates **which hand** (`IsHeldInTheLeftHand`) from **whether to mirror** (`dual && mount.IsOffHand`). That fixes the crossbow pointing backwards without special-casing meshes. `ShownWeapon` stays the character's weapon even on the left mount, so the tests read naturally.
- `WeaponMount.Show(mesh, material, mirrored)` keeps the old two-argument overload's behaviour (`mirrored: offHand`), so existing callers are unaffected.
- The no-GPU path is a small `internal static Func<bool>` seam behind `InternalsVisibleTo`, with every dependent fixture saving and restoring it. Batch `-nographics` runs now cover the hidden path and the shown path.
- `PlateButton`'s label colouring is opt-in (`label` left empty keeps the authored colour), so the server list's Enter plate didn't change. The plate and the label move together through one `Sync`.
- The empty account reuses the normal roster path (`WirePageBar`, `ShowRosterPage(0)`, `ClearSelection`) instead of a parallel one, and `_profiles = Array.Empty` stops a page turn from resurrecting the previous account's cards.
- `ArtPipelineBuild` moved the art build into `OneTimeSetUp`, where NUnit's 180-second per-test limit doesn't apply. That fixes the alphabetical-first-reader timeout at its cause.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings (Findings #1–#5 fixed in fix pass v1.1).

<!-- Run history -->
- v1 — 2026-11-06 — initial review of T00017's part (40 files over `origin/T00005`, merged + uncommitted): 1 HIGH (dais rebuild menu drops unsaved scene edits), 2 MEDIUM (failed rebuild still saves; builder untested), 2 LOW (WeaponMount doc; bow tooltip and unused getters) — CHANGES REQUIRED
