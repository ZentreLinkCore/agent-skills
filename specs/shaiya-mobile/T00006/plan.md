# Implementation Plan — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00006 |
| Feature Name | Combat, World Scene & Entity Synchronization |
| Specification | `.agents/specs/shaiya-mobile/T00006/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-10-25 |
| Plan Status | Draft |

> **Plan Status is Draft, not Ready.** TASK-02 (starter map terrain) is BLOCKED on Q-01, which no ticket currently owns, and TASK-10 depends on Q-02. Every other task is executable against a blockout stand-in and `FakeShaiyaServer` (spec D-01). The plan moves to Ready when Q-01 and Q-02 are answered.

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | shaiya-mobile — Unity project root is `shaiya-mobile/` (git remote `ZentreLinkCore/shaiya-mobile`) |
| Backend | N/A for authoring — `ps_game.exe` and the Lua AI scripts are existing server assets this ticket does not modify |
| Frontend | Unity 6 LTS, C#, URP; combat under `Assets/Scripts/Combat/`, entities under `Assets/Scripts/Entities/`, camera under `Assets/Scripts/Input/` |
| HTTP client | N/A — packets arrive through T00005's `GameClient`; this layer never touches a socket |
| State | `WorldState` and `PlayerState` (T00005) are the authoritative source; `EntityRegistry` maps ids to live instances |
| Database conventions | Read-only SQLite via `GameDatabase` (T00001): `GetMob(short)`, `GetSkill(short, byte)` |
| Design system | `Assets/Prefabs/Combat/` and `Assets/Prefabs/Entities/` — world-space, distinct from T00003's screen-space cards |
| Reference implementation | `Assets/Scripts/Network/State/WorldState.cs` (T00005) for the state source; `Assets/Scripts/Input/VirtualJoystick.cs` (T00002) for the input pattern |
| Checks | Unity Editor console: 0 errors, 0 warnings from project scripts |
| Tests | Unity Test Framework — `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` and `-testPlatform PlayMode`; `FakeShaiyaServer` (T00005 TASK-02) scripts entity and combat packets |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `WorldState` entity feed | T00005 `plan.md` TASK-16 | `Assets/Scripts/Network/State/WorldState.cs` | REUSE — the only entity source; this layer never parses packets |
| `MobileInputManager.MoveInput` | T00002 `spec.md` FR-05 | `Assets/Scripts/Input/MobileInputManager.cs` | REUSE — locomotion input |
| `CombatActionWheel` action events | T00002 `spec.md` FR-04 | `Assets/Scripts/Input/CombatActionWheel.cs` | REUSE — cast triggers |
| `GameDatabase.GetMob` / `GetSkill` | T00001 `spec.md:47` | `Assets/Scripts/Data/GameDatabase.cs` | REUSE — mob and skill definitions |
| Character prefabs | T00004 `plan.md` TASK-16 | `Assets/Art/Generated/Prefabs/*.prefab` | REUSE — player and mob meshes via Addressables |
| `ObjectPool<T>` | T00002 `spec.md` §4 Not Included; `mobile-game.md:56-58` requires pooling | Not built by T00002 | CREATE — `Core` has no pool yet; built here in TASK-03 |
| `FakeShaiyaServer` | T00005 `plan.md` TASK-02 | `Assets/Tests/Shared/FakeShaiyaServer.cs` | REUSE — extended here with entity and combat scripts |
| Server mob behaviour contract | `Server Files/PSM_Client/Bin/Data/Lua/118.lua:21`; 81 graphify Lua nodes | `Init`, `OnAttackable`, `OnAttacked`, `OnDeath`, `OnMoveEnd`, `OnNormalReset`, `OnReturnHome`, `WhileCombat` | REUSE (read-only) — defines `MobEntity`'s visual states (FR-05) |
| Mob id → AI assignment | `Server Files/PSM_Client/Bin/Data/Mob_AI.ini:1-15` | Flat map; ids 0–9 are `ai/empty` | REUSE (read-only) — which mobs have behaviour worth animating |
| Player spawn position | `Server Files/PSM_Client/Bin/Data/Map.ini:30` | Human start `(1, 577.98, 78.56, 1762.12)` | REUSE (read-only) — the starter map's spawn point |
| Combat value bounds | `Server Files/PSM_Client/Bin/Data/ServerConfig.ini:2-3` | `LevelCap=80`, `EnchantCap=20` | REUSE (read-only) — nameplate and bar bounds |
| `.svmap` terrain | `find Server Files/PSM_Client/Bin/Data/Map -name '*.svmap'` → 82 files; no parser anywhere | 82 binary files, format undocumented | CREATE blockout stand-in — real conversion is unowned (Q-01, D-01) |
| Damage formula | `Server Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H:4-20` | Verb constants only, no arithmetic | REUSE server results — never recompute (D-02) |

---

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

---

## 4. Phase 1 — Preparation

- **Goal:** Assemblies, the world scene shell, a generic pool and a scripted entity feed exist.
- **Exit check:** The `World` scene loads with a walkable surface and the fake server replays an entity sequence.

- [ ] **TASK-01 — Create the Combat and Entities assembly definitions**
  - **Files:** `Assets/Scripts/Entities/Entities.asmdef` (Create), `Assets/Scripts/Combat/Combat.asmdef` (Create)
  - **Change:** `Entities.asmdef` references `Core`, `Network` and `Data`. `Combat.asmdef` references `Core`, `Network`, `Data`, `Input` and `Entities`. Do not modify `Core.asmdef`, `Input.asmdef`, `UI.asmdef` or `Network.asmdef`.
  - **Test:** None — an assembly definition has no behavior; proven by the phase exit check.
  - **Covers:** NFR-04
  - **Depends on:** None (requires T00002 and T00005 to have landed)
  - **Done when:** Both assemblies compile and resolve `WorldState`, `GameDatabase` and `MobileInputManager`.

- [ ] **TASK-02 — Create the World scene with the starter map** — **BLOCKED (Q-01)**
  - **Files:** `Assets/Scenes/World.unity` (Create)
  - **Change:** Create the `World` scene for map 1 with the player spawn at the Human start position `(577.98, 78.56, 1762.12)` from `Map.ini:30`. Terrain comes from Q-01's answer; until then use a blockout stand-in — a flat collider plane with a few walls — sized to let locomotion, camera collision and spawn tests run. Blocked for *real* terrain only; the stand-in unblocks every other task (D-01).
  - **Test:** None — a scene has no behavior of its own; exercised by every PlayMode test from TASK-21 on.
  - **Covers:** FR-01
  - **Depends on:** TASK-01, **Q-01** (real terrain only)
  - **Done when:** The scene loads, the player spawns at the Map.ini position, and a character can stand on the surface.

- [ ] **TASK-03 — Implement a generic ObjectPool**
  - **Files:** `Assets/Scripts/Core/ObjectPool.cs` (Create)
  - **Change:** `ObjectPool<T>` with a warm-up count, a hard cap, `Get()`, `Release(T)` and oldest-reuse at the cap. No allocation on `Get` or `Release` after warm-up. Pre-size internal collections to the cap.
  - **Test:** Covered by `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` (TASK-16), which exercises serve, release, cap and oldest-reuse through its first consumer.
  - **Covers:** NFR-03
  - **Depends on:** TASK-01
  - **Done when:** The pool serves and releases with no allocation after warm-up and reuses the oldest at the cap.

- [ ] **TASK-04 — Extend FakeShaiyaServer with entity and combat scripts**
  - **Files:** `Assets/Tests/Shared/FakeShaiyaServer.cs` (Modify)
  - **Change:** Add scripted sequences for spawn, move, state, damage, death and despawn, plus the adverse cases: a move for an unknown id, a duplicate despawn, a spawn naming a mob id with no prefab, out-of-order position sequences, and a drop-and-reconnect with 12 entities. Do not change the login or framing scripts T00005 relies on.
  - **Test:** Self-proving — every PlayMode test in Phase 4 fails if a script misbehaves; a smoke test asserts one spawn-to-despawn sequence replays.
  - **Covers:** NFR-04
  - **Depends on:** TASK-01
  - **Done when:** The smoke test replays a full spawn → move → damage → death → despawn sequence.

---

## 5. Phase 2 — Backend

- **Goal:** Entity, locomotion, targeting and casting logic, each unit-tested without a scene.
- **Exit check:** Every EditMode test under `Combat/` and `Entities/` is green.

- [ ] **TASK-05 — Implement EntityRegistry**
  - **Files:** `Assets/Scripts/Entities/EntityRegistry.cs` (Create), `Assets/Tests/EditMode/Entities/EntityRegistryTests.cs` (Create)
  - **Change:** Server entity id → live instance map, pre-sized to the 50-entity cap so it never grows during combat. `TryGet`, `Add`, `Remove`. A duplicate `Remove` is a no-op. A recycled id leaves no stale reference.
  - **Test:** `Assets/Tests/EditMode/Entities/EntityRegistryTests.cs` — asserts add, look up and remove; a duplicate remove is a no-op; re-using a recycled id resolves to the new instance, not the old one.
  - **Covers:** FR-04, AC-11, AC-12
  - **Depends on:** TASK-01
  - **Done when:** All `EntityRegistryTests` pass.

- [ ] **TASK-06 — Implement MobEntity**
  - **Files:** `Assets/Scripts/Entities/MobEntity.cs` (Create)
  - **Change:** Pooled monster instance. `SetState(MobVisualState)` maps the server's state to a visual state — Idle, Engaging, Attacked, Combat, ReturningHome, Resetting, Dying — mirroring the Lua callback set. The state changes **only** when a server state packet sets it; nothing is inferred locally (D-04). `Bind(mobId)` resolves `GameDatabase.GetMob(short)` for the nameplate and health maximum, and falls back to a placeholder capsule with a once-logged warning when the mob id or prefab is missing. Position interpolates between updates. No allocation in `Update`.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21), which drives every state and the placeholder path from the fake server.
  - **Covers:** FR-04, FR-05, AC-14, AC-16, AC-17
  - **Depends on:** TASK-05, TASK-03
  - **Done when:** The component compiles, renders each state, and falls back to a placeholder for an unknown mob id.

- [ ] **TASK-07 — Implement PlayerEntity**
  - **Files:** `Assets/Scripts/Entities/PlayerEntity.cs` (Create)
  - **Change:** Local and remote player representation hosting the T00004 race prefab, with an `Animator` driven by movement speed. Exposes the transform `PlayerLocomotion` drives and `PositionReconciler` corrects.
  - **Test:** Covered by `Assets/Tests/PlayMode/Combat/ReconciliationTests.cs` (TASK-22).
  - **Covers:** FR-04
  - **Depends on:** TASK-05
  - **Done when:** The component compiles and hosts a race prefab with a running animator.

- [ ] **TASK-08 — Implement WorldHealthBar**
  - **Files:** `Assets/Scripts/Entities/WorldHealthBar.cs` (Create)
  - **Change:** Pooled, camera-facing bar following its entity, showing `current / max` clamped to `0.0`–`1.0`. Releases to the pool in the same frame its entity despawns, leaving no orphan. Shares one world-space `Canvas` across the pool rather than one per bar.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21), which asserts no orphan bar after despawn.
  - **Covers:** FR-08, AC-30
  - **Depends on:** TASK-03, TASK-06
  - **Done when:** A bar follows its entity, faces the camera, and releases on despawn.

- [ ] **TASK-09 — Implement EntitySyncService**
  - **Files:** `Assets/Scripts/Entities/EntitySyncService.cs` (Create)
  - **Change:** Apply spawn, move, state and despawn from `WorldState` through `EntityRegistry` and the pool. A move or state packet for an unknown id is ignored and the id logged **once per distinct value**. A duplicate despawn is ignored. `ClearAll()` empties the registry and returns every instance to the pool — called on reconnect before re-application (AC-32). No allocation in the per-frame apply loop.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21).
  - **Covers:** FR-04, AC-12, AC-13, AC-15, AC-32
  - **Depends on:** TASK-06, TASK-08
  - **Done when:** The service applies a full packet sequence and survives every adverse case from TASK-04.

- [ ] **TASK-10 — Implement PositionReconciler** — **BLOCKED (Q-02) for the sequence field**
  - **Files:** `Assets/Scripts/Combat/PositionReconciler.cs` (Create), `Assets/Tests/EditMode/Combat/PositionReconcilerTests.cs` (Create)
  - **Change:** `static ReconcileResult Resolve(Vector3 predicted, Vector3 authoritative, int sequence, int lastSequence, float snapThreshold)` as a pure method: discard a sequence at or below `lastSequence`; interpolate over 0.2 s at or below 2.0 m; snap above it. Blocked only on whether the server supplies a sequence number (Q-02 / A-03); the policy and its tests are written now.
  - **Test:** `Assets/Tests/EditMode/Combat/PositionReconcilerTests.cs` — asserts 1.5 m interpolates, 5.0 m snaps, sequences 10/12/11 discard 11, and a duplicate sequence is discarded.
  - **Covers:** FR-02, AC-04, AC-05, AC-06
  - **Depends on:** TASK-01, **Q-02** (sequence field only)
  - **Done when:** All `PositionReconcilerTests` pass.

- [ ] **TASK-11 — Implement PlayerLocomotion**
  - **Files:** `Assets/Scripts/Combat/PlayerLocomotion.cs` (Create)
  - **Change:** Read `MobileInputManager.MoveInput` and move the player on the same frame, camera-relative. Send movement intent at a fixed 10 Hz using a cached timer, not a per-frame allocation. Ignore input unless the connection state is `InWorld`. Apply `PositionReconciler`'s result each time a position packet arrives.
  - **Test:** Covered by `Assets/Tests/PlayMode/Combat/ReconciliationTests.cs` (TASK-22).
  - **Covers:** FR-01, AC-01, AC-02, AC-03
  - **Depends on:** TASK-10, TASK-07
  - **Done when:** The character moves on the input frame and emits exactly 10 intents per second.

- [ ] **TASK-12 — Implement OrbitCamera**
  - **Files:** `Assets/Scripts/Input/OrbitCamera.cs` (Create), `Assets/Tests/EditMode/Input/OrbitCameraTests.cs` (Create)
  - **Change:** Follow the player at a distance clamped to 3–12 m. `static (float yaw, float pitch, float distance) ComputeOrbit(...)` as a pure method with pitch clamped to −10°–70°. One-finger swipe orbits, two-finger pinch zooms. Check `EventSystem.current.IsPointerOverGameObject()` **before** consuming a gesture (AC-09). Raycast against terrain so the camera stops at a surface instead of passing through (AC-10).
  - **Test:** `Assets/Tests/EditMode/Input/OrbitCameraTests.cs` — asserts pitch clamps at −10° and 70°, and distance clamps at 3 m and 12 m.
  - **Covers:** FR-03, AC-07, AC-08
  - **Depends on:** TASK-01
  - **Done when:** All `OrbitCameraTests` pass and the camera follows without entering terrain.

- [ ] **TASK-13 — Implement TargetLockController**
  - **Files:** `Assets/Scripts/Combat/TargetLockController.cs` (Create), `Assets/Tests/EditMode/Combat/TargetLockControllerTests.cs` (Create)
  - **Change:** Select the nearest valid entity within 30 m, preferring the camera's forward arc. Tapping again switches to the next candidate. Release on death, despawn or beyond 40 m. Refuse a lock on an id absent from `EntityRegistry`. Selection is local over `WorldState`; no packet is sent.
  - **Test:** `Assets/Tests/EditMode/Combat/TargetLockControllerTests.cs` — asserts the nearest of three at 10/25/35 m is chosen; a second tap switches; release fires on death, despawn and 40 m; an unknown id is refused.
  - **Covers:** FR-06, AC-18, AC-19, AC-20, AC-21
  - **Depends on:** TASK-05
  - **Done when:** All `TargetLockControllerTests` pass.

- [ ] **TASK-14 — Implement SkillCaster**
  - **Files:** `Assets/Scripts/Combat/SkillCaster.cs` (Create), `Assets/Tests/EditMode/Combat/SkillCasterTests.cs` (Create)
  - **Change:** `static CastRefusal? Validate(SkillDef skill, float distance, float cooldownRemaining, int hp, int sp, int mp)` as a pure method returning the exact refusal: "Out of range", the remaining cooldown, or "Not enough SP"/"MP"/"HP". A refused cast sends **no** packet. An allowed cast shows a cast bar over `SkillDef.CastTime` and sends once. A server rejection or a target death mid-cast cancels the visual. Cooldowns live in a `Dictionary<short, float>` pre-sized at startup. Never compute damage (D-02).
  - **Test:** `Assets/Tests/EditMode/Combat/SkillCasterTests.cs` — asserts range 5 with a target at 12 m refuses; a 3000 ms cooldown cast 1 s ago refuses with the remaining time; `UseSP` 50 at 20 SP refuses; a valid cast returns no refusal.
  - **Covers:** FR-07, AC-22, AC-23, AC-24, AC-25
  - **Depends on:** TASK-13
  - **Done when:** All `SkillCasterTests` pass and no refused case sends a packet.

- [ ] **TASK-15 — Implement DamageFloater**
  - **Files:** `Assets/Scripts/Combat/DamageFloater.cs` (Create)
  - **Change:** Pooled floater rising and fading over 1.0 s, then self-releasing. Distinct styling for Normal, Critical, Miss, Block and Heal. The value comes only from the server's damage packet. Build the label into a cached `StringBuilder`; no string allocation per floater.
  - **Test:** Covered by `Assets/Tests/PlayMode/Combat/CombatFlowTests.cs` (TASK-23) and the allocation assertion in TASK-25.
  - **Covers:** FR-08, AC-27
  - **Depends on:** TASK-03
  - **Done when:** A floater rises, fades and releases in 1.0 s with no per-floater string allocation.

- [ ] **TASK-16 — Implement DamageFloaterPool**
  - **Files:** `Assets/Scripts/Combat/DamageFloaterPool.cs` (Create), `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` (Create)
  - **Change:** `ObjectPool<DamageFloater>` capped at 40, warmed up at scene load. At the cap the oldest floater is reused rather than allocating or dropping silently. A damage packet for an already-despawned target is skipped.
  - **Test:** `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` — asserts serve and release, no `Instantiate` after warm-up, the 41st request reuses the oldest, and a floater for a despawned target is skipped.
  - **Covers:** FR-08, AC-29, SC-03
  - **Depends on:** TASK-15, TASK-03
  - **Done when:** All `DamageFloaterPoolTests` pass.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Prefabs and the world scene assemble a playable slice.
- **Exit check:** A player can walk, orbit, lock, cast and see damage in Play Mode against the fake server.

- [ ] **TASK-17 — Build the MobEntity prefab**
  - **Files:** `Assets/Prefabs/Entities/MobEntity.prefab` (Create)
  - **Change:** Pooled shell with a collider, `Animator`, nameplate anchor and a mesh socket that hosts a T00004 prefab or the placeholder capsule, with `MobEntity` attached.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21).
  - **Covers:** FR-04
  - **Depends on:** TASK-06
  - **Done when:** The prefab instantiates, binds a mob id, and falls back to the capsule for an unknown id.

- [ ] **TASK-18 — Build the WorldHealthBar prefab**
  - **Files:** `Assets/Prefabs/Combat/WorldHealthBar.prefab` (Create)
  - **Change:** World-space bar with fill and nameplate, parented to the pool's shared canvas rather than carrying its own.
  - **Test:** Covered by `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (TASK-21).
  - **Covers:** FR-08
  - **Depends on:** TASK-08
  - **Done when:** The bar follows an entity, faces the camera, and shares the pool canvas.

- [ ] **TASK-19 — Build the DamageFloater prefab**
  - **Files:** `Assets/Prefabs/Combat/DamageFloater.prefab` (Create)
  - **Change:** World-space text with the five damage-kind styles, parented to the pool's shared canvas.
  - **Test:** Covered by `Assets/Tests/PlayMode/Combat/CombatFlowTests.cs` (TASK-23).
  - **Covers:** FR-08
  - **Depends on:** TASK-15
  - **Done when:** Each damage kind renders in its own style and the floater animates correctly.

- [ ] **TASK-20 — Assemble the World scene**
  - **Files:** `Assets/Scenes/World.unity` (Modify)
  - **Change:** Add the player with `PlayerEntity`, `PlayerLocomotion`, `SkillCaster` and `TargetLockController`; the `OrbitCamera`; `EntitySyncService` with the entity, bar and floater pools warmed up; and the T00003 `HUDCanvas` instance. Register the scene in Build Settings. Do not modify the HUD or card prefabs.
  - **Test:** Covered by every PlayMode test from TASK-21 on, all of which load this scene.
  - **Covers:** FR-01, FR-03, FR-04
  - **Depends on:** TASK-17, TASK-18, TASK-19, TASK-11, TASK-12, TASK-14, TASK-09
  - **Done when:** Entering Play Mode against the fake server shows a controllable player, a following camera and spawned monsters.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass.
- **Exit check:** Both suites green; AC walk complete; MT-01 to MT-05 run on device.

- [ ] **TASK-21 — PlayMode entity sync tests**
  - **Files:** `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` (Create)
  - **Change:** Drive the fake server's sequences: spawn entity 42 / mob 11 binds the right prefab and registry entry; a duplicate despawn releases once with no exception; a move for unknown id 99 twice is ignored and logged once; a spawn naming mob 9999 produces a placeholder capsule with no invisible collider; 5 Hz move packets interpolate smoothly at 60 FPS; a state packet sets the combat visual and 10 s of silence does not change it; a despawn leaves no orphan bar; a drop-and-reconnect with 12 entities yields exactly 12, with no duplicate.
  - **Covers:** AC-11 to AC-17, AC-30, AC-32, SC-04
  - **Depends on:** TASK-20
  - **Done when:** All `EntitySyncTests` pass in the PlayMode suite.

- [ ] **TASK-22 — PlayMode locomotion and reconciliation tests**
  - **Files:** `Assets/Tests/PlayMode/Combat/ReconciliationTests.cs` (Create)
  - **Change:** At 150 ms simulated RTT assert movement begins on the input frame; count exactly 10 intent packets over 1 s; assert input while `Reconnecting` moves nothing and sends nothing; assert a 1.5 m difference interpolates over 0.2 s and a 5.0 m difference snaps in-frame.
  - **Covers:** AC-01, AC-02, AC-03, AC-04, AC-05, SC-05
  - **Depends on:** TASK-20
  - **Done when:** All `ReconciliationTests` pass in the PlayMode suite.

- [ ] **TASK-23 — PlayMode combat flow tests**
  - **Files:** `Assets/Tests/PlayMode/Combat/CombatFlowTests.cs` (Create)
  - **Change:** Lock a target and cast; assert a server damage packet of 250 `Critical` produces a critical-styled floater reading `250` that fades in 1.0 s and drops the bar to `hpAfter`; assert a server rejection cancels the cast visual and applies the server's outcome; assert a target dying mid-cast cancels the cast and releases the lock.
  - **Covers:** AC-26, AC-27
  - **Depends on:** TASK-20
  - **Done when:** All `CombatFlowTests` pass in the PlayMode suite.

- [ ] **TASK-24 — PlayMode camera gesture tests**
  - **Files:** `Assets/Tests/PlayMode/Combat/CameraGestureTests.cs` (Create)
  - **Change:** Assert a swipe beginning over an open card does not move the camera; assert orbiting into a wall stops the camera at the surface rather than passing through.
  - **Covers:** AC-09, AC-10
  - **Depends on:** TASK-20
  - **Done when:** All `CameraGestureTests` pass in the PlayMode suite.

- [ ] **TASK-25 — PlayMode frame budget test**
  - **Files:** `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` (Create)
  - **Change:** Populate the scene with 30 entities, 10 health bars and 20 active floaters; run 300 frames under `Unity.Profiling.Recorder`; assert the frame rate stays ≥ 55 FPS, GC allocation is 0 B, and zero `Instantiate` or `Destroy` calls occur after pool warm-up over a 60 s combat session.
  - **Covers:** AC-28, AC-31, SC-01, SC-02, SC-03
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
| AC-23 | Automated | EditMode — `SkillCasterTests` (cooldown) | TASK-14 |
| AC-24 | Automated | EditMode — `SkillCasterTests` (insufficient SP) | TASK-14 |
| AC-25 | Automated | EditMode — `SkillCasterTests` (valid cast) | TASK-14 |
| AC-26 | Automated | PlayMode — `CombatFlowTests` (server rejection, death mid-cast) | TASK-23 |
| AC-27 | Automated | PlayMode — `CombatFlowTests` (250 Critical floater) | TASK-23 |
| AC-28 | Automated | PlayMode — `FrameBudgetTests` (0 Instantiate over 60 s) | TASK-25 |
| AC-29 | Automated | EditMode — `DamageFloaterPoolTests` (41st reuses oldest) | TASK-16 |
| AC-30 | Automated | PlayMode — `EntitySyncTests` (no orphan bar) | TASK-21 |
| AC-31 | Automated | PlayMode — `FrameBudgetTests` (30/10/20 at ≥ 55 FPS, 0 B) | TASK-25 |
| AC-32 | Automated | PlayMode — `EntitySyncTests` (reconnect, 12 entities) | TASK-21 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `git checkout -b T00006` in `shaiya-mobile/` | Before the first edit, per the Mandatory Branch Gate | `git checkout <base> && git branch -D T00006` |
| 2 | Answer Q-01: decide who converts `.svmap` terrain, or approve the blockout stand-in for this slice | Before TASK-02 | N/A — a decision, not a command |
| 3 | Answer Q-02 and Q-08: confirm whether the server sends an explicit entity state and a position sequence number, and whether `SkillDef.CastTime`/`CoolTime` are milliseconds | Before TASK-10 | N/A — information, not a command |
| 4 | Build the T00004 Addressables `CharacterArt` group so character prefabs resolve at runtime | Before TASK-20 | Rebuild or clear the Addressables build folder |
| 5 | Build to a mid-range Android device for MT-01 to MT-05 | TASK-26 | N/A — read-only |
| 6 | Run both suites: `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` then `-testPlatform PlayMode` | TASK-27 | N/A — read-only |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-25 | 1.0 | Created plan; Status Draft because TASK-02 depends on Q-01 and TASK-10 on Q-02 | All |
