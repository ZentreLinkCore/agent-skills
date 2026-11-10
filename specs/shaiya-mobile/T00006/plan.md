# Implementation Plan — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00006 |
| Feature Name | Combat, World Scene & Entity Synchronization |
| Specification | `.agents/specs/shaiya-mobile/T00006/spec.md` |
| Based on Spec Version | 1.1 |
| Plan Revision | 2 |
| Created Date | 2026-10-25 |
| Last Updated | 2026-11-10 |
| Plan Status | In Progress |

> **Plan Status is Draft, not Ready.** TASK-02 (starter map terrain) is BLOCKED on Q-01, which no ticket currently owns. Every other task is executable against a blockout stand-in and `FakeShaiyaServer` (spec D-01). The plan moves to Ready when Q-01 is answered.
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

**Not touched, by spec §14:** `Assets/Scripts/Data/**`, `Assets/Scripts/UI/Cards/**` and `Hud/**`, `Assets/Art/**`, the T00002 input components, and every file under `Server Files/`. Rows 34–40 and 42–43 modify files spec v1.0 had declared off-limits; spec v1.1 §14 narrows that ban to **additive** changes only — no shipped opcode value, struct layout, handler or signature may change.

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

- [ ] **TASK-26 — Device verification**
  - **Files:** None — manual device testing
  - **Change:** Run MT-01 (walk, orbit, pinch for 2 minutes on a mid-range Android device), MT-02 (fight several monsters to death, watching for visual leaks), MT-03 (aeroplane mode for 3 s mid-combat, confirming no duplicated monsters), MT-04 (swipe and pinch over an open card), MT-05 (pull 30+ monsters with the profiler attached).
  - **Covers:** AC-01, AC-07, AC-08, AC-09, AC-10, AC-27, AC-30, AC-31, AC-32
  - **Depends on:** TASK-25
  - **Done when:** All five scenarios pass on a physical device with no stutter, leak or duplication.

- [ ] **TASK-27 — Full suite run and CHANGELOG**
  - **Files:** `CHANGELOG.md` (Modify)
  - **Change:** Run both suites. Add the combat and world entry to `CHANGELOG.md` and bump `bundleVersion` per `conditional/versioning.md`. Record that the slice ships one map and name the follow-up work (remaining maps, bosses, death and respawn, loot).
  - **Covers:** SC-06
  - **Depends on:** TASK-26
  - **Done when:** Both suites report 100% pass and `CHANGELOG.md` carries the entry with its scope note.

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

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `git checkout -b T00006` in `shaiya-mobile/` | Before the first edit, per the Mandatory Branch Gate | `git checkout main && git branch -D T00006` |
| 2 | Decide Q-09: whether this ticket is `T00006` (the spec folder) or `T00008` (`ROADMAP.md:32`), so the branch and PR title match the roadmap | Before step 1 | N/A — a decision, not a command |
| 3 | Answer Q-01: decide who converts `.svmap` terrain, or approve the blockout stand-in for this slice | Before TASK-02 | N/A — a decision, not a command |
| 4 | Answer Q-08: what unit are `SkillDef.ReadyTime` (byte) and `ResetTime` (short) — seconds, tenths, or other? | Before TASK-14 | N/A — information, not a command |
| 5 | Answer Q-02 and Q-05 if a packet capture is available: the real entity-state and damage-kind encodings, and whether positions carry a sequence | Before TASK-28, if available. **Not blocking** — the opcodes ship `provisional` either way (D-08) | N/A — information, not a command |
| 6 | Decide Q-10: whether `tools/DevServer/dev_server.py` should learn the FR-09 packets, so the world can be hand-walked without `ps_game.exe` | Before TASK-26 | N/A — a decision, not a command |
| 7 | Build the T00004 Addressables `CharacterArt` group so character prefabs resolve at runtime | Before TASK-20 | Rebuild or clear the Addressables build folder |
| 8 | Add `Assets/Scenes/World.unity` to the build settings scene list | Part of TASK-33; the Editor change must be saved and committed | Remove it from the list |
| 9 | Build to a mid-range Android device for MT-01 to MT-05 | TASK-26 | N/A — read-only |
| 10 | Run both suites: `tools/run-tests.ps1` (or `-Fast` to skip the `ArtPipeline` category) | TASK-27 | N/A — read-only |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-25 | 1.0 | Created plan; Status Draft because TASK-02 depends on Q-01 and TASK-10 on Q-02 | All |
| 2 | 2026-11-10 | 1.1 | Added TASK-28 to TASK-31 (the in-world packet surface spec v1.0 assumed existed), TASK-32 (auto-attack) and TASK-33 (Character Select → World entry); 27 tasks → 33, 33 files → 44. Unblocked TASK-10 (the sequence field is now this ticket's own, TASK-30). Corrected TASK-14 to `AttackRange` / `ResetTime` / `ReadyTime` / `SP` / `MP` and dropped the HP gate. Re-verified every §2 Reuse Map row against `main` at 0.10.0, flipping four from REUSE to EXTEND. Rewrote §1 Technical Context and §9 Commands. | TASK-04, TASK-10, TASK-14, TASK-28 to TASK-33; §1, §2, §3, §8, §9 |
