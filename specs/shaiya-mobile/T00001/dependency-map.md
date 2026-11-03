# Dependency Map — Game Data Extraction & Mobile Client Model Bridge

| Field | Value |
| --- | --- |
| Ticket | T00001 (shaiya-mobile) |
| Context Run | v2.0 — 2026-10-25 |

## 1. Chains

```mermaid
flowchart LR
  subgraph Backend["SQL Server (PS_GameDefs)"]
    bak["Database/PS_GameDefs.bak"] --> tables["Items / Mobs / Skills / ProductList Tables"]
  end
  subgraph Pipeline["Extraction Tooling"]
    tables --> extractor["tools/data-extractor"]
  end
  subgraph Client["Unity Mobile Client (Assets/)"]
    extractor --> sqlite[("gamedefs.db (StreamingAssets)")]
    extractor --> models["C# Models (ItemDef, MobDef, SkillDef, ProductDef)"]
    sqlite --> db["GameDatabase.cs (Lookup Engine)"]
    models --> db
    db --> ui["Mobile UI / Combat Systems"]
  end
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `Database/PS_GameDefs.bak` | `PS_GameDefs Tables` | restores database records to | [Database/PS_GameDefs.bak](file:///c:/ShaiyaServer/Database/PS_GameDefs.bak) |
| `PS_GameDefs Tables` | `tools/data-extractor` | read by query batch | [.agents/specs/shaiya-mobile/T00001/plan.md:45](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/plan.md#L45) |
| `tools/data-extractor` | `Assets/StreamingAssets/gamedefs.db` | generates SQLite file | [.agents/specs/shaiya-mobile/T00001/plan.md:45](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/plan.md#L45) |
| `tools/data-extractor` | `Assets/Scripts/Data/Models/*.cs` | generates C# classes | [.agents/specs/shaiya-mobile/T00001/plan.md:48](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/plan.md#L48) |
| `Assets/StreamingAssets/gamedefs.db` | `Assets/Scripts/Data/GameDatabase.cs` | loaded into cache by | [.agents/specs/shaiya-mobile/T00001/plan.md:49](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/plan.md#L49) |
| `Assets/Scripts/Data/Models/*.cs` | `Assets/Scripts/Data/GameDatabase.cs` | typed return objects | [.agents/specs/shaiya-mobile/T00001/spec.md:47](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L47) |

## 3. Callers That Must Keep Working

None found.
