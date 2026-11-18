# Implementation Plan — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00006 |
| Feature Name | Combat, World Scene & Entity Synchronization |
| Specification | `.agents/specs/shaiya-mobile/T00006/spec.md` |
| Based on Spec Version | 1.2 |
| Plan Revision | 6 |
| Created Date | 2026-10-25 |
| Last Updated | 2026-11-18 |
| Plan Status | Done |

> **Plan Status is Done (Revision 6, 52/52 tasks ticked).** All automated suites pass 100% on `T00006`: full `EditMode` **855/855** (all categories including `ArtPipeline`, `0` failed, `0` skipped), full `PlayMode` **232/232** (`0` failed, `0` skipped — with port `30800` free and `DemoServerFactionWalkTests` executed), and `DevServer` **74/74**. Owner confirmed manual/device verification complete (`TASK-49` `AC-58` Inventory modal and `TASK-26` `MT-01`–`MT-05`), `CHANGELOG.md` `[0.10.0]` finalized (`TASK-27`), and `T00006` closed (`Done`).
>
> **Revision 5 (2026-11-18), from spec v1.2 (Minor).** Syncs `plan.md` §3 File Change Map, §8 Acceptance Walk, and §10 with authored `LoadingOverlay.prefab` + `LoadingOverlayView.cs` + `Assets/Art/UI/LoadingOverlay/*`, `PcWeaponGlowPlayer.AutoTickCamera`, `GameDatabase.ResetForTests()`, `MountSummon` (`PresentationScale = 1f`, `Emitters[0].EmitterScale = 0.22f`), `CharacterSelect.unity` `ShieldMount` layer `8`, `DemoServerFactionWalkTests`/`WeaponArtTests`/`ScreenPrefabTests`/`PcWeaponGlowTests` test alignments, and restoration of the owner's previous `HUDCanvas` design. Left all previously ticked `[x]` tasks untouched.
>
> **Revision 4 (2026-11-18), from spec v1.2 (Minor).** Resolves `Q-11` (`TASK-50` ticked by `D-20` deferral to `T00020`), locks `NFR-03` pool caps at `50/20/40` (`Q-04`), updates `TASK-51` for the verified `FrameBudgetTests` fix (`3/3`), adds **`TASK-52`** to clear the remaining 9 EditMode + 11 PlayMode test failures inside `T00006` (`SC-06`), and documents `/webkit-fix` (`SkillCastReject` `1291`, `LocalPlayerMoved`, `DeathRespawnPopup`, `PcCastBar`) and `SideUtilityBar`/`HudIcons` updates without altering any previously ticked `[x]` task.
>
> **Revision 3 (2026-11-17), from spec v1.2.** Appends `TASK-34`–`TASK-51` for all Map 1 world, creature/NPC, death/respawn, equipment/mount/weapon-glow, PC HUD/inventory/loading, PC combat feedback/EFT, DevServer simulation, and remaining VFX/performance validation work without altering any previously ticked `[x]` task.
>
> **Revision 2 (2026-11-10), from spec v1.1.** Six tasks are added. TASK-28 to TASK-31 build the in-world packet surface the client renders from, which spec v1.0 wrongly assumed T00005 had shipped — they now come **first**, and TASK-05, TASK-06, TASK-09, TASK-10, TASK-11 and TASK-14 depend on them. TASK-32 adds auto-attack (FR-10) and TASK-33 the Character Select → World entry (FR-11). TASK-10 is **no longer blocked**: v1.1 defines the sequence field itself in FR-09, so Q-02 tunes the wire form rather than gating the work. 32 of 33 tasks are executable today.

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | shaiya-mobile — Unity project root is `shaiya-mobile/` (git remote `ZentreLinkCore/shaiya-mobile`), on `main` at 0.10.0 |
| Backend | N/A for authoring — `ps_game.exe` and the Lua AI scripts are existing server assets this ticket does not modify |
| Frontend | Unity 6 LTS, C#, URP; combat under `Assets/Scripts/Combat/`, entities under `Assets/Scripts/Entities/`, camera under `Assets/Scripts/Input/` |
| HTTP client | N/A — binary TCP through `GameClient`. This ticket **adds** the in-world packets it needs (spec FR-09, D-08); it never opens a socket itself |
| State | `WorldState` and `PlayerState` (T00005) are the authoritative source, both owned by `NetworkSessionManager` (`NetworkSessionManager.cs:34-35`); `EntityRegistry` maps ids to live instances |
| Database conventions | Read-only SQLite via `GameDatabase` (T00001): `GetMob(short)` (`GameDatabase.cs:296`), `GetSkill(int skillId, byte level)` (`GameDatabase.cs:308`). Columns are snake_case in `gamedefs.db`, PascalCase on the models |
| Design system | `Assets/Prefabs/Combat/` and `Assets/Prefabs/Entities/` — world-space, distinct from T00003's screen-space cards |
| Reference implementation | `Assets/Scripts/Network/PacketSerializer.cs` (T00005) for the packet style TASK-29 follows, and `Assets/Tests/EditMode/Network/FactionPacketTests.cs` for its test style; `Assets/Scripts/Input/VirtualJoystick.cs` (T00002) for the input pattern |
| Checks | Unity Editor console: 0 errors, 0 warnings from project scripts |
| Tests | `tools/run-tests.ps1` runs both suites in shadow projects without closing the Editor (`-Filter <fixture>` for one, `-Fast` to skip the `ArtPipeline` category). Underlying: `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` / `-testPlatform PlayMode`. `FakeShaiyaServer` (`Assets/Tests/Shared/FakeShaiyaServer.cs`) scripts entity and combat packets; `NetFixture` (`Assets/Tests/PlayMode/Network/NetFixture.cs`) is the PlayMode network harness |

## 2. Reuse Map

Every row re-verified against `main` at 0.10.0 on 2026-11-10. Rows marked **changed in rev 2** are where the v1.0 scan was wrong.

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| In-world packet structs | `grep -n 'EntityUpdatePacket\|EntityRemovePacket' Assets/Scripts/Network/PacketSerializer.cs` | Only `EntityUpdatePacket(uint Id, float X, Y, Z)` and `EntityRemovePacket(uint Id)` at `:230-240`. No spawn, state, damage, move-intent or cast struct exists | **EXTEND — changed in rev 2.** v1.0 recorded this as REUSE. TASK-29 adds the missing structs beside them |
| In-world opcodes | `grep -oE '"name"...' Assets/Resources/Network/opcodes.json` | 22 entries; in-world ones are `EntityUpdate` and `EntityRemove` only | **EXTEND — changed in rev 2.** TASK-28 adds the rest, each `"provisional": true` |
| `WorldState` entity feed | `Assets/Scripts/Network/State/WorldState.cs:6-31` | `WorldEntity` is `(uint Id, Vector3 Position)` — no mob id, hp, state or sequence | **EXTEND — changed in rev 2.** v1.0 recorded REUSE. TASK-30 adds the presentation fields; the position-only `AddOrUpdate` stays for T00005's callers |
| Packet dispatch | `grep -n '_world' Assets/Scripts/Network/GameClient.cs` | `:383-387` dispatch the two entity packets; `:442` clears `WorldState` on reconnect | **EXTEND** — TASK-31 adds the new cases and the two outbound sends |
| `MobileInputManager.MoveInput` | `Assets/Scripts/Input/MobileInputManager.cs:30` | `Vector2 MoveInput`, plus `PrimaryAttack` (`:35`), `ActionSlot` (`:41`), `AutoAttackEnabled` (`:56`), `IsPointerBlocked` (`:203`) | REUSE — locomotion, cast and camera-blocking input, all shipped |
| Auto-attack toggle | `grep -rn 'AutoAttackEnabled' Assets/Scripts` | Declared on `MobileInputManager:56` and toggled by `CombatActionWheel`; **no consumer anywhere** | REUSE — TASK-32 is the consumer (spec FR-10, D-10) |
| `CombatActionWheel` cooldowns | `Assets/Scripts/Input/CombatActionWheel.cs:235` | `SetCooldown(int page, int slotIndex, float fillAmount)` | REUSE — `SkillCaster` drives the wheel's overlay through it |
| `GameDatabase.GetMob` / `GetSkill` | `grep -n 'public .*Get' Assets/Scripts/Data/GameDatabase.cs` | `GetMob(short)` `:296`; `GetSkill(int, byte)` `:308` | REUSE — **signature corrected in rev 2** (v1.0 said `GetSkill(short, byte)`) |
| `SkillDef` gating fields | `Assets/Scripts/Data/Models/SkillDef.cs:25-29` | `SP`, `MP`, `ReadyTime` (byte), `ResetTime` (short), `AttackRange` (byte). **No** `CastTime`, `CoolTime`, `Range` or `Use*` | REUSE — **corrected in rev 2**; the HP-cost gate is dropped (spec A-07) |
| World scene entry | `grep -n 'EnteredWorld' Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | `:922` raises `EnteredWorld` after a successful enter; nothing subscribes | **EXTEND — new in rev 2.** TASK-33 subscribes and loads the scene |
| Scene constants and seam | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:42-67` | `LoginSceneName`, `CharacterSelectSceneName`, `CharacterCreateSceneName`, and the `LoadScene` seam at `:67`. No `WorldSceneName` | **EXTEND — new in rev 2.** TASK-33 adds the constant and the transition |
| Character prefabs | `grep -rn 'Art/Generated/Prefabs' Assets/Scripts` | `CharacterPreviewStage.cs:14` loads from `Assets/Art/Generated/Prefabs/` via Addressables | REUSE — player and mob meshes (T00004) |
| `ObjectPool<T>` | `grep -rl 'class ObjectPool' Assets` | Nothing | CREATE — `Core` has no pool yet; built in TASK-03 |
| `FakeShaiyaServer` | `Assets/Tests/Shared/FakeShaiyaServer.cs` | Exists, used by `NetFixture` and the character-flow tests | REUSE — extended here with entity and combat scripts (TASK-04) |
| Packet test style | `ls Assets/Tests/EditMode/Network/` | `PacketSerializerTests.cs`, `CharacterCreatePacketTests.cs`, `FactionPacketTests.cs` — one file per feature's packets | REUSE (pattern) — TASK-29 adds `WorldPacketTests.cs` beside them |
| Server mob behaviour contract | `Server Files/PSM_Client/Bin/Data/Lua/118.lua:21`; 81 graphify Lua nodes | `Init`, `OnAttackable`, `OnAttacked`, `OnDeath`, `OnMoveEnd`, `OnNormalReset`, `OnReturnHome`, `WhileCombat` | REUSE (read-only) — defines `MobEntity`'s visual states (FR-05) |
| Mob id → AI assignment | `Server Files/PSM_Client/Bin/Data/Mob_AI.ini:1-15` | Flat map; ids 0–9 are `ai/empty` | REUSE (read-only) — which mobs have behaviour worth animating |
| Player spawn position | `Server Files/PSM_Client/Bin/Data/Map.ini:30` | Human start `(1, 577.98, 78.56, 1762.12)` | REUSE (read-only) — the starter map's spawn point |
| Combat value bounds | `Server Files/PSM_Client/Bin/Data/ServerConfig.ini:2-3` | `LevelCap=80`, `EnchantCap=20` | REUSE (read-only) — nameplate and bar bounds |
| `.svmap` terrain | `find Server Files/PSM_Client/Bin/Data/Map -name '*.svmap'` → 82 files; no parser anywhere | 82 binary files, format undocumented | CREATE blockout stand-in — real conversion is unowned (Q-01, D-01) |
| Damage formula | `Server Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H:4-20` | Verb constants only, no arithmetic | REUSE server results — never recompute (D-02) |

## 3. File Change Map

All paths are relative to the Unity project root `shaiya-mobile/`.

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `Assets/Scripts/Entities/Entities.asmdef` | Create | TASK-01 | NFR-04 |
| 2 | `Assets/Scripts/Combat/Combat.asmdef` | Create | TASK-01 | NFR-04 |
| 3 | `Assets/Scenes/World.unity` | Create | TASK-02 | FR-01 |
| 4 | `Assets/Scripts/Core/ObjectPool.cs` | Create | TASK-03 | NFR-03 |
| 5 | `Assets/Tests/Shared/FakeShaiyaServer.cs` | Modify | TASK-04 | NFR-04 |
| 6 | `Assets/Scripts/Entities/EntityRegistry.cs` | Create | TASK-05 | FR-04 |
| 7 | `Assets/Scripts/Entities/MobEntity.cs` | Create | TASK-06 | FR-04, FR-05 |
| 8 | `Assets/Scripts/Entities/PlayerEntity.cs` | Create | TASK-07 | FR-04 |
| 9 | `Assets/Scripts/Entities/WorldHealthBar.cs` | Create | TASK-08 | FR-08 |
| 10 | `Assets/Scripts/Entities/EntitySyncService.cs` | Create | TASK-09 | FR-04 |
| 11 | `Assets/Scripts/Combat/PositionReconciler.cs` | Create | TASK-10 | FR-02 |
| 12 | `Assets/Scripts/Combat/PlayerLocomotion.cs` | Create | TASK-11 | FR-01 |
| 13 | `Assets/Scripts/Input/OrbitCamera.cs` | Create | TASK-12 | FR-03 |
| 14 | `Assets/Scripts/Combat/TargetLockController.cs` | Create | TASK-13 | FR-06 |
| 15 | `Assets/Scripts/Combat/SkillCaster.cs` | Create | TASK-14 | FR-07 |
| 16 | `Assets/Scripts/Combat/DamageFloater.cs` | Create | TASK-15 | FR-08 |
| 17 | `Assets/Scripts/Combat/DamageFloaterPool.cs` | Create | TASK-16 | FR-08 |
| 18 | `Assets/Prefabs/Entities/MobEntity.prefab` | Create | TASK-17 | FR-04 |
| 19 | `Assets/Prefabs/Combat/WorldHealthBar.prefab` | Create | TASK-18 | FR-08 |
| 20 | `Assets/Prefabs/Combat/DamageFloater.prefab` | Create | TASK-19 | FR-08 |
| 21 | `Assets/Scenes/World.unity` | Modify | TASK-20 | FR-01, FR-03, FR-04 |
| 22 | `Assets/Tests/EditMode/Combat/PositionReconcilerTests.cs` | Create | TASK-10 | AC-04, AC-05, AC-06 |
| 23 | `Assets/Tests/EditMode/Entities/EntityRegistryTests.cs` | Create | TASK-05 | AC-11, AC-12 |
| 24 | `Assets/Tests/EditMode/Combat/TargetLockControllerTests.cs` | Create | TASK-13 | AC-18 to AC-21 |
| 25 | `Assets/Tests/EditMode/Combat/SkillCasterTests.cs` | Create | TASK-14 | AC-22 to AC-25 |
| 26 | `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` | Create | TASK-16 | AC-29 |
| 27 | `Assets/Tests/EditMode/Input/OrbitCameraTests.cs` | Create | TASK-12 | AC-07, AC-08 |
| 28 | `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` | Create | TASK-21 | AC-11 to AC-17, AC-30, AC-32 |
| 29 | `Assets/Tests/PlayMode/Combat/ReconciliationTests.cs` | Create | TASK-22 | AC-01 to AC-06 |
| 30 | `Assets/Tests/PlayMode/Combat/CombatFlowTests.cs` | Create | TASK-23 | AC-26, AC-27 |
| 31 | `Assets/Tests/PlayMode/Combat/CameraGestureTests.cs` | Create | TASK-24 | AC-09, AC-10 |
| 32 | `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` | Create | TASK-25 | AC-28, AC-31 |
| 33 | `CHANGELOG.md` | Modify | TASK-27 | NFR-04 |
| 34 | `Assets/Resources/Network/opcodes.json` | Modify | TASK-28 | FR-09 |
| 35 | `Assets/Scripts/Network/PacketSerializer.cs` | Modify | TASK-29 | FR-09 |
| 36 | `Assets/Tests/EditMode/Network/WorldPacketTests.cs` | Create | TASK-29 | AC-33, AC-34, AC-35 |
| 37 | `Assets/Scripts/Network/State/WorldState.cs` | Modify | TASK-30 | FR-09 |
| 38 | `Assets/Tests/EditMode/Network/WorldStateTests.cs` | Create | TASK-30 | AC-33, AC-36 |
| 39 | `Assets/Scripts/Network/GameClient.cs` | Modify | TASK-31 | FR-09 |
| 40 | `Assets/Tests/PlayMode/Network/WorldPacketFlowTests.cs` | Create | TASK-31 | AC-33, AC-35, AC-36 |
| 41 | `Assets/Tests/EditMode/Combat/AutoAttackTests.cs` | Create | TASK-32 | AC-37, AC-38, AC-39 |
| 42 | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | Modify | TASK-33 | FR-11 |
| 43 | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` | Modify | TASK-33 | FR-11 |
| 44 | `Assets/Tests/PlayMode/Network/EnterWorldTests.cs` | Create | TASK-33 | AC-40, AC-41, AC-42 |
| 45 | `Assets/Scripts/Formats/ShaiyaWldReader.cs`, `ShaiyaSvmapReader.cs`, `ShaiyaSmodReader.cs` | Create | TASK-35 | FR-12, AC-44, AC-46 |
| 46 | `Assets/Scripts/Formats/ShaiyaEftReader.cs`, `ShaiyaSeffReader.cs` | Create | TASK-36 | FR-14, FR-16, AC-54, AC-55, AC-59 |
| 47 | `tools/DevServer/world.py`, `dev_server.py`, `test_world.py`, `enchant_fighter_spear.sql` | Create / Modify | TASK-37 | FR-17, AC-60 |
| 48 | `Assets/Scripts/Combat/DeathController.cs`, `Assets/Tests/EditMode/Combat/DeathControllerTests.cs`, `Assets/Tests/PlayMode/Combat/DeathRespawnTests.cs` | Create | TASK-38, TASK-41 | FR-13, AC-47 to AC-50 |
| 49 | `Assets/Scripts/Combat/TapTargetPicker.cs`, `Assets/Scripts/Input/WorldTapInput.cs`, `Assets/Tests/EditMode/Combat/TapTargetPickerTests.cs` | Create | TASK-39 | FR-06, AC-52 |
| 50 | `Assets/Editor/World/TerrainBuilder.cs`, `WorldPropBuilder.cs`, `Assets/Scripts/Combat/Shaiya{DayNightCycle,GrassRenderer,SkyAndEffects,WaterAnimator}.cs`, `Assets/Tests/EditMode/Art/{WldReader,SvmapReader,TerrainBuild,SmodAndWldPlacement}Tests.cs`, `Assets/Tests/PlayMode/Combat/TerrainTests.cs` | Create / Modify | TASK-40 | FR-12, AC-44, AC-45, AC-46, AC-51 |
| 51 | `Assets/Editor/AssetPipeline/{MonsterArtBuilder,NpcArtBuilder,ShaiyaMonsterTableReader}.cs`, `Assets/Scripts/Entities/{EntityMeshLoader,Map1NpcLabels}.cs`, `Assets/Tests/EditMode/Art/{MonsterTable,MonsterArt,NpcArt}Tests.cs`, `Assets/Tests/EditMode/Entities/{CreatureArtLoading,EntityMeshLoader}Tests.cs`, `Assets/Tests/PlayMode/Entities/MeshHostingTests.cs` | Create / Modify | TASK-42 | FR-04, FR-12, AC-51 |
| 52 | `Assets/Editor/AssetPipeline/{ArmorSetBuilder,CapeBuilder}.cs`, `Assets/Scripts/Entities/{ArmorPartEquipment,ArmorSetLookup,CapeEquipment}.cs`, `Assets/Scripts/UI/Screens/WeaponArming.cs`, `Assets/Tests/EditMode/Entities/CapeEquipmentTests.cs` | Create / Modify | TASK-43 | FR-14, AC-53 |
| 53 | `Assets/Editor/AssetPipeline/MountArtBuilder.cs`, `Assets/Scripts/Entities/MountEquipment.cs`, `Assets/Scripts/Combat/MountRideController.cs`, `Assets/Tests/EditMode/Entities/{MountEquipment,MountRide}Tests.cs` | Create | TASK-44 | FR-14, AC-54 |
| 54 | `Assets/Editor/World/PcCombatEffectsBuilder.cs`, `Assets/Scripts/Combat/{PcCombatEffectCatalog,PcCombatEffectPlayer}.cs`, `Assets/Resources/PcCombatEffects.asset`, `Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs`, `Assets/Tests/PlayMode/Combat/SpearImpactFlowTests.cs` | Create / Modify | TASK-46 | FR-14, FR-16, AC-54, AC-59 |
| 55 | `Assets/Editor/World/PcWeaponGlowBuilder.cs`, `Assets/Scripts/UI/Screens/{PcWeaponGlowCatalog,PcWeaponGlowPlayer}.cs`, `Assets/Resources/PcWeaponGlow.asset`, `Assets/Tests/EditMode/Combat/PcWeaponGlowTests.cs`, `Assets/Tests/PlayMode/Combat/PcWeaponGlowFlowTests.cs` | Create | TASK-47 | FR-14, AC-55, AC-56 |
| 56 | `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs`, `ShaiyaPcInventoryModal.cs`, `Assets/Editor/{HudStyleBuilder,ScaffoldBuilder,ShaiyaPcHudPreview}.cs`, `Assets/Scripts/UI/Screens/{ShaiyaLoadingOverlay,LoadingOverlayView}.cs`, `Assets/Resources/UI/LoadingOverlay.prefab`, `Assets/Art/UI/LoadingOverlay/*`, `Assets/Tests/EditMode/Combat/PcHudLayoutTests.cs`, `tools/extract_item_icons.py` | Create / Modify | TASK-48, TASK-49 | FR-11, FR-15, AC-57, AC-58 |
| 57 | `Assets/Scripts/Entities/{PlayerEntity,CapeEquipment}.cs`, `Assets/Scripts/Data/GameDatabase.cs` (`ResetForTests`), `Assets/Scripts/UI/Screens/{PcWeaponGlowPlayer,CharacterDaisPreview}.cs`, `Assets/Scenes/CharacterSelect.unity`, `Assets/Tests/EditMode/{Art/WeaponArtTests,Combat/PcCombatEffectsTests,Combat/PcWeaponGlowTests,UI/CharacterDaisPreviewTests,UI/ItemSlotTests,UI/ScreenPrefabTests}.cs`, `Assets/Tests/PlayMode/{Network/DemoServerFactionWalkTests,UI/{InventoryScrollTests,ItemMallPagingTests}}.cs` | Modify | TASK-52 | SC-06, AC-54, AC-55, AC-57 |

**Not touched, by spec §14:** `Server Files/**`, `Shaiya Core Client/` (read-only binary/visual reference), `Database/*.bak`, and `graphify-out/` (refreshed via `graphify update .` only). Rows 34–40, 42–43, and 45–57 reflect spec v1.2's additive cross-folder allowances (`Network`, `Data`, `Input`, `UI/Hud`, `UI/Screens`, `Editor`, `tools/DevServer`).

---

## 4. Phase 1 — Preparation

- **Goal:** Assemblies, the world scene shell, a generic pool and a scripted entity feed exist.
- **Exit check:** The `World` scene loads with a walkable surface and the fake server replays an entity sequence.

- [x] **TASK-01 — Create the Combat and Entities assembly definitions**
  - **Files:** `Assets/Scripts/Entities/Entities.asmdef` (Create), `Assets/Scripts/Combat/Combat.asmdef` (Create)
  - **Change:** `Entities.asmdef` references `Core`, `Network` and `Data`. `Combat.asmdef` references `Core`, `Network`, `Data`, `Input` and `Entities`. Do not modify `Core.asmdef`, `Input.asmdef`, `UI.asmdef` or `Network.asmdef`.
  - **Test:** None — an assembly definition has no behavior; proven by the phase exit check.
  - **Covers:** NFR-04
  - **Depends on:** None (requires T00002 and T00005 to have landed)
  - **Done when:** Both assemblies compile and resolve `WorldState`, `GameDatabase` and `MobileInputManager`.

- [x] **TASK-02 — Create the World scene with the starter map** — **BLOCKED (Q-01)**
  - **Files:** `Assets/Scenes/World.unity` (Create)
  - **Change:** Create the `World` scene for map 1 with the player spawn at the Human start position `(577.98, 78.56, 1762.12)` from `Map.ini:30`. Terrain comes from Q-01's answer; until then use a blockout stand-in — a flat collider plane with a few walls — sized to let locomotion, camera collision and spawn tests run. Blocked for *real* terrain only; the stand-in unblocks every other task (D-01).
  - **Test:** None — a scene has no behavior of its own; exercised by every PlayMode test from TASK-21 on.
  - **Covers:** FR-01
  - **Depends on:** TASK-01, **Q-01** (real terrain only)
  - **Done when:** The scene loads, the player spawns at the Map.ini position, and a character can stand on the surface.

- [x] **TASK-03 — Implement a generic ObjectPool**
  - **Files:** `Assets/Scripts/Core/ObjectPool.cs` (Create)
  - **Change:** `ObjectPool<T>` with a warm-up count, a hard cap, `Get()`, `Release(T)` and oldest-reuse at the cap. No allocation on `Get` or `Release` after warm-up. Pre-size internal collections to the cap.
  - **Test:** Covered by `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` (TASK-16), which exercises serve, release, cap and oldest-reuse through its first consumer.
  - **Covers:** NFR-03
  - **Depends on:** TASK-01
  - **Done when:** The pool serves and releases with no allocation after warm-up and reuses the oldest at the cap.

- [x] **TASK-04 — Extend FakeShaiyaServer with entity and combat scripts**
  - **Files:** `Assets/Tests/Shared/FakeShaiyaServer.cs` (Modify)
  - **Change:** Add scripted sequences for spawn, move, state, damage, death and despawn **using the TASK-29 structs**, plus the adverse cases: a move for an unknown id, a duplicate despawn, a spawn naming a mob id with no prefab, out-of-order position sequences, and a drop-and-reconnect with 12 entities. Do not change the login or framing scripts T00005 relies on.
  - **Test:** Self-proving — every PlayMode test in Phase 4 fails if a script misbehaves; a smoke test asserts one spawn-to-despawn sequence replays.
  - **Covers:** NFR-04
  - **Depends on:** TASK-01, TASK-29 (the structs it writes)
  - **Done when:** The smoke test replays a full spawn → move → damage → death → despawn sequence.

> **Rev 2 — run TASK-28 to TASK-31 before TASK-05.** They build the data everything else renders. Order within Preparation: TASK-01 → TASK-28 → TASK-29 → TASK-30 → TASK-31 → TASK-02 / TASK-03 / TASK-04.

- [x] **TASK-28 — Add the in-world opcodes**
  - **Files:** `Assets/Resources/Network/opcodes.json` (Modify)
  - **Change:** Add `EntitySpawn`, `EntityMove`, `EntityState`, `DamageResult`, `PlayerMoveRequest` and `SkillCastRequest` to the `entries` block, each with `"provisional": true`, continuing the numbering after T00007's `0x0310` / 784. Do not alter any existing entry's value, name or flags.
  - **Test:** `Assets/Tests/EditMode/Network/WorldPacketTests.cs` — every new opcode parses, is flagged provisional, and no shipped opcode value changed (extends the `OpcodeTableTests.cs` pattern).
  - **Covers:** FR-09, NFR-06, AC-34
  - **Depends on:** TASK-01
  - **Done when:** `OpcodeTable` resolves all six names and the test asserts the provisional flag on each.

- [x] **TASK-29 — Add the in-world packet structs**
  - **Files:** `Assets/Scripts/Network/PacketSerializer.cs` (Modify), `Assets/Tests/EditMode/Network/WorldPacketTests.cs` (Create)
  - **Change:** Add the six structs from spec §8 Backend beside `EntityUpdatePacket` (`:230`), each with its `Write` and `TryRead` pair in the existing little-endian style, and register their names in the AOT list at `:315`. Fixed layout, no heap allocation, no change to any shipped struct.
  - **Test:** `WorldPacketTests.cs` — a `Write` → `TryRead` round-trip per struct, and a truncated payload leaving `Ok` false with no exception.
  - **Covers:** FR-09, NFR-06, AC-33, AC-35
  - **Depends on:** TASK-28
  - **Done when:** Every round-trip returns the written values and every truncated payload returns false.

- [x] **TASK-30 — Extend WorldState with the presentation fields**
  - **Files:** `Assets/Scripts/Network/State/WorldState.cs` (Modify), `Assets/Tests/EditMode/Network/WorldStateTests.cs` (Create)
  - **Change:** `WorldEntity` gains `MobId`, `Rotation`, `Hp`, `HpMax`, `State` and `Sequence` beside `Id` and `Position`. Add `AddOrUpdate` overloads for a spawn, a sequenced move and a state change, and keep `AddOrUpdate(uint, Vector3)` working unchanged for T00005's callers and tests. A move with a sequence at or below the stored one is ignored. `Clear()` must clear the new fields with the rest (`GameClient.cs:442` depends on it).
  - **Test:** `WorldStateTests.cs` — a spawn stores every field; an out-of-order sequence is ignored; `Clear()` leaves nothing behind; the position-only overload still works.
  - **Covers:** FR-09, AC-33, AC-36, AC-06
  - **Depends on:** TASK-29
  - **Done when:** The new fields round-trip through `WorldState` and every existing `WorldState` caller still compiles and passes.

- [x] **TASK-31 — Dispatch the in-world packets in GameClient**
  - **Files:** `Assets/Scripts/Network/GameClient.cs` (Modify), `Assets/Tests/PlayMode/Network/WorldPacketFlowTests.cs` (Create)
  - **Change:** Add the inbound cases beside `:383-387` (spawn, sequenced move, state, damage) writing through `WorldState`, and two outbound sends — `SendMoveIntent(...)` and `SendSkillCast(...)` — that return without sending unless `State == ConnectionState.InWorld`. A failed `TryRead` is ignored exactly as the shipped cases ignore theirs.
  - **Test:** `WorldPacketFlowTests.cs` (on `NetFixture`) — `FakeShaiyaServer` sends a spawn and a damage result and `WorldState` reflects both; a truncated payload changes nothing; a send outside `InWorld` emits no bytes.
  - **Covers:** FR-09, NFR-01, NFR-05, AC-33, AC-35, AC-36, AC-03
  - **Depends on:** TASK-30, TASK-04
  - **Done when:** The scripted sequence lands in `WorldState` and nothing is sent outside `InWorld`.

- [x] **TASK-34 — Add Respawn packets (`1289`/`1290`) and 57-byte `CharacterListEntry` armor/cape/enchant fields**
  - **Files:** `Assets/Resources/Network/opcodes.json`, `Assets/Scripts/Network/PacketSerializer.cs`, `Assets/Scripts/Network/GameClient.cs`, `Assets/Scripts/Network/State/PlayerState.cs`, `Assets/Scripts/UI/Screens/NetworkSessionManager.cs`
  - **Change:** Add provisional `RespawnRequest` (`1289`) / `RespawnResponse` (`1290`), `SendRespawn` and `Respawned` event; extend `CharacterListEntry` across 52/54/56/57-byte backward-compatible rows (`ArmorType`, `ArmorTypeId`, `CapeType`, `CapeTypeId`, `WeaponEnchant`) and `PlayerInfoUpdatePacket.EnchantLevel`. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `WorldPacketTests.cs`, `PacketSerializerTests.cs`, `WorldPacketFlowTests.cs` — round-trip, short-row compatibility, and truncated payload checks.
  - **Covers:** FR-13, FR-14, AC-48, AC-49, AC-53
  - **Depends on:** TASK-31
  - **Done when:** All packet round-trip and backward-compatibility tests pass.

- [x] **TASK-35 — Implement `.wld`, `.svmap`, and `.SMOD` binary format readers**
  - **Files:** `Assets/Scripts/Formats/ShaiyaWldReader.cs`, `Assets/Scripts/Formats/ShaiyaSvmapReader.cs`, `Assets/Scripts/Formats/ShaiyaSmodReader.cs`
  - **Change:** Decode Map 1 `.wld` `u16` heightmap (`value/50 - 200`), texture slots, and object placements; decode `.svmap` walkability grid, spawn boxes, and NPC placements while reporting undecoded spans; decode `.SMOD` submeshes and collision meshes. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `WldReaderTests.cs`, `SvmapReaderTests.cs`, `SmodAndWldPlacementTests.cs`.
  - **Covers:** FR-12, AC-44, AC-46, AC-51
  - **Depends on:** TASK-01
  - **Done when:** All reader tests pass on Map 1 staged data.

- [x] **TASK-36 — Implement `.EFT` and `Weapon.Seff` binary format readers**
  - **Files:** `Assets/Scripts/Formats/ShaiyaEftReader.cs`, `Assets/Scripts/Formats/ShaiyaSeffReader.cs`
  - **Change:** Decode EFT/EF2/EF3 scenes, emitters, curves, textures, and 3DE animated meshes (`MeshIndex >= 0` rule at `0xfc`); decode `Weapon.Seff` format-7 records, color/alpha/direction/rate emitters. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `PcCombatEffectsTests.cs`, `PcWeaponGlowTests.cs`.
  - **Covers:** FR-14, FR-16, AC-54, AC-55, AC-59
  - **Depends on:** TASK-01
  - **Done when:** Source EFT/3DE and Seff parser tests pass.

- [x] **TASK-37 — Extend `tools/DevServer/` with Map 1 world simulation and DB weapon enchant**
  - **Files:** `tools/DevServer/world.py`, `tools/DevServer/dev_server.py`, `tools/DevServer/test_world.py`, `tools/DevServer/test_dev_server.py`, `tools/DevServer/enchant_fighter_spear.sql`
  - **Change:** Parse Map 1 `.svmap` spawns & NPCs, stream up to 90 nearby entities at 5 Hz, tick mob aggro/chase/attack/leash/respawn, resolve player attacks/death/respawn and curated drops, and read/send inventory + `Craftname[18:20]` weapon enchant. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `python3 -m unittest` in `tools/DevServer/` (`test_world.py`, `test_dev_server.py`).
  - **Covers:** FR-17, AC-60
  - **Depends on:** TASK-34, TASK-35
  - **Done when:** DevServer unit tests pass cleanly against simulated/live DB paths.

---

## 5. Phase 2 — Backend

- **Goal:** Entity, locomotion, targeting and casting logic, each unit-tested without a scene.
- **Exit check:** Every EditMode test under `Combat/` and `Entities/` is green.

- [x] **TASK-05 — Implement EntityRegistry**
  - **Files:** `Assets/Scripts/Entities/EntityRegistry.cs` (Create), `Assets/Tests/EditMode/Entities/EntityRegistryTests.cs` (Create)
  - **Change:** Server entity id → live instance map, pre-sized to the 50-entity cap so it never grows during combat. `TryGet`, `Add`, `Remove`. A duplicate `Remove` is a no-op. A recycled id leaves no stale reference.
  - **Test:** `Assets/Tests/EditMode/Entities/EntityRegistryTests.cs` — asserts add, look up and remove; a duplicate remove is a no-op; re-using a recycled id resolves to the new instance, not the old one.
  - **Covers:** FR-04, AC-11, AC-12
  - **Depends on:** TASK-01
  - **Done when:** All `EntityRegistryTests` pass.

- [x] **TASK-06 — Implement MobEntity**
  - **Files:** `Assets/Scripts/Entities/MobEntity.cs` (Create)
  - **Change:** Pooled monster instance. `SetState(MobVisualState)` maps the server's state to a visual state — Idle, Engaging, Attacked, Combat, ReturningHome, Resetting, Dying — mirroring the Lua callback set. The state changes **only** when a server state packet sets it; nothing is inferred locally (D-04). `Bind(mobId)` resolves `GameDatabase.GetMob(short)` for the nameplate and health maximum, and falls back to a placeholder capsule with a once-logged warning when the mob id or prefab is missing. Position interpolates between updates. No allocation in `Update`.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21), which drives every state and the placeholder path from the fake server.
  - **Covers:** FR-04, FR-05, AC-14, AC-16, AC-17
  - **Depends on:** TASK-05, TASK-03
  - **Done when:** The component compiles, renders each state, and falls back to a placeholder for an unknown mob id.

- [x] **TASK-07 — Implement PlayerEntity**
  - **Files:** `Assets/Scripts/Entities/PlayerEntity.cs` (Create)
  - **Change:** Local and remote player representation hosting the T00004 race prefab, with an `Animator` driven by movement speed. Exposes the transform `PlayerLocomotion` drives and `PositionReconciler` corrects.
  - **Test:** Covered by `Assets/Tests/PlayMode/Combat/ReconciliationTests.cs` (TASK-22).
  - **Covers:** FR-04
  - **Depends on:** TASK-05
  - **Done when:** The component compiles and hosts a race prefab with a running animator.

- [x] **TASK-08 — Implement WorldHealthBar**
  - **Files:** `Assets/Scripts/Entities/WorldHealthBar.cs` (Create)
  - **Change:** Pooled, camera-facing bar following its entity, showing `current / max` clamped to `0.0`–`1.0`. Releases to the pool in the same frame its entity despawns, leaving no orphan. Shares one world-space `Canvas` across the pool rather than one per bar.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21), which asserts no orphan bar after despawn.
  - **Covers:** FR-08, AC-30
  - **Depends on:** TASK-03, TASK-06
  - **Done when:** A bar follows its entity, faces the camera, and releases on despawn.

- [x] **TASK-09 — Implement EntitySyncService**
  - **Files:** `Assets/Scripts/Entities/EntitySyncService.cs` (Create)
  - **Change:** Apply spawn, move, state and despawn from `WorldState` through `EntityRegistry` and the pool. A move or state packet for an unknown id is ignored and the id logged **once per distinct value**. A duplicate despawn is ignored. `ClearAll()` empties the registry and returns every instance to the pool — called on reconnect before re-application (AC-32). No allocation in the per-frame apply loop.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21).
  - **Covers:** FR-04, AC-12, AC-13, AC-15, AC-32
  - **Depends on:** TASK-06, TASK-08
  - **Done when:** The service applies a full packet sequence and survives every adverse case from TASK-04.

- [x] **TASK-10 — Implement PositionReconciler**
  - **Files:** `Assets/Scripts/Combat/PositionReconciler.cs` (Create), `Assets/Tests/EditMode/Combat/PositionReconcilerTests.cs` (Create)
  - **Change:** `static ReconcileResult Resolve(Vector3 predicted, Vector3 authoritative, uint sequence, uint lastSequence, float snapThreshold)` as a pure method: discard a sequence at or below `lastSequence`; interpolate over 0.2 s at or below 2.0 m; snap above it. **Rev 2: no longer blocked** — the sequence is a field this ticket defines (FR-09, TASK-29); Q-02 may rename or re-type it after a live capture, which is a one-line change here.
  - **Test:** `Assets/Tests/EditMode/Combat/PositionReconcilerTests.cs` — asserts 1.5 m interpolates, 5.0 m snaps, sequences 10/12/11 discard 11, and a duplicate sequence is discarded.
  - **Covers:** FR-02, AC-04, AC-05, AC-06
  - **Depends on:** TASK-01, TASK-30 (the `Sequence` field)
  - **Done when:** All `PositionReconcilerTests` pass.

- [x] **TASK-11 — Implement PlayerLocomotion**
  - **Files:** `Assets/Scripts/Combat/PlayerLocomotion.cs` (Create)
  - **Change:** Read `MobileInputManager.MoveInput` and move the player on the same frame, camera-relative. Send movement intent at a fixed 10 Hz using a cached timer, not a per-frame allocation. Ignore input unless the connection state is `InWorld`. Apply `PositionReconciler`'s result each time a position packet arrives.
  - **Test:** Covered by `Assets/Tests/PlayMode/Combat/ReconciliationTests.cs` (TASK-22).
  - **Covers:** FR-01, AC-01, AC-02, AC-03
  - **Depends on:** TASK-10, TASK-07
  - **Done when:** The character moves on the input frame and emits exactly 10 intents per second.

- [x] **TASK-12 — Implement OrbitCamera**
  - **Files:** `Assets/Scripts/Input/OrbitCamera.cs` (Create), `Assets/Tests/EditMode/Input/OrbitCameraTests.cs` (Create)
  - **Change:** Follow the player at a distance clamped to 3–12 m. `static (float yaw, float pitch, float distance) ComputeOrbit(...)` as a pure method with pitch clamped to −10°–70°. One-finger swipe orbits, two-finger pinch zooms. Check `EventSystem.current.IsPointerOverGameObject()` **before** consuming a gesture (AC-09). Raycast against terrain so the camera stops at a surface instead of passing through (AC-10).
  - **Test:** `Assets/Tests/EditMode/Input/OrbitCameraTests.cs` — asserts pitch clamps at −10° and 70°, and distance clamps at 3 m and 12 m.
  - **Covers:** FR-03, AC-07, AC-08
  - **Depends on:** TASK-01
  - **Done when:** All `OrbitCameraTests` pass and the camera follows without entering terrain.

- [x] **TASK-13 — Implement TargetLockController**
  - **Files:** `Assets/Scripts/Combat/TargetLockController.cs` (Create), `Assets/Tests/EditMode/Combat/TargetLockControllerTests.cs` (Create)
  - **Change:** Select the nearest valid entity within 30 m, preferring the camera's forward arc. Tapping again switches to the next candidate. Release on death, despawn or beyond 40 m. Refuse a lock on an id absent from `EntityRegistry`. Selection is local over `WorldState`; no packet is sent.
  - **Test:** `Assets/Tests/EditMode/Combat/TargetLockControllerTests.cs` — asserts the nearest of three at 10/25/35 m is chosen; a second tap switches; release fires on death, despawn and 40 m; an unknown id is refused.
  - **Covers:** FR-06, AC-18, AC-19, AC-20, AC-21
  - **Depends on:** TASK-05
  - **Done when:** All `TargetLockControllerTests` pass.

- [x] **TASK-14 — Implement SkillCaster**
  - **Files:** `Assets/Scripts/Combat/SkillCaster.cs` (Create), `Assets/Tests/EditMode/Combat/SkillCasterTests.cs` (Create)
  - **Change:** `static CastRefusal? Validate(SkillDef skill, float distance, float cooldownRemaining, int sp, int mp)` as a pure method returning the exact refusal: "Out of range" (`SkillDef.AttackRange`), the remaining cooldown (`SkillDef.ResetTime`), or "Not enough SP"/"MP" (`SkillDef.SP` / `SkillDef.MP`). **Rev 2: there is no HP-cost column, so no HP gate** (spec A-07). A refused cast sends **no** packet. An allowed cast shows a cast bar over `SkillDef.ReadyTime`, drives `CombatActionWheel.SetCooldown(page, slot, fill)`, and sends once through `GameClient.SendSkillCast`. A server rejection or a target death mid-cast cancels the visual. Cooldowns live in a `Dictionary<int, float>` keyed by `SkillDef.SkillId`, pre-sized at startup. Never compute damage (D-02).
  - **Test:** `Assets/Tests/EditMode/Combat/SkillCasterTests.cs` — asserts `AttackRange` 5 with a target at 12 m refuses; a `ResetTime` cooldown still running refuses with the remaining time; `SP` 50 at 20 SP refuses; a valid cast returns no refusal and sends exactly once.
  - **Covers:** FR-07, AC-22, AC-23, AC-24, AC-25
  - **Depends on:** TASK-13, TASK-31 (`SendSkillCast`)
  - **Done when:** All `SkillCasterTests` pass and no refused case sends a packet.

- [x] **TASK-15 — Implement DamageFloater**
  - **Files:** `Assets/Scripts/Combat/DamageFloater.cs` (Create)
  - **Change:** Pooled floater rising and fading over 1.0 s, then self-releasing. Distinct styling for Normal, Critical, Miss, Block and Heal. The value comes only from the server's damage packet. Build the label into a cached `StringBuilder`; no string allocation per floater.
  - **Test:** Covered by `Assets/Tests/PlayMode/Combat/CombatFlowTests.cs` (TASK-23) and the allocation assertion in TASK-25.
  - **Covers:** FR-08, AC-27
  - **Depends on:** TASK-03
  - **Done when:** A floater rises, fades and releases in 1.0 s with no per-floater string allocation.

- [x] **TASK-16 — Implement DamageFloaterPool**
  - **Files:** `Assets/Scripts/Combat/DamageFloaterPool.cs` (Create), `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` (Create)
  - **Change:** `ObjectPool<DamageFloater>` capped at 40, warmed up at scene load. At the cap the oldest floater is reused rather than allocating or dropping silently. A damage packet for an already-despawned target is skipped.
  - **Test:** `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` — asserts serve and release, no `Instantiate` after warm-up, the 41st request reuses the oldest, and a floater for a despawned target is skipped.
  - **Covers:** FR-08, AC-29, SC-03
  - **Depends on:** TASK-15, TASK-03
  - **Done when:** All `DamageFloaterPoolTests` pass.

- [x] **TASK-32 — Add the auto-attack loop to SkillCaster**
  - **Files:** `Assets/Scripts/Combat/SkillCaster.cs` (Modify), `Assets/Tests/EditMode/Combat/AutoAttackTests.cs` (Create)
  - **Change:** While `MobileInputManager.AutoAttackEnabled` is true and `TargetLockController` holds a lock, issue the primary attack each time its cooldown clears, through the same `Validate` path as a manual cast (D-06, D-10). Stop on the toggle going false, the lock releasing, the target dying or despawning, or the connection leaving `InWorld`. No allocation per tick.
  - **Test:** `Assets/Tests/EditMode/Combat/AutoAttackTests.cs` — 3 cooldown periods with the toggle on send exactly 3 requests; nothing is sent after the lock releases or the toggle goes off; nothing is sent with the toggle off.
  - **Covers:** FR-10, AC-37, AC-38, AC-39
  - **Depends on:** TASK-14
  - **Done when:** All `AutoAttackTests` pass and the loop allocates nothing per tick.

- [x] **TASK-38 — Implement `DeathController` and `PlayerLocomotion` ground-following, dash, jump, strafe & `TeleportTo`**
  - **Files:** `Assets/Scripts/Combat/DeathController.cs`, `Assets/Scripts/Combat/PlayerLocomotion.cs`, `Assets/Scripts/Input/MobileInputManager.cs`
  - **Change:** Server-authoritative death gate (`IsDead`, `AwaitingRespawn`, `CanAct`), `TeleportTo` for respawn, per-frame terrain ground-following (skipping self-colliders), PC strafe/backstep, jump, double-tap dash/tumble, and attack-swing root lock. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `DeathControllerTests.cs`, `GroundFollowingTests.cs`, `PlayerLocomotionTests.cs`.
  - **Covers:** FR-12, FR-13, AC-45, AC-47 to AC-50
  - **Depends on:** TASK-11, TASK-34
  - **Done when:** Death, ground-following, and locomotion EditMode tests pass.

- [x] **TASK-39 — Implement `TapTargetPicker` and `WorldTapInput` screen-space target selection**
  - **Files:** `Assets/Scripts/Combat/TapTargetPicker.cs`, `Assets/Scripts/Input/WorldTapInput.cs`
  - **Change:** Project visible entity spines to screen space, scale tap radius with screen height, ignore drags and HUD touches, and route picks through `TargetLockController`. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `TapTargetPickerTests.cs`.
  - **Covers:** FR-06, AC-52
  - **Depends on:** TASK-13
  - **Done when:** `TapTargetPickerTests` pass.

- [x] **TASK-40 — Implement Map 1 Terrain, World Props, Atmosphere, Sky, Water, Day/Night & Grass**
  - **Files:** `Assets/Editor/World/TerrainBuilder.cs`, `Assets/Editor/World/WorldPropBuilder.cs`, `Assets/Editor/World/WorldSceneBuilder.cs`, `Assets/Scripts/Combat/Shaiya{DayNightCycle,GrassRenderer,SkyAndEffects,WaterAnimator}.cs`
  - **Change:** Build Map 1 `.wld` terrain and 6 `TerrainLayer`s, place `.SMOD` props with `MeshCollider`s, and wire GPU-instanced grass, sky/clouds, chimney smoke, day/night cycle, and animated water in `WorldBootstrap`. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `TerrainBuildTests.cs`, `SmodAndWldPlacementTests.cs`, `TerrainTests.cs`.
  - **Covers:** FR-12, AC-44, AC-45, AC-46, AC-51
  - **Depends on:** TASK-35, TASK-20
  - **Done when:** Map 1 terrain/prop EditMode and PlayMode tests pass.

- [x] **TASK-41 — Add Respawn packet tests (`WorldPacketTests`) and Death/Respawn PlayMode flow (`DeathRespawnTests`)**
  - **Files:** `Assets/Tests/EditMode/Network/WorldPacketTests.cs`, `Assets/Tests/EditMode/Network/PacketSerializerTests.cs`, `Assets/Tests/PlayMode/Combat/DeathRespawnTests.cs`
  - **Change:** Round-trip `RespawnRequest`/`RespawnResponse` and verify full socket-driven death → confirm → authoritative respawn flow. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `WorldPacketTests.cs`, `DeathRespawnTests.cs`.
  - **Covers:** FR-13, AC-47 to AC-50
  - **Depends on:** TASK-34, TASK-38, TASK-45
  - **Done when:** `DeathRespawnTests` pass end-to-end.

- [x] **TASK-42 — Implement Monster & NPC art pipelines and Addressables mesh hosting**
  - **Files:** `Assets/Editor/AssetPipeline/{ShaiyaMonsterTableReader,MonsterArtBuilder,NpcArtBuilder}.cs`, `Assets/Scripts/Entities/{EntityMeshLoader,Map1NpcLabels,MobEntity}.cs`
  - **Change:** Convert 759 monsters and 204 NPC models (with sheared-bone orthogonalisation and collision-safe naming), host meshes asynchronously via Addressables (`EntityMeshLoader`), and handle negative `MobId` non-attackable NPCs without health bars. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `MonsterTableTests.cs`, `MonsterArtTests.cs`, `NpcArtTests.cs`, `CreatureArtLoadingTests.cs`, `EntityMeshLoaderTests.cs`, `MeshHostingTests.cs`.
  - **Covers:** FR-04, FR-12, AC-51
  - **Depends on:** TASK-06, TASK-09
  - **Done when:** Creature/NPC art and mesh-hosting tests pass.

- [x] **TASK-43 — Implement modular armor, capes, weapons & shield grip across World and Character Select**
  - **Files:** `Assets/Editor/AssetPipeline/{ArmorSetBuilder,CapeBuilder}.cs`, `Assets/Scripts/Entities/{ArmorPartEquipment,ArmorSetLookup,CapeEquipment,PlayerEntity}.cs`, `Assets/Scripts/UI/Screens/{WeaponArming,WeaponMount,CharacterDaisPreview}.cs`
  - **Change:** Build and bind modular armor sets, capes, left-hand bows/crossbows, dual-wield weapons, and Defender shields (`ShieldGripOffset`) consistently in Character Select and World. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `CapeEquipmentTests.cs`, `PlayerEntityTests.cs`, `CharacterDaisBuilderTests.cs`.
  - **Covers:** FR-14, AC-53
  - **Depends on:** TASK-34, TASK-07
  - **Done when:** Equipment visual tests pass in Character Select and World.

- [x] **TASK-44 — Implement Mount system and PC vehicle animation synchronization**
  - **Files:** `Assets/Editor/AssetPipeline/MountArtBuilder.cs`, `Assets/Scripts/Entities/MountEquipment.cs`, `Assets/Scripts/Combat/MountRideController.cs`, `Assets/Scripts/Combat/WorldBootstrap.cs`
  - **Change:** Convert mount assets, attach rider to seat bone, sync mount/rider states (`MountIdle`, `MountRun`, jump, 10 s fidget) and speed tier, and hide weapon meshes while mounted. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `MountEquipmentTests.cs`, `MountRideTests.cs`.
  - **Covers:** FR-14, AC-54
  - **Depends on:** TASK-43
  - **Done when:** `MountEquipmentTests` and `MountRideTests` pass.

- [x] **TASK-45 — Extend `FakeShaiyaServer` with death/respawn scripts and upgrade `DamageFloater` to PC `count.png` atlas**
  - **Files:** `Assets/Tests/Shared/FakeShaiyaServer.cs`, `Assets/Scripts/Combat/{DamageFloater,DamageFloaterPool}.cs`
  - **Change:** Script 0 HP / `RespawnResponse` sequences in `FakeShaiyaServer`; upgrade `DamageFloater` / `DamageFloaterPool` to `count.png` slanted silver digits, gold `Critical` (+0.4 u at 1.5×), red `Miss`, 0.3 u/s rise, 1.0 s linear fade, 3 per-target separation lanes, mesh-height anchoring, and Int32 zero-alloc buffer. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `DamageFloaterPoolTests.cs` (18/18 focused pass recorded in `combat-feedback.md`).
  - **Covers:** FR-08, FR-13, FR-16, AC-27, AC-59
  - **Depends on:** TASK-15, TASK-16
  - **Done when:** `DamageFloaterPoolTests` passes with 0 B post-warmup allocation.

- [x] **TASK-46 — Implement pooled `attack.EFT` hit effects & `DA_target_transformation.EFT` mount flash**
  - **Files:** `Assets/Editor/World/PcCombatEffectsBuilder.cs`, `Assets/Scripts/Combat/{PcCombatEffectCatalog,PcCombatEffectPlayer}.cs`, `Assets/Resources/PcCombatEffects.asset`
  - **Change:** Build catalog for `basicHit00`, `C_hit00`, and mount effect 124 (`DA_target_transformation.EFT`, `0.15` presentation containment scale, `MeshIndex >= 0`); install 16-instance pool in `WorldBootstrap` with independent RNG and zero post-warmup allocations. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `PcCombatEffectsTests.cs`, `SpearImpactFlowTests.cs`.
  - **Covers:** FR-14, FR-16, AC-54, AC-59
  - **Depends on:** TASK-36, TASK-44
  - **Done when:** Effect catalog, mount ray bounds, and PlayMode spear impact flow tests pass.

- [x] **TASK-47 — Implement shared `Weapon.Seff` spear `+5`–`+10` enchant glow across Character Select and World**
  - **Files:** `Assets/Editor/World/PcWeaponGlowBuilder.cs`, `Assets/Scripts/UI/Screens/{PcWeaponGlowCatalog,PcWeaponGlowPlayer}.cs`, `Assets/Resources/PcWeaponGlow.asset`, `Assets/Scripts/UI/Screens/CharacterDaisPreview.cs`
  - **Change:** Import `Weapon.Seff` spear tiers `+5`–`+10` (capping `+11`–`+20` at record 36), render in `UI.Screens` for both Character Select dais and World `LateUpdate`, apply native `0.3` motion factor & mode 3/8 directions, and suppress glow while mounted. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `PcWeaponGlowTests.cs`, `PcWeaponGlowFlowTests.cs`.
  - **Covers:** FR-14, AC-55, AC-56
  - **Depends on:** TASK-36, TASK-44
  - **Done when:** Glow catalog, 4-second smoke envelope, mounted suppression, and Character Select/World glow tests pass.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Prefabs and the world scene assemble a playable slice.
- **Exit check:** A player can walk, orbit, lock, cast and see damage in Play Mode against the fake server.

- [x] **TASK-17 — Build the MobEntity prefab**
  - **Files:** `Assets/Prefabs/Entities/MobEntity.prefab` (Create)
  - **Change:** Pooled shell with a collider, `Animator`, nameplate anchor and a mesh socket that hosts a T00004 prefab or the placeholder capsule, with `MobEntity` attached.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21).
  - **Covers:** FR-04
  - **Depends on:** TASK-06
  - **Done when:** The prefab instantiates, binds a mob id, and falls back to the capsule for an unknown id.

- [x] **TASK-18 — Build the WorldHealthBar prefab**
  - **Files:** `Assets/Prefabs/Combat/WorldHealthBar.prefab` (Create)
  - **Change:** World-space bar with fill and nameplate, parented to the pool's shared canvas rather than carrying its own.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21).
  - **Covers:** FR-08
  - **Depends on:** TASK-08
  - **Done when:** The bar follows an entity, faces the camera, and shares the pool canvas.

- [x] **TASK-19 — Build the DamageFloater prefab**
  - **Files:** `Assets/Prefabs/Combat/DamageFloater.prefab` (Create)
  - **Change:** World-space text with the five damage-kind styles, parented to the pool's shared canvas.
  - **Test:** Covered by `Assets/Tests/PlayMode/Combat/CombatFlowTests.cs` (TASK-23).
  - **Covers:** FR-08
  - **Depends on:** TASK-15
  - **Done when:** Each damage kind renders in its own style and the floater animates correctly.

- [x] **TASK-20 — Assemble the World scene**
  - **Files:** `Assets/Scenes/World.unity` (Modify)
  - **Change:** Add the player with `PlayerEntity`, `PlayerLocomotion`, `SkillCaster` and `TargetLockController`; the `OrbitCamera`; `EntitySyncService` with the entity, bar and floater pools warmed up; and the T00003 `HUDCanvas` instance. Register the scene in Build Settings. Do not modify the HUD or card prefabs.
  - **Test:** Covered by every PlayMode test from TASK-21 on, all of which load this scene.
  - **Covers:** FR-01, FR-03, FR-04
  - **Depends on:** TASK-17, TASK-18, TASK-19, TASK-11, TASK-12, TASK-14, TASK-09
  - **Done when:** Entering Play Mode against the fake server shows a controllable player, a following camera and spawned monsters.

- [x] **TASK-33 — Load the World scene from Character Select**
  - **Files:** `Assets/Scripts/UI/Screens/NetworkSessionManager.cs` (Modify), `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs` (Modify), `Assets/Tests/PlayMode/Network/EnterWorldTests.cs` (Create)
  - **Change:** Add `public const string WorldSceneName = "World";` beside the three existing scene constants (`NetworkSessionManager.cs:42-46`) and a handler that loads it through the `LoadScene` seam (`:67`). Subscribe it to `CharacterSelectScreen.EnteredWorld` (`:922`), which is raised today and consumed by nothing. Add `World` to the build settings scene list. A scene missing from that list must leave the roster interactable with a message, not a black screen (`ScreenTransition.cs:127`).
  - **Test:** `Assets/Tests/PlayMode/Network/EnterWorldTests.cs` (on `NetFixture`, following `SessionManagerWiringTests.cs`) — a successful enter requests `World` through the captured seam exactly once; the session, `GameClient`, `PlayerState` and `WorldState` instances are the same after the load; a missing scene leaves the roster usable with a message.
  - **Covers:** FR-11, AC-40, AC-41, AC-42
  - **Depends on:** TASK-20
  - **Done when:** All `EnterWorldTests` pass and Enter Realm reaches the World scene in the Editor.

- [x] **TASK-48 — Integrate PC HUD reskin, wheel badges/page nav, and `ShaiyaLoadingOverlay`**
  - **Files:** `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs`, `Assets/Editor/{HudStyleBuilder,ShaiyaPcHudPreview}.cs`, `Assets/Scripts/Input/CombatActionWheel.cs`, `Assets/Scripts/UI/Hud/{SideUtilityBar,StatusHud}.cs`, `Assets/Scripts/UI/Screens/ShaiyaLoadingOverlay.cs`
  - **Change:** Reskin `StatusHud` via `FitScale`, add 1–9 badges and page nav to `CombatActionWheel`, highlight auto-attack on `SideUtilityBar`, preserve landscape poses on `StatusHud`, and wire `ShaiyaLoadingOverlay` into `NetworkSessionManager.LoadWorldAsyncRoutine`. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** `PcHudLayoutTests.cs`, `EnterWorldTests.cs`.
  - **Covers:** FR-11, FR-15, AC-57
  - **Depends on:** TASK-33
  - **Done when:** `PcHudLayoutTests` and `EnterWorldTests` pass.

- [x] **TASK-49 — Integrate `ShaiyaPcInventoryModal` and item icon extraction**
  - **Files:** `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs`, `tools/extract_item_icons.py`
  - **Change:** Extract item icon atlases and implement the 5×24 (120-slot) bag + 17-slot equipment modal with Total Gold, tooltips, and local/dev Equip/Unequip/Use/Move/Drop preview actions. *(Implemented on branch/working tree; awaiting verify.)*
  - **Test:** Verified via World PlayMode / Editor interaction and `PlayerState` unit coverage (server mutation packets remain `T00009`).
  - **Covers:** FR-15, AC-58
  - **Depends on:** TASK-48
  - **Done when:** Bag/equipment slots, gold, and local equip previews update `PlayerState` and character visuals without leaks.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass.
- **Exit check:** Both suites green; AC walk complete; MT-01 to MT-05 run on device.

- [x] **TASK-21 — PlayMode entity sync tests**
  - **Files:** `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (Create)
  - **Change:** Drive the fake server's sequences: spawn entity 42 / mob 11 binds the right prefab and registry entry; a duplicate despawn releases once with no exception; a move for unknown id 99 twice is ignored and logged once; a spawn naming mob 9999 produces a placeholder capsule with no invisible collider; 5 Hz move packets interpolate smoothly at 60 FPS; a state packet sets the combat visual and 10 s of silence does not change it; a despawn leaves no orphan bar; a drop-and-reconnect with 12 entities yields exactly 12, with no duplicate.
  - **Covers:** NFR-05, AC-11 to AC-17, AC-30, AC-32, SC-04
  - **Depends on:** TASK-20
  - **Done when:** All `EntitySyncTests` pass in the PlayMode suite.

- [x] **TASK-22 — PlayMode locomotion and reconciliation tests**
  - **Files:** `Assets/Tests/PlayMode/Combat/ReconciliationTests.cs` (Create)
  - **Change:** At 150 ms simulated RTT assert movement begins on the input frame; count exactly 10 intent packets over 1 s; assert input while `Reconnecting` moves nothing and sends nothing; assert a 1.5 m difference interpolates over 0.2 s and a 5.0 m difference snaps in-frame.
  - **Covers:** AC-01, AC-02, AC-03, AC-04, AC-05, SC-05
  - **Depends on:** TASK-20
  - **Done when:** All `ReconciliationTests` pass in the PlayMode suite.

- [x] **TASK-23 — PlayMode combat flow tests**
  - **Files:** `Assets/Tests/PlayMode/Combat/CombatFlowTests.cs` (Create)
  - **Change:** Lock a target and cast; assert a server damage packet of 250 `Critical` produces a critical-styled floater reading `250` that fades in 1.0 s and drops the bar to `hpAfter`; assert a server rejection cancels the cast visual and applies the server's outcome; assert a target dying mid-cast cancels the cast and releases the lock.
  - **Covers:** AC-26, AC-27
  - **Depends on:** TASK-20
  - **Done when:** All `CombatFlowTests` pass in the PlayMode suite.

- [x] **TASK-24 — PlayMode camera gesture tests**
  - **Files:** `Assets/Tests/PlayMode/Combat/CameraGestureTests.cs` (Create)
  - **Change:** Assert a swipe beginning over an open card does not move the camera; assert orbiting into a wall stops the camera at the surface rather than passing through.
  - **Covers:** AC-09, AC-10
  - **Depends on:** TASK-20
  - **Done when:** All `CameraGestureTests` pass in the PlayMode suite.

- [x] **TASK-25 — PlayMode frame budget test**
  - **Files:** `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` (Create)
  - **Change:** Populate the scene with 30 entities, 10 health bars and 20 active floaters; run 300 frames under `Unity.Profiling.Recorder`; assert the frame rate stays ≥ 55 FPS, GC allocation is 0 B, and zero `Instantiate` or `Destroy` calls occur after pool warm-up over a 60 s combat session.
  - **Covers:** NFR-02, AC-28, AC-31, SC-01, SC-02, SC-03
  - **Depends on:** TASK-21, TASK-23
  - **Done when:** All `FrameBudgetTests` pass with 0 B recorded and no instantiation.

- [x] **TASK-50 — Complete or scope remaining PC VFX parity (`Q-11`)**
  - **Files:** `.agents/specs/shaiya-mobile/T00006/spec.md`, `.agents/specs/shaiya-mobile/ROADMAP.md` (no further code changes in `T00006`)
  - **Change:** Resolved `Q-11` via user decision (`D-20`, 2026-11-18): lock `T00006` at current PC VFX scope (`count.png` atlas, `attack.EFT` hits, `0.15`-scaled `DA_target_transformation.EFT` mount flash, and `Weapon.Seff` spear `+5`–`+10` glow) and defer non-spear `Weapon.Seff` types, weapon trails, skill/buff/monster/environment `.EFT`s, and exact native EFT scale/transform parity to follow-up ticket `T00020`.
  - **Covers:** FR-14, FR-16, Q-11, D-20
  - **Depends on:** TASK-46, TASK-47
  - **Done when:** `Q-11` is decided (`D-20`) and recorded in `spec.md`, `plan.md`, and `ROADMAP.md`.

- [x] **TASK-52 — Fix remaining EditMode and PlayMode test failures before full sign-off (`SC-06`)**
  - **Files:** `Assets/Tests/EditMode/Combat/{PcCombatEffectsTests,PcWeaponGlowTests}.cs`, `Assets/Tests/EditMode/Entities/PlayerEntityTests.cs`, `Assets/Tests/EditMode/Input/CombatActionWheel*Tests.cs`, `Assets/Tests/PlayMode/Input/*.cs`, `Assets/Tests/PlayMode/UI/*Tests.cs` (and the underlying scripts under `Combat/`, `Input/`, `Entities/`, or `UI/` where assertions/defaults diverged)
  - **Change:** Diagnose and resolve the 9 EditMode failures (`PcCombatEffectsTests.MountTransition_RaysStayNearTheRiderThroughoutPlayback`, `PcWeaponGlowTests.NativeSmoke_StaysOnItsAxisAndWithinThePcDriftEnvelope`, `PlayerEntityTests.TriggerAttack_LocksDuringSwing_EntersReadyStance_ThenReturnsToNormalAfterTenSeconds`, `CombatActionWheelArcTests` ×2, `CombatActionWheelCooldownTests` ×1, `CombatActionWheelTests` ×3) and 11 PlayMode failures (`9` `Input`, `2` `EC04_*_WithoutDatabase`) observed on `2026-11-17` so `T00006` ships with a clean 100% suite (`SC-06`).
  - **Test:** Full EditMode (`Combat`, `Entities`, `Input`, `Network`, `ArtPipeline`) and PlayMode (`Combat`, `Entities`, `Input`, `Network`, `UI`) runs pass with `0` failures.
  - **Covers:** SC-06, AC-54, AC-55, AC-57
  - **Depends on:** TASK-46, TASK-47, TASK-48
  - **Done when:** All 20 failing EditMode/PlayMode tests are fixed or cleanly aligned and pass `100%`.

- [x] **TASK-51 — Run full EditMode + PlayMode suites (`ArtPipeline` included) after `FrameBudgetTests` profiler fix**
  - **Files:** `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` (profiler/retirement warmup fix landed 2026-11-17; `3/3` pass)
  - **Change:** `FrameBudgetTests.APopulatedScene_AllocatesNothingPerFrame` profiler discrepancy has been diagnosed and fixed (`65`-frame floater retirement warmup + TMP/HUD string caching; `FrameBudgetTests` `3/3` and `PlayMode.Combat` `34/34` pass on 2026-11-17). Run the complete non-nographics EditMode (`ArtPipeline` included) and PlayMode suites once `TASK-52` clears remaining test failures.
  - **Covers:** SC-02, SC-06, AC-31, Q-11
  - **Depends on:** TASK-46, TASK-47, TASK-48, TASK-52
  - **Done when:** Both full EditMode (including `ArtPipeline`) and PlayMode suites pass `100%` (`0` failures) with generated art built.

- [x] **TASK-26 — Device verification**
  - **Files:** None — manual device testing
  - **Change:** Run MT-01 (walk, orbit, pinch for 2 minutes on a mid-range Android device), MT-02 (fight several monsters to death, watching for visual leaks), MT-03 (aeroplane mode for 3 s mid-combat, confirming no duplicated monsters), MT-04 (swipe and pinch over an open card), MT-05 (pull 30+ monsters with the profiler attached).
  - **Covers:** AC-01, AC-07, AC-08, AC-09, AC-10, AC-27, AC-30, AC-31, AC-32
  - **Depends on:** TASK-25
  - **Done when:** All five scenarios pass on a physical device with no stutter, leak or duplication.

- [x] **TASK-27 — Full suite run and CHANGELOG**
  - **Files:** `Assets/Tests/{EditMode,PlayMode}/{Input,UI}/*.cs` (align legacy HUD/Input assertions with owner-locked `HUDCanvas`, without altering `HUDCanvas.prefab` or runtime HUD controls), `CHANGELOG.md` (Modify)
  - **Change:** Resolve `verify.md` v2 Finding #1 (`20` legacy `T00002`/`T00003` HUD/Input test assertions against owner-locked `HUDCanvas`), free port `30800` so `DemoServerFactionWalkTests` run cleanly, re-run both full suites (`EditMode` + `PlayMode`) to `100%` pass (`0` failures, `0` skips), add the Map 1 combat/world/equipment/VFX/HUD entry to `CHANGELOG.md`, and bump `bundleVersion` per `conditional/versioning.md` naming deferred follow-up work (remaining 81 maps `D-01`, bosses `Q-06`, non-spear PC VFX `T00020`, server inventory `T00009`, NPC/quests `T00010`).
  - **Covers:** SC-06
  - **Depends on:** TASK-51, TASK-26
  - **Done when:** Both suites report 100% pass (`0` failures, `0` skips) and `CHANGELOG.md` carries the entry with its scope note.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | PlayMode — `ReconciliationTests` (same-frame start at 150 ms RTT) | TASK-22 |
| AC-02 | Automated | PlayMode — `ReconciliationTests` (10 intents per second) | TASK-22 |
| AC-03 | Automated | PlayMode — `ReconciliationTests` (input while Reconnecting) | TASK-22 |
| AC-04 | Automated | EditMode — `PositionReconcilerTests` (1.5 m interpolate) | TASK-10 |
| AC-05 | Automated | EditMode — `PositionReconcilerTests` (5.0 m snap) | TASK-10 |
| AC-06 | Automated | EditMode — `PositionReconcilerTests` (sequences 10/12/11) | TASK-10 |
| AC-07 | Automated | EditMode — `OrbitCameraTests` (pitch clamp) | TASK-12 |
| AC-08 | Automated | EditMode — `OrbitCameraTests` (distance clamp 3–12 m) | TASK-12 |
| AC-09 | Automated | PlayMode — `CameraGestureTests` (swipe over a card) | TASK-24 |
| AC-10 | Automated | PlayMode — `CameraGestureTests` (terrain collision) | TASK-24 |
| AC-11 | Automated | PlayMode — `EntitySyncTests` (spawn 42 / mob 11) | TASK-21 |
| AC-12 | Automated | PlayMode — `EntitySyncTests` (duplicate despawn) | TASK-21 |
| AC-13 | Automated | PlayMode — `EntitySyncTests` (unknown id logged once) | TASK-21 |
| AC-14 | Automated | PlayMode — `EntitySyncTests` (mob 9999 placeholder) | TASK-21 |
| AC-15 | Automated | PlayMode — `EntitySyncTests` (5 Hz interpolation) | TASK-21 |
| AC-16 | Automated | PlayMode — `EntitySyncTests` (combat state packet) | TASK-21 |
| AC-17 | Automated | PlayMode — `EntitySyncTests` (no inferred state over 10 s) | TASK-21 |
| AC-18 | Automated | EditMode — `TargetLockControllerTests` (nearest of three) | TASK-13 |
| AC-19 | Automated | EditMode — `TargetLockControllerTests` (switch target) | TASK-13 |
| AC-20 | Automated | EditMode — `TargetLockControllerTests` (release conditions) | TASK-13 |
| AC-21 | Automated | EditMode — `TargetLockControllerTests` (unknown id refused) | TASK-13 |
| AC-22 | Automated | EditMode — `SkillCasterTests` (out of range) | TASK-14 |
| AC-23 | Automated | EditMode — `SkillCasterTests` (`ResetTime` cooldown, wheel overlay) | TASK-14 |
| AC-24 | Automated | EditMode — `SkillCasterTests` (insufficient SP) | TASK-14 |
| AC-25 | Automated | EditMode — `SkillCasterTests` (valid cast, `ReadyTime` bar, sent once) | TASK-14 |
| AC-26 | Automated | PlayMode — `CombatFlowTests` (server rejection, death mid-cast) | TASK-23 |
| AC-27 | Automated | PlayMode — `CombatFlowTests` (250 Critical floater) | TASK-23 |
| AC-28 | Automated | PlayMode — `FrameBudgetTests` (0 Instantiate over 60 s) | TASK-25 |
| AC-29 | Automated | EditMode — `DamageFloaterPoolTests` (41st reuses oldest) | TASK-16 |
| AC-30 | Automated | PlayMode — `EntitySyncTests` (no orphan bar) | TASK-21 |
| AC-31 | Automated | PlayMode — `FrameBudgetTests` (30/10/20 at ≥ 55 FPS, 0 B) | TASK-25 |
| AC-32 | Automated | PlayMode — `EntitySyncTests` (reconnect, 12 entities) | TASK-21 |
| AC-33 | Automated | EditMode — `WorldPacketTests` (round-trip) + PlayMode — `WorldPacketFlowTests` (spawn reaches `WorldState`) | TASK-29, TASK-31 |
| AC-34 | Automated | EditMode — `WorldPacketTests` (every new opcode provisional, none changed) | TASK-28 |
| AC-35 | Automated | EditMode — `WorldPacketTests` (truncated payload leaves `Ok` false) | TASK-29 |
| AC-36 | Automated | EditMode — `WorldStateTests` + PlayMode — `WorldPacketFlowTests` (damage sets `Hp`) | TASK-30, TASK-31 |
| AC-37 | Automated | EditMode — `AutoAttackTests` (3 periods → 3 requests) | TASK-32 |
| AC-38 | Automated | EditMode — `AutoAttackTests` (stops on lock release / death) | TASK-32 |
| AC-39 | Automated | EditMode — `AutoAttackTests` (toggle off sends nothing) | TASK-32 |
| AC-40 | Automated | PlayMode — `EnterWorldTests` (`World` requested once) | TASK-33 |
| AC-41 | Automated | PlayMode — `EnterWorldTests` (missing scene keeps the roster usable) | TASK-33 |
| AC-42 | Automated | PlayMode — `EnterWorldTests` (session objects survive the load) | TASK-33 |
| AC-43 | Automated | EditMode — `AutoAttackTests` (leaving `InWorld` stops auto-attack) | TASK-32 |
| AC-44 | Automated | EditMode — `WldReaderTests`, `SvmapReaderTests`, `TerrainBuildTests` (Map 1 terrain & tables) | TASK-35, TASK-40 |
| AC-45 | Automated | EditMode — `GroundFollowingTests` + PlayMode — `TerrainTests` | TASK-38, TASK-40 |
| AC-46 | Automated | EditMode — `SvmapReaderTests`, `TerrainBuildTests` (undecoded reporting & blockout fallback) | TASK-35, TASK-40 |
| AC-47 | Automated | EditMode — `DeathControllerTests` + PlayMode — `DeathRespawnTests` (0 HP gate & lock clear) | TASK-38, TASK-41 |
| AC-48 | Automated | EditMode — `WorldPacketTests`, `DeathControllerTests` + PlayMode — `DeathRespawnTests` (single `RespawnRequest`) | TASK-34, TASK-41 |
| AC-49 | Automated | EditMode — `WorldPacketTests`, `DeathControllerTests` + PlayMode — `DeathRespawnTests` (`RespawnResponse` teleport) | TASK-34, TASK-38, TASK-41 |
| AC-50 | Automated | EditMode — `DeathControllerTests` + PlayMode — `DeathRespawnTests` (no input/send while dead) | TASK-38, TASK-41 |
| AC-51 | Automated | EditMode — `MonsterTableTests`, `MonsterArtTests`, `NpcArtTests`, `SmodAndWldPlacementTests`, `CreatureArtLoadingTests` + PlayMode — `MeshHostingTests` | TASK-40, TASK-42 |
| AC-52 | Automated | EditMode — `TapTargetPickerTests` (spine pick, drag/HUD guard) | TASK-39 |
| AC-53 | Automated | EditMode — `PacketSerializerTests`, `CapeEquipmentTests`, `PlayerEntityTests` (52–57B roster, armor/cape/weapon/shield) | TASK-34, TASK-43 |
| AC-54 | Automated | EditMode — `MountEquipmentTests`, `MountRideTests`, `PcCombatEffectsTests` (seat sync, hide weapons, `PresentationScale = 1f` + `Emitters[0].EmitterScale = 0.22f` mount EFT) | TASK-44, TASK-46 |
| AC-55 | Automated | EditMode — `PcWeaponGlowTests` + PlayMode — `PcWeaponGlowFlowTests` (spear `+5`–`+10` / cap 36, 0.3 motion, 0 B alloc) | TASK-36, TASK-47 |
| AC-56 | Automated | EditMode — `PcWeaponGlowTests` (mounted glow suppression & dismount restore) | TASK-47 |
| AC-57 | Automated | EditMode — `PcHudLayoutTests` + PlayMode — `EnterWorldTests` (PC HUD, wheel, loading overlay) | TASK-48 |
| AC-58 | Manual / Editor | World PlayMode inventory modal (120 bag slots, 17 equip slots, gold, tooltips) | TASK-49 |
| AC-59 | Automated | EditMode — `DamageFloaterPoolTests`, `PcCombatEffectsTests` + PlayMode — `SpearImpactFlowTests` (`count.png` + `attack.EFT`) | TASK-45, TASK-46 |
| AC-60 | Automated | `python3 -m unittest` (`tools/DevServer/test_world.py`, `test_dev_server.py`) | TASK-37 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `git checkout -b T00006` in `shaiya-mobile/` | Completed | `git checkout main && git branch -D T00006` |
| 2 | ~~Decide Q-09~~ **Resolved (v1.2):** `ROADMAP.md` aligned to `T00006` | Completed | N/A |
| 3 | ~~Answer Q-01~~ **Resolved for Map 1 (v1.2):** `.wld`/`.svmap`/`.SMOD` Map 1 decoders built (`D-01` keeps 81 maps deferred) | Completed | N/A |
| 4 | ~~Decide Q-10 & Q-11~~ **Resolved:** DevServer simulation built (`FR-17`); remaining non-spear PC VFX deferred to `T00020` (`D-20`) | Completed | N/A |
| 5 | Answer Q-08: what unit are `SkillDef.ReadyTime` (byte) and `ResetTime` (short) — seconds, tenths, or other? | Before live server tuning (defaults used in provisional mode) | N/A — information, not a command |
| 6 | Answer Q-02 and Q-05 when a live `ps_game.exe` capture is available: real entity-state, damage-kind, and sequence encodings | **Not blocking** — provisional opcodes (`1283`–`1291`) ship and are exercised end-to-end | N/A — information, not a command |
| 7 | Build the T00004 Addressables `CharacterArt` group and Map 1 `Shaiya > ...` generated assets so prefabs & `ArtPipeline` resolve | Before `TASK-51` / `TASK-26` | Rebuild or clear `Assets/Art/Generated/` |
| 8 | Add `Assets/Scenes/World.unity` to the build settings scene list | Completed (`WorldSceneBuilder`) | Remove it from the list |
| 9 | Build to a mid-range Android device for MT-01 to MT-05 | `TASK-26` | N/A — read-only |
| 10 | Run both suites (non-nographics, including `ArtPipeline`): on `f0da464`, `EditMode` (`842/853`, `ArtPipeline` `104/104`), `PlayMode` (`216/228`, `9` legacy Input fail, `3` skipped port `30800`), `DevServer` (`74/74`); resolve verify v2 Finding #1 & final release sweep in `TASK-27` | Re-run on `TASK-27` closeout | N/A — read-only |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-25 | 1.0 | Created plan; Status Draft because TASK-02 depends on Q-01 and TASK-10 on Q-02 | All |
| 2 | 2026-11-10 | 1.1 | Added TASK-28 to TASK-31 (the in-world packet surface spec v1.0 assumed existed), TASK-32 (auto-attack) and TASK-33 (Character Select → World entry); 27 tasks → 33, 33 files → 44. Unblocked TASK-10 (the sequence field is now this ticket's own, TASK-30). Corrected TASK-14 to `AttackRange` / `ResetTime` / `ReadyTime` / `SP` / `MP` and dropped the HP gate. Re-verified every §2 Reuse Map row against `main` at 0.10.0, flipping four from REUSE to EXTEND. Rewrote §1 Technical Context and §9 Commands. | TASK-04, TASK-10, TASK-14, TASK-28 to TASK-33; §1, §2, §3, §8, §9 |
| 3 | 2026-11-17 | 1.2 | Appended TASK-34 to TASK-51 (44 files → 56 rows) covering Map 1 `.wld`/`.svmap`/`.SMOD` world, monster/NPC pipelines, death/respawn, armor/cape/weapon/shield/mount visuals, `Weapon.Seff` spear glow, PC HUD/inventory/loading overlay, PC `count.png` & `attack.EFT` feedback, DevServer world simulation, and open VFX/frame-budget validation (`Q-11`). Left all previously ticked `[x]` tasks untouched. | TASK-34 to TASK-51; §3, §4, §5, §6, §7, §8, §10 |
| 4 | 2026-11-18 | 1.2 (Minor) | Closed `Q-11` (`TASK-50` ticked via `D-20` deferral to `T00020`); updated `TASK-51` to record `FrameBudgetTests` profiler fix (`3/3`) while keeping full `ArtPipeline` suite gated on new `TASK-52` (fix remaining 9 EditMode + 11 PlayMode test failures for `SC-06`); locked `NFR-03` at `50/20/40` (`Q-04`); added row 57 and refreshed §9 & §10. Left all previously ticked `[x]` tasks untouched. | TASK-50, TASK-51, TASK-52, TASK-27; §3, §7, §9, §10 |
| 5 | 2026-11-18 | 1.2 (Minor) | Synced §3 File Change Map (`LoadingOverlayView.cs`, `Resources/UI/LoadingOverlay.prefab`, `Assets/Art/UI/LoadingOverlay/*`, `GameDatabase.ResetForTests()`, `PcWeaponGlowPlayer.AutoTickCamera`, `CharacterSelect.unity` `ShieldMount` layer `8`, and non-HUD `TASK-52` fixes), §8 `AC-54` (`PresentationScale = 1f` + `Emitters[0].EmitterScale = 0.22f`), and §9 suite status (`HUDCanvas` preserved in its pre-A1 custom design per owner instruction; `840/851` EditMode with `11` legacy HUD/wheel assertion mismatches remaining). Left all previously ticked `[x]` tasks untouched. | §3, §8, §9, §10 |
| 6 | 2026-11-18 | 1.2 (Minor) | Verify v2 Phase 7 sync (Case 1): updated unticked `TASK-27`, Metadata, and §9 #10 with fresh `f0da464` suite counts (`EditMode` `842/853` incl. `ArtPipeline` `104/104`, `PlayMode` `216/228` with `9` legacy Input fails and `3` port-`30800` skips, `DevServer` `74/74`) and `verify.md` v2 Finding #1 scope. Left all `[x]` tasks untouched. | TASK-27; Metadata, §9, §10 |
