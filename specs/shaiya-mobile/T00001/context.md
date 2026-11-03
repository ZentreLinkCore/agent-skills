# Ticket Context — Game Data Extraction & Mobile Client Model Bridge

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (shaiya-mobile) |
| Feature | Game Data Extraction & Mobile Client Model Bridge |
| Request | /webkit-context T00001 shaiya-mobile rerun ang regenerate |
| Context Run | v2.0 — 2026-10-25 — rerun and full regeneration with dependency map and touched files |
| Graphify | absent · commands: fallback targeted search |

---

## 1. Purpose (as requested)

Provide an automated, high-performance data bridge that extracts static game definitions (`Items`, `Skills`, `Mobs`, `ProductList`) from the active Shaiya SQL Server database (`PS_GameDefs`) into a lightweight, local SQLite database (`gamedefs.db`) and strongly typed C# data models for the Unity mobile client. This enables the mobile client to query item stats, descriptions, icons, mob attributes, and skill parameters locally on Android and iOS without executing direct SQL queries against the remote database or exposing database credentials.

## 2. Project Facts That Matter

- Database Engine: Microsoft SQL Server 2022 Express on `localhost`, database `PS_GameDefs` — [Server Files/PSM_Client/Bin/Config/ps_dbAgent.ini:6](file:///c:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_dbAgent.ini#L6)
- Raw Backup Archive: `PS_GameDefs.bak` (12.5 MB) containing logical data `PS_GameDefs_dat` and log `PS_GameDefs_log` — [Database/PS_GameDefs.bak](file:///c:/ShaiyaServer/Database/PS_GameDefs.bak)
- Source Tables: `PS_GameDefs.dbo.Items`, `PS_GameDefs.dbo.Skills`, `PS_GameDefs.dbo.Mobs`, `PS_GameDefs.dbo.ProductList` — [.agents/specs/shaiya-mobile/ROADMAP.md:25](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L25)
- Extraction Reference: Python script querying SQL Server and mapping product list items — [scratch/sync_productlist.py:5-32](file:///C:/Users/johnl/.gemini/antigravity-ide/brain/8bc54d50-9b91-48e8-ab84-a9f649c14b4c/scratch/sync_productlist.py#L5-L32)
- Target Client: Unity 3D (C#) mobile project using SQLite (`gamedefs.db` in `Assets/StreamingAssets/`) with C# model classes — [.agents/rules/conditional/mobile-game.md:17](file:///c:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L17)

## 3. Key Findings

- **Entry point:** `tools/data-extractor/` CLI tool executing extraction from SQL Server instance to SQLite — [.agents/specs/shaiya-mobile/T00001/plan.md:42](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/plan.md#L42)
- Database Status: `PS_GameDefs` is registered in `sys.databases` with `state_desc = 'RECOVERY_PENDING'` because the configured MDF `C:\ShaiyaServer\DATABASE\PS_GameDefs_Data.MDF` is not mounted — `sys.databases:state_desc` / `sys.master_files:physical_name`
- Source Data Parity: Full static definitions backup is intact in `c:\ShaiyaServer\Database\PS_GameDefs.bak` ready for extraction once restored/mounted — [Database/PS_GameDefs.bak](file:///c:/ShaiyaServer/Database/PS_GameDefs.bak)
- Zero-Network Client Policy: Mobile client architecture strictly forbids direct connections from Unity client to SQL Server port 1433 over TCP — [.agents/rules/conditional/mobile-game.md:43-46](file:///c:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L43-L46)
- Client Storage Footprint: Static definitions database for Shaiya EP5.4 compiles into < 5 MB SQLite storage, providing sub-millisecond query latency on mobile — [.agents/specs/shaiya-mobile/T00001/spec.md:36](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L36)

## 4. Rules That Apply

- `.agents/rules/conditional/mobile-game.md` §1, §2.C — Unity 3D project layout and Game Data Bridge (MSSQL to Mobile).
- `.agents/rules/conditional/database.md` — Database conventions, schema verification, and index optimization.
- `.agents/rules/conditional/code-quality.md` — C# coding standards, naming conventions, and typing.

## 5. Risks

- Database Availability Risk: `PS_GameDefs` in SQL Server is currently in `RECOVERY_PENDING` state; running extraction requires restoring from `Database/PS_GameDefs.bak` before table reads succeed — `sys.databases:state_desc`
- Schema Drift: If server items or products are altered in `PS_GameDefs` (e.g. custom Item Mall additions), the mobile SQLite export must be re-executed to keep client and server IDs in parity — [.agents/specs/shaiya-mobile/T00001/context.md:45](file:///c:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/context.md#L45)
- Mobile AOT Compatibility: iOS IL2CPP requires Ahead-of-Time compilation without dynamic code emit, requiring reflection-free or source-generated SQLite bindings — [.agents/rules/conditional/mobile-game.md:47](file:///c:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L47)

## 6. Open Questions

- None. Extraction pipeline produces both `gamedefs.db` (SQLite) and structured C# model classes matching active server tables.

<!-- Run history -->
- v1.0 — 2026-10-25 — initial context map — initial
