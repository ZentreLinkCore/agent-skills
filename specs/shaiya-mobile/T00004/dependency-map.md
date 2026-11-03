# Dependency Map — 3D Asset Pipeline & Character Visuals

| Field | Value |
| --- | --- |
| Ticket | T00004 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

## 1. Chains

Solid edges exist on disk today and are evidenced in §2. Dashed edges are the pipeline this ticket will create; no node in them exists yet (every path checked → `ABSENT`), so they carry no evidence.

```mermaid
flowchart LR
  saf[("Shaiya Core Client/data.saf 3.37 GB")] --> sah["data.sah index SAH magic"]
  sah --> tools["Tools/ SahEditor · File Converter V2 · shStudio 8"]
  mapini["Map.ini HU/EL/BA/DE start positions"] --> races["4 playable races"]
  t1spec["T00001 ItemDef.Model · MobDef.Model"] --> modelref["model id reference"]

  tools -.-> extract["asset-extractor manifest"]
  extract -.-> raw["raw .3DC / .ANI / textures"]
  raw -.-> conv["3DC mesh converter"]
  raw -.-> convani["ANI clip converter"]
  raw -.-> tex["texture → ASTC / ETC2"]
  conv -.-> mesh["Assets/Art/Models/*.asset"]
  convani -.-> clip["Assets/Art/Animations/*.anim"]
  tex -.-> mat["URP Mobile Lit materials"]
  mesh -.-> prefab["Assets/Prefabs/Characters/{Human,Elf,Vail,Deatheye}.prefab"]
  clip -.-> prefab
  mat -.-> prefab
  races -.-> prefab
  modelref -.-> prefab
  urp["Assets/Settings/URP-Mobile.asset · T00002"] -.-> mat
  prefab -.-> pool["ObjectPool<T> consumers · T00006"]
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `data.sah` | `data.saf` | index into payload; `SAH\0` magic at offset 0 | `xxd` of first 64 bytes of `Shaiya Core Client/data.sah` |
| `Tools/SahEditor v2.22.exe` | `data.sah` / `data.saf` | reads and unpacks the archive pair | [Tools/](file:///C:/ShaiyaServer/Tools/) |
| `Tools/Shaiya File Converter V2.exe` | `.3DC` / `.ANI` payloads | converts Shaiya binary art formats | [Tools/](file:///C:/ShaiyaServer/Tools/) |
| `Map.ini` `HU/EL/BA/DE GameStartMapPos` | the four character prefab families | names the playable races in server data | [Server Files/PSM_Client/Bin/Data/Map.ini:30-33](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L30-L33) |
| `Map.ini` `MapCount = 82` | environment art scope | 82 maps, matching 82 `.svmap` files | [Server Files/PSM_Client/Bin/Data/Map.ini:29](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L29) |
| T00001 `ItemDef.Model`, `MobDef.Model` | extracted mesh identity | game data references artwork by model id | [.agents/specs/shaiya-mobile/T00001/spec.md:43-44](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L43-L44) |
| `mobile-game.md` §1 | `Assets/Art/{Textures,Models,Animations,Audio}/` | prescribes the art layout | [.agents/rules/conditional/mobile-game.md:18](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L18) |
| `mobile-game.md` §2.D | URP Mobile/Simple Lit, ASTC/ETC2, GPU instancing | prescribes shader and compression targets | [.agents/rules/conditional/mobile-game.md:59-63](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L59-L63) |
| `shaiya-mobile.yml` warning | `.meta` files matching added or moved assets | version step requires it, and this ticket moves the most assets | [.agents/config/shaiya-mobile.yml:26-28](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L26-L28) |

No runtime code edge can be evidenced: the graph contains 0 C#/Unity nodes and no art-pipeline node — [graphify-out/graph.json](file:///C:/ShaiyaServer/graphify-out/graph.json).

## 3. Callers That Must Keep Working

None found. No C# or Unity node exists in the repository, so `graphify affected` has no node to run against and nothing can call what this ticket creates. The dependencies run in both directions across unbuilt tickets:

| Ticket (unbuilt) | Direction | What it needs | Evidence |
| --- | --- | --- | --- |
| T00002 Scaffold | **upstream** — T00004 needs it | URP render pipeline asset, project settings, texture compression platform settings | [.agents/specs/shaiya-mobile/T00002/touched-files.md:24-25](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L24-L25) |
| T00001 Data Extraction | **upstream** — T00004 resolves ids against it | `ItemDef.Model`, `MobDef.Model` model references | [.agents/specs/shaiya-mobile/T00001/spec.md:43-44](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L43-L44) |
| T00003 Card UI | **downstream** — needs art T00004 does not currently scope | item icon artwork from the same archive | [.agents/specs/shaiya-mobile/T00003/context.md:40](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00003/context.md#L40) |
| T00006 Combat & World | **downstream** | character and mob prefabs to pool, spawn and animate | [.agents/specs/shaiya-mobile/ROADMAP.md:30](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L30) |
