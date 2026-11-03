# Ticket Context — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Feature | Combat, World Scene & Entity Synchronization |
| Request | /webkit-context T00006 — map the remaining ROADMAP milestone, one ticket per number |
| Context Run | v1.0 — 2026-10-25 — initial |
| Graphify | used — **partial match**: 0 client-side C#/Unity nodes, but 81 Lua nodes and 54 AI `.H` nodes describe the server's mob behaviour contract · commands: `explain "VirtualJoystick" --all` ×1 (no node), AI/Lua node scan ×1, graph composition scan ×1 |

---

## 1. Purpose (as requested)

Bring the world to life on the client: third-person orbit camera, character locomotion driven by the T00002 joystick, monster spawning and position synchronisation from server packets, a target lock-on system, skill casts, object-pooled floating damage numbers and world-space health bars. This is the last ROADMAP milestone and the one that consumes every earlier ticket — data from T00001, input from T00002, HUD from T00003, character and mob prefabs from T00004 and the authoritative packet feed from T00005. The server already owns all combat outcomes; the client's job here is faithful presentation and prediction, never authority.

## 2. Project Facts That Matter

- Project is `shaiya-mobile` (Unity 3D / C# Mobile); specs live in `.agents/specs/shaiya-mobile/` — [.agents/rules/core/project-gate.md:13](file:///C:/ShaiyaServer/.agents/rules/core/project-gate.md#L13)
- Combat and entity code belongs in `Assets/Scripts/Combat/` and `Assets/Scripts/Entities/`: player movement, monster AI/targeting, skill execution, health bars — [.agents/rules/conditional/mobile-game.md:16](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L16)
- The camera controller lives with the touch controls in `Assets/Scripts/Input/` — [.agents/rules/conditional/mobile-game.md:14](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L14)
- **Object pooling is mandatory** for projectiles, damage floaters, hit effects and mob instances: `ObjectPool<T>`, never runtime `Instantiate`/`Destroy` — [.agents/rules/conditional/mobile-game.md:56-58](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L56-L58)
- **Zero-allocation update loops**: no object creation, array allocation or string concatenation in `Update`, `FixedUpdate` or `LateUpdate`; cache `WaitForSeconds`; use `StringBuilder` for text — [.agents/rules/conditional/mobile-game.md:52-55](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L52-L55)
- Camera gestures are pinch-to-zoom and one-finger swipe to orbit, and UI must block gameplay touches via `EventSystem.current.IsPointerOverGameObject()` — [.agents/rules/conditional/mobile-game.md:31-32](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L31-L32)
- A target lock-on toggle and a quick-interact button are part of the right-thumb control set — [.agents/rules/conditional/mobile-game.md:29-30](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L29-L30)
- All dynamic state — position, health, experience, party — is synchronised strictly over authoritative network packets — [.agents/rules/conditional/mobile-game.md:48](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L48)
- Review checklist item 4 for this project is data-contract fidelity: mob ids and skill formulas must be faithful to the server definitions — [.agents/rules/conditional/mobile-game.md:77](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L77)

## 3. Key Findings

- **Entry point:** none exists on the client — there is no Unity project, no combat or entity code; every target path checked → `ABSENT`
- **The server's mob behaviour contract is explicit and indexed in Graphify.** The Lua AI scripts expose a fixed callback set: `Init()`, `OnAttackable()`, `OnAttacked()`, `OnDeath()`, `OnMoveEnd()`, `OnNormalReset()`, `OnReturnHome()`, `WhileCombat()` — 81 nodes across `111.lua`–`119.lua` — [Server Files/PSM_Client/Bin/Data/Lua/118.lua:21](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Lua/118.lua#L21)
- These callbacks name exactly the entity states the client must render: spawn, aggro, taking damage, death, movement completion, reset and return-home — the same list, from the server's own vocabulary — graphify Lua node labels
- **Mob AI is assigned per mob id** in a flat id → script map (`10 data/ai/sorp1`, `11 data/ai/croco1`, `13 data/ai/Troll1`), with ids 0–9 reserved as `ai/empty` — [Server Files/PSM_Client/Bin/Data/Mob_AI.ini:1-15](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Mob_AI.ini#L1-L15)
- **180 AI data files** back those scripts (`.ac`, `.afs`, `.ah`, `.ai`, `.alo` and `_AI_FUNCTION.H` per creature), including named bosses such as `Alcarian`, `Belizabeth` and `CrypticOne` — [Server Files/PSM_Client/Bin/Data/AI/](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/AI/)
- The AI function headers enumerate the server's combat verb set as hashed constants — `ISBATTLE`, `ATTACKUSER`, `SELECTUSER`, `GETENERGYPERCENT`, `SETATTACKSPEED`, `SETRUNAWAYPOSITION`, `SETSUMMONMOB`, `ISFIRSTATTACK` — [Server Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H:4-20](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H#L4-L20)
- **Spawning is group-and-percentage based, server-side**: `MobCreateSet` blocks hold up to 1024 sets, each with up to 512 `(GroupID, Percent)` columns and per-map enable/disable lists — [Server Files/PSM_Client/Bin/Data/MobCreate.ini:2-7](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/MobCreate.ini#L2-L7)
- **The world is 82 maps**, matching `MapCount = 82` and 82 `.svmap` server map files, with per-map weather state and rate — [Server Files/PSM_Client/Bin/Data/Map.ini:29](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L29)
- Per-race spawn coordinates are concrete and verifiable, e.g. Human `(1, 577.98, 78.56, 1762.12)`, Elf `(1, 1678.92, 38.92, 1776.91)`, Vail `(2, 165.25, 118.50, 397.89)` — [Server Files/PSM_Client/Bin/Data/Map.ini:30-33](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L30-L33)
- Combat value ranges are bounded by `LevelCap=80` and `EnchantCap=20` — [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:2-3](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L2-L3)
- The combat numbers the client renders are already specified in T00001's extraction contract: `MobDef` carries `Level`, `HP`, `SP`, `MP`, `Attack`, `Defense`, `Magic`, `Exp`; `SkillDef` carries `CastTime`, `CoolTime`, `UseHP/SP/MP`, `Range`, `Damage` — [.agents/specs/shaiya-mobile/T00001/spec.md:44-45](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L44-L45)
- **The `.svmap` terrain format is undocumented here** — 82 binary files with no parser, header note or converter found on disk — [Server Files/PSM_Client/Bin/Data/Map/](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map/)

## 4. Rules That Apply

- `conditional/mobile-game.md` §1 (`Combat/`, `Entities/`, `Input/` layout), §2.A (camera gestures, target lock, UI touch blocking), §2.D (object pooling, zero-allocation loops), §2.E (`Combat.asmdef`), §3.4 (data-contract fidelity) — the governing rule.
- `conditional/performance.md` — frame budget with many visible entities, pooling and culling.
- `conditional/realtime.md` — the router row for live state synchronisation conventions.
- `conditional/code-quality.md` — C# naming, smallest diff, XML docstrings.
- `conditional/testing.md` "Every Code Change Ships With a Test (MANDATORY)".
- `conditional/versioning.md` with `.agents/config/shaiya-mobile.yml`.
- `core/security-baseline.md` — the client is never authoritative over combat results; server state wins every reconciliation.
- `core/git-workflow.md` — branch `T00006` before the first edit (see Risks).

## 5. Risks

- **Depends on every other ticket.** T00006 needs T00001's definitions, T00002's input and frame budget, T00003's HUD, T00004's character and mob prefabs and T00005's packet feed; all five are unbuilt, and T00002–T00005 are not yet specified — [.agents/specs/shaiya-mobile/T00001/task.md:31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/task.md#L31)
- **No terrain pipeline exists for the 82 `.svmap` files.** The ROADMAP assigns the world scene to this ticket but assigns no ticket the job of converting server map geometry into Unity scenes, and the format is undocumented on disk — [Server Files/PSM_Client/Bin/Data/Map/](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map/)
- **Client-side prediction versus server authority is the hardest correctness risk here.** Movement must feel responsive on mobile latency while the server owns the real position; a naive implementation either rubber-bands visibly or lets the client drift out of authority — [.agents/rules/conditional/mobile-game.md:48](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L48)
- **Mobile frame budget is the binding constraint.** A populated field spawns many mobs, health bars, damage floaters and effects at once, against a 60 FPS target and a hard no-allocation rule in the update loops — [.agents/rules/conditional/mobile-game.md:51-58](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L51-L58)
- **Damage formulas are not reproducible on the client.** The AI headers expose verbs, not arithmetic; `ps_game.exe` computes damage, so any client-side number is presentation of a server result, and inventing a formula would violate the data-fidelity checklist — [Server Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H:4-20](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/AI/Alcarian_AI_FUNCTION.H#L4-L20)
- **Spawn behaviour cannot be mirrored client-side.** `MobCreate.ini` percentages and per-map enable lists are evaluated by the server; the client must render spawn packets rather than reproduce the roll — [Server Files/PSM_Client/Bin/Data/MobCreate.ini:2-7](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/MobCreate.ini#L2-L7)
- **No reachable server to synchronise against.** `GamePublicIP=127.0.0.1` with blank ports, and `PS_GameDefs` is in `RECOVERY_PENDING`, so entity sync can only be exercised against a fake server until the stack is restored — [.agents/specs/shaiya-mobile/T00001/context.md:37](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/context.md#L37)
- **No git repository.** `git rev-parse --is-inside-work-tree` returns `fatal: not a git repository`, so the Mandatory Branch Gate cannot create branch `T00006` — `git rev-parse --is-inside-work-tree`
- **Scene and prefab assets are unreviewable as diffs**, so camera rigs, pools and bar prefabs need in-editor or automated verification — [.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)

## 6. Open Questions

- Who converts the 82 `.svmap` server maps into Unity scenes, and is the `.svmap` format documented anywhere? No ticket currently owns terrain.
- Does this ticket ship one playable map or all 82? The ROADMAP says "World Scene", singular, while the server defines 82.
- What movement model does the server use — tick rate, position update frequency, and does it accept client movement intent or absolute positions? This decides whether prediction is viable.
- Which reconciliation policy applies on a mismatch: snap, interpolate, or rewind-and-replay?
- How does target lock-on select a target — nearest, facing-weighted, or tab-cycle — and does the server validate the chosen target id?
- Are floating damage numbers derived purely from server damage packets (expected), and are critical, miss, block and heal distinguished in the protocol?
- What are the visibility limits: how many entities can be in range at once, and what is the client's budget for simultaneous health bars and floaters?
- Do mob visual states need to mirror the Lua callbacks one-to-one (`OnAttackable`, `OnReturnHome`, `OnNormalReset`), and does the server send a state packet for each, or must the client infer them?
- Are boss creatures with dedicated AI (`Alcarian`, `Belizabeth`, `CrypticOne`) in scope for this ticket, or is it ordinary field mobs only?

<!-- Run history -->
