# Implementation Plan — Character Select Redesign (Figma 35:21)

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00017 |
| Feature Name | Character Select Redesign (Figma 35:21) |
| Specification | `.agents/specs/shaiya-mobile/T00017/spec.md` |
| Based on Spec Version | 1.1 |
| Plan Revision | 2 |
| Created Date | 2026-11-04 |
| Plan Status | Draft |

> Plan Status is **Draft** while spec Q-01 (the designer's text-free art) is open. Q-01 blocks only TASK-09; TASK-01 – TASK-08 and TASK-10's automated part are executable once §9 steps 1–2 have run.

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile` (Unity 3D / C# mobile), resolved by `shaiya-mobile/Assets/` and `ProjectSettings/` (`core/project-gate.md`) |
| Backend | None — client-only (spec §8 Backend) |
| Frontend | Unity 6000.6.7f1, URP, uGUI + TextMeshPro; assembly `UI.Screens` (`Assets/Scripts/UI/Screens/`); scene `Assets/Scenes/CharacterSelect.unity` |
| HTTP client | N/A — `GameClient` (T00005), unchanged |
| State | `CharacterSelectScreen` (selection, busy), `CharacterSelectionView` (spawned slots), `CharacterDaisPreview` (preview on / off) |
| Database conventions | N/A |
| Design system | Editor-authored prefabs under `Assets/Prefabs/UI/CharacterSelect/` (T00005 D-16); art in `Assets/Resources/UI/{Login,CharacterSelect}/`; `PlateButton`, `CardPalette`, `CanvasMetrics` (1 dp = 2.625 units) |
| Reference implementation | `CharacterSelectionView.ShowSlots` / `ClearSlots` (spawn into a `VerticalLayoutGroup`); `PlateButton` on `LoginScreen.prefab`'s `LoginButton` (idle / active plates) |
| Checks | Compilation through the test runs below; `node .agents/scripts/check-changed.mjs` does not apply |
| Tests | Unity Test Framework, batch mode, from the repository root: `/Applications/Unity/Hub/Editor/6000.6.7f1/Unity.app/Contents/MacOS/Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform EditMode -testResults <file>`, then `-testPlatform PlayMode`; one fixture with `-testFilter`. The Unity Editor must be closed. Screens are mounted with `Assets/Tests/PlayMode/UI/ScreenPrefabs.cs`. **Pre-existing failures:** `HudAllocationTests.AC18_*` and `ScreenTouchTargetTests.LoginScreen_*`; `ScreenTouchTargetTests.CharacterSelectScreen_*` is expected to **pass** after TASK-07 (AC-17). **Unity side effect:** batch runs rewrite `ProjectSettings/ProjectSettings.asset` (drop `SENTIS_ANALYTICS_ENABLED`) and `shaiya-mobile.slnx` (project order); restore both after each run. Exception: TASK-01's `TagManager.asset` change is intended |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Roster spawning | `Assets/Scripts/UI/Screens/CharacterSelectionView.cs` | `ShowSlots(count)` into `slotContainer` with a `VerticalLayoutGroup`; `maxSlots` = 3 | EXTEND — `maxSlots` 5, + `statsPanel`, + `preview` |
| Slot card binding and class art | `CharacterSlotView.cs` | `Bind`, `SetSelected`, class-art table, `defaultCard` | REUSE; only prefab data changes |
| Name / stats binding | `CharacterInformationView.cs` | `Bind`, `BindStats`, seven action `Button` fields | EXTEND — drop the seven, + `rankStars` |
| Enter Realm plates | `PlateButton.cs` | idle / active sprites by `interactable` | REUSE on `ReadyButton` |
| Dais 3D preview | `grep -rn "RenderTexture\|targetTexture" Assets/Scripts`; `git ls-tree -r --name-only origin/T00007 \| grep -i preview` | NONE on this branch. `origin/T00007` has `CharacterPreviewStage.cs`, which is unmerged, swaps race prefabs by `ShowRace` and renders full screen (its D-06) | CREATE `CharacterDaisPreview`, under its own name (spec D-10) — no in-canvas preview exists |
| Character model | `Assets/Art/Generated/Prefabs/*.prefab` | `Human`, `Elf`, `Vail`, `Deatheye`; `Human` has an `Animator` with a controller | REUSE `Human.prefab` (A-03) |
| Render layer | `ProjectSettings/TagManager.asset` | Built-ins only (Default, TransparentFX, Ignore Raycast, Water, UI) | CREATE user layer 8 `CharacterPreview` |
| "Empty Slot" art | `Assets/Resources/UI/{Login,CharacterSelect}/` | `TA_2D_Roster_Card_EmptySlot.png` (649 × 187, "Empty Slot" painted: static text, allowed) | REUSE |
| Occupied-slot stand-in | same | `TA_2D_Roster_Card_Empty.png` (field labels only, no values) | REUSE until Q-01 |
| Name-panel stand-in | same | `TA_2D_Roster_HeaderCard_Blank.png` | REUSE until Q-01 |
| Stats stand-ins | same | `TA_2D_Stats_{Guild,Attr,Combat}Card_Blank.png`, `TA_2D_Pill_CombatPower_Blank.png` | REUSE until Q-01 |
| Currency-bar stand-in | same | NONE text-free (`TA_2D_Currency_Bar` and `TA_2D_Currency_IconsOnly` both paint "TP: 432 / DP: 0") | REUSE the LoginScrim plate `Assets/UI/Screens/Screen_Pill_128x128_r28_w2_0A0D14D1_334761BF_b69b7e2f.png` with the existing `TA_2D_Icon_TP_Coin` / `TA_2D_Icon_DP_Diamond` |
| Enter Realm plates | `Assets/Resources/UI/Login/` | `TA_2D_Btn_Gold_Ready.png` (current READY plate), `TA_2D_Btn_Bronze_Pressed.png` | REUSE |
| Status line plate | `CharacterSelectionUI.prefab` `StatusPanel` | LoginScrim plate | REUSE, moved |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `shaiya-mobile/ProjectSettings/TagManager.asset` | Modify | TASK-01 | FR-05, D-08 |
| 2 | `shaiya-mobile/Assets/UI/Screens/CharacterPreview.renderTexture` **(new)** | Create | TASK-01 | FR-05 |
| 3 | `shaiya-mobile/Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` | Modify | TASK-01, TASK-03, TASK-04, TASK-08, TASK-09 | AC-04, AC-19, AC-20, AC-21 |
| 4 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterDaisPreview.cs` **(new)** | Create | TASK-02 | FR-05, NFR-02, NFR-05 |
| 5 | `shaiya-mobile/Assets/Tests/PlayMode/UI/CharacterDaisPreviewTests.cs` **(new)** | Create | TASK-02 | AC-22, AC-23 |
| 6 | `shaiya-mobile/Assets/Scenes/CharacterSelect.unity` | Modify | TASK-03 | FR-05 |
| 7 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectionView.cs` | Modify | TASK-03 | FR-04, FR-05 |
| 8 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` | Modify | TASK-03, TASK-04, TASK-07, TASK-08 | FR-01, FR-05, FR-07, FR-08 |
| 9 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/CharacterSlot.prefab` | Modify | TASK-04, TASK-09 | FR-02, FR-09 |
| 10 | `shaiya-mobile/Assets/Tests/EditMode/UI/CharacterSelectionLayoutTests.cs` | Modify | TASK-04, TASK-05, TASK-06, TASK-07 | AC-04, AC-06, AC-07, AC-08, AC-14 |
| 11 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/CharacterInformation.prefab` | Modify | TASK-05, TASK-06, TASK-09 | FR-03, FR-04, FR-09 |
| 12 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterInformationView.cs` | Modify | TASK-05, TASK-06 | FR-03, FR-04 |
| 13 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/CharacterActions.prefab` | Modify | TASK-07 | FR-06 |
| 14 | `shaiya-mobile/Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-08 | FR-01, FR-03 – FR-08 |
| 15 | `shaiya-mobile/Assets/Prefabs/UI/CharacterSelect/EmptyRosterPopup.prefab` | Delete | TASK-08 | FR-08 |
| 16 | `shaiya-mobile/Assets/Tests/PlayMode/UI/CharacterSelectRedesignTests.cs` **(new)** | Create | TASK-08 | AC-01 – AC-03, AC-05 – AC-15, AC-18 |
| 17 | `shaiya-mobile/Assets/Resources/UI/CharacterSelect/` (Q-01 text-free PNGs) **(new)** | Create | TASK-09 | FR-09 |

Each new file ships with its `.meta`.

---

## 4. Phase 1 — Preparation

- **Goal:** the render layer and the render texture the dais needs exist.
- **Exit check:** `-testPlatform EditMode -testFilter ShaiyaMobile.Tests.EditMode.UI.ScreenPrefabTests` green.

- [ ] **TASK-01 — Add the CharacterPreview layer and its render texture**
  - **Files:** `ProjectSettings/TagManager.asset` (Modify); `Assets/UI/Screens/CharacterPreview.renderTexture` (Create); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify)
  - **Change:** user layer 8 named `CharacterPreview`; render texture 512 × 1024, colour format R8G8B8A8_UNorm, depth-stencil D24_UNorm_S8_UInt, no mipmaps, bilinear, clamp.
  - **Test:** `ScreenPrefabTests.TheDaisPreview_HasItsLayerAndTexture` — `LayerMask.NameToLayer("CharacterPreview") == 8`; the asset loads as a `RenderTexture` with width 512, height 1024 and `useMipMap == false`.
  - **Covers:** FR-05, D-08
  - **Depends on:** None (§9 step 1 done)
  - **Done when:** the test passes in EditMode

---

## 5. Phase 2 — Backend

- **Goal:** None — client-only (spec §8 Backend).
- **Exit check:** N/A.

None.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** the roster matches spec §8 Layout and every FR's behaviour, authored in the prefabs and the scene.
- **Exit check:** EditMode and PlayMode suites green, except the pre-existing failures in §1. `ScreenTouchTargetTests.CharacterSelectScreen_*` green. No `Assets/Editor` one-shot script left in the tree.

- [ ] **TASK-02 — CharacterDaisPreview component**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterDaisPreview.cs` (Create); `Assets/Tests/PlayMode/UI/CharacterDaisPreviewTests.cs` (Create)
  - **Change:**
    - **Members.** `public sealed class CharacterDaisPreview : MonoBehaviour` with `[SerializeField] Camera? previewCamera`, `GameObject? model`, `RawImage? display`; `public bool IsShowing`.
    - **`Show()`.** Return without effect (display inactive) when `SystemInfo.graphicsDeviceType == GraphicsDeviceType.Null` or `model == null` or `previewCamera == null`. Otherwise activate the model and the display, and enable the camera.
    - **`Hide()`.** Disable the camera, deactivate the model and the display.
    - **Constraints.** No `Update` work, no `Instantiate`, no `new` per call (spec §8, NFR-02).
  - **Test:** `CharacterDaisPreviewTests`, on a rig built in the test (camera + `GameObject` + `RawImage` under a canvas):
    - `Show` → camera enabled, display and model active;
    - `Hide` → all off;
    - model `null` → display inactive, no exception (AC-23);
    - 120 frames with the stage shown → `Is.Not.AllocatingGCMemory()` (AC-22).
  - **Covers:** FR-05, NFR-02, NFR-05, AC-22, AC-23, D-10
  - **Depends on:** TASK-01
  - **Done when:** `-testFilter ShaiyaMobile.Tests.PlayMode.UI.CharacterDaisPreviewTests` green

- [ ] **TASK-03 — Author the dais: preview rig and display**
  - **Files:** `Assets/Scenes/CharacterSelect.unity` (Modify); `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (Modify); `Assets/Scripts/UI/Screens/CharacterSelectionView.cs` (Modify); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify)
  - **Change:**
    - **Scene.** Root `CharacterPreviewRig` at (0, −1000, 0), inactive, with `CharacterDaisPreview`. Children:
      - `PreviewCamera`: `targetTexture` = `CharacterPreview.renderTexture`, culling mask = `CharacterPreview` only, background Solid Color (0, 0, 0, 0), post-processing off, framing the model full-body;
      - `PreviewLight`: directional, culling mask `CharacterPreview`;
      - a `Human.prefab` instance with every child on layer `CharacterPreview`.
    - **Prefab.** `CharacterSelectionUI.prefab`: the `CharacterSelection/CharacterPreview` `Image` becomes a `RawImage` with texture `CharacterPreview.renderTexture`, centre (16, −73), 317 × 634, `raycastTarget` off.
    - **View.** `CharacterSelectionView` gains `[SerializeField] RectTransform? statsPanel` and `[SerializeField] CharacterDaisPreview? preview`, with getters.
    - **Wiring in the scene.** The stage's `display` → that `RawImage`; `CharacterSelectionView.preview` → the stage.
  - **Test:** `ScreenPrefabTests.TheCharacterSelectScene_AuthorsTheDaisRig`. It opens the scene additively and asserts:
    - the rig's camera `targetTexture` is the asset, and its `cullingMask == 1 << 8`;
    - every renderer under the model is on layer 8;
    - the view's `preview` and the stage's `display` are wired;
    - the display's texture is the asset.
  - **Covers:** FR-05, AC-10 (authoring)
  - **Depends on:** TASK-02
  - **Done when:** the test passes; `ScreenPrefabTests.EveryInspectorReference_IsWired` keeps `preview` in its scene-wired exceptions (like `background`)

- [ ] **TASK-04 — Five-slot roster column**
  - **Files:** `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (Modify); `Assets/Prefabs/UI/CharacterSelect/CharacterSlot.prefab` (Modify); `Assets/Tests/EditMode/UI/CharacterSelectionLayoutTests.cs` (Modify); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify)
  - **Change:**
    - **Column.** Per spec §8 Layout (left edge −827, top 60 below the safe area's top, width 437).
    - **Empty slots.** An `EmptySlots` column with a `VerticalLayoutGroup` (spacing 23, upper-centre, no size control) holding five `Image`s of `TA_2D_Roster_Card_EmptySlot`, 437 × 126, `raycastTarget` off. `RosterSlots` gets the same rect and layout settings, drawn after `EmptySlots`.
    - **`maxSlots`.** 5.
    - **`CharacterSlot.prefab`.**
      - Size 437 × 126.
      - Frame sprite `TA_2D_Roster_Card_Empty` (stand-in; field labels painted). The `Level`, `Class`, `Online`, `Location` labels show values only, beside the painted labels.
      - Class-art table: every `Card` cleared to `None` (the class cards paint sample values, FR-09). `Icon` entries kept.
      - `defaultCard` = `TA_2D_Roster_Card_Empty`.
  - **Test:**
    - `CharacterSelectionLayoutTests`: `MaxSlots == 5`; `TheEmptySlots_AreFiveStaticCards` (5 `Image`s, no `Selectable`, `raycastTarget` false — AC-04); `Layout_StaysInsideTheCanvas` covers the new column.
    - `ScreenPrefabTests.NoBannedSpriteIsReferenced`: walks every `Image.sprite` and `CharacterSlotView` class-art entry in `Assets/Prefabs/UI/CharacterSelect/*.prefab`; none is in spec FR-09's banned list (AC-20).
  - **Covers:** FR-01, FR-02, FR-09, AC-04, AC-20
  - **Depends on:** TASK-03
  - **Done when:** both test files green

- [ ] **TASK-05 — Currency bar and name panel**
  - **Files:** `Assets/Prefabs/UI/CharacterSelect/CharacterInformation.prefab` (Modify); `Assets/Scripts/UI/Screens/CharacterInformationView.cs` (Modify); `Assets/Tests/EditMode/UI/CharacterSelectionLayoutTests.cs` (Modify)
  - **Change:**
    - **Currency bar.** `TpPill` and `DpPill` become one `CurrencyBar`, 437 × 33 at the column head: the LoginScrim plate, `TA_2D_Icon_TP_Coin` and `TA_2D_Icon_DP_Diamond`, and the existing `tp` / `dp` labels.
    - **Name panel.** `NameCard` becomes `NamePanel`: 437 × 158 on `TA_2D_Roster_HeaderCard_Blank`, with the `playerName` and `playerTitle` labels and a `RankStars` group (three `TA_2D_Icon_Rank_Star` images), inactive.
    - **Art buttons.** The `ChangeName`, `Title` and `NameColor` controls lose their `Button` (drawn as art, D-07).
    - **`CharacterInformationView`.** − `changeName`, `changeTitle`, `nameColor`; + `[SerializeField] GameObject? rankStars` (left inactive by `Bind`). `UnimplementedActions()` lists only the remaining buttons.
  - **Test:** `CharacterSelectionLayoutTests`:
    - `Information_NameCard_ShowsTheSelectedCharacter` keeps passing;
    - new `TheCurrencyBar_ShowsPlaceholdersWithoutData` — "TP: —", "DP: —" (AC-06, AC-07);
    - new `RankStars_StayHiddenWithoutARank`.
  - **Covers:** FR-03, AC-06, AC-07
  - **Depends on:** TASK-04
  - **Done when:** `CharacterSelectionLayoutTests` green

- [ ] **TASK-06 — Stats panel**
  - **Files:** `Assets/Prefabs/UI/CharacterSelect/CharacterInformation.prefab` (Modify); `Assets/Scripts/UI/Screens/CharacterInformationView.cs` (Modify); `Assets/Tests/EditMode/UI/CharacterSelectionLayoutTests.cs` (Modify)
  - **Change:**
    - **Group.** `CombatPowerPill`, `ModePill`, `GuildCard`, `AttributesCard` and `CombatCard` go under a `StatsPanel` rect: left edge 355, top 383, 547 × 816, per spec §8 Layout.
    - **Labels.** `Guild Info`, `Equipment`, `Member` (renamed from `Inspect`) and `VIEW DETAILED STATS` lose their `Button`.
    - **`CharacterInformationView`.** − `guildInfo`, `equipment`, `inspect`, `detailedStats`.
    - **Wiring.** `CharacterSelectionView.statsPanel` (`CharacterSelectionUI.prefab`) is wired to `StatsPanel`.
  - **Test:** `CharacterSelectionLayoutTests`:
    - `TheStatsPanel_HoldsNoButton` (AC-08);
    - the existing `Stats_*` binding tests keep passing;
    - `EveryConceptButton_MeetsTheTouchMinimum` keeps passing over the remaining buttons.
  - **Covers:** FR-04, AC-08
  - **Depends on:** TASK-05
  - **Done when:** `CharacterSelectionLayoutTests` green

- [ ] **TASK-07 — Action row, Back and status line**
  - **Files:** `Assets/Prefabs/UI/CharacterSelect/CharacterActions.prefab` (Modify); `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (Modify); `Assets/Tests/EditMode/UI/CharacterSelectionLayoutTests.cs` (Modify)
  - **Change:**
    - **Action row.**
      - Centre y = −456.
      - `ReadyButton`: 423 × 126; label `"Enter Realm"`; + `PlateButton` (`idlePlate` = `TA_2D_Btn_Bronze_Pressed`, `activePlate` = `TA_2D_Btn_Gold_Ready`).
      - Circles: 126 × 126, 23 apart, symmetric.
    - **Back.** `BackBtn` becomes 126 × 126, anchored top-right of the safe area, 21 from both edges.
    - **Status line.** `StatusPanel` becomes 600 × 44, its bottom 10 above the action row.
  - **Test:**
    - `CharacterSelectionLayoutTests`: `BottomRow_IsSymmetricAroundTheReadyPlate`, `BottomRow_MeetsTheTouchMinimum`; new `TheReadyButton_ReadsEnterRealm`.
    - PlayMode `ScreenTouchTargetTests.CharacterSelectScreen_EveryControlMeetsTheTouchMinimum` now passes (AC-17).
  - **Covers:** FR-06, FR-07, NFR-06, AC-14 (layout), AC-16, AC-17
  - **Depends on:** TASK-06
  - **Done when:** both test files green; the touch-target test for Character Select passes

- [ ] **TASK-08 — Roster behaviour: empty account, Enter Realm state, stats and preview visibility**
  - **Files:** `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify); `Assets/Prefabs/UI/CharacterSelect/CharacterSelectionUI.prefab` (Modify); `Assets/Prefabs/UI/CharacterSelect/EmptyRosterPopup.prefab` (Delete); `Assets/Tests/PlayMode/UI/CharacterSelectRedesignTests.cs` (Create); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify)
  - **Change:**
    - **`CharacterSelectScreen.ShowCharacters`, 0 entries.**
      - Keep `characterSelection` active.
      - `ShowSlots(0)`; `statsPanel` inactive; `preview.Hide()`.
      - `ready.interactable = false`, then `PlateButton.Sync(ready)`.
      - Status "No characters"; `Information.Bind` with a placeholder profile.
      - No popup.
    - **1 or more entries.** As today, plus: `statsPanel` active, `preview.Show()`, `ready.interactable = true` + `PlateButton.Sync`.
    - **`ShowServers`.** `preview?.Hide()`.
    - **Popup retired.** − `emptyRosterPopup` and `ShowEmptyRoster`. Remove the nested `EmptyRosterPopup` instance from `CharacterSelectionUI.prefab`, then delete `EmptyRosterPopup.prefab` and its `.meta` once a GUID search finds no reference.
  - **Test:**
    - `CharacterSelectRedesignTests` (PlayMode), mounting `CharacterSelectionUI.prefab` with a test rig assigned to `preview`:
      - AC-01 – AC-03 (slot counts with 0 / 3 / 6);
      - AC-05 (slot values);
      - AC-06, AC-07, AC-09 (placeholders, stats hidden);
      - AC-10 – AC-12 (preview on / off);
      - AC-13 (20 cycles);
      - AC-14, AC-15 (Enter Realm states; `onClick` with 0 characters sends nothing — `FakeShaiyaServer.ReceivedBytes` unchanged);
      - AC-18 (no `PopupController`).
    - `ScreenPrefabTests`: drop `EmptyRosterPopup.prefab` from its cases; new `TheEmptyRosterPopup_IsRetired` (asset absent, GUID unreferenced — AC-19).
  - **Covers:** FR-01, FR-03 – FR-08, AC-01 – AC-03, AC-05 – AC-15, AC-18, AC-19
  - **Depends on:** TASK-07
  - **Done when:** `CharacterSelectRedesignTests`, `ScreenPrefabTests`, `LoginFlowTests` and `SessionManagerWiringTests` green; `LoginFlowTests.EmptyCharacterList_ShowsNoCharacters` still reads "No characters"

- [ ] **TASK-09 — Swap in the text-free art** — BLOCKED (Q-01)
  - **Files:** `Assets/Resources/UI/CharacterSelect/` (Create: the delivered PNGs and their `.meta`, imported as Sprite); `Assets/Prefabs/UI/CharacterSelect/CharacterInformation.prefab` (Modify); `Assets/Prefabs/UI/CharacterSelect/CharacterSlot.prefab` (Modify); `Assets/Tests/EditMode/UI/ScreenPrefabTests.cs` (Modify)
  - **Change:**
    - **Panels.** Assign the delivered currency bar, name panel and stats panel.
    - **Slot cards.** Fill the class-art table's `Card` entries with the six delivered class cards, and set `defaultCard` to the delivered neutral card.
    - **Labels.** Move the slot labels from values-only to full `"Level: {n}"` text if the delivered cards carry no field labels (spec FR-02).
  - **Test:** `ScreenPrefabTests.TheDeliveredArt_IsInPlace` — each delivered asset is referenced where FR-09 says; `NoBannedSpriteIsReferenced` still green (AC-20, AC-21).
  - **Covers:** FR-09, AC-21
  - **Depends on:** TASK-08; Q-01 answered with the files
  - **Done when:** both tests green; MT-01 re-run

- [x] **TASK-11 — Owner-built side panel: labels, one-template empty slots, kill-rank badge** (rev 2)
  - **Files:**
    - Create: `Assets/Scripts/UI/Screens/CharacterSidePanelView.cs`, `Assets/Scripts/UI/Screens/KillRankTable.cs`, `Assets/UI/Rank/KillRankInsignia.png` (from data.sah `Interface/grade2.png`, sliced into `KillRank_01`–`KillRank_30` + `KillRank_Limit`), `Assets/UI/Rank/KillRankTable.asset`, `Assets/Tests/EditMode/UI/CharacterSidePanelTests.cs`.
    - Modify: `Assets/Prefabs/UI/CharacterSelect/CharacterSidePanel.prefab`, `CharacterSelectionUI.prefab`, `Assets/Scripts/UI/Screens/CharacterSelectionView.cs` (+ `sidePanel`), `CharacterSelectScreen.cs` (`SelectCharacter` binds it), `Assets/Scenes/CharacterSelect.unity`, `ScreenPrefabTests.cs`, `CharacterSelectionLayoutTests.cs`.
  - **Change:** spec D-11 – D-13.
    - The panel root became a RectTransform column with a vertical layout.
    - The rows and labels were re-anchored, and `RankBadge` lost its Button.
    - The five cards became one `EmptySlot` under `EmptySlots`.
    - The scene's stale removals of the old five cards were dropped.
  - **Test:** `CharacterSidePanelTests`:
    - one authored card, five shown;
    - one width and left edge, equal 23-unit gaps;
    - heights 33 / 158 / 126, and a slot is at least 48 dp tall;
    - binding values and placeholders;
    - badge per kills at 149 / 150 / 3000 / 3749 / 3750 / 12288 and beyond;
    - the badge is not a control;
    - the ladder matches KillStatus.SData.
    - `CharacterSelectionLayoutTests.SidePanel_IsWired_AndFollowsTheSelectedCharacter` also covers it.
  - **Covers:** FR-01, FR-03, D-11, D-12, D-13
  - **Done when:** the fixtures are green — done 2026-11-04 (EditMode 36/36 for the two fixtures; PlayMode `ScreenPrefabRuntimeTests` 7/7)

- [x] **TASK-12 — Character cards on the empty slots; old roster parts out; Back top-right** (rev 2)
  - **Files:** Modify:
    - prefabs: `CharacterSidePanel.prefab` (`Slots` / `EmptySlots` / `CharacterSlots`, gap 23), `CharacterSlot.prefab` (437 × 126, neutral card, values-only labels as fractions of the art), `CharacterSelectionUI.prefab` (`CharacterPreview`, `CharacterInformation`, `RosterSlots` removed; `slotContainer` → `CharacterSlots`; `maxSlots` 5; BackBtn deleted, as the owner removed it);
    - scene: `CharacterSelect.unity` (no removals);
    - code: `CharacterSlotView.cs` (values only);
    - tests: `CharacterSelectionLayoutTests.cs`, `CharacterSidePanelTests.cs`, `ScreenPrefabTests.cs`, `ScreenPrefabRuntimeTests.cs`.
  - **Change:** spec D-14.
  - **Test:**
    - `CharacterSelectionLayoutTests`:
      - `RosterCards_SitExactlyOnTheEmptySlots`;
      - the five-slot roster;
      - Back included in the 48 dp check;
      - the card shows the value only;
      - the information-panel tests mount `CharacterInformation.prefab` on its own.
    - `ScreenPrefabTests`:
      - the cards' container sits inside the side column;
      - the art floor drops 54 → 31;
      - `information` is optional.
    - `ScreenPrefabRuntimeTests`: the name binds onto the side column.
    - `ScreenTouchTargetTests.CharacterSelectScreen_*` now passes: the gaps are 23, and the undersized Back is gone.
  - **Covers:** FR-01, FR-07, D-14
  - **Done when:** both suites are green except the known HUD and Login touch failures

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass. The per-task tests already exist (each task's Test line); this phase adds the cross-task tests (an AC that spans several tasks) and runs everything together.
- **Exit check:** EditMode and PlayMode suites green except §1's pre-existing failures; MT-01 and MT-02 recorded; MT-03 recorded, or pending with its reason.

- [ ] **TASK-10 — Full suites and visual comparison with Figma**
  - **Files:** None — runs and manual checks
  - **Change:**
    - Run both suites.
    - MT-01 and MT-02: Editor Play Mode with the demo server at 3 and at 0 characters, compared side by side with Figma frames `62:21` and `66:85`.
    - MT-03 on a notched phone, or record it pending.
  - **Covers:** AC-01 – AC-23, SC-05
  - **Depends on:** TASK-01 – TASK-08 (TASK-09 when Q-01 is answered)
  - **Done when:** both suite commands report no failure beyond §1's pre-existing list; MT-01 and MT-02 recorded

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.UI.CharacterSelectRedesignTests` | TASK-08 |
| AC-02 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-03 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-04 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.UI.CharacterSelectionLayoutTests` | TASK-04 |
| AC-05 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-06 | Automated | `CharacterSelectionLayoutTests` · `CharacterSelectRedesignTests` | TASK-05, TASK-08 |
| AC-07 | Automated | `CharacterSelectionLayoutTests` · `CharacterSelectRedesignTests` | TASK-05, TASK-08 |
| AC-08 | Automated | `CharacterSelectionLayoutTests` | TASK-06 |
| AC-09 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-10 | Automated | `CharacterSelectRedesignTests` · `ScreenPrefabTests` | TASK-03, TASK-08 |
| AC-11 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-12 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-13 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-14 | Automated | `CharacterSelectRedesignTests` · `CharacterSelectionLayoutTests` | TASK-07, TASK-08 |
| AC-15 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-16 | Automated; Manual | `ScreenPrefabRuntimeTests` · MT-03 | TASK-07 |
| AC-17 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.UI.ScreenTouchTargetTests` | TASK-07 |
| AC-18 | Automated | `CharacterSelectRedesignTests` | TASK-08 |
| AC-19 | Automated | `-testFilter ShaiyaMobile.Tests.EditMode.UI.ScreenPrefabTests` | TASK-08 |
| AC-20 | Automated | `ScreenPrefabTests` | TASK-04 |
| AC-21 | Automated; Manual | `ScreenPrefabTests` · MT-01 | TASK-09 |
| AC-22 | Automated | `-testFilter ShaiyaMobile.Tests.PlayMode.UI.CharacterDaisPreviewTests` | TASK-02 |
| AC-23 | Automated | `CharacterDaisPreviewTests` · `CharacterSelectRedesignTests` | TASK-02, TASK-08 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | In `shaiya-mobile/` on branch `T00005`, commit the uncommitted editor-first refactor together with the T00016 Remember Me fix (one change set; the TMP fallback font asset in its own `chore(unity):` commit) (spec A-01) | Before TASK-01 | `git revert <commit>` |
| 2 | Decide the order with T00015: implement T00015 and T00017 one after the other, the second on top of the first, never as parallel branches (spec §14). Run `/webkit-implement T00017` from the tip of whichever landed last | Before TASK-01 | N/A — ordering |
| 3 | Ask the designer for the text-free exports in spec Q-01 and drop them in `Assets/Resources/UI/CharacterSelect/`; then `/webkit-specify T00017` records Q-01 as answered | Before TASK-09 | Remove the files |
| 4 | Close the Unity Editor before each implement run | Each run | N/A |

---

## 10. Plan Change Log

> - **Spec Minor change** that affects the plan: edit the affected tasks in place, bump **Plan Revision**, add a row. **Based on Spec Version** is unchanged.
> - **Spec Major change**: bring the plan to the new version, set **Based on Spec Version** to it, bump **Plan Revision**, add a row.
> - **Plan-only correction** (wrong path, missing task, wrong order; the spec is right): edit in place, bump **Plan Revision**, add a row.
> - A task already ticked `[x]` is never edited or unticked. A change to finished work is a new task appended to its phase.

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-11-04 | 1.0 | Created plan | All |
| 2 | 2026-11-04 | 1.1 | Spec v1.1 (D-11 – D-13): TASK-11 appended and done. TASK-04 / TASK-05's empty-slot and rank-star parts are superseded; their remaining parts (character cards over the slots, currency / name panels) follow the owner-built panel | TASK-11 |
| 2 | 2026-11-04 | 1.1 | Minor D-14: TASK-12 appended and done (cards on the empty slots, old parts removed, Back top-right, gap 23). It covers the rest of TASK-04 and Back from TASK-07 | TASK-12 |
