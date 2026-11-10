# Feature Specification — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00006 |
| Feature Name | Combat, World Scene & Entity Synchronization |
| Created Date | 2026-10-25 |
| Last Updated | 2026-11-10 |
| Specification Version | 1.1 |
| Status | Draft |

> **v1.1 (2026-11-10) — Major.** Re-specified against `main` at 0.10.0, where T00001–T00005 have all landed (A-01 is now confirmed). Three things v1.0 assumed proved wrong against the shipped code, and the ticket grows to cover them:
>
> - **The in-world wire surface does not exist.** T00005 ships exactly two in-world packets — `EntityUpdatePacket(uint Id, float X, Y, Z)` and `EntityRemovePacket(uint Id)` (`Assets/Scripts/Network/PacketSerializer.cs:230-240`) — and `WorldState` stores only an id and a position (`Assets/Scripts/Network/State/WorldState.cs:6-31`). Spawn metadata, entity state, HP, damage results, movement intent and cast requests are all unwritten. v1.0 listed them as a contract to consume; this ticket now **builds** them (FR-09), and §14's blanket "never touch `Assets/Scripts/Network/**`" is narrowed to allow that additive work.
> - **`SkillDef` has no `CastTime`, `CoolTime`, `Range` or `Use*` field.** The real members are `ReadyTime`, `ResetTime`, `AttackRange`, `SP` and `MP` (`Assets/Scripts/Data/Models/SkillDef.cs:25-29`); there is no HP-cost column at all. §8 Database, FR-07 and AC-22 to AC-25 are corrected, and Q-08 is restated against the fields that exist.
> - **Entity ids are `uint`, not `int`** (`WorldState.cs:8`), and `GameDatabase.GetSkill` takes `(int, byte)`, not `(short, byte)` (`GameDatabase.cs:308`).
>
> Two requirements are added from shipped seams that have no consumer: **auto-attack** (FR-10), which the roadmap assigns to this milestone and which `MobileInputManager.AutoAttackEnabled` already exposes, and the **Character Select → World entry** (FR-11), which `CharacterSelectScreen.EnteredWorld` (`CharacterSelectScreen.cs:922`) raises into nothing today.

---

## 1. Overview

- **What is being built:** A playable vertical slice on one starter map: joystick-driven locomotion with server reconciliation, a third-person orbit camera, server-synchronised monster entities, target lock-on, skill casts, and pooled floating damage numbers and world-space health bars.
- **Problem it solves:** Every earlier milestone produces a part — data, input, UI, art, packets — but nothing yet puts a player in the world and lets them fight.
- **Why this feature exists:** It is the milestone that turns five infrastructure tickets into a game, and it proves the whole chain end to end on real hardware.

> **Scope boundary (D-01).** This ticket ships **one starter map**, not all 82. The server defines `MapCount = 82`, but no ticket owns `.svmap` terrain conversion and the format is undocumented (Q-01). The slice uses map 1 — the Human and Elf start zone — with terrain supplied per Q-01's answer or a blockout stand-in. Remaining maps are a follow-up ticket.

---

## 2. Objective

### Main Goals

1. Move a player character from joystick input while the server stays authoritative over position.
2. Orbit, pinch-zoom and follow with a third-person camera that never fights the UI for touches.
3. Spawn, move and despawn monster entities from server packets through an object pool.
4. Lock onto a target, cast a skill against it, and present the server's damage result.
5. Hold 60 FPS with a populated scene and zero per-frame allocation.

### Expected Outcome

A player logs in, enters the starter map, walks with the left thumb, orbits the camera with a swipe, locks a nearby monster, taps a wheel slot to cast, and sees floating damage numbers and a depleting health bar over the target — all driven by server packets, at 60 FPS on a mid-range phone.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Populated scene holds the frame-rate target | ≥ 55 FPS with 30 visible entities, 10 health bars and 20 active floaters | `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` |
| SC-02 | Combat and entity update loops allocate nothing per frame | 0 B GC alloc over 300 frames of active combat | `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` |
| SC-03 | Pooling replaces runtime instantiation | 0 `Instantiate` calls after pool warm-up during a 60 s combat session | `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` |
| SC-04 | Reconnection leaves no duplicated entity | Entity count after reconnect equals the server's count exactly | `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` |
| SC-05 | Movement feels responsive under latency | Local movement starts within 1 frame of input at 150 ms simulated RTT | `Assets/Tests/PlayMode/Combat/ReconciliationTests.cs` |
| SC-06 | EditMode and PlayMode suites pass | 100% pass | Unity Test Runner, both suites |

---

## 3. Background and Motivation

- **Current limitation:** No world scene, player locomotion, camera or combat presentation exists; `Assets/Scripts/Combat/` and `Assets/Scripts/Entities/` are unwritten. The network layer reaches `ConnectionState.InWorld` (`Assets/Scripts/Network/GameClient.cs:287`) and then has nothing in-world to exchange beyond an entity position and an entity removal.
- **Business or technical reason:** The ROADMAP assigns combat, the world scene and entity synchronisation to this milestone (`ROADMAP.md:32`, listed there under the number T00008 — see Q-09).
- **Why this solution is needed:** The server already owns spawning, aggro, damage and death — its Lua AI exposes a fixed callback set (`Init`, `OnAttackable`, `OnAttacked`, `OnDeath`, `OnMoveEnd`, `OnNormalReset`, `OnReturnHome`, `WhileCombat`) across `111.lua`–`119.lua` — so the client's job is faithful presentation and prediction, never recomputation.

## 4. Scope

### Included

- `World` scene for the starter map (map 1), with the player spawn at the Human start position.
- The **in-world packet surface** this slice needs, added to T00005's serialiser and `GameClient` in its existing style: movement intent and cast requests outbound; entity spawn, move, state, despawn and damage results inbound (FR-09). Every new opcode ships `"provisional": true`, as T00005's in-world opcodes do.
- `PlayerLocomotion` driven by `MobileInputManager.MoveInput`.
- `PositionReconciler` resolving predicted position against authoritative server positions.
- `OrbitCamera` with swipe-to-orbit, pinch-to-zoom and UI touch blocking.
- `EntitySyncService` applying spawn, move, despawn and state packets from `WorldState`.
- `MobEntity` and `PlayerEntity` as pooled instances, with visual states mirroring the server's Lua callbacks.
- `EntityRegistry` mapping server entity ids to live instances.
- `TargetLockController` for lock-on selection, switching and release.
- `SkillCaster` gating casts on `SkillDef` cast time, cooldown, range and resource cost.
- **Auto-attack** on the locked target, driven by the `MobileInputManager.AutoAttackEnabled` toggle T00002 shipped (FR-10).
- `DamageFloater` and `WorldHealthBar`, both pooled.
- The **Character Select → World transition** off `CharacterSelectScreen.EnteredWorld` (FR-11).

### Not Included

- The remaining 81 maps — terrain conversion is unowned; see Q-01 and D-01.
- Client-side damage calculation — the server computes damage; the client renders the result (D-02).
- Client-side spawn logic — `MobCreate.ini` group and percentage rolls are evaluated server-side; the client renders spawn packets.
- Boss AI presentation for named creatures (`Alcarian`, `Belizabeth`, `CrypticOne`) — see Q-06; this ticket covers ordinary field mobs.
- PvP, party, guild, trade, chat and quests — no ROADMAP milestone covers them.
- Death, respawn and resurrection flow — see Q-07.
- Loot drops, pickup and NPC interaction — deferred; the quick-interact button is wired but opens nothing.
- Mounts, pets, wings and costumes — deferred.
- Equipment visuals on the character body — T00004 ships base race bodies only.

## 5. User Flow

### Flow 1 — Move through the world (Player)

**Entry point:** The `World` scene, loaded from Character Select's Enter Realm (FR-11) after `GameClient.EnterCharacterAsync` reaches `InWorld`.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Pushes the joystick | `PlayerLocomotion` begins moving locally on the same frame and sends movement intent to the server | The character starts moving within 1 frame, with no wait for a round trip |
| 2 | Keeps moving | The server sends authoritative positions; `PositionReconciler` compares them to the predicted position | Movement stays smooth; small differences are interpolated invisibly |
| 3 | Releases the joystick | Locomotion decelerates and a stop intent is sent | The character stops; the server's final position is adopted |
| 4 | Swipes with the right thumb outside the controls | `OrbitCamera` rotates around the character | The view orbits; the character does not turn |
| 5 | Pinches | `OrbitCamera` zooms between its minimum and maximum distance | The camera distance changes within its clamp |

**Failure paths:**

- Step 2, when the authoritative position differs by more than the snap threshold (2.0 m): the character snaps to the server position → the client never drifts out of authority.
- Step 4, when the swipe begins over a UI element: `EventSystem.current.IsPointerOverGameObject()` blocks it → the camera does not move while the player uses a card.
- Any step, when the connection drops: locomotion stops and input is ignored until T00005 reconnects → the character does not keep walking on a dead session.

### Flow 2 — Fight a monster (Player)

**Entry point:** The `World` scene, with a monster in range.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Taps the lock-on button | `TargetLockController` selects the nearest valid entity within 30 m | The target is highlighted and its health bar appears |
| 2 | Taps the primary attack button | `SkillCaster` validates range, cooldown and cost, then sends the cast request | The cast starts; the cast bar fills over `SkillDef.ReadyTime` |
| 3 | Waits | The server resolves the attack and sends a damage packet | A floating damage number rises over the target and its health bar drops |
| 4 | Taps a wheel slot | The bound skill is validated and sent the same way | The skill's cast plays and its result is presented |
| 4b | Turns the wheel's AUTO toggle on | `SkillCaster` repeats the primary attack against the locked target at its interval (FR-10) | Attacks continue without further taps until the toggle is off or the lock releases |
| 5 | Defeats the monster | The server sends a death packet; `MobEntity` plays its death state and returns to the pool | The monster dies visually, then despawns; the target lock releases |

**Failure paths:**

- Step 2, when the target is beyond `SkillDef.AttackRange`: the cast is refused locally with "Out of range" → no packet is sent.
- Step 2, when the skill is on cooldown: the cast is refused locally with the remaining time → no packet is sent.
- Step 2, when SP or MP is below the skill's cost: the cast is refused with "Not enough SP" (or MP) → no packet is sent. `skill_defs` has no HP-cost column, so no HP gate exists (A-07).
- Step 3, when the server rejects a cast the client allowed: the client cancels the cast visual and applies the server's outcome → the server always wins.
- Step 5, when the target dies while a cast is in flight: the cast cancels and the lock releases → no floater is shown for a dead entity.

### Flow 3 — Monsters live around the player (Player)

**Entry point:** The `World` scene.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Walks into a populated area | `EntitySyncService` applies spawn packets, taking instances from the pool | Monsters appear with their race-appropriate prefab and idle animation |
| 2 | Watches a monster move | Move packets update the entity, interpolated between updates | Movement looks continuous, not stepped |
| 3 | Aggros a monster | A state packet marks it in combat; `MobEntity` plays the combat state | The monster visibly engages |
| 4 | Walks away | The monster returns home on the server; a state packet marks it resetting | The monster disengages and returns |
| 5 | Leaves the area | Despawn packets arrive; entities return to the pool | Monsters disappear and their bars and floaters are released |

**Failure paths:**

- Step 1, when a spawn packet names a mob id with no prefab: a placeholder capsule is spawned and the id is logged once → the scene never has an invisible, collidable entity.
- Step 2, when a move packet arrives for an unknown entity id: it is ignored and logged once → no ghost entity is created from a stray update.
- Step 5, when a despawn arrives for an entity already despawned: it is ignored → no double-release corrupts the pool.
- Any step, after a reconnect: `WorldState` is cleared and re-applied → no monster appears twice.

---

## 6. Functional Requirements

### FR-01 — Player locomotion with prediction

- **Requirement ID:** FR-01
- **Description:** The system must move the player from joystick input without waiting for the server.
- **Expected Behavior:** `PlayerLocomotion` reads `MobileInputManager.MoveInput` and begins moving on the same frame, sending movement intent to the server at a fixed 10 Hz. Movement direction is relative to the camera's facing. Input is ignored while the connection state is not `InWorld`.
- **Verified by:** AC-01, AC-02, AC-03

### FR-02 — Server reconciliation

- **Requirement ID:** FR-02
- **Description:** The system must keep the client's position subordinate to the server's.
- **Expected Behavior:** `PositionReconciler` compares each authoritative position to the predicted one. A difference at or below 2.0 m is interpolated over 0.2 s. A difference above 2.0 m snaps immediately. Out-of-order and duplicate position updates are discarded by sequence number, not applied.
- **Verified by:** AC-04, AC-05, AC-06

### FR-03 — Third-person orbit camera

- **Requirement ID:** FR-03
- **Description:** The system must provide a touch-driven follow camera.
- **Expected Behavior:** `OrbitCamera` follows the player at a distance clamped to 3–12 m. A one-finger swipe outside the controls orbits horizontally and vertically, with pitch clamped to −10°–70°. A two-finger pinch zooms within the distance clamp. Any gesture starting over a UI element is ignored via `IsPointerOverGameObject()`. The camera never passes through terrain.
- **Verified by:** AC-07, AC-08, AC-09, AC-10

### FR-04 — Entity synchronisation

- **Requirement ID:** FR-04
- **Description:** The system must render entities from server packets through a pool.
- **Expected Behavior:** `EntitySyncService` applies spawn, move, state and despawn packets from `WorldState`. `EntityRegistry` maps server entity ids (`uint`, as `WorldState` holds them) to instances. Spawns take instances from an `ObjectPool<T>`; despawns return them. A move or state packet for an unknown id is ignored and logged once. A duplicate despawn is ignored. A spawn naming a mob id with no prefab spawns a placeholder capsule and logs the id once. Positions interpolate between updates rather than stepping.
- **Verified by:** AC-11, AC-12, AC-13, AC-14, AC-15

### FR-05 — Mob visual states mirroring the server

- **Requirement ID:** FR-05
- **Description:** The system must present the monster states the server's AI defines.
- **Expected Behavior:** `MobEntity` renders a visual state for each server-driven state: idle (`Init`), engaging (`OnAttackable`), taking damage (`OnAttacked`), in combat (`WhileCombat`), returning home (`OnReturnHome`), resetting (`OnNormalReset`) and dying (`OnDeath`). The state is set from the server's state packet; the client never infers a state the server did not send.
- **Verified by:** AC-16, AC-17

### FR-06 — Target lock-on

- **Requirement ID:** FR-06
- **Description:** The system must let the player lock a target with one thumb.
- **Expected Behavior:** `TargetLockController` selects the nearest valid entity within 30 m, preferring entities within the camera's forward arc. The locked target is highlighted and shows a health bar. Tapping again switches to the next candidate. The lock releases when the target dies, despawns or leaves 40 m. A lock request naming an unknown entity id is refused.
- **Verified by:** AC-18, AC-19, AC-20, AC-21

### FR-07 — Skill casting with local gating

- **Requirement ID:** FR-07
- **Description:** The system must validate a cast locally before sending it, and defer to the server's outcome.
- **Expected Behavior:** `SkillCaster` reads `SkillDef` through `GameDatabase.GetSkill(int skillId, byte level)` and refuses a cast that is out of range (`SkillDef.AttackRange`), on cooldown (`SkillDef.ResetTime`) or unaffordable (`SkillDef.SP` / `SkillDef.MP`), showing the exact message and sending no packet. `skill_defs` carries no HP-cost column, so there is no HP gate. An allowed cast shows a cast bar over `SkillDef.ReadyTime` and sends the request. A server rejection cancels the visual and applies the server's outcome. A target dying mid-cast cancels the cast. The wheel's cooldown overlay is driven through `CombatActionWheel.SetCooldown(page, slot, fill)`.
- **Verified by:** AC-22, AC-23, AC-24, AC-25, AC-26

### FR-08 — Pooled combat feedback

- **Requirement ID:** FR-08
- **Description:** The system must present damage and health without runtime instantiation.
- **Expected Behavior:** `DamageFloater` and `WorldHealthBar` are served from `ObjectPool<T>`. Floaters rise and fade over 1.0 s, then return to the pool; crit, miss, block and heal are visually distinct. Health bars face the camera and follow their entity, releasing when it despawns. After warm-up no `Instantiate` or `Destroy` occurs. Floater values come only from server damage packets.
- **Verified by:** AC-27, AC-28, AC-29, AC-30

### FR-09 — In-world packet surface

- **Requirement ID:** FR-09
- **Description:** The system must carry the in-world exchange this slice needs, which the network layer does not yet have.
- **Expected Behavior:** `PacketSerializer` gains fixed-layout, AOT-safe structs and `GameClient` the matching handlers, in T00005's existing style: outbound `PlayerMoveRequest` (intent) and `SkillCastRequest`; inbound `EntitySpawn` (entity id, mob id, position, rotation, hp, hpMax, state), `EntityMove` (the existing `EntityUpdatePacket` plus a sequence number), `EntityState` and `DamageResult`. `WorldState.WorldEntity` grows the fields the presentation layer reads (mob id, rotation, hp, hpMax, state, sequence); `AddOrUpdate` keeps its position-only overload so existing callers and tests are unaffected. Every new opcode is added to `Assets/Resources/Network/opcodes.json` marked `"provisional": true`, as T00005's in-world opcodes are, and a short or malformed payload leaves `TryRead` false and is ignored.
- **Verified by:** AC-33, AC-34, AC-35, AC-36

### FR-10 — Auto-attack on the locked target

- **Requirement ID:** FR-10
- **Description:** The system must repeat the primary attack while the player leaves auto-attack on.
- **Expected Behavior:** While `MobileInputManager.AutoAttackEnabled` is true and a target is locked, `SkillCaster` issues the primary attack each time its cooldown clears, through the same validation path as a manual cast (FR-07). It stops immediately when the toggle goes off, the lock releases, the target dies or despawns, or the connection leaves `InWorld`. With auto-attack off, nothing is sent without a tap.
- **Verified by:** AC-37, AC-38, AC-39

### FR-11 — Entry from Character Select into the world

- **Requirement ID:** FR-11
- **Description:** The system must take a player from the roster into the `World` scene.
- **Expected Behavior:** `CharacterSelectScreen.EnteredWorld` — raised today after a successful `EnterCharacterAsync` and consumed by nothing — loads the `World` scene through `NetworkSessionManager`'s `LoadScene` seam, under a new `WorldSceneName` constant beside `LoginSceneName`, `CharacterSelectSceneName` and `CharacterCreateSceneName`. `NetworkSessionManager` persists across the load, so the session, `GameClient`, `PlayerState` and `WorldState` survive it. A scene missing from the build list leaves the player on Character Select with a message rather than a black screen, as `ScreenTransition.cs:127` already describes for that failure.
- **Verified by:** AC-40, AC-41, AC-42

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | The client is never authoritative over a combat result; details in §13 | 0 client-computed damage values; server state wins every reconciliation |
| NFR-02 | Performance | Populated combat holds the frame target with no per-frame allocation | ≥ 55 FPS with 30 entities, 10 bars, 20 floaters; 0 B GC alloc over 300 frames |
| NFR-03 | Scalability | Cost is bounded by visible entities, not by world population | Pool caps: 50 entities, 20 bars, 40 floaters; excess requests reuse the oldest |
| NFR-04 | Maintainability | Combat and entity code follow the documented layout | `shaiya-mobile/README.md` Project Layout; `conditional/mobile-game.md` §1, §2.D |
| NFR-05 | Reliability | A stray, duplicate or unknown packet never corrupts the scene | Unknown id ignored and logged once; duplicate despawn ignored; reconnect clears and re-applies |
| NFR-06 | Maintainability | The packets added by FR-09 follow T00005's conventions and stay replaceable | Fixed-layout structs with `TryRead`/`Write` pairs and a round-trip test each; every new opcode `"provisional": true` until a live capture confirms it |

---

## 8. Technical Design

### Architecture

- **Where it fits:** The Unity client at `shaiya-mobile/`, layers `Combat` and `Entities`, consuming `Input` (T00002), `Network` (T00005), `Data` (T00001) and character prefabs (T00004), and extending `Network` additively for the in-world packets (FR-09).
- **Pattern followed:** Unity component architecture with pooled entities per `conditional/mobile-game.md` §1 and §2.D — reference: `Assets/Scripts/Network/State/WorldState.cs` (T00005), the authoritative source this layer renders, and `Assets/Scripts/Network/PacketSerializer.cs` for the packet style FR-09 follows.

| Component | Status | Path |
| --- | --- | --- |
| `Combat.asmdef` | New | `Assets/Scripts/Combat/Combat.asmdef` |
| `Entities.asmdef` | New | `Assets/Scripts/Entities/Entities.asmdef` |
| `PlayerLocomotion` | New | `Assets/Scripts/Combat/PlayerLocomotion.cs` |
| `PositionReconciler` | New | `Assets/Scripts/Combat/PositionReconciler.cs` |
| `TargetLockController` | New | `Assets/Scripts/Combat/TargetLockController.cs` |
| `SkillCaster` | New | `Assets/Scripts/Combat/SkillCaster.cs` |
| `DamageFloater` | New | `Assets/Scripts/Combat/DamageFloater.cs` |
| `DamageFloaterPool` | New | `Assets/Scripts/Combat/DamageFloaterPool.cs` |
| `OrbitCamera` | New | `Assets/Scripts/Input/OrbitCamera.cs` |
| `ObjectPool<T>` | New | `Assets/Scripts/Core/ObjectPool.cs` — nothing in `Core` pools today |
| `EntitySyncService` | New | `Assets/Scripts/Entities/EntitySyncService.cs` |
| `EntityRegistry` | New | `Assets/Scripts/Entities/EntityRegistry.cs` |
| `MobEntity` | New | `Assets/Scripts/Entities/MobEntity.cs` |
| `PlayerEntity` | New | `Assets/Scripts/Entities/PlayerEntity.cs` |
| `WorldHealthBar` | New | `Assets/Scripts/Entities/WorldHealthBar.cs` |
| `PacketSerializer` | **Extended** | `Assets/Scripts/Network/PacketSerializer.cs:230-240` — holds only `EntityUpdatePacket` and `EntityRemovePacket`; FR-09 adds the spawn, state, damage, move-intent and cast structs |
| `GameClient` | **Extended** | `Assets/Scripts/Network/GameClient.cs:383-387` — dispatches the two existing entity packets; FR-09 adds the rest and the two outbound sends |
| `opcodes.json` | **Extended** | `Assets/Resources/Network/opcodes.json` — adds the FR-09 opcodes, each `"provisional": true` |
| `WorldState` | **Extended** | `Assets/Scripts/Network/State/WorldState.cs:6-31` — `WorldEntity` carries only `Id` and `Position`; FR-09 adds mob id, rotation, hp, hpMax, state and sequence |
| `NetworkSessionManager` | **Extended** | `Assets/Scripts/UI/Screens/NetworkSessionManager.cs:42-67` — adds `WorldSceneName` and the Enter Realm transition (FR-11) |
| `CharacterSelectScreen` | **Extended** | `Assets/Scripts/UI/Screens/CharacterSelectScreen.cs:922` — its `EnteredWorld` event is wired to the scene load (FR-11) |
| `GameDatabase` | Reused | `Assets/Scripts/Data/GameDatabase.cs:296,308` — `GetMob(short)`, `GetSkill(int, byte)` (T00001) |
| `MobileInputManager` | Reused | `Assets/Scripts/Input/MobileInputManager.cs:30,35,41,56,203` — `MoveInput`, `PrimaryAttack`, `ActionSlot`, `AutoAttackEnabled`, `IsPointerBlocked` (T00002) |
| `CombatActionWheel` | Reused | `Assets/Scripts/Input/CombatActionWheel.cs:235` — `SetCooldown(page, slot, fill)` (T00002) |
| `FakeShaiyaServer` | Extended | `Assets/Tests/Shared/FakeShaiyaServer.cs` — scripted entity and combat sequences (T00005) |
| Character prefabs | Reused | `Assets/Art/Generated/Prefabs/*.prefab` via Addressables (T00004); the folder is the one `CharacterPreviewStage.cs:14` loads from |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `World` scene | `Assets/Scenes/World.unity` | New | Starter map, player, camera, pools, HUD |
| `DamageFloater` prefab | `Assets/Prefabs/Combat/DamageFloater.prefab` | New | Pooled rising damage number |
| `WorldHealthBar` prefab | `Assets/Prefabs/Combat/WorldHealthBar.prefab` | New | Pooled camera-facing bar |
| `MobEntity` prefab | `Assets/Prefabs/Entities/MobEntity.prefab` | New | Pooled monster shell hosting a race or mob mesh |
| `StatusHud` prefab | `Assets/Prefabs/UI/Hud/StatusHud.prefab` | Reused | Player resources; unchanged by this ticket |
| `HUDCanvas` prefab | `Assets/Prefabs/UI/HUDCanvas.prefab` | Reused | The HUD root the World scene instantiates; unchanged by this ticket |
| `CombatActionWheel` prefab | `Assets/Prefabs/UI/CombatActionWheel.prefab` | Reused | Cast and auto-attack input; unchanged by this ticket |
| `VirtualJoystick` prefab | `Assets/Prefabs/UI/VirtualJoystick.prefab` | Reused | Locomotion input; unchanged by this ticket |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `PredictedPosition` | `PlayerLocomotion` | `Vector3` | Every frame input is held |
| `LastServerPosition` | `PositionReconciler` | `(Vector3 position, uint sequence)` | A position packet is applied |
| `LockedTarget` | `TargetLockController` | `uint?` server entity id | Lock, switch, release |
| `Cooldowns` | `SkillCaster` | `Dictionary<int, float>` pre-sized, keyed by `SkillDef.SkillId` | A cast is sent or a cooldown expires |
| `LiveEntities` | `EntityRegistry` | `Dictionary<uint, MobEntity>` pre-sized to the pool cap | Spawn and despawn |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Joystick held | `PlayerMoveRequest` at 10 Hz via `GameClient` (FR-09) | None — movement is predicted locally | Server position reconciles the prediction | Connection not `InWorld`: input ignored, no packet sent |
| Lock-on tap | None — lock is client-side selection over `WorldState` | None | Target highlighted, bar shown | Unknown entity id: refused, nothing sent |
| Cast tap or auto-attack tick | `SkillCastRequest` via `GameClient` (FR-09) | Cast bar over `SkillDef.ReadyTime` | `DamageResult` drives the floater and bar | "Out of range" / cooldown remaining / "Not enough SP": refused locally, no packet |
| Enter Realm | `GameClient.EnterCharacterAsync`, already shipped | "Entering world..." on Character Select | `EnteredWorld` loads the `World` scene (FR-11) | Scene missing from the build list: the player stays on Character Select with a message |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| TCP | `ps_game.exe` in-world packets, through `GameClient` | N/A — binary protocol, not HTTP | `EntitySyncService`, `SkillCaster`, `PlayerLocomotion` | Authenticated in-world session |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| N/A — no server-side class is written. `ps_game.exe` and the Lua AI scripts are existing server assets this ticket does not modify | N/A | N/A | N/A |

**Request / response contract** — the structs FR-09 adds to `PacketSerializer`, in its existing fixed-layout style. Field widths are little-endian, as `PacketSpanReader` reads them (`PacketSerializer.cs:243`). Every opcode is **provisional** until a live capture confirms it (D-08, Q-10).

```csharp
// Already shipped by T00005 (PacketSerializer.cs:230-240)
readonly struct EntityUpdatePacket { uint Id; float X, Y, Z; }
readonly struct EntityRemovePacket { uint Id; }

// Inbound, added here
readonly struct EntitySpawnPacket  { uint Id; short MobId; float X, Y, Z; float Rotation; int Hp; int HpMax; byte State; }
readonly struct EntityMovePacket   { uint Id; uint Sequence; float X, Y, Z; }
readonly struct EntityStatePacket  { uint Id; byte State; }   // State: 0 Idle, 1 Engaging, 2 Attacked, 3 Combat, 4 ReturningHome, 5 Resetting, 6 Dying
readonly struct DamageResultPacket { uint TargetId; uint SourceId; int Amount; byte Kind; int HpAfter; }
                                                              // Kind: 0 Normal, 1 Critical, 2 Miss, 3 Block, 4 Heal (Q-05)

// Outbound, added here
readonly struct PlayerMoveRequestPacket { uint Sequence; float X, Y, Z; float Rotation; }
readonly struct SkillCastRequestPacket  { int SkillId; byte SkillLevel; uint TargetId; }
```

**Processing logic**

1. `GameClient` reads each inbound packet into its struct and writes it into `WorldState`; a `TryRead` that fails is ignored, as the two shipped entity packets already are (`GameClient.cs:383-387`).
2. `EntitySyncService` polls `WorldState` changes and applies spawn, move, state and despawn to pooled instances through `EntityRegistry`.
3. `PlayerLocomotion` moves the player from `MoveInput` immediately and queues intent at 10 Hz.
4. `PositionReconciler` discards out-of-order sequences, interpolates differences at or below 2.0 m and snaps above it.
5. `TargetLockController` selects over `WorldState` locally; no packet is sent for a lock.
6. `SkillCaster` gates on `SkillDef` values from `GameDatabase`, then sends the request; the server's `DamageResult` drives presentation. Auto-attack re-enters the same path (FR-10).
7. `DamageFloaterPool` and the health-bar pool serve and release visuals with no runtime `Instantiate`.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `mob_defs` | Reused | Monster level, HP, name for bars and nameplates — T00001 FR-02 |
| `skill_defs` | Reused | Cast time, cooldown, range and resource cost for local gating — T00001 FR-03 |

**Fields** — verified against `tools/data-extractor/Program.cs:387,570` (the SQLite schema) and `Assets/Scripts/Data/Models/`. v1.0 named `CastTime`, `CoolTime`, `Range` and `Use*`; **none of those exists**.

| Table.Column | C# member | Type | Nullable | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `mob_defs.mob_id` | `MobDef.MobId` | short | No | PRIMARY KEY | Reused — spawn packet lookup key |
| `mob_defs.mob_name` | `MobDef.MobName` | string | No | — | Reused — nameplate |
| `mob_defs.level` | `MobDef.Level` | short | No | — | Reused — nameplate |
| `mob_defs.hp` | `MobDef.HP` | int | No | — | Reused — health bar maximum fallback when a spawn omits `HpMax` |
| `skill_defs.ready_time` | `SkillDef.ReadyTime` | byte | No | — | Reused — cast bar duration; units unconfirmed (Q-08) |
| `skill_defs.reset_time` | `SkillDef.ResetTime` | short | No | — | Reused — local cooldown gate; units unconfirmed (Q-08) |
| `skill_defs.attack_range` | `SkillDef.AttackRange` | byte | No | — | Reused — local range gate |
| `skill_defs.sp` | `SkillDef.SP` | short | No | — | Reused — local SP cost gate |
| `skill_defs.mp` | `SkillDef.MP` | short | No | — | Reused — local MP cost gate |

**Relationships:** A spawn packet's `MobId` resolves to `mob_defs.mob_id` via `GameDatabase.GetMob(short)` (`GameDatabase.cs:296`); a cast's skill resolves via `GameDatabase.GetSkill(int skillId, byte level)` (`GameDatabase.cs:308`).

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| N/A — no table is created or changed; `gamedefs.db` is produced by T00001 | N/A | N/A |

**Data backfill / seed:** N/A — no database work. `FakeShaiyaServer` (`Assets/Tests/Shared/FakeShaiyaServer.cs`) supplies scripted entity and combat packet sequences for tests.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| `ps_game.exe` | Authoritative spawning, movement, aggro, damage and death | TCP through `GameClient` | Session token from T00005 | Inherited from T00005's reconnect policy | Locomotion stops, input ignored, `WorldState` cleared on reconnect |
| `tools/DevServer/dev_server.py` | Development stand-in while `ps_game.exe` is unavailable | Same TCP protocol, provisional opcodes | Reads the local `shaiya-mssql` database | N/A — local | Falls back to the Editor demo server; neither answers the FR-09 packets until extended (Q-10) |

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | An in-world session at 150 ms simulated RTT | The joystick is pushed | The character begins moving on the same frame, before any server response |
| AC-02 | FR-01 | The joystick is held for 1 second | Movement intent is counted | Exactly 10 intent packets are sent (10 Hz) |
| AC-03 | FR-01 | The connection state is `Reconnecting` | The joystick is pushed | No movement occurs and no packet is sent |
| AC-04 | FR-02 | A predicted position 1.5 m from the authoritative one | The position packet is applied | The character interpolates to the server position over 0.2 s with no snap |
| AC-05 | FR-02 | A predicted position 5.0 m from the authoritative one | The position packet is applied | The character snaps to the server position in the same frame |
| AC-06 | FR-02 | Position packets with sequences 10, 12, then 11 | All three are applied in that order | Sequence 11 is discarded; the position matches sequence 12 |
| AC-07 | FR-03 | The camera at 7 m | A one-finger swipe of 200 px horizontally outside the controls | The camera orbits horizontally and the character's facing is unchanged |
| AC-08 | FR-03 | The camera at 7 m | A pinch-out gesture | The distance decreases, clamped at a minimum of 3 m; a pinch-in clamps at 12 m |
| AC-09 | FR-03 | A card overlay is open | A swipe begins over the card | The camera does not move |
| AC-10 | FR-03 | The camera orbiting toward terrain | The orbit continues into a wall | The camera stops at the surface and does not pass through |
| AC-11 | FR-04 | An empty scene | A spawn packet for entity 42, mob 11 arrives | One pooled `MobEntity` is active at the packet's position with mob 11's prefab, and `EntityRegistry` maps 42 to it |
| AC-12 | FR-04 | Entity 42 is live | A despawn for 42 arrives twice | The entity is released once, the pool count is correct, and no exception is thrown |
| AC-13 | FR-04 | Entity 42 is live | A move packet for unknown entity 99 arrives twice | Both are ignored, entity 99 is logged exactly once, and no entity is created |
| AC-14 | FR-04 | An empty scene | A spawn names mob id 9999, absent from `mob_defs` and with no prefab | A placeholder capsule spawns, the id is logged once, and the scene has no invisible collider |
| AC-15 | FR-04 | Entity 42 receiving move packets at 5 Hz | The scene renders at 60 FPS | The entity's position interpolates smoothly with no visible stepping |
| AC-16 | FR-05 | Entity 42 is idle | A state packet sets `Combat` | `MobEntity` plays its combat visual state |
| AC-17 | FR-05 | Entity 42 is in combat | No state packet arrives for 10 s | The state does not change — the client never infers a state the server did not send |
| AC-18 | FR-06 | Three monsters at 10 m, 25 m and 35 m | The lock-on button is tapped | The 10 m monster is locked, highlighted and shows a health bar |
| AC-19 | FR-06 | A monster is locked | The lock-on button is tapped again | The next candidate within 30 m is locked |
| AC-20 | FR-06 | A monster is locked | It dies, despawns, or moves beyond 40 m | The lock releases and the highlight and bar are removed |
| AC-21 | FR-06 | No entity with id 777 exists | A lock on 777 is requested | The request is refused and no lock is set |
| AC-22 | FR-07 | A skill with `AttackRange` 5 and a target at 12 m | The cast is tapped | "Out of range" is shown and no packet is sent |
| AC-23 | FR-07 | A skill with `ResetTime` 3, cast one unit ago | The cast is tapped | The remaining cooldown is shown, `CombatActionWheel.SetCooldown` reflects it, and no packet is sent |
| AC-24 | FR-07 | A skill with `SP` 50 and the player at 20 SP | The cast is tapped | "Not enough SP" is shown and no packet is sent |
| AC-25 | FR-07 | A valid cast with `ReadyTime` 3 | The cast is tapped | The cast bar fills over the duration Q-08 fixes for that value and the request is sent exactly once |
| AC-26 | FR-07 | A cast in flight | The server rejects it, or the target dies | The cast visual cancels and the server's outcome is applied |
| AC-27 | FR-08 | A locked target | A damage packet of 250, kind `Critical` arrives | A floater reading `250` in the critical style rises and fades over 1.0 s, and the target's bar drops to `hpAfter` |
| AC-28 | FR-08 | A 60-second combat session after pool warm-up | `Instantiate` calls are counted | Zero `Instantiate` and zero `Destroy` calls occur |
| AC-29 | FR-08 | 40 floaters active (the pool cap) | A 41st damage packet arrives | The oldest floater is reused; no allocation occurs and no floater is lost silently |
| AC-30 | FR-08 | An entity with a health bar | The entity despawns | Its bar returns to the pool in the same frame and no orphan bar remains |
| AC-31 | NFR-02 | 30 visible entities, 10 health bars, 20 active floaters | The scene runs for 300 frames | The frame rate stays ≥ 55 FPS and GC allocation is 0 B |
| AC-32 | NFR-05 | An in-world session with 12 live entities | The connection drops and reconnects | `WorldState` is cleared and re-applied; the entity count equals the server's exactly, with no duplicate |
| AC-33 | FR-09 | `FakeShaiyaServer` scripted to send a spawn for entity 42, mob 11, hp 300/300, state `Idle` | The client is in-world | `WorldState` holds entity 42 with mob id 11, hp 300, hpMax 300 and state `Idle` — not a position alone |
| AC-34 | FR-09 | The opcode table after this ticket | `opcodes.json` is parsed | Every opcode added here carries `"provisional": true`, and no existing opcode's value changed |
| AC-35 | FR-09 | A spawn payload truncated to 4 bytes | It is dispatched | `TryRead` returns false, nothing is written to `WorldState`, no entity spawns, and no exception escapes |
| AC-36 | FR-09 | A `DamageResult` of 250, kind `Critical`, `hpAfter` 50 for entity 42 | It arrives | Entity 42's `Hp` in `WorldState` is 50 and the value reaching the floater is the packet's, never a client computation |
| AC-37 | FR-10 | Auto-attack on, a target locked, the primary attack off cooldown | 3 cooldown periods elapse with no further taps | Exactly 3 cast requests are sent, one per period |
| AC-38 | FR-10 | Auto-attack on and attacking | The target dies, despawns, or the lock releases | No further cast request is sent after that frame |
| AC-39 | FR-10 | Auto-attack off, a target locked | 3 cooldown periods elapse with no taps | No cast request is sent |
| AC-40 | FR-11 | The roster with a character selected | Enter Realm succeeds (`EnterCharacterAsync` returns true) | The `World` scene is requested through the `LoadScene` seam exactly once |
| AC-41 | FR-11 | `World` absent from the build list | Enter Realm succeeds | The player stays on Character Select with a message, and the screen stays interactable — no black screen |
| AC-42 | FR-11 | An in-world session | The `World` scene finishes loading | The same `NetworkSessionManager`, `GameClient`, `PlayerState` and `WorldState` instances are still live; the connection is not re-established |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | A move or state packet names an unknown entity id; a lock is requested on a non-existent id | Ignored and logged once per id; the lock request is refused | AC-13, AC-21 |
| EC-02 | Empty data | A spawn names a mob id with no definition and no prefab | A placeholder capsule spawns and the id is logged once | AC-14 |
| EC-03 | Permission | The client attempts a cast the server rejects, or tries to act while not `InWorld` | The server's rejection cancels the visual and wins; input is ignored outside `InWorld` | AC-03, AC-26 |
| EC-04 | Failure | The connection drops mid-combat | Locomotion stops, input is ignored, `WorldState` is cleared, and re-application after reconnect adds no duplicate | AC-32 |
| EC-06 | Unexpected behavior | A spawn or move packet arrives while the `World` scene is still loading | It is written to `WorldState` as usual and applied by `EntitySyncService` on its first tick after the scene is ready; nothing is dropped and nothing spawns twice | AC-42, AC-32 |
| EC-05 | Unexpected behavior | A duplicate despawn; a damage packet for a dead target; more floaters than the pool cap | Duplicate despawn ignored; a floater for a dead entity is skipped; the oldest floater is reused at the cap | AC-12, AC-29 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `PositionReconciler.Resolve` | 1.5 m → interpolate; 5.0 m → snap; sequences 10, 12, 11 → discard 11; duplicate sequence ignored | AC-04, AC-05, AC-06 |
| `TargetLockController.SelectTarget` | Nearest of three; switch to next; release on death, despawn and 40 m; unknown id refused | AC-18, AC-19, AC-20, AC-21 |
| `SkillCaster.Validate` | Out of range; on cooldown; insufficient SP, MP and HP; a valid cast passes | AC-22, AC-23, AC-24, AC-25 |
| `EntityRegistry` | Add, look up, remove; duplicate remove; re-use of a recycled id leaves no stale reference | AC-11, AC-12 |
| `DamageFloaterPool` | Serve and release; cap reached reuses the oldest; no allocation past the cap | AC-29 |
| `OrbitCamera.ComputeOrbit` | Pitch clamped to −10°–70°; distance clamped to 3–12 m | AC-07, AC-08 |
| `PacketSerializer` FR-09 structs | `Write` → `TryRead` round-trip per struct; a truncated payload leaves `Ok` false | AC-33, AC-35 |
| `opcodes.json` | Every opcode added here is `provisional`; no shipped value changed | AC-34 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Spawn to despawn | `FakeShaiyaServer` scripted spawn → move → state → damage → death → despawn | Each step renders correctly; no orphan bar or floater after despawn | AC-11, AC-15, AC-16, AC-27, AC-30 |
| Malformed entity traffic | Unknown-id moves, duplicate despawn, unknown mob id | Ignored and logged once each; placeholder spawned; no exception | AC-12, AC-13, AC-14 |
| Locomotion under latency | 150 ms simulated RTT | Movement starts within 1 frame; 10 intents per second; interpolation and snap behave per threshold | AC-01, AC-02, AC-04, AC-05 |
| Combat flow | Locked target, valid and invalid casts | Refusals send no packet; a valid cast sends once and the server's result drives the visuals | AC-22 to AC-26 |
| Reconnect integrity | 12 entities, drop, reconnect | Entity count matches the server exactly, no duplicates | AC-32 |
| Frame budget | 30 entities, 10 bars, 20 floaters, 300 frames | ≥ 55 FPS, 0 B GC alloc, 0 `Instantiate` after warm-up | AC-28, AC-31 |
| Auto-attack loop | Auto-attack on, locked target, 3 cooldown periods | Exactly 3 requests; none after the lock releases or the toggle goes off | AC-37, AC-38, AC-39 |
| Enter Realm into the world | A roster with one character, the `LoadScene` seam captured | `World` requested once; the session objects survive the load; a missing scene keeps the roster usable | AC-40, AC-41, AC-42 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | A mid-range Android device, in-world on the starter map | Walk, orbit the camera, pinch zoom for 2 minutes | Movement and camera feel responsive; no stutter; the character never walks through terrain | AC-01, AC-07, AC-08, AC-10 |
| MT-02 | A device in a populated area | Fight several monsters to death | Floaters and bars appear and clear correctly; no visual leaks after kills | AC-27, AC-30 |
| MT-03 | A device in combat | Toggle aeroplane mode for 3 s, then off | After reconnect every monster appears exactly once | AC-32 |
| MT-04 | A device with a card open | Swipe and pinch over the card | The camera does not move | AC-09 |
| MT-05 | A device in a dense area | Pull 30+ monsters and watch the profiler | Frame rate holds ≥ 55 FPS with no GC spikes | AC-31 |

**Test command:** `tools/run-tests.ps1` (runs both suites in shadow projects without closing the Editor; `-Filter` for one fixture, `-Fast` to skip the `ArtPipeline` category). The underlying command is `Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` / `-testPlatform PlayMode`.

---

## 13. Security Considerations

### Authentication

- N/A at this layer — the authenticated session is established by T00005. This ticket operates only inside an existing `InWorld` session and ignores all input outside it (AC-03).

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| In-world player | Move, orbit the camera, lock a target, request a cast | The server rejects an invalid cast or an unowned action; the client cancels its visual and applies the server's outcome (AC-26). The client never retries a rejected action silently |
| Any client | N/A — the client holds no authority over combat results, spawning, damage or death. Every outcome is the server's | A client-side prediction that disagrees with the server is discarded, never reconciled in the client's favour (AC-05) |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| Inbound `entityId` | Must exist in `EntityRegistry` for a move, state or despawn | Packet ignored; the id is logged once per distinct value; no entity is created |
| Inbound `mobId` | Should resolve in `mob_defs` and have a prefab | Placeholder capsule spawned; the id is logged once |
| Position `sequence` | Must be greater than the last applied sequence | Out-of-order or duplicate sequence discarded, not applied |
| Any FR-09 payload | Must be long enough for its fixed layout; `PacketSpanReader.Ok` must be true | Packet ignored; nothing is written to `WorldState`; no exception escapes (AC-35) |
| Inbound `State` byte | Must be one of the seven defined states | An unknown value leaves the current state unchanged and is logged once |
| Damage `amount` and `hpAfter` | Applied as received; never recomputed or adjusted locally | A value for an already-despawned target is skipped |
| Outbound cast request | Target locked and valid; within `SkillDef.AttackRange`; off cooldown; cost affordable | Refused locally with the exact message; no packet is sent |
| Outbound movement intent | Only while the connection state is `InWorld` | No packet is sent otherwise |

### Data Protection

- **Sensitive fields:** N/A — this layer handles entity positions, health values and damage numbers. No credential, token, account identifier or personal data passes through it.
- **Exposure rules:** Unknown entity and mob ids are logged once per distinct value to avoid a log flood from a hostile or buggy stream; no packet payload is dumped in release builds.
- **Write protection:** The client writes nothing authoritative. It sends only movement intent and cast requests, both of which the server validates independently; it never sends a damage value, a health value or a death.

### API Security

- **Object access (IDOR):** Entity ids originate from the server and are echoed back only for a target the player has locked from `WorldState`. The client never enumerates or guesses ids, and the server validates every targeted action against the session's own character.
- **Mass assignment:** Inbound packets are read by T00005's hand-written serialisers, which populate only declared fields; this layer reads those typed structs and never binds raw payloads to state.
- **Rate limits:** Movement intent is capped at 10 Hz by design (AC-02), and a cast cannot be re-sent while on cooldown or in flight (AC-23), bounding client-originated traffic. Server-side rate limiting remains the server's responsibility.
- **Untrusted input:** Every inbound entity packet is untrusted. The concrete defences are the registry membership check (AC-13), the sequence-number guard (AC-06), the unknown-mob placeholder (AC-14) and the pool caps in NFR-03, which together prevent a hostile stream from creating unbounded entities or corrupting the pool.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/mobile-game.md` §1, §2.A, §2.D, §2.E, §3.4; `conditional/performance.md`; `core/security-baseline.md`; `conditional/code-quality.md`.
- **Do not change:** `Server Files/PSM_Client/Bin/Data/Lua/`, `Data/AI/`, `Data/Map/`, `MobCreate.ini`, `Map.ini`, `Mob_AI.ini`, `ServerConfig.ini` (live server behaviour and tuning, shared with the desktop client — read as contract, never edited); `Server Files/PSM_Client/Bin/ps_*.exe` and `sdev*.dll`; `Shaiya Core Client/`; `Database/*.bak`; `Assets/Scripts/Data/**` (T00001); `Assets/Scripts/Core/**` except the new `ObjectPool.cs`; the T00002 input components — this ticket adds only `OrbitCamera.cs` to `Assets/Scripts/Input/` and consumes the rest; `Assets/Scripts/UI/Cards/**` and `Hud/**` (T00003); `Assets/Art/**` and `Assets/Prefabs/Characters/**` (T00004); `Tools/`, `tools/` (except the dev-server note below), `graphify-out/`, `.agents/specs/shaiya-mobile/ROADMAP.md`.
- **`Assets/Scripts/Network/**` — narrowed in v1.1.** v1.0 forbade this folder outright. FR-09 makes that impossible: the packets this ticket renders do not exist yet. The allowance is **additive only** — new structs beside the existing ones in `PacketSerializer.cs`, new cases in `GameClient`'s dispatch, new entries in `opcodes.json`, and new fields on `WorldState.WorldEntity`. No shipped opcode value, struct layout, handler or method signature may change, and `WorldState.AddOrUpdate(uint, Vector3)` keeps working for T00005's callers and tests. Anything beyond that is T00005's and stops here.
- **Known pitfalls:** Reconnecting without clearing `WorldState` silently duplicates every visible entity — the single most likely defect in this ticket (AC-32); `GameClient.cs:442` already clears it, so the new fields must clear with it. Damage must never be computed client-side: the AI headers expose verbs (`ATTACKUSER`, `GETENERGYPERCENT`), not arithmetic, and `ps_game.exe` owns the formula, so any client-side number would violate the data-fidelity rule in `mobile-game.md` §3.4. Spawning must not mirror `MobCreate.ini`'s group and percentage rolls — those are evaluated server-side and the client renders only the resulting packets. A `Dictionary` that grows during combat allocates: pre-size `EntityRegistry` and `Cooldowns` to their caps. Health bars and floaters are world-space UI and will tank the frame rate if each one carries its own `Canvas`; share one canvas per pool. `IsPointerOverGameObject()` must be checked before the camera consumes a gesture, or the camera will orbit while the player scrolls a card (AC-09) — `MobileInputManager.IsPointerBlocked(pointerId)` already wraps this. Auto-attack must run through the same validation path as a manual cast, or it will spam the server with casts that cannot succeed (FR-10, D-06). The `World` scene must be added to the build list, or `SceneManager.LoadScene` logs and returns with no scene change (`ScreenTransition.cs:127`).
- **Config / environment:** No new package beyond T00002's and T00004's sets. The starter map's terrain comes from Q-01's answer or a blockout stand-in; the player spawn is the Human start position `(1, 577.98, 78.56, 1762.12)` from `Server Files/PSM_Client/Bin/Data/Map.ini:30`. Neither the Editor demo server nor `tools/DevServer/dev_server.py` answers the FR-09 packets today, so Play Mode exercise runs against `FakeShaiyaServer` until one of them is extended (Q-10).
- **Deployment / rollback:** Ships with the client build. Rollback is `git revert` of the T00006 branch merge, which removes the world scene and combat layer and leaves the client at character select; the additive packet work reverts with it and T00005's own packets are untouched by design.
- **Review findings:** N/A — not yet reviewed.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | T00001 to T00005 have all landed | This ticket cannot start; it consumes all five | **Confirmed 2026-11-10** — `ROADMAP.md:25-29` marks all five DONE; T00001–T00004 `task.md` are Done and T00005 is 32/35 with verify ✅ PASS. T00005's one open task (TASK-34) does not touch the entity feed |
| A-02 | The server sends an explicit entity state matching its Lua callback set | `MobEntity` must infer states from movement and damage, which contradicts FR-05 and AC-17 | Supported — the Lua callbacks (`Init`, `OnAttackable`, `OnAttacked`, `OnDeath`, `OnMoveEnd`, `OnNormalReset`, `OnReturnHome`, `WhileCombat`) are confirmed in `Server Files/PSM_Client/Bin/Data/Lua/118.lua:21`; whether each is sent to the client is not (Q-02) |
| A-03 | Position updates carry a sequence number | Out-of-order detection must use timestamps or be dropped; AC-06 changes | **Unconfirmed, and now this ticket's own field** — the shipped `EntityUpdatePacket` carries no sequence (`PacketSerializer.cs:230`), so FR-09 adds one. Whether the real server supplies it is still Q-02 |
| A-04 | A 2.0 m snap threshold and 0.2 s interpolation suit the server's update rate | Visible rubber-banding or drift; both are serialised fields | Unconfirmed — the server's movement tick rate is unknown (Q-03) |
| A-05 | 30 m lock range and 40 m release range are reasonable | Tuning only; two serialised fields | Unconfirmed |
| A-06 | Pool caps of 50 entities, 20 bars and 40 floaters fit the device budget | Caps change; NFR-03 constants | Unconfirmed — no entity visibility limit found on disk (Q-04) |
| A-07 | A skill's cost is SP and MP only | An HP-cost skill would gate wrongly | **Confirmed 2026-11-10** — `skill_defs` has `sp` and `mp` and no HP-cost column (`tools/data-extractor/Program.cs:584-585`); `SkillDef` exposes `SP` and `MP` (`SkillDef.cs:25-26`). v1.0's `UseHP`/`UseSP`/`UseMP` gate is dropped |
| A-08 | `ReadyTime` is the cast time and `ResetTime` the cooldown | Cast bars and cooldowns are wrong, and possibly swapped | Partially confirmed — the names and types are confirmed (`SkillDef.cs:27-28`); their **units** are not (Q-08). A `byte` `ReadyTime` cannot hold milliseconds above 255, which argues against ms |
| A-09 | The opcode values FR-09 invents will be replaced from a live capture | Nothing breaks in development; a real server ignores or misreads every in-world packet | Supported — this is exactly what T00005 did (`opcodes.json` `_note`: "PROVISIONAL values … none of these has been observed on the wire"), so the pattern and its risk are already accepted here (D-08) |
| A-10 | `NetworkSessionManager` survives a scene load | The session would be rebuilt on entering the world and the connection dropped | Supported — it is a singleton created through `EnsureInstance()` and already survives Login → Character Select → Character Create (`NetworkSessionManager.cs:69,132`); AC-42 asserts it |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Ship one starter map (map 1, the Human/Elf start zone), not all 82 | All 82 maps; no terrain at all with a flat placeholder | User decision, 2026-10-25. `.svmap` terrain conversion is owned by no ticket and the format is undocumented (Q-01); one map proves the entire loop — locomotion, camera, spawns, targeting, combat — and the rest is a repeat of a solved problem |
| D-02 | The client renders server damage results and never computes damage | Reproducing the damage formula client-side for instant feedback | The AI headers expose verbs, not arithmetic; `ps_game.exe` owns the formula. A client-side number would diverge from the server and violate `mobile-game.md` §3.4 data fidelity |
| D-03 | Movement is predicted locally and reconciled, rather than waiting for the server | Pure server-driven movement with no prediction | On mobile latency, waiting for a round trip before moving makes the joystick feel broken; AC-01 requires same-frame response, and AC-05's snap keeps the server authoritative |
| D-04 | Mob visual states are set only from server state packets, never inferred | Inferring combat state from incoming damage or movement | AC-17 makes this testable. Inference drifts from the server's actual AI state and produces monsters that look engaged when the server has already reset them |
| D-05 | Entities, health bars and floaters all come from `ObjectPool<T>` with hard caps | Instantiating per spawn and per damage event | `mobile-game.md` §2.D bans runtime `Instantiate` on hot paths; a dense pull would otherwise allocate dozens of objects per second. Caps also bound a hostile or buggy packet stream (§13) |
| D-06 | Cast validation happens locally first, then the server decides | Sending every cast and letting the server refuse | Local gating gives immediate feedback and avoids spamming the server with casts that cannot succeed; the server still wins every disagreement (AC-26) |
| D-07 | `OrbitCamera` lives in `Assets/Scripts/Input/` rather than `Combat/` | Placing it with the combat code | `mobile-game.md:14` assigns the camera controller to the touch-controls folder alongside the joystick and wheel |
| D-08 | **This ticket adds the in-world packets itself, with provisional opcodes** | Blocking on a T00005 follow-up; inferring state from the two shipped packets; waiting for a live capture | **v1.1, 2026-11-10.** T00005 is closed and its scope was login, roster and session, not combat. The packets exist for nothing but this feature, so the ticket that needs them builds them. `opcodes.json` already carries a provisional block with the same caveat, so this follows a pattern the project has accepted twice (T00005, T00007) rather than inventing one. Deferring instead would leave 20 of 27 tasks untestable |
| D-09 | **`WorldState.WorldEntity` grows, rather than a second parallel entity store in `Entities/`** | A `CombatEntityState` dictionary alongside `WorldState`; keeping presentation state only on `MobEntity` | A parallel store is a second source of truth that reconnect handling (`GameClient.cs:442`) would have to clear separately — exactly the duplication AC-32 exists to catch. `system-awareness.md` §4 forbids the duplicate, and `WorldState` is already the one thing cleared on every disconnect path |
| D-10 | **Auto-attack is a `SkillCaster` loop over the existing toggle, not a new input control** | A separate auto-attack component; a new button | **v1.1, 2026-11-10.** `MobileInputManager.AutoAttackEnabled` and `CombatActionWheel`'s AUTO button shipped in T00002 with no consumer; FR-10 is the consumer. Routing it through `SkillCaster` keeps one validation path (D-06) |
| D-11 | **The World scene loads from `CharacterSelectScreen.EnteredWorld` through `NetworkSessionManager.LoadScene`** | Loading the scene inside `CharacterSelectScreen`; a new scene-flow manager | **v1.1, 2026-11-10.** The event exists and is raised already (`CharacterSelectScreen.cs:922`); `NetworkSessionManager` already owns the scene-name constants and the `LoadScene` seam the tests capture (`NetworkSessionManager.cs:42-67`), so the transition is testable without a real scene load |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| Q-01 | Who converts the `.svmap` server maps into Unity scenes, and is the format documented? No ticket owns terrain. | Product owner | The starter map's real terrain. A blockout stand-in unblocks every other FR (D-01) |
| Q-02 | Does the server send an explicit entity state per Lua callback, and does it carry a position sequence number? | Server operator / `sdev` author | The **wire** form of FR-05 and FR-02. v1.1 defines both fields in FR-09 and tests them against `FakeShaiyaServer`, so no task is blocked; a capture may rename or re-type them |
| Q-03 | What is the server's movement tick rate and position update frequency, and does it accept movement intent or absolute positions? | Server operator | FR-02 threshold tuning (A-04); the reconciliation *policy* is testable now |
| Q-04 | How many entities can be in range at once, and what is the budget for simultaneous health bars and floaters? | Product owner | NFR-03 pool caps (A-06) |
| Q-05 | Are critical, miss, block and heal distinguished in the damage packet? | Server operator | The `Kind` byte's encoding in FR-09; the kinds themselves are specified |
| Q-06 | Are boss creatures with dedicated AI (`Alcarian`, `Belizabeth`, `CrypticOne`) in scope, or ordinary field mobs only? | Product owner | §4 Not Included — a follow-up ticket |
| Q-07 | What is the death and respawn flow for the player — where do they respawn, and with what penalty? | Product owner | §4 Not Included — a follow-up ticket |
| Q-08 | What unit are `SkillDef.ReadyTime` (byte) and `ResetTime` (short) in — seconds, tenths, or something else? v1.0 asked this about `CastTime` and `CoolTime`, which do not exist. | Server operator | FR-07 cast bar and cooldown correctness (A-08). A wrong unit is immediately visible, and `byte` rules out milliseconds |
| Q-09 | **The ROADMAP and the ticket folders disagree on this ticket's number.** `ROADMAP.md:32` calls this milestone **T00008** and gives T00006 to Character Creation, which the `T00007/` folder already specifies and has built (0.10.0). Which numbering wins, and should the ROADMAP be renumbered? | Product owner | Nothing in this spec — the folder `T00006/` is the ticket per `ticket-numbering.md`. Raised so the branch, PR title and roadmap do not disagree |
| Q-10 | Should `tools/DevServer/dev_server.py` or the Editor demo server be taught the FR-09 packets, so the world can be walked without `ps_game.exe`? | Product owner | Nothing — `FakeShaiyaServer` covers the automated tests. It blocks only hand-walking the world off a real-ish server (MT-01 to MT-05) |

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-25 | Initial | Created specification | — | All |
| 1.1 | 2026-11-10 | Major | Re-specified against `main` at 0.10.0. Added FR-09 (the in-world packet surface, which does not exist), FR-10 (auto-attack) and FR-11 (Character Select → World entry), with AC-33 to AC-42 and EC-06. Corrected §8 Database to the real `skill_defs` / `mob_defs` columns, entity ids to `uint`, and `GetSkill` to `(int, byte)`. Narrowed §14's ban on `Assets/Scripts/Network/**` to allow additive packet work. Confirmed A-01 and A-07, restated A-03 and Q-08, added A-08 to A-10, D-08 to D-11, and Q-09 and Q-10. | v1.0 assumed T00005 shipped an in-world packet contract to consume; it ships two packets (entity position, entity removal) and a `WorldState` of id plus position, so 20 of 27 planned tasks had no data to render. The ticket now owns that surface. The `SkillDef` fields v1.0 gated casts on do not exist under those names. Auto-attack and world entry are milestone deliverables with shipped, unconsumed seams. | Metadata, §3, §4, §5, §6, §7, §8, §10, §11, §12, §13, §14, §15, §16 |
