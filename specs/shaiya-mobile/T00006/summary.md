# Ticket Summary — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Feature | Combat, World Scene & Entity Synchronization |
| Branch | `T00006` (base `origin/main` `2301c6c`, `HEAD` `00a168c` + `CHANGELOG.md` closeout) |
| Spec | `spec.md` v1.2 — Done |
| Plan | `plan.md` rev 6 — Done (`52/52` tasks) |
| Summary Run | v1 — 2026-11-18 — initial |
| Sources | `spec v1.2`, `plan rev 6`, `task.md`, `context.md`, `verify v2.1`, `code-review v1.1`, `refactor v1`, `combat-feedback.md` |

---

## 1. Feature Purpose

Delivers the playable in-world vertical slice on Map 1 (Human/Elf starter zone) consuming T00001 game data, T00002 touch controls, T00003 HUD/card patterns, T00004 character art, and T00005 login/roster networking (`spec §1`, `§3`). Combines real Map 1 `.wld`/`.svmap`/`.SMOD` terrain, 759 monsters, 204 NPC models, server-authoritative locomotion/reconciliation, orbit camera, target lock & screen-space tap picking, gated skill casts/auto-attack, death/respawn, modular gear/mounts/spear glow, reskinned PC HUD/inventory modal, pooled combat feedback (`count.png`, `attack.EFT`, `DA_target_transformation.EFT`), and a local `tools/DevServer/` Map 1 simulation (`spec §1`, `§4`, `§6 FR-01–FR-17`). While `ps_game.exe` owns all spawning, damage, kills, and respawn outcomes, the mobile client handles responsive prediction and zero-allocation presentation (`spec §2`, `§13`, `D-02`).

## 2. Status

- Verify: `✅ PASS (2 AC pending manual check at v2.1; owner confirmed TASK-49 AC-58 & TASK-26 device MT-01–MT-05 complete on 2026-11-18)` (`verify.md`, `task.md`)
- Code review: `APPROVED WITH COMMENTS (after fix pass v1.1)` — `0` CRITICAL, `0` HIGH open (`Finding #1–#2` fixed; MEDIUM `Finding #3–#4` addressed by `refactor v1`) (`code-review.md`)
- Refactor: `✅ BEHAVIOR PRESERVED` (`refactor.md`)
- **Done** — `52/52` plan tasks ticked; full `EditMode` **855/855** (incl. `ArtPipeline`), full `PlayMode` **232/232** (`0` failed, `0` skipped with port `30800` free), and `DevServer` **74/74** (`plan.md`, `task.md`)

## 3. Files Changed

Branch diff (`git diff origin/main` at `00a168c`: `813` files changed — `437` Added, `278` Deleted, `78` Modified, `20` Renamed) reconciled with `plan §3` (`57` rows):

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `Assets/Scripts/Core/ObjectPool.cs`, `Assets/Scripts/Data/GameDatabase.cs` | A / M | Core / Data | Allocation-free pooling (`TASK-03`), native SQLite fallback & `ResetForTests` (`TASK-52`) | planned + changed |
| `Assets/Resources/Network/opcodes.json`, `Assets/Scripts/Network/{GameClient,OpcodeTable,PacketSerializer}.cs`, `Assets/Scripts/Network/State/{PlayerState,ServerPlayerStateProvider,WorldState}.cs` | M | Network | Provisional in-world opcodes `1283`–`1291` (`FR-09`, `FR-13`, `TASK-28`–`31`, `TASK-34`) | planned + changed |
| `Assets/Scripts/Formats/Shaiya{3dc,3do,Ani,Eft,Seff,Smod,Svmap,Wld,Texture}*.cs` | A / M | Formats | Binary parsers for terrain, spawns, props, `.EFT`, and `Weapon.Seff` (`TASK-35`–`36`) | planned + changed |
| `Assets/Scripts/Entities/{Entities.asmdef,ArmorPartEquipment,ArmorSetLookup,CapeEquipment,EntityMeshLoader,EntityRegistry,EntitySyncService,Map1NpcLabels,MobEntity,MountEquipment,PlayerEntity,WorldHealthBar}.cs` | A / M | Entities | Pooled entities, nameplates, armor/cape/mount visual rigs (`TASK-01`, `05`–`09`, `42`–`44`) | planned + changed |
| `Assets/Scripts/Combat/{Combat.asmdef,WorldBootstrap,PlayerLocomotion,PositionReconciler,TargetLockController,TapTargetPicker,SkillCaster,DeathController,DamageFloater,DamageFloaterPool,MountRideController,PcCombatEffectCatalog,PcCombatEffectPlayer,ShaiyaPcHudStyler,ShaiyaPcInventoryModal,ShaiyaDayNightCycle,ShaiyaGrassRenderer,ShaiyaSkyAndEffects,ShaiyaWaterAnimator}.cs` | A / M | Combat | World loop, combat/death/VFX pools, Map 1 environment, PC HUD/inventory (`TASK-01`, `10`–`16`, `32`, `38`–`40`, `44`–`49`) | planned + changed |
| `Assets/Scripts/Combat/{DeathPromptView,OfflineWorldSimulation,WorldMountPresenter}.cs` | A | Combat | Extracted subsystems from `WorldBootstrap` (`refactor v1`, `code-review #4`) | changed, not planned |
| `Assets/Scripts/Input/{OrbitCamera,WorldTapInput,CombatActionWheel,MobileInputManager,VirtualJoystick,UtilityAction}.cs` | A / M | Input | Orbit camera, screen tap picker, 1–9/5-page wheel (`TASK-12`, `39`, `48`) | planned + changed |
| `Assets/Scripts/UI/Hud/{SideUtilityBar,StatusHud}.cs`, `Assets/Scripts/UI/Screens/{NetworkSessionManager,CharacterSelectScreen,CharacterDaisPreview,WeaponArming,ShaiyaLoadingOverlay,LoadingOverlayView,PcWeaponGlowCatalog,PcWeaponGlowPlayer}.cs` | A / M | UI | World entry, dais armor/glow parity, 6-button utility bar (`TASK-33`, `43`, `47`–`48`) | planned + changed |
| `Assets/Editor/{AssetPipeline/*,World/{PcCombatEffectsBuilder,PcInventoryModalBuilder,PcWeaponGlowBuilder,TerrainBuilder,WorldPropBuilder,WorldSceneBuilder}.cs,CardUIPrefabBuilder.cs,HudStyleBuilder.cs,ScaffoldBuilder.cs,ShaiyaPcHudPreview.cs}` | A / M | Editor | Map 1 terrain/props/art builders, `ShaiyaPcInventoryModal` prefab builder (`TASK-40`–`48`, `refactor v1`) | planned + changed |
| `Assets/Scenes/{World,CharacterSelect,Bootstrap}.unity`, `Assets/Prefabs/**`, `Assets/Resources/{PcCombatEffects,PcWeaponGlow}.asset`, `Assets/Resources/UI/{LoadingOverlay,DeathRespawnPopup,ShaiyaPcInventoryModal}.prefab`, `Assets/Art/{UI/LoadingOverlay,UI/Inventory,Generated}/**` | A / M / D | Scenes & Assets | World scene assembly (`200/200` caps, `m_DeathPrompt`), prefabs (`TASK-02`, `17`–`20`, `code-review #1`, `refactor v1`) | planned + changed / extra fix/refactor prefabs |
| `Assets/Tests/{EditMode,PlayMode,Shared}/**`, `tools/DevServer/{world.py,dev_server.py,test_world.py,test_dev_server.py,enchant_fighter_spear.sql}`, `tools/extract_item_icons.py`, `CHANGELOG.md`, `ProjectSettings/ProjectSettings.asset`, `.mcp.json` | A / M | Tests & Tooling | Unit/integration/art tests, local DevServer simulation, `0.10.0` changelog (`TASK-04`, `21`–`25`, `27`, `37`, `52`, `code-review #1–#4`) | planned + changed / extra config/tests |

*(Note: 20 renames/278 deletions come from moving `PcWeaponGlow*` into `UI.Screens`, migrating generated asset paths, and cleaning obsolete test assets; `plan §3` has 0 unimplemented rows.)*

## 4. Architecture Decisions

- One starter map (Map 1) vertical slice instead of 82 maps (`spec §15 D-01`).
- Server-authoritative combat, damage, spawning, and respawn; client never computes damage (`spec §15 D-02`, `D-19`).
- Client-predicted locomotion reconciled by server sequences (`≤ 2.0 m` interpolate over `0.2 s`, `> 2.0 m` snap) (`spec §15 D-03`).
- Explicit server `EntityState` only; never infer mob state client-side (`spec §15 D-04`).
- `ObjectPool<T>` caps on entities, health bars (`World.unity` `200/200` to cover DevServer `MAX_VISIBLE = 120`, standalone defaults `50/20`), and `40` floaters (`spec §15 D-05`, `Q-04`).
- Local pre-cast validation through one shared `SkillCaster` path for manual and auto-attack casts (`spec §15 D-06`, `D-10`).
- `OrbitCamera` in `Assets/Scripts/Input/` (`spec §15 D-07`); additive provisional opcodes (`1283`–`1291`) inside `Network/` extending `WorldState.WorldEntity` in place (`spec §15 D-08`, `D-09`); `NetworkSessionManager.LoadScene` handles World entry (`spec §15 D-11`).
- Map 1 `.wld` `u16` elevation (`value/50 - 200`), negative `MobId = -(model + 1)` for non-attackable NPCs, screen-space spine `TapTargetPicker`, shared `WeaponArming`/`PcWeaponGlowPlayer` in `UI.Screens`, backward-compatible 52–57B `CharacterListEntry`, `fitScale` HUD reskin keeping `HUDCanvas` GUIDs intact (`spec §15 D-12–D-18`).
- `T00006` PC VFX locked to `count.png`, `attack.EFT`, `DA_target_transformation.EFT` (`PresentationScale = 1f`, `Emitters[0].EmitterScale = 0.22f`), and `Weapon.Seff` spear `+5`–`+10` (cap `36`); non-spear types/trails/native EFT parity deferred to `T00020` (`spec §15 D-20`).
- Owner-locked `HUDCanvas.prefab` & controls preserved (`verify v2 #1`); `DeathRespawnPopup` wired in `World.unity` + `Resources/UI/` (`code-review v1 #1`); `ShaiyaPcHudStyler` caches loaded textures/sprites and frees `_portraitRt` on `Reset()` (`code-review v1 #2`); `ShaiyaPcInventoryModal` prefab-first + `WorldBootstrap` subsystems split (`refactor v1`).

## 5. Important Constraints

- **Review rules (`spec §14`):** `ResourceUpdate` `0/0` ignored before initial sync; local `DamageResult` and `HP <= 0` feed `DeathController`; `SkillCastReject` (`1291`) cancels cast bar; `LocalPlayerMoved` feeds `PositionReconciler`; `AwardMobKillExpAndBless` stays gated to `IsOfflineEditor()`; `ShaiyaPcHudStyler.Reset()` frees `_portraitRt` on `WorldBootstrap.OnDestroy()`; `DeathRespawnPopup` uses authored scene/`Resources` prefab rather than Editor-only assets.
- **Do not change (`spec §14`):** `Server Files/PSM_Client/Bin/**`, `Data/{Lua,AI,Map}/*.ini`, `Shaiya Core Client/` (read-only), `Database/*.bak`, `graphify-out/` (via `graphify update .` only), **owner-locked `HUDCanvas.prefab`** (`162/264`, `(-40, 64)`, `1/5`, `6`-button `SideUtilityBar`, `Joystick (123, 166) 210x210`, guarded by `WorldSceneTests`), and **`World.unity` `[WorldBootstrap]` `m_EntityCap >= 200` / `m_HealthBarCap >= 200`**.
- **Security & Performance (`spec §13`, `mobile-game.md §2`):** Clear `WorldState` on reconnect (`AC-32`), never allocate GC heap per frame (`0 B` in `FrameBudgetTests`), check `IsPointerOverGameObject()` before camera gestures (`AC-09`), resolve attack range on load/equip rather than per frame (`refactor v1`).

## 6. Open Items

None — all verification checks, review CRITICAL/HIGH findings, and plan tasks (`52/52`) are closed. *(Non-blocking live server capture questions `Q-02`, `Q-03`, `Q-05`, `Q-08` remain documented for `ps_game.exe` wire confirmation; note in `task.md §4` that branch `T00007` also bumps `0.9.0 → 0.10.0`, so whichever merges second to `main` must recompute SemVer.)*

**Optional, not scheduled:** `code-review: 1 LOW (#5 — interleaved fields/stale (0 to 2) docstrings/dead variable)` (`code-review.md`), `verify Improvement #1` (completed by `refactor v1`).

## 7. Future Improvements

- Remaining 81 maps (`.wld`/`.svmap`/`.SMOD` conversion beyond Map 1) — (`spec §4`, `§15 D-01`).
- Named boss creature AI presentation (`Alcarian`, `Belizabeth`, `CrypticOne`) — (`spec §4`, `§15 Q-06`).
- **`T00020`:** Non-spear `Weapon.Seff` types, weapon trails, skill/buff/monster/environment `.EFT` parity, and native EFT transform parity — (`spec §4`, `§15 D-20`, `ROADMAP.md`).
- **`T00009`–`T00014`:** Server inventory/equipment packets (`T00009`), NPC dialogue/quests/shops (`T00010`), social/chat/party/trade (`T00011`), audio (`T00012`), PvP/Bless (`T00013`), mobile optimization/CDN patcher (`T00014`) — (`spec §4`, `ROADMAP.md`).
- Live `ps_game.exe` packet capture to confirm provisional opcodes (`1283`–`1291`), sequence field, movement rate, `DamageKind` values, and `ReadyTime`/`ResetTime` units — (`spec §15 Q-02`, `Q-03`, `Q-05`, `Q-08`).
- Clean up `WorldBootstrap`/`MobileInputManager` field grouping, stale `(0 to 2)` doc comments in `CombatActionWheel`, and dead initializer in `CombatFlowTests.cs:375` — (`code-review v1 #5`).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | `v1.2` | `Done` | Full `FR-01`–`FR-17`, `AC-01`–`AC-60`, `EC-01`–`EC-07`, §8 packet structs & §14 constraints |
| [plan.md](./plan.md) | `rev 6` | `Done` (`52/52`) | Task breakdown (`TASK-01`–`TASK-52`) & full file change map |
| [task.md](./task.md) | — | `Done` | Activity timeline & historical milestone notes |
| [context.md](./context.md) | `v1.0` | `Initial` | Original pre-spec findings (`Lua`/`AI`/`.ini` contract) |
| [verify.md](./verify.md) | `v2.1` | `✅ PASS` | Requirement-by-requirement verification & spec Case 1 sync |
| [code-review.md](./code-review.md) | `v1.1` | `APPROVED WITH COMMENTS` | Code quality findings (`#1`–`#2` HIGH fixed, `#3`–`#5` details) |
| [refactor.md](./refactor.md) | `v1` | `✅ BEHAVIOR PRESERVED` | `ShaiyaPcInventoryModal` prefab extraction & `WorldBootstrap` subsystem split |
| [combat-feedback.md](./combat-feedback.md) | — | `Reference` | Reverse-engineered `Game.exe` addresses for `count.png`, `.EFT`, and `Weapon.Seff` |

<!-- Run history -->
