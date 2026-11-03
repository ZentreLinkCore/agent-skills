# Touched Files — Game Data Extraction & Mobile Client Model Bridge

| Field | Value |
| --- | --- |
| Ticket | T00001 (shaiya-mobile) |
| Context Run | v2.0 — 2026-10-25 |

## 1. Modify

None.

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `tools/data-extractor/` | Extraction pipeline CLI tooling querying MSSQL and compiling SQLite | `Test-Path tools/data-extractor` → False |
| `Assets/StreamingAssets/gamedefs.db` | Local mobile SQLite database file containing static definitions | `Test-Path Assets/StreamingAssets/gamedefs.db` → False |
| `Assets/Scripts/Data/Models/ItemDef.cs` | Strongly-typed C# model for item definitions | `Test-Path Assets/Scripts/Data/Models/ItemDef.cs` → False |
| `Assets/Scripts/Data/Models/MobDef.cs` | Strongly-typed C# model for monster definitions | `Test-Path Assets/Scripts/Data/Models/MobDef.cs` → False |
| `Assets/Scripts/Data/Models/SkillDef.cs` | Strongly-typed C# model for skill definitions | `Test-Path Assets/Scripts/Data/Models/SkillDef.cs` → False |
| `Assets/Scripts/Data/Models/ProductDef.cs` | Strongly-typed C# model for Item Mall product definitions | `Test-Path Assets/Scripts/Data/Models/ProductDef.cs` → False |
| `Assets/Scripts/Data/GameDatabase.cs` | In-memory lookup cache and query provider for Unity client | `Test-Path Assets/Scripts/Data/GameDatabase.cs` → False |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `Database/PS_GameDefs.bak` | Full static definitions database backup (Items, Mobs, Skills, ProductList) | Authoritative source data for game definitions — [Database/PS_GameDefs.bak](file:///c:/ShaiyaServer/Database/PS_GameDefs.bak) |
| `Server Files/PSM_Client/Bin/Config/ps_dbAgent.ini` | SQL Server instance and connection reference (`127.0.0.1`) | Server DB host configurations — [Server Files/PSM_Client/Bin/Config/ps_dbAgent.ini:6](file:///c:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Config/ps_dbAgent.ini#L6) |
| `scratch/sync_productlist.py` | Query syntax and column ordering for `PS_GameDefs.dbo.ProductList` | Field mappings for Item Mall product extraction — [scratch/sync_productlist.py:5-32](file:///C:/Users/johnl/.gemini/antigravity-ide/brain/8bc54d50-9b91-48e8-ab84-a9f649c14b4c/scratch/sync_productlist.py#L5-L32) |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `Server Files/PSM_Client/Bin/` | Server binaries (`ps_game.exe`, `ps_login.exe`, `sdev.dll`) must not be modified |
| `Server Files/PSM_Client/Bin/Config/` | Production server configuration INI files must remain unaltered |
| `Database/*.bak` | Immutable server reference backups must not be overwritten |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `Assets/Tests/Data/DataParityTests.cs` | new | Parity verification between MSSQL row counts and SQLite table rows, plus sub-millisecond lookup latency |
