# Implementation Plan — Game Data Extraction & Mobile Client Model Bridge

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00001 |
| Feature Name | Game Data Extraction & Mobile Client Model Bridge |
| Specification | `.agents/specs/shaiya-mobile/T00001/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 1 |
| Created Date | 2026-10-25 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile` (Unity 3D / C# Mobile MMORPG Client) |
| Source Database | Microsoft SQL Server (`localhost`, `PS_GameDefs`) |
| Client Storage | SQLite 3 (`gamedefs.db`) + C# Models |
| Rules | `.agents/rules/conditional/mobile-game.md`, `.agents/rules/conditional/database.md` |

---

## 2. Reuse Map

| Artifact / Pattern | Source | Decision |
| :--- | :--- | :--- |
| Parsec C# App | `scratch/ParsecApp/` | REUSE database connection patterns |
| Database Schema | `PS_GameDefs` (MSSQL) | MIRROR columns for Items, Mobs, Skills, ProductList |
| Unity SQLite Bridge | Native SQLite C# wrapper | CREATE `GameDatabase.cs` for sub-millisecond local queries |

---

## 3. Plan Tasks

### Preparation
- [x] **TASK-01:** Create directory layout for extraction tools (`tools/data-extractor/`) and client data (`Assets/Scripts/Data/Models/`, `Assets/StreamingAssets/`). Covers FR-01.

### Data Extraction Pipeline
- [x] **TASK-02:** Implement extraction script/tool querying `PS_GameDefs.dbo.Items`, `PS_GameDefs.dbo.Mobs`, `PS_GameDefs.dbo.Skills`, and `PS_GameDefs.dbo.ProductList`, generating `gamedefs.db` (SQLite) and structured JSON caches. Covers FR-01, FR-02, FR-03, FR-04, AC-01, AC-03.

### Client Data Models & Local Lookup
- [x] **TASK-03:** Create strongly typed C# data models (`ItemDef.cs`, `MobDef.cs`, `SkillDef.cs`, `ProductDef.cs`) with XML documentation and serialization attributes. Covers FR-05.
- [x] **TASK-04:** Implement `GameDatabase.cs` providing high-performance in-memory cache and indexed lookup methods (`GetItem`, `GetMob`, `GetSkill`, `GetProduct`). Covers FR-05, AC-02.

### Validation & Verification
- [x] **TASK-05:** Run automated verification asserting 100% row match between MSSQL `PS_GameDefs` and SQLite `gamedefs.db`, testing latency of item lookups. Covers AC-01, AC-02, AC-03.
