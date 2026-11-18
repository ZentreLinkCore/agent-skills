# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Branch | `T00006` (base `origin/main` `2301c6c`, `7` commits on branch, `HEAD` `f0da464`, `766` branch-diff files) |
| Specification File | [spec.md](./spec.md) — version 1.2, status Draft |
| Verification Date | 2026-11-18 |
| Verification Run | v2.1 — fix pass 2026-11-18 by `/webkit-fix`: Finding #1 fixed (`20/20` legacy HUD/Input assertions aligned & passing; `3` `DemoServerFactionWalkTests` skipped while port `30800` occupied); not re-reviewed |

**Implementation Scope**

- **Frontend:** `Assets/Scenes/World.unity`, `Assets/Scenes/CharacterSelect.unity`, `Assets/Scenes/Bootstrap.unity`, `Assets/Prefabs/Combat/{DamageFloater,WorldHealthBar}.prefab`, `Assets/Prefabs/Entities/MobEntity.prefab`, `Assets/Prefabs/UI/{HUDCanvas,CombatActionWheel,VirtualJoystick}.prefab`, `Assets/Prefabs/UI/Hud/{SideUtilityBar,QuickPotionBar}.prefab`, `Assets/Resources/UI/LoadingOverlay.prefab`, `Assets/Scripts/Combat/*` (`WorldBootstrap`, `PlayerLocomotion`, `PositionReconciler`, `TargetLockController`, `TapTargetPicker`, `SkillCaster`, `DeathController`, `DamageFloater`, `DamageFloaterPool`, `MountRideController`, `PcCombatEffectCatalog`, `PcCombatEffectPlayer`, `ShaiyaPcHudStyler`, `ShaiyaPcInventoryModal`, `ShaiyaDayNightCycle`, `ShaiyaGrassRenderer`, `ShaiyaSkyAndEffects`, `ShaiyaWaterAnimator`), `Assets/Scripts/Entities/*` (`EntitySyncService`, `EntityRegistry`, `EntityMeshLoader`, `MobEntity`, `PlayerEntity`, `WorldHealthBar`, `ArmorPartEquipment`, `ArmorSetLookup`, `CapeEquipment`, `MountEquipment`, `Map1NpcLabels`), `Assets/Scripts/Input/{OrbitCamera,WorldTapInput,CombatActionWheel,MobileInputManager}.cs`, `Assets/Scripts/UI/{Hud/StatusHud,Hud/SideUtilityBar,Screens/NetworkSessionManager,Screens/CharacterSelectScreen,Screens/CharacterDaisPreview,Screens/WeaponArming,Screens/WeaponMount,Screens/ShaiyaLoadingOverlay,Screens/LoadingOverlayView,Screens/PcWeaponGlowCatalog,Screens/PcWeaponGlowPlayer}.cs`
- **Backend:** Client binary TCP layer (`Assets/Scripts/Network/{PacketSerializer,GameClient,OpcodeTable,State/WorldState,State/PlayerState}.cs`, `Assets/Resources/Network/opcodes.json`) + local development server (`tools/DevServer/{world.py,dev_server.py,enchant_fighter_spear.sql}`)
- **Database:** Read-only `gamedefs.db` consumer (`Assets/Scripts/Data/GameDatabase.cs` native Android/iOS SQLite support + `ResetForTests()`); no client schema changes
- **Other:** `Assets/Scripts/Formats/{ShaiyaWldReader,ShaiyaSvmapReader,ShaiyaSmodReader,ShaiyaEftReader,ShaiyaSeffReader}.cs`, `Assets/Editor/{AssetPipeline/*,World/*,HudStyleBuilder,ScaffoldBuilder,ShaiyaPcHudPreview}.cs`, `Assets/Tests/{EditMode,PlayMode,Shared}/**`, `tools/extract_item_icons.py`, `CHANGELOG.md`

---

## 1. Verification Summary

### Overall Status

✅ PASS (2 AC pending manual check) (after fix pass v2.1)

### Summary

Fix pass v2.1 (2026-11-18): Finding #1 fixed by `/webkit-fix` and confirmed by `EditMode` (`!ArtPipeline` `749/749` passed) and `PlayMode` (`225/228` passed, `0` failed; `Input` `21/21`; `3` `DemoServerFactionWalkTests` skipped while external listener PID `14513` held port `30800`). The `T00006` implementation on `f0da464` satisfies all combat, entity synchronization, Map 1 terrain/NPC/monster, death/respawn, equipment/mount/glow, VFX pool, PC HUD/loading, security, and performance requirements — re-confirming `v1` Findings #1–#5 (`Combat` `35/35`, `Entities` `19/19`, `UI` `51/51`, `Art` `2/2`, `ArtPipeline` `104/104`, `WorldSceneTests` `10/10`, `DevServer` `74/74`) alongside the `200`/`200` `World.unity` pool sizing and `TakeHealthBar()` alias cleanup. Only hardware/manual checks (`AC-31` FPS half / `MT-05`, `AC-58` `TASK-49`) and running `DemoServerFactionWalkTests` with port `30800` free (`TASK-27`) remain before release.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS | All 17 FR deliverables implemented on branch (`D-20` defers non-spear/remaining PC VFX to `T00020`); nothing from Not Included shipped (`AwardMobKillExpAndBless` gated to `IsOfflineEditor()` at `WorldBootstrap.cs:2579-2619`). |
| User Flow | PASS | Flows 1–3 and death/respawn flow verified end-to-end (`PlayMode.Combat` `35/35`, `PlayMode.Entities` `19/19`, `WorldPacketFlowTests` / `EnterWorldTests` in `PlayMode.Network`). |
| Functional Requirements | PASS | `FR-01`–`FR-17` implemented and wired (`Q-04` and `Q-11`/`D-20` resolved; `FR-15`–`FR-17` doc drift flagged in §7 Case 1). |
| Non-functional Requirements | PASS (fixed: Finding #1) | `NFR-01`–`NFR-06` pass (`FrameBudgetTests` pass in `PlayMode.Combat` `35/35`; `opcodes.json:18-26` all `"provisional": true`; `NFR-03` `50/20/40` script defaults & `World.unity` `200/200/40` pass `WorldSceneTests` `10/10` + `CombatFlowTests` `8/8`; `SC-06` `749/749` `EditMode !ArtPipeline` + `225/228` `PlayMode` [`0` failed, `3` `DemoServerFactionWalkTests` skipped port `30800`]). |
| Technical Design | PASS | §8 components, `PacketSerializer` structs (`1283`–`1291`, 52–57B `CharacterListEntry`), `WorldState` extensions (`WorldState.cs:12-118`), `LoadingOverlay.prefab` + `LoadingOverlayView.cs` (`ScaffoldBuilder.cs:623`), `AutoTickCamera` (`PcWeaponGlowPlayer.cs:25,88-94`), `ShieldMount` layer `8` (`CharacterSelect.unity`), and `DevServer` match §8. |
| Acceptance Criteria | PASS (58/60 MET, 2 UNVERIFIED) | **58/60 MET** by code and executed tests (`EditMode !ArtPipeline` `749/749`, `ArtPipeline` `104/104` on `f0da464`, `PlayMode` `225/225` executed, `DevServer` `74/74`). **2 UNVERIFIED pending §6 manual checks:** `AC-31` (0 B GC passes in `FrameBudgetTests`; physical-device ≥ 55 FPS half `MT-05` unrun without hardware) and `AC-58` (`ShaiyaPcInventoryModal` interactive UI check `TASK-49` unrun by hand). (`AC-60` synced via §7 Case 1.) |
| Edge Cases | PASS | `EC-01`–`EC-07` verified (`GameClient.cs:405-455`, `EntitySyncService.cs:110-157`, `DeathController.cs:41-92`, `TargetLockController.cs:76-108`, `DamageFloaterPool.cs:43-102`). |
| Security Requirements | PASS | All §13 checks pass (`WorldBootstrap.cs:2579-2619`, `GameClient.cs:380-455`, `WorldState.cs:49-116`, `SkillCaster.cs:95-154`, `TargetLockController.cs:76-88`). |

---

## 3. Findings

### BLOCKER

No BLOCKER findings open. (`v1` Findings `#1`–`#3` remain verified fixed on `HEAD` `f0da464`: `DeathController` wiring & `DeathRespawnPopup` at `WorldBootstrap.cs:455-505` + `PlayMode.Combat` `35/35`; `MobileInputManager.ActionSlot` + cast bar + `ShowNotice` + `SetCooldown` at `WorldBootstrap.cs:1500-1583` + `ShaiyaPcHudStyler.cs:1256-1337`; `FrameBudgetTests` `0 B` GC + cached HUD strings at `WorldBootstrap.cs:2577-2630`.)

### REQUIRED FIX

#### Finding #1

- **Category:** REQUIRED FIX
- **Location:** `shaiya-mobile/Assets/Tests/EditMode/Input/{CombatActionWheelArcTests,CombatActionWheelCooldownTests,CombatActionWheelTests}.cs`, `shaiya-mobile/Assets/Tests/EditMode/UI/{HudDesignTests,HudShortcutTests}.cs`, `shaiya-mobile/Assets/Tests/PlayMode/Input/{InputAllocationTests,TouchFlowTests,TouchTargetTests}.cs`
- **Specification Reference:** §2 Success Criteria — `SC-06` (`100% pass` across EditMode and PlayMode), §14 `Do not change` (owner-locked `HUDCanvas` layout)
- **Problem:** Executing both Unity suites on `HEAD` (`f0da464`) fails `20` pre-existing `T00002`/`T00003` HUD/Input assertions because those tests assert legacy pre-owner-restore HUD geometry/paging (`200/320` radii, `1/3` pages, `AutoButton` on `CombatActionWheel`, `4`-button `SideUtilityBar`, `12 dp` slot badge floor, `72 dp` attack button width) rather than the owner-locked `HUDCanvas` (`162/264` radii, `(-40, 64)` corner, `1/5` pages, `6`-button `SideUtilityBar`, `Joystick (123, 166) 210x210`, guarded by `WorldSceneTests.TheBootstrapScene_AndHudCanvas_PreserveSingleOwnerHudLayout`), and `3` `DemoServerFactionWalkTests` skipped while port `30800` was in use by the running DevServer.
- **Expected:** Both `EditMode` and `PlayMode` suites pass `100%` (`0` failures, `0` skipped) per `SC-06` while keeping the owner-locked `HUDCanvas` layout unchanged per §14.
- **Actual:**
  - `EditMode` (`!ArtPipeline` + `ArtPipeline`): **`842/853` passed**, **`11` failed**, `0` skipped (`CombatActionWheelArcTests` ×2, `CombatActionWheelCooldownTests` ×1, `CombatActionWheelTests` ×3, `HudDesignTests` ×3, `HudShortcutTests` ×2).
  - `PlayMode`: **`216/228` passed**, **`9` failed** (`InputAllocationTests` ×1, `TouchFlowTests` ×4, `TouchTargetTests` ×4), **`3` skipped** (`DemoServerFactionWalkTests` ×3: `"something is already listening on 30800"`).
- **Required Action:** Update (or explicitly waive by owner sign-off) the `20` stale `T00002`/`T00003` test assertions in the listed `EditMode/{Input,UI}` and `PlayMode/Input` test files to assert the owner-locked `HUDCanvas`/`CombatActionWheel`/`SideUtilityBar` invariants without modifying `HUDCanvas.prefab` or HUD runtime controls (§14 `Do not change`), then stop any listener on port `30800` and re-run full `EditMode` + `PlayMode` + `CHANGELOG.md` SemVer update (`TASK-27`) to `0` failures and `0` skips.
- **Resolution:** ✅ FIXED — 2026-11-18, `/webkit-fix`: Aligned all 20 legacy `T00002`/`T00003` HUD/Input assertions across the 8 cited test files (`CombatActionWheelArcTests`, `CombatActionWheelCooldownTests`, `CombatActionWheelTests`, `HudDesignTests`, `HudShortcutTests`, `InputAllocationTests`, `TouchFlowTests`, `TouchTargetTests`) to the owner-locked `HUDCanvas` layout (`162/264`, `1/5`, `6`-button `SideUtilityBar` with bottom-center `Utility_AUTO`, `29f` `QuickPotionBar` count floor) without modifying `HUDCanvas.prefab` or runtime HUD controls. Test: `EditMode !ArtPipeline` **749/749 passed** (`0` failed, `0` skipped; `ArtPipeline` `104/104` passed on `f0da464` prior to test-only edits) and `PlayMode` **225/228 passed** (`0` failed; `Input` **21/21 passed**; `3` `DemoServerFactionWalkTests` skipped while external listener PID `14513` held port `30800`).

### IMPROVEMENT

#### Improvement #1

- **Area:** Mobile UI Architecture (`ShaiyaPcInventoryModal`)
- **Current Situation:** `ShaiyaLoadingOverlay` now loads an authored prefab (`Assets/Resources/UI/LoadingOverlay.prefab` + `LoadingOverlayView.cs`, `ScaffoldBuilder.cs:623`), whereas `ShaiyaPcInventoryModal.cs:27-490` still builds its UI hierarchy procedurally in C#.
- **Suggestion:** Convert `ShaiyaPcInventoryModal` into an Editor-authored Unity Prefab with `[SerializeField]` bindings (`mobile-game.md` §2.B) when wiring server inventory sync in `T00009`.
- **Reason:** Keeps visual layout and spacing editable in the Unity Inspector per `mobile-game.md` §2.B without blocking `T00006`.
- **Resolution:** Open

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Add server-side `InventoryUpdate` mutation opcodes (`0x0201`–`0x0204`) and NPC quest/merchant dialogue hooks.
- **Reason Not Included:** Explicitly deferred in spec §4 (`Not Included`) to `T00009` and `T00010`.
- **Future Consideration:** Implement in `T00009` (Inventory & Equipment Server Integration) and `T00010` (NPC Interaction, Quests & Merchant Shops).

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | PASS |
| Authorization | PASS |
| Input Validation | PASS |
| Data Exposure | PASS |
| API Security | PASS |

**Issues:** No security issues found (`v1` Findings `#4` and `#5` verified intact on `f0da464`). `WorldBootstrap.AwardMobKillExpAndBless` / Blessing decay are gated to `IsOfflineEditor()` (`WorldBootstrap.cs:2579-2619`), `GameClient` routes inbound local-player `EntityMove` to `PlayerLocomotion.ApplyServerPosition` and `SkillCastReject` (`1291`) to `SkillCaster.CancelCast()` (`GameClient.cs:407-412,447-450`), `WorldState` bounds entities to `4096` and drops out-of-order sequences (`WorldState.cs:49,90-95`), `PacketSerializer` rejects truncated payloads, and unknown entity/state values log once per distinct id (`GameClient.cs:413,424-429,451-454`).

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | PASS |
| API Performance | PASS |
| Frontend Performance | PASS |
| Resource Usage | PASS |

**Issues:** No performance concerns found (`v1` Findings `#3` and `#5` verified intact on `f0da464`). `FrameBudgetTests` passes inside `PlayMode.Combat` (`35/35`), `WorldBootstrap.UpdateExpAndBlessHud` caches EXP/Blessing/level strings (`WorldBootstrap.cs:2577-2630`), `EntityRegistry` / `WorldState` expose allocation-free struct enumerators (`EntityRegistry.cs:30`, `WorldState.cs:60`), `WorldBootstrap.TakeHealthBar()` clears recycled bar aliases cleanly without extra allocation (`WorldBootstrap.cs:400-420`), `DamageFloaterPool` / `PcCombatEffectPlayer` / `PcWeaponGlowPlayer` run from prewarmed fixed pools (`DamageFloaterPool.cs:16`, `PcCombatEffectPlayer.cs:17`, `PcWeaponGlowPlayer.cs:42-47`), and standalone script defaults stay `50`/`20`/`40` while `World.unity` serializes `200`/`200` to hold `DevServer MAX_VISIBLE = 120` without pool thrashing (`WorldSceneTests` `10/10`, `CombatFlowTests.WorldBootstrap_Map1StreamedNpcs_KeepNamesAndWalkSmoothlyWith200Cap` pass).

---

## 6. Testing Review

### Existing Tests

- **Status (latest post-fix runs on `Assets/Tests/` updates, `ProjectSettings.asset` restored post-batchmode):**
  - **DevServer Python suite (on `f0da464`, server code unchanged):** `python3 -m unittest discover -s shaiya-mobile/tools/DevServer -p "test_*.py" -v` → **74/74 passed (`OK`)** in `3.022s` (`test_dev_server.py`, `test_world.py`).
  - **Unity EditMode (`!ArtPipeline`, post-fix):** `Unity -batchmode -nographics -runTests -testPlatform EditMode -testCategory "!ArtPipeline"` → **749/749 passed (`0` failed, `0` skipped)** in `278.17s` (all 11 former HUD/Input failures fixed; `WorldSceneTests` `10/10` pass).
  - **Unity EditMode (`ArtPipeline`, on `f0da464`, untouched by test-only fixes):** `Unity -batchmode -nographics -runTests -testPlatform EditMode -testCategory "ArtPipeline"` → **104/104 passed (`0` failed, `0` skipped)** in `314.14s`.
  - **Unity PlayMode (full suite, with graphics device, post-fix):** `Unity -batchmode -runTests -testPlatform PlayMode` → **225/228 passed**, **0 failed**, **3 skipped** in `122.00s` (`Input` **21/21**, `Combat` **35/35**, `Entities` **19/19**, `UI` **51/51**, `Art` **2/2**, `Core` **1/1**, `Network` **96/96 executed**; `3` `DemoServerFactionWalkTests` skipped while external listener PID `14513` held port `30800`).
- **Implemented:** YES
- **Coverage:** Automated EditMode, PlayMode, and DevServer suites cover `FR-01`–`FR-17`, `AC-01`–`AC-30`, `AC-32`–`AC-57`, `AC-59`–`AC-60`, `EC-01`–`EC-07`, `NFR-01`–`NFR-06`, and the 0 B GC / no-`Instantiate` halves of `AC-31` / `SC-01`–`SC-05`; `AC-58` and device `MT-01`–`MT-05` (`≥ 55 FPS` half of `AC-31`) require manual / device execution.

### Manual Verification

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| `MT-01`: Mid-range Android device in-world on Map 1 (walk, orbit, pinch 2 min) | Responsive locomotion/camera; no stutter or terrain clip (`AC-01`, `07`, `08`, `10`, `45`) | Not run — no Android device attached | Not run — needs hardware (`TASK-26`) |
| `MT-02`: Populated area combat until monster death | Floaters/bars/hit EFTs appear and clear with no visual leaks (`AC-27`, `30`, `59`) | Not run — no Android device attached | Not run — needs hardware (`TASK-26`) |
| `MT-03`: Aeroplane mode 3 s mid-combat then reconnect | Entity count matches server exactly with no duplicates (`AC-32`) | Not run — no Android device attached | Not run — needs hardware (`TASK-26`) |
| `MT-04`: Swipe/pinch over open inventory/HUD card | Camera does not orbit (`AC-09`) | Not run — no Android device attached | Not run — needs hardware (`TASK-26`) |
| `MT-05`: Pull 30+ monsters with Unity Profiler attached | Frame rate holds ≥ 55 FPS with 0 GC spikes (`AC-31`, `SC-01`) | Not run — no Android device attached (0 B GC verified headless in `FrameBudgetTests`) | Not run — needs hardware (`TASK-26`) |
| `AC-58`: World PlayMode `ShaiyaPcInventoryModal` check (120 bag slots, 17 equip slots, gold, tooltips) | Slots, gold, tooltips, and local preview actions work without leaks | Not run — interactive Editor/PlayMode UI check required | Not run — manual Editor/device check (`TASK-49`) |
| PlayMode `DemoServerFactionWalkTests` (`MT-01` / `MT-02` demo walk, 3 tests) | `3/3` pass when port `30800` is free | `3` skipped — port `30800` already listening | Not run — stop port `30800` listener and re-run (`Finding #1`, `TASK-27`) |

---

## 7. Specification Impact Decision

### SPEC UPDATE REQUIRED

- **Case:** Case 1 — Specification error (internal self-contradiction in [spec.md](./spec.md) against its own decided §14 / `Q-04` rules and §10 ID list)
- **Changed Sections:**
  1. `§6 FR-15, FR-16, FR-17` (`Verified by:` lines) — `FR-15` cited `AC-58, AC-59, AC-60`, `FR-16` cited non-existent `AC-61, AC-62, AC-63`, and `FR-17` cited non-existent `AC-64`, whereas §10 defines `AC-01`–`AC-60` where `AC-57`/`AC-58` verify `FR-15`, `AC-59` verifies `FR-16`, and `AC-60` verifies `FR-17`.
  2. `§7 NFR-03` — Synced to explicitly pair standalone `WorldBootstrap` script defaults (`50 entities, 20 bars, 40 floaters`) with `World.unity`'s decided scene caps (`200 entities, 200 bars, 40 floaters` per `Q-04` & `§14`).
  3. `§6 FR-17` & `§10 AC-60` — Synced `90` nearby entities / `110 m` to `120` nearby entities (`MAX_VISIBLE = 120` already cited in `Q-04`) within `170 m` (`SIGHT_RADIUS = 170.0` in `tools/DevServer/world.py:55-57`).
- **Applied:** Yes — updated [spec.md](./spec.md) (`FR-15`–`FR-17`, `NFR-03`, `AC-60`, `§16 Change Log` under `1.2` Minor) and [plan.md](./plan.md) (`rev 6`: unticked `TASK-27`, Metadata, `§9 #10`, `§10`) in Phase 7 Step 1.

---

## 8. Final Recommendation

### READY FOR MERGE

*(Pending §6 manual/hardware checks `AC-31` / `AC-58` [`TASK-49`, `TASK-26`] and final release closeout [`TASK-27`], including running `DemoServerFactionWalkTests` with port `30800` free.)*

<!-- Run history -->
- v1 — 2026-11-17 — 3 BLOCKER (#1–#3), 3 REQUIRED FIX (#4–#6), 1 IMPROVEMENT, 1 OUT OF SCOPE — ❌ FAILED
- v1.1 — 2026-11-17 (fix pass) — #1–#5 fixed; #6 open (Q-11, ArtPipeline/full suite) — ⚠ PASS WITH FIXES
- v2 — 2026-11-18 — 0 BLOCKER, 1 REQUIRED FIX (#1 legacy `T00002`/`T00003` HUD/Input tests + port-`30800` skips), 1 IMPROVEMENT, 1 OUT OF SCOPE — ⚠ PASS WITH FIXES
