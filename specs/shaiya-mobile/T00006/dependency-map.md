# Dependency Map — Combat, World Scene & Entity Synchronization

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

## 1. Chains

Solid edges exist on disk today and are evidenced in §2 — they describe the **server-side behaviour contract** this ticket must present faithfully. Dashed edges are the client half this ticket will create; no node in them exists yet (every path checked → `ABSENT`).

```mermaid
flowchart LR
  subgraph srv["Server behaviour contract (exists, not modified)"]
    mobai["Mob_AI.ini · mobId → ai script"] --> luafiles["Lua 111-119.lua"]
    luafiles --> cb["Init · OnAttackable · OnAttacked · OnDeath · OnMoveEnd · OnNormalReset · OnReturnHome · WhileCombat"]
    aih["*_AI_FUNCTION.H · ISBATTLE, ATTACKUSER, SELECTUSER, SETSUMMONMOB"] --> luafiles
    mobcreate["MobCreate.ini · GroupID/Percent sets"] --> spawnsrv["server spawn roll"]
    mapini["Map.ini · MapCount 82 · HU/EL/BA/DE spawns"] --> svmap[("82 .svmap files")]
  end

  cb -.mirrored as visual states.-> entity["MobEntity.cs"]
  spawnsrv -.spawn packet.-> sync["EntitySyncService.cs"]
  net["GameClient / WorldState · T00005"] -.-> sync
  sync -.-> pool["ObjectPool<MobEntity>"]
  pool -.-> entity
  entity -.-> bar["WorldHealthBar.cs pooled"]
  entity -.-> floater["DamageFloater.cs pooled"]
  joy["VirtualJoystick · T00002"] -.-> loco["PlayerLocomotion.cs"]
  loco -.intent.-> net
  net -.authoritative position.-> recon["PositionReconciler.cs"]
  recon -.-> loco
  wheel["CombatActionWheel · T00002"] -.-> cast["SkillCaster.cs"]
  skilldef["SkillDef CastTime/CoolTime/Range · T00001"] -.-> cast
  cast -.-> net
  lock["TargetLockController.cs"] -.-> entity
  cam["OrbitCamera.cs pinch + swipe"] -.-> loco
  prefabs["Character & mob prefabs · T00004"] -.-> pool
  hud["StatusHud · T00003"] -.-> recon
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `Mob_AI.ini` | per-mob AI script path | maps mob id → `data/ai/<name>`; ids 0–9 are `ai/empty` | [Server Files/PSM_Client/Bin/Data/Mob_AI.ini:1-15](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Mob_AI.ini#L1-L15) |
| Lua AI scripts | the mob state callback set | defines `Init`, `OnAttackable`, `OnAttacked`, `OnDeath`, `OnMoveEnd`, `OnNormalReset`, `OnReturnHome`, `WhileCombat` | [Server Files/PSM_Client/Bin/Data/Lua/118.lua:21](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Lua/118.lua#L21) · 81 graphify Lua nodes |
| `*_AI_FUNCTION.H` | the server's combat verb set | `ISBATTLE`, `ATTACKUSER`, `SELECTUSER`, `GETENERGYPERCENT`, `SETATTACKSPEED`, `SETSUMMONMOB` as hashed constants | [Server Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H:4-20](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H#L4-L20) |
| `MobCreate.ini` | server-side spawn selection | `MobCreateSet` blocks, max 1024 sets × 512 `(GroupID, Percent)` columns, per-map enable/disable | [Server Files/PSM_Client/Bin/Data/MobCreate.ini:2-7](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/MobCreate.ini#L2-L7) |
| `Map.ini` `MapCount = 82` | the 82 `.svmap` files | the world's map set | [Server Files/PSM_Client/Bin/Data/Map.ini:29](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L29) |
| `Map.ini` race start positions | player spawn coordinates per race | `HU (1, 577.98, 78.56, 1762.12)`, `EL (1, 1678.92, …)`, `BA (2, 165.25, …)` | [Server Files/PSM_Client/Bin/Data/Map.ini:30-33](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L30-L33) |
| `ServerConfig.ini` | combat value ranges | `LevelCap=80`, `EnchantCap=20` | [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:2-3](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L2-L3) |
| T00001 `MobDef` | health bar and nameplate values | `Level`, `HP`, `SP`, `MP`, `Attack`, `Defense`, `Magic`, `Exp` | [.agents/specs/shaiya-mobile/T00001/spec.md:44](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L44) |
| T00001 `SkillDef` | cast bar, cooldown and range checks | `CastTime`, `CoolTime`, `UseHP/SP/MP`, `Range`, `Damage` | [.agents/specs/shaiya-mobile/T00001/spec.md:45](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L45) |
| `mobile-game.md` §2.D | pooling of mobs, floaters and effects | forbids runtime `Instantiate`/`Destroy` | [.agents/rules/conditional/mobile-game.md:56-58](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L56-L58) |
| `mobile-game.md` §2.A | orbit camera gestures and UI touch blocking | pinch-zoom, swipe-orbit, `IsPointerOverGameObject()` | [.agents/rules/conditional/mobile-game.md:31-32](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L31-L32) |

**Not evidenced, and deliberately absent:** damage arithmetic, movement tick rate, position-update frequency and the `.svmap` terrain layout. These are `context.md` §6 Open Questions, not facts.

Graphify was genuinely useful here, unusually for this project: the Lua and AI `.H` nodes supplied the callback and verb vocabulary above. It still holds 0 client-side C#/Unity nodes — [graphify-out/graph.json](file:///C:/ShaiyaServer/graphify-out/graph.json).

## 3. Callers That Must Keep Working

No client callers exist — `graphify affected` has no client node to run against and every client path checked is `ABSENT`. The binding constraints run inward, from the server and from five unbuilt upstream tickets.

| Must keep working / upstream | What T00006 depends on | Evidence |
| --- | --- | --- |
| `ps_game.exe` + Lua AI scripts | Server owns spawning, aggro, damage and death; the client mirrors their outcomes and never recomputes them | [Server Files/PSM_Client/Bin/Data/Lua/118.lua:21](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Lua/118.lua#L21) |
| `Shaiya Core Client/Game.exe` | The desktop client keeps playing the same world unchanged while this is built | [Shaiya Core Client/Version.ini:2-4](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/Version.ini#L2-L4) |
| T00001 Data Extraction | `MobDef` and `SkillDef` values for bars, nameplates, cast times and ranges | [.agents/specs/shaiya-mobile/T00001/spec.md:44-45](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L44-L45) |
| T00002 Scaffold & Touch Controls | Joystick movement input, action wheel, 60 FPS budget, `ObjectPool<T>` in `Core/` | [.agents/specs/shaiya-mobile/T00002/touched-files.md:26-33](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L26-L33) |
| T00003 Card UI System | HUD bars the reconciled player state drives | [.agents/specs/shaiya-mobile/T00003/touched-files.md:24](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00003/touched-files.md#L24) |
| T00004 Asset Pipeline | Character and mob prefabs with animation clips to pool and drive | [.agents/specs/shaiya-mobile/T00004/touched-files.md:28-31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00004/touched-files.md#L28-L31) |
| T00005 Network Client | Spawn, move, damage and death packets, plus `WorldState` | [.agents/specs/shaiya-mobile/T00005/touched-files.md:28-29](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00005/touched-files.md#L28-L29) |
