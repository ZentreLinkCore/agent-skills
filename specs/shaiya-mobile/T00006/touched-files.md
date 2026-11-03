# Touched Files — Combat, World Scene & Entity Synchronization

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

Paths assume the Unity project sits at the **repository root**, matching T00001–T00005. Unresolved — see `context.md` §6; if `/webkit-specify` places the project in `shaiya-mobile/`, every row gains that prefix.

## 1. Modify

None. No Unity project, combat code or world scene exists: `Assets/`, `Assets/Scripts/Combat/`, `Assets/Scripts/Entities/` all checked → `ABSENT`. Every file this ticket would extend (`ObjectPool<T>`, the input layer, `WorldState`, character prefabs) is a Create candidate in an earlier, unbuilt ticket — so T00006 must be sequenced last.

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `Assets/Scripts/Entities/EntitySyncService.cs` | Applies spawn, move, despawn and state packets to pooled entities | `Test-Path Assets/Scripts/Entities` → False |
| `Assets/Scripts/Entities/MobEntity.cs` | A pooled monster instance mirroring the server's Lua callback states | `Test-Path Assets/Scripts/Entities` → False |
| `Assets/Scripts/Entities/PlayerEntity.cs` | The local and remote player representation | `Test-Path Assets/Scripts/Entities` → False |
| `Assets/Scripts/Entities/EntityRegistry.cs` | Server entity id → live instance lookup, allocation-free | `Test-Path Assets/Scripts/Entities` → False |
| `Assets/Scripts/Entities/WorldHealthBar.cs` | Pooled world-space health bar that faces the camera | `Test-Path Assets/Scripts/Entities` → False |
| `Assets/Scripts/Combat/PlayerLocomotion.cs` | Joystick-driven movement with server reconciliation | `Test-Path Assets/Scripts/Combat` → False |
| `Assets/Scripts/Combat/PositionReconciler.cs` | Resolves predicted position against the authoritative packet position | `Test-Path Assets/Scripts/Combat` → False |
| `Assets/Scripts/Combat/TargetLockController.cs` | Lock-on selection, switching and release | `Test-Path Assets/Scripts/Combat` → False |
| `Assets/Scripts/Combat/SkillCaster.cs` | Cast requests, cast bar, cooldown and range gating from `SkillDef` | `Test-Path Assets/Scripts/Combat` → False |
| `Assets/Scripts/Combat/DamageFloater.cs` | Pooled floating damage number with crit / miss / heal variants | `Test-Path Assets/Scripts/Combat` → False |
| `Assets/Scripts/Combat/DamageFloaterPool.cs` | `ObjectPool<T>` wrapper sized to the on-screen budget | `Test-Path Assets/Scripts/Combat` → False |
| `Assets/Scripts/Combat/Combat.asmdef` | Named assembly module required by `mobile-game.md` §2.E | `Test-Path Assets/Scripts/Combat` → False |
| `Assets/Scripts/Input/OrbitCamera.cs` | Third-person orbit camera: swipe to rotate, pinch to zoom, UI-blocked | `Test-Path Assets/Scripts/Input` → False |
| `Assets/Scenes/World.unity` | The playable world scene hosting the camera, player and entity pools | `Test-Path Assets/Scenes` → False |
| `Assets/Prefabs/Combat/DamageFloater.prefab` | Pooled floater visual | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/Combat/WorldHealthBar.prefab` | Pooled health bar visual | `Test-Path Assets/Prefabs` → False |

Every new asset also ships its generated `.meta` file ([.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)); `.meta` files are not listed row by row. Terrain and map geometry are **not** listed: no ticket owns `.svmap` conversion (`context.md` §6).

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `Server Files/PSM_Client/Bin/Data/Lua/111.lua`–`119.lua` | The mob state callback set: `Init`, `OnAttackable`, `OnAttacked`, `OnDeath`, `OnMoveEnd`, `OnNormalReset`, `OnReturnHome`, `WhileCombat` | The server's own vocabulary for the visual states `MobEntity` must present — [Server Files/PSM_Client/Bin/Data/Lua/118.lua:21](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Lua/118.lua#L21) |
| `Server Files/PSM_Client/Bin/Data/Mob_AI.ini` | Mob id → AI script assignment; ids 0–9 are `ai/empty` | Tells the client which mobs have behaviour worth animating — [Server Files/PSM_Client/Bin/Data/Mob_AI.ini:1-15](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Mob_AI.ini#L1-L15) |
| `Server Files/PSM_Client/Bin/Data/AI/*_AI_FUNCTION.H` | Combat verb set (`ISBATTLE`, `ATTACKUSER`, `SELECTUSER`, `SETSUMMONMOB`, `SETATTACKSPEED`) | The actions the client may have to visualise, including summons and flee — [Server Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H:4-20](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H#L4-L20) |
| `Server Files/PSM_Client/Bin/Data/MobCreate.ini` | Spawn group and percentage structure, per-map enable lists | Explains why spawning is server-rolled and the client only renders results — [Server Files/PSM_Client/Bin/Data/MobCreate.ini:2-7](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/MobCreate.ini#L2-L7) |
| `Server Files/PSM_Client/Bin/Data/Map.ini` | `MapCount = 82`, per-race start positions, weather state and rate | World scale and the player's spawn coordinates — [Server Files/PSM_Client/Bin/Data/Map.ini:29-33](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L29-L33) |
| `Server Files/PSM_Client/Bin/Data/ServerConfig.ini` | `LevelCap=80`, `EnchantCap=20` | Bounds the values bars and floaters must render — [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:2-3](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L2-L3) |
| `.agents/specs/shaiya-mobile/T00001/spec.md` | `MobDef` and `SkillDef` field lists, `GetMob` / `GetSkill` lookups | The definition contract for bars, nameplates, cast times and ranges — [.agents/specs/shaiya-mobile/T00001/spec.md:44-47](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L44-L47) |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `Server Files/PSM_Client/Bin/Data/Lua/`, `Data/AI/`, `Data/Map/` | Server-side behaviour, AI and terrain data: read as contract, never edited — changing them changes the live game |
| `Server Files/PSM_Client/Bin/Data/MobCreate.ini`, `Map.ini`, `Mob_AI.ini`, `ServerConfig.ini` | Live server tuning data shared with the desktop client |
| `Server Files/PSM_Client/Bin/ps_*.exe`, `sdev*.dll` | Server daemons and protocol hooks are authoritative |
| `Server Files/PSM_Server/`, `Log/`, `LogGather/`, `LogPatch/` | Service, patch and log trees |
| `Shaiya Core Client/` | Legacy desktop client must keep playing the same world unchanged |
| `Database/*.bak` | Immutable server reference backups |
| `Assets/Scripts/Data/**`, `Assets/StreamingAssets/gamedefs.db` | T00001 owns the static data bridge — [.agents/specs/shaiya-mobile/T00001/touched-files.md:15-22](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/touched-files.md#L15-L22) |
| `Assets/Scripts/Core/**`, `Assets/Scripts/Input/VirtualJoystick.cs`, `CombatActionWheel.cs`, `MobileInputManager.cs` | T00002 owns the scaffold and the touch controls; T00006 adds only `OrbitCamera.cs` in that folder and consumes the rest — [.agents/specs/shaiya-mobile/T00002/touched-files.md:26-33](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L26-L33) |
| `Assets/Scripts/UI/**`, `Assets/Prefabs/UI/**` | T00003 owns the card UI and HUD; world-space bars and floaters are this ticket's and live under `Combat/` and `Entities/` |
| `Assets/Scripts/Network/**` | T00005 owns the packet bridge; T00006 consumes `WorldState`, never parses packets itself |
| `Assets/Art/**`, `Assets/Prefabs/Characters/**`, `Assets/Editor/AssetPipeline/**` | T00004 owns converted art and character prefabs |
| `Tools/`, `tools/`, `graphify-out/` | Vendored binaries and generated graph output |
| `.agents/specs/shaiya-mobile/ROADMAP.md` | Read-only to this skill; a scope change belongs to `/webkit-specify` |
| `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, `.vs/` | Unity caches and build output: never tracked — [.agents/rules/conditional/mobile-game.md:69-70](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L69-L70) |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `Assets/Tests/EditMode/Combat/PositionReconcilerTests.cs` | new | Small drift interpolates, large drift snaps, out-of-order and duplicate position updates are ignored rather than applied |
| `Assets/Tests/EditMode/Combat/TargetLockControllerTests.cs` | new | Selection among candidates, switching target, releasing on death or out-of-range, and no lock on an unknown entity id |
| `Assets/Tests/EditMode/Combat/SkillCasterTests.cs` | new | Cooldown gating from `SkillDef.CoolTime`, range rejection from `SkillDef.Range`, insufficient HP/SP/MP, and cast interruption |
| `Assets/Tests/EditMode/Entities/EntityRegistryTests.cs` | new | Spawn, lookup, despawn and re-use of a recycled id without stale references |
| `Assets/Tests/EditMode/Combat/DamageFloaterPoolTests.cs` | new | Pool reuse under burst load: no `Instantiate` past the pool size, correct release on expiry, no allocation in the update path |
| `Assets/Tests/PlayMode/Entities/EntitySyncTests.cs` | new | Spawn → move → damage → death packet sequence from a scripted fake server renders the right states; a despawn mid-sequence leaves no orphan bar or floater |
| `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` | new | A populated scene (many mobs, bars and floaters at once) holds the 60 FPS target with zero GC allocation per frame |

Three caveats for `/webkit-specify`: `testing.md` records no Unity Test Framework convention (its tables are PHPUnit and web-frontend only — [.agents/rules/conditional/testing.md:11](file:///C:/ShaiyaServer/.agents/rules/conditional/testing.md#L11)); the reconciliation and frame-budget tests need the movement model and entity-count budget from `context.md` §6; and all sync tests require a scripted fake server, since no live server is reachable today ([T00001/context.md:37](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/context.md#L37)).
