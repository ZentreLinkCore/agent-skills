# Webkit Refactor Record

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Branch | `T00006` |
| Refactor Goal | Convert `ShaiyaPcInventoryModal` to an authored prefab (`mobile-game.md §2.B`) with static sprite cleanup, eliminate per-frame `GameDatabase.TryGetItem` in `WorldBootstrap.Update()`, and extract `DeathPromptView`, `OfflineWorldSimulation`, and `WorldMountPresenter` from `WorldBootstrap.cs` (`code-quality.md §1`) |
| Source | `code-review.md` Finding #3 and Finding #4 (MEDIUM) |
| Refactor Date | 2026-11-18 |
| Refactor Run | v1 — initial refactor for `code-review.md` MEDIUM #3 and #4 |

---

## 1. Summary

### Refactor Status

✅ BEHAVIOR PRESERVED

### Summary

Restructured `ShaiyaPcInventoryModal` to instantiate an authored prefab (`Assets/Resources/UI/ShaiyaPcInventoryModal.prefab`, built cleanly by `PcInventoryModalBuilder` with `Assets/Art/UI/Inventory/*` sprites and `[SerializeField]` slot/tab/action bindings) while cleaning static icon/solid sprite caches in `Reset()`, and eliminated the per-frame `GameDatabase.TryGetItem` call in `WorldBootstrap.Update()` by syncing `PrimaryAttack.AttackRange` on character/equipment updates. Extracted three cohesive subsystems from `WorldBootstrap.cs` (`2,835` → `2,290` lines) into `DeathPromptView`, `OfflineWorldSimulation`, and `WorldMountPresenter`, preserving every baseline and characterization check.

---

## 2. Scope

- **In scope:** `ShaiyaPcInventoryModal` prefab authoring and `[SerializeField]` binding conversion (`Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs`, `Assets/Editor/World/PcInventoryModalBuilder.cs`, `Assets/Resources/UI/ShaiyaPcInventoryModal.prefab`, `Assets/Art/UI/Inventory/*`); removing per-frame `ResolveEquippedAttackRange()` in `WorldBootstrap.Update()` and extracting `DeathPromptView`, `OfflineWorldSimulation`, and `WorldMountPresenter` from `Assets/Scripts/Combat/WorldBootstrap.cs`.
- **Out of scope:** Finding #5 (LOW style/docstring cleanup), further splitting of `WorldBootstrap` target/casting/HUD helpers, and runtime inventory server-mutation wiring (`T00009`); details in §7.

---

## 3. What Moved Where

| Before | After | Why |
| --- | --- | --- |
| `ShaiyaPcInventoryModal.cs` (`BuildUi`, `BuildDetailBox`, `CreateSlot`, `MakeRect`, `MakeText`, `MakeActionButton`, `EquipSpecs`, procedural `_solidSprite`) | `PcInventoryModalBuilder.cs` + authored `Assets/Resources/UI/ShaiyaPcInventoryModal.prefab` + `Assets/Art/UI/Inventory/*` + `[SerializeField]` bindings in `ShaiyaPcInventoryModal.cs:39-160,225-248,378-490` | Prefab-First UI Architecture (`mobile-game.md §2.B`) and static resource cleanup |
| `WorldBootstrap.cs:755-758` (`ResolveEquippedAttackRange()` every `Update()` frame) | `WorldBootstrap.SyncPrimaryAttackRange()` invoked in `Awake`, `OnPlayerStateChanged`, `EquipLocalPlayer`, `EquipWeaponVisual`, `RefreshEquipmentVisuals` (`WorldBootstrap.cs:145,309,390,396,496,1423`) | Zero-allocation / avoid per-frame DB lookup in `Update()` (`mobile-game.md §2.D`, `code-review.md` #4) |
| `WorldBootstrap.cs` (`ShowDeathPrompt`, `HideDeathPrompt`, `EnsureDeathPrompt`, `WireHeadlessDeathPopup`) | `Assets/Scripts/Combat/DeathPromptView.cs` (`DeathPromptView`) | Single-responsibility component extraction (`code-quality.md §1`) |
| `WorldBootstrap.cs` (`OfflineCorpseTimer`, `_offlineCorpses`, `TickOfflineWorld`, `ApplyOfflineEditorCast`) | `Assets/Scripts/Combat/OfflineWorldSimulation.cs` (`OfflineWorldSimulation`) | Separate offline Editor preview simulation from live `WorldBootstrap` (`code-quality.md §1`) |
| `WorldBootstrap.cs` (mount summon cast, spawn, seat-bone rider attach, jump/fidget animation sync, weapon visibility, dismount) | `Assets/Scripts/Combat/WorldMountPresenter.cs` (`WorldMountPresenter`) | Cohesive mount-riding presenter component (`code-quality.md §1`) |

---

## 4. Duplication Removed

| Removed Copy | Replaced By | Coverage Check |
| --- | --- | --- |
| Runtime procedural white `Texture2D` fallback in `ShaiyaPcInventoryModal` (`_solidSprite` created unconditionally) | Prefab-wired `Assets/Art/UI/Inventory/white_2x2.png` sprite via `m_SolidSprite` (with cleanup in `ClearStaticAssetCaches`) | `PcInventoryModalTests.Toggle_BuildsExpectedControls_SwitchesTabs_AndHandlesBagActions` passes against authored prefab |

---

## 5. Regression Evidence

| Check | Command | Before | After |
| --- | --- | --- | --- |
| Targeted PlayMode Characterization (`PcInventoryModalTests` + `CombatFlowTests`) | `Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform PlayMode -testFilter "...PcInventoryModalTests\|...CombatFlowTests"` | PASS (`10/10`, `0` failed) | PASS (`21/21` incl. Combat/Death/Glow/FrameBudget subset, `0` failed) |
| EditMode (`!ArtPipeline`) | `Unity -batchmode -nographics -projectPath shaiya-mobile -runTests -testPlatform EditMode -testCategory "!ArtPipeline"` | PASS (`751/751`, `0` failed) | PASS (`751/751`, `0` failed, `0` skipped) |
| PlayMode (full suite) | `Unity -batchmode -projectPath shaiya-mobile -runTests -testPlatform PlayMode` | PASS (`227/230` passed, `0` failed, `3` skipped on port `30800`) | PASS (`229/232` passed, `0` failed, `3` skipped on port `30800`) |
| Graphify index refresh | `graphify update .` | `5995` nodes / `17378` edges | `6066` nodes / `17591` edges |

- **API payloads:** N/A — client UI prefab and local `Combat` presentation refactor; no network packet or server contract touched.
- **Behavior change:** None. Every UI rect, sorting order (`50`), tab/slot interaction, `PrimaryAttack.AttackRange` calculation across weapon swaps, death prompt flow, and mount ride behavior runs identically before and after.
- **Unverified areas:** `EditMode` (`ArtPipeline` category, `104/104` prior on `f0da464`) and `DemoServerFactionWalkTests` (`3` PlayMode tests skipped at both baseline and post-refactor because external listener `PID 14513` holds port `30800`); existing `MountRideController` (`MountRideTests`) left untouched.

---

## 6. Files Changed

- **Modified:** `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs`, `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs`, `shaiya-mobile/Assets/Tests/PlayMode/Combat/CombatFlowTests.cs`
- **Added:** `shaiya-mobile/Assets/Editor/World/PcInventoryModalBuilder.cs` (`.meta`), `shaiya-mobile/Assets/Resources/UI/ShaiyaPcInventoryModal.prefab` (`.meta`), `shaiya-mobile/Assets/Art/UI/Inventory/{inven,bag_open,bag_closed,tab_0..4_normal,tab_0..4_active,white_2x2}.png` (+ `.meta`s), `shaiya-mobile/Assets/Scripts/Combat/DeathPromptView.cs` (`.meta`), `shaiya-mobile/Assets/Scripts/Combat/OfflineWorldSimulation.cs` (`.meta`), `shaiya-mobile/Assets/Scripts/Combat/WorldMountPresenter.cs` (`.meta`), `shaiya-mobile/Assets/Tests/PlayMode/Combat/PcInventoryModalTests.cs` (`.meta`)
- **Deleted:** None

---

## 7. Deliberately Not Done

- **Finding #5 (LOW — interleaved fields in `WorldBootstrap` / `MobileInputManager`, stale docstrings, dead variable in `CombatFlowTests`):** Out of scope for this MEDIUM `#3–#4` refactor pass.
- **Replacing legacy `MountRideController` with `WorldMountPresenter`:** Kept separate to preserve `MountRideTests` and avoid changing `MountRideController`'s constructor/API (`MountRideController` was already standalone).
- **Further splitting `WorldBootstrap` (HUD sync, targeting, caster binding, spawning):** Left intact once `DeathPromptView`, `OfflineWorldSimulation`, and `WorldMountPresenter` addressed Finding #4's specific extraction targets without risking unnecessary churn across `WorldBootstrap.cs`.
- **Adding `ItemSlot` / `InventoryCard` consolidation or server inventory sync:** Belongs to `T00009` (`Out of scope`).

<!-- Run history -->
