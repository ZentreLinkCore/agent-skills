# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (shaiya-mobile) |
| Investigation Type | Bug |
| Severity | HIGH — the character sheet, one of the ticket's three cards, renders no equipment and its item detail pane is unreachable |
| Affected Area | Mobile client · UI / Cards · frontend (Unity UGUI prefab + MonoBehaviour) |
| Branch Analyzed | `T00003` (working tree at `6e9f51c` plus the uncommitted fix pass v2.1) |
| Investigation Date | 2026-10-26 |
| Investigation Run | v1 — initial |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED

### Summary

`CharacterSheetCard.prefab` was authored with no `ItemSlot` objects at all — `EquipmentGrid` has `m_Children: []` and the component's `equipmentSlots` list is empty — and nothing populates that list at runtime, so `CharacterSheetCard.OnStateChanged`'s binding loop runs zero times. The fix is to generate the eight slots into the prefab through the existing `CardUIPrefabBuilder`, the same way the Item Mall tiles were just generated, and to add a prefab-level test so an empty list fails the suite.

---

## 2. Issue Description

- **Reported Symptom:** `CharacterSheetCard.prefab` ships with an empty `equipmentSlots` list, so the shipped character card renders no equipment slots. Found while applying `verify.md` Finding #2; not covered by any finding in that report.
- **Expected Behavior:** spec §6 FR-03 — "The card renders one slot per equipment position, each showing the equipped item's icon or a silhouette placeholder when empty". Spec §10 AC-09 — "A character with 3 of 8 equipment slots filled / The character card opens / The 3 filled slots show their item icons and the 5 empty slots show silhouette placeholders". plan TASK-16's Done-when repeats it: "The card opens showing 3 filled and 5 empty equipment slots."
- **Actual Behavior:** The card opens and renders its title, level, enchant, detail panel and close button, but the `EquipmentGrid` area is empty. No slot is ever bound, and because `SlotSelected` is subscribed only inside the binding loop, the item detail pane can never be opened from this card either.
- **Steps to Reproduce:**
  1. Open `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` and select the root `CharacterSheetCard` component.
  2. Observe the `Equipment Slots` list in the inspector: size 0.
  3. Expand `EquipmentGrid`: it has no children.
  4. Enter Play mode in `Assets/Scenes/Bootstrap.unity` and tap the HUD's **Char** button: the card opens with no equipment slots, and tapping anywhere in the grid area does nothing.
- **Reproduced:** YES — by static inspection of the shipped prefab (`equipmentSlots: []` at `CharacterSheetCard.prefab:96`, `m_Children: []` at `:465`) and by tracing the single consumer of that list. `grep -c` for the `ItemSlot` script GUID in the prefab returns `0`, so there is nothing to bind even if the list were wired.
- **Frequency and Reach:** Always, for every player on every platform. It became user-visible with fix pass v2.1: before that, `HUDCanvas.prefab` held an empty placeholder in place of this card (`verify.md` Finding #2), so nothing rendered at all; now the canvas mounts the real prefab and the Character button works, this is the remaining gap on that card.
- **First Seen:** Commit `a79c218` (2026-10-25, "feat(ui): implement mobile card UI system, recycling grid, and status HUD"), the commit that created the prefab. `git log -p -- Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` shows exactly one change to that line, the initial `+  equipmentSlots: []`: the list has never held a value.

```text
None — no exception is thrown and nothing is logged. The loop simply iterates zero times.
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | The list is wired but the slot objects are disabled or mis-positioned | `grep -c "51234a5bb1df82041a6a8cbab2cd0009"` (the `ItemSlot` script GUID) in `CharacterSheetCard.prefab` returns `0`; `EquipmentGrid`'s RectTransform has `m_Children: []` (`CharacterSheetCard.prefab:465`) | Ruled out — no slot object exists |
| H2 | The slots are instantiated at runtime from a prefab reference, like `VirtualizedGrid` does for the inventory | `CharacterSheetCard` has no slot-prefab field and never calls `Instantiate`; its only slot source is the serialized `equipmentSlots` list (`CharacterSheetCard.cs:21`) | Ruled out |
| H3 | Something calls `CharacterSheetCard.Setup(...)` at runtime and supplies the slots | The only non-test caller of the card is `CardUIBinder`, which calls `Bind` and `RegisterCard` but never `Setup` (`CardUIBinder.cs:88, 108`); `grep` across `Assets/Scripts/` finds no other reference | Ruled out |
| H4 | The prefab was populated once and a later edit emptied it | `git log --oneline -- Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` returns a single commit, `a79c218`; its diff adds `equipmentSlots: []` and nothing else ever touched it | Ruled out |
| H5 | The prefab was hand-authored without ever creating the eight slot objects that TASK-16 called for, and the serialized list was left empty | `equipmentSlots: []` at `CharacterSheetCard.prefab:96` while all seven sibling references on the same component are wired (`levelLabel`, `enchantLabel`, `characterNameLabel`, `detailPanel`, `detailNameLabel`, `detailStatsLabel`, `closeButton`); `EquipmentGrid` exists as an empty container with only a RectTransform and no layout group | **Confirmed** |
| H6 | The suite should have caught this | `CardStackTests` builds its own eight `ItemSlot` objects and injects them through `Setup(...)`, so it exercises the binding logic and never the prefab; `CardTouchTargetTests` does load the prefab but audits whatever interactive rects it finds, and with zero slots the slot half of that audit passes vacuously | Confirmed (detection gap, not the cause) |

### Root Cause

`Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` contains no `ItemSlot` instances: `EquipmentGrid` is an empty container and the `CharacterSheetCard` component's `equipmentSlots` list has size 0. `CharacterSheetCard` reads its slots **only** from that serialized list — it never instantiates them and no runtime caller supplies them — so the card's binding loop iterates zero times for every player, on every open.

### Evidence

- [`Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab:96`](shaiya-mobile/Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab#L96) — `equipmentSlots: []`, while the component's seven other references on lines 97–104 are all wired. The one list that needed content is the one left empty.
- [`Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab:444-467`](shaiya-mobile/Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab#L444-L467) — the `EquipmentGrid` GameObject carries a single component (a RectTransform) and `m_Children: []`. There is no slot object and no `GridLayoutGroup` to lay one out.
- [`Assets/Scripts/UI/Cards/CharacterSheetCard.cs:148-164`](shaiya-mobile/Assets/Scripts/UI/Cards/CharacterSheetCard.cs#L148-L164) — `for (int i = 0; i < equipmentSlots.Count; i++)` is the sole place slots are bound **and** the sole place `SlotSelected` is subscribed. With `Count == 0` both never happen.
- [`Assets/Scripts/UI/CardUIBinder.cs:108`](shaiya-mobile/Assets/Scripts/UI/CardUIBinder.cs#L108) — the runtime binder calls `characterCard.Bind(_provider)` only; no `Setup(...)` call exists outside tests, so nothing fills the list at runtime.
- `git log --oneline -- Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` → one commit, `a79c218` (2026-10-25). The list was empty from creation.

### Cause Chain

TASK-16 authored the prefab by hand without instancing `ItemSlot.prefab` into `EquipmentGrid`, leaving `equipmentSlots: []` → `CharacterSheetCard` has no slot source, because it reads only that serialized list and no runtime caller supplies one → `OnStateChanged`'s binding loop iterates zero times → **(a)** no equipment slot renders, filled or empty (FR-03, AC-09), and **(b)** `SlotSelected` is never subscribed, so the item detail pane is unreachable from the character card (AC-10's character path).

### Confidence

High — the defect is visible in the shipped asset, the single consumer of the list is traced end to end, all four competing hypotheses are ruled out by direct evidence, and the git history shows the value was never anything else.

### Specification Check

The spec is correct and the code deviates from it: FR-03 and AC-09 describe exactly the behavior that is missing, and plan TASK-16's Done-when states it. No specification clarification is required. TASK-16 is ticked in `plan.md` although its Done-when never held — that is a bookkeeping consequence of this defect, not a second cause.

---

## 4. Scope & Impact

### Affected Files

| File | Lines | Role |
| --- | --- | --- |
| `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` | 96 | root cause — `equipmentSlots: []` |
| `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` | 444–467 | root cause — `EquipmentGrid` with no children and no layout group |
| `Assets/Scripts/UI/Cards/CharacterSheetCard.cs` | 148–164 | symptom surface — the loop that no-ops, and the only `SlotSelected` subscription |
| `Assets/Scripts/UI/CardUIBinder.cs` | 108 | caller — binds the provider but supplies no slots |
| `Assets/Prefabs/UI/HUDCanvas.prefab` | — | caller — nests the prefab, so the empty card is what players now see |
| `Assets/Tests/PlayMode/UI/CardStackTests.cs` | — | detection gap — supplies its own slots through `Setup(...)` |
| `Assets/Tests/PlayMode/UI/CardTouchTargetTests.cs` | — | detection gap — the slot half of the audit passes vacuously at zero slots |

### Affected Data

- **Tables / models:** None.
- **Already-affected records:** None.

```sql
-- N/A — no persisted data affected. The card is read-only UI over GameDatabase definitions
-- and IPlayerStateProvider; nothing was written incorrectly.
```

### Affected Endpoints and Views

- Character sheet card (`Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab`), reached from the HUD's **Char** button. No endpoint — this ticket has no network layer.

### Dependencies

- `Assets/Prefabs/UI/Components/ItemSlot.prefab` (64 × 64, fully wired) — the cell the fix instances; already used this way by `ItemMallCard.prefab`, which references it 12 times after fix pass v2.1.
- `Assets/Editor/CardUIPrefabBuilder.cs` — the generator that already builds `StatusHud`, `ItemMallCard` and `HUDCanvas`; its `SerializePrivate` helper currently handles `List<CardEntry>` and single object references only, so it needs a list-of-components branch.
- `Assets/Prefabs/UI/HUDCanvas.prefab` — nests `CharacterSheetCard.prefab`; regenerating the card changes its fileIDs, so the canvas must be re-mounted in the same run.

**Severity: HIGH** — a core flow of this ticket is broken for every user: one of the three cards the feature delivers shows none of its primary content, and its detail pane cannot be opened. Not CRITICAL: no data loss, no wrong money, no security or tenancy exposure; the card opens and closes cleanly and the rest of the UI is unaffected.

---

## 5. Recommended Solution

### Approach

Generate the eight equipment slots into the prefab, using the generator that already exists. Add `BuildCharacterSheetCardPrefab()` to `Assets/Editor/CardUIPrefabBuilder.cs`, modelled on the `BuildItemMallCardPrefab` / `CreateProductTile` pair that fixed the same class of defect on the Item Mall card: instance `ItemSlot.prefab` eight times under `EquipmentGrid` in a 4 × 2 arrangement, keeping each cell at its 64 dp size with ≥ 8 dp gaps, and write the eight components into `equipmentSlots` through `SerializePrivate`. Then re-run `CardUIPrefabBuilder.BuildAll`, which re-mounts `HUDCanvas` so its nested instance picks up the new fileIDs.

`EquipmentGrid` has no layout group, so position each slot explicitly as `CreateProductTile` does, rather than adding a `GridLayoutGroup` — that keeps the fix to one pattern and leaves the touch-target maths visible to `CardTouchTargetTests`.

### Changes

| File | What changes |
| --- | --- |
| `Assets/Editor/CardUIPrefabBuilder.cs` | Add `BuildCharacterSheetCardPrefab()` building the card with 8 `ItemSlot.prefab` instances under `EquipmentGrid` at ≥ 48 dp with ≥ 8 dp margins, wiring `equipmentSlots`, the stat labels, the detail panel and the close button; call it from `BuildAll()` before `MountCardLayerIntoHudCanvas()`. |
| `Assets/Editor/CardUIPrefabBuilder.cs` | Extend `SerializePrivate` with a `List<ItemSlot>` (or general `IList<Component>`) branch, so a component list can be written the way `List<CardEntry>` already is. |
| `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` | Regenerated: 8 slot instances under `EquipmentGrid`, `equipmentSlots` populated. |
| `Assets/Prefabs/UI/HUDCanvas.prefab` | Regenerated by the same run so its nested `CharacterSheetCard` instance tracks the new fileIDs. |
| `Assets/Tests/PlayMode/UI/CardStackTests.cs` | Add a prefab-level case: instantiate `CharacterSheetCard.prefab`, bind `MockPlayerStateProvider`, assert `EquipmentSlots.Count == 8` and that 3 bind filled and 5 bind empty. This is the assertion whose absence let the defect ship; keep the existing `Setup(...)`-based case, which covers the binding logic. |

### Why This Approach

It removes the root cause (the prefab has no slots) rather than the symptom, reuses `ItemSlot.prefab` and the generator that already produces three of this ticket's prefabs, and adds the one assertion that would have caught it. Hand-authoring the YAML is what produced both this defect and the invented `ScrollRect` GUID in `InventoryCard.prefab`, so generation is also the lower-risk path.

### Alternatives Considered

| Option | Reason not chosen |
| --- | --- |
| Instantiate the slots at runtime in `CharacterSheetCard.Awake` from a serialized slot prefab | Changes the component's contract and diverges from the other two cards, which hold explicit serialized references; it also hides prefab authoring errors behind runtime code, which is how this class of defect goes unnoticed. |
| Hand-edit `CharacterSheetCard.prefab` YAML to add the eight slots | The same authoring path that produced this defect and the `InventoryCard.prefab` GUID corruption; fileIDs and nested-instance references are easy to get wrong by hand. |
| Reuse `VirtualizedGrid` for the equipment grid | Virtualisation buys nothing for a fixed set of 8 slots, and it would pull scroll behaviour into a card that does not scroll. |

### Data Correction

Not needed — no persisted data was affected.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | The change is additive within one prefab; `CharacterSheetCard.cs` is untouched. Both suites plus the new prefab-level case cover it: EditMode 63/63 and PlayMode 37 passed / 2 ignored is the current baseline. |
| Data / migration | Low | No schema, no migration, no persisted data. |
| Deployment | Medium | Regenerating the card changes its fileIDs, so `HUDCanvas.prefab` must be regenerated in the same run or its nested instance breaks. `BuildAll()` already does both in order; do not run `BuildCharacterSheetCardPrefab()` alone. |
| Rollback | Low | `git checkout -- Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab Assets/Prefabs/UI/HUDCanvas.prefab` restores both; the generator code is inert until invoked from the Shaiya menu. |

---

## 7. Fix Plan

- [x] Extend `SerializePrivate` with a component-list branch — `Assets/Editor/CardUIPrefabBuilder.cs`
- [x] Add `BuildCharacterSheetCardPrefab()` creating 8 `ItemSlot.prefab` instances under `EquipmentGrid` (4 × 2, ≥ 48 dp cells, ≥ 8 dp gaps) and wiring `equipmentSlots`, the stat labels, the detail panel and the close button — `Assets/Editor/CardUIPrefabBuilder.cs`
- [x] Call it from `BuildAll()` ahead of `MountCardLayerIntoHudCanvas()` — `Assets/Editor/CardUIPrefabBuilder.cs`
- [x] Run `Unity.exe -batchmode -quit -executeMethod ShaiyaMobile.Editor.CardUIPrefabBuilder.BuildAll` to regenerate the card and re-mount the canvas — `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab`, `Assets/Prefabs/UI/HUDCanvas.prefab`
- [x] Add the prefab-level AC-09 case asserting 8 slots, 3 filled and 5 empty — `Assets/Tests/PlayMode/UI/CardStackTests.cs`

**Effort:** small (one editor file, one regenerated prefab pair, one test).

### Verification Checklist

- [ ] `Unity.exe -runTests -batchmode -testPlatform EditMode` — 63/63 passing, unchanged
- [ ] `Unity.exe -runTests -batchmode -testPlatform PlayMode` — the new AC-09 prefab case passes; the 2 AC-18 `[Ignore]`s remain the only non-passes
- [ ] The new test fails against the current prefab before the fix (assert `EquipmentSlots.Count == 8` against `equipmentSlots: []`)
- [ ] §2 steps 1–4 now show 8 slots, 3 filled and 5 with the silhouette placeholder, and tapping a filled slot opens the detail pane
- [ ] `CardTouchTargetTests` still passes with the slots present — each slot is ≥ 48 dp and ≥ 8 dp from its neighbours
- [ ] `CardSafeAreaTests` still passes — the populated card stays inside the safe area

---

## 8. Other Findings

- `Assets/Prefabs/UI/Cards/InventoryCard.prefab:359` carried an invented `ScrollRect` script GUID (`1aa08ab6e0800fa44ae55d478d45b07a` instead of the real `1aa08ab6e0800fa44ae55d278d1423e3`), so the inventory grid had no working `ScrollRect` and could not scroll. Repaired during fix pass v2.1 because Unity refuses to save any prefab nesting a missing script, which blocked `verify.md` Finding #2. The repair is in the working tree, but **nobody has verified that inventory scrolling now behaves correctly on a device** — separate ticket recommended.
- `verify.md` Finding #9 (AC-18's 0 B HUD allocation budget) remains open and is a dependency-level decision, not a defect in this ticket's code — tracked in `verify.md` and `task.md`, not here.
- The two detection gaps in §3 H6 are addressed by this fix's test step; no separate ticket needed.

---

## 9. Resolution

**Fixed — 2026-10-26, branch `T00003`.**

`Assets/Editor/CardUIPrefabBuilder.cs` gained `BuildCharacterSheetCardPrefab()`, which instances `ItemSlot.prefab` eight times into `EquipmentGrid` (4 × 2, 64 dp cells, 8 dp gaps) and writes them into `equipmentSlots` through a new component-list branch in `SerializePrivate`; `BuildAll()` calls it before `MountCardLayerIntoHudCanvas()` so the canvas re-mounts in the same pass. The prefab now carries 8 slot objects and 8 list entries (`CharacterSheetCard.prefab:97-105`).

Verification: `CardStackTests.AC09_ShippedCharacterSheetPrefab_CarriesEightEquipmentSlots` was written first and **failed on the pre-fix prefab** with "The shipped character sheet registers no equipment slots", and passes after. Full suites after the fix: EditMode 63/63 passed; PlayMode 40 passed, 0 failed. The §2 reproduction now shows 8 slots, 3 filled and 5 empty.

Not re-verified on hardware: MT-01 / MT-02 still need a device run.

<!-- Run history -->
- v1 — 2026-10-26 — initial investigation: ✅ ROOT CAUSE CONFIRMED, HIGH severity
