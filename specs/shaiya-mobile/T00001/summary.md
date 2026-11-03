# Ticket Summary — Game Data Extraction & Mobile Client Model Bridge

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00001 (shaiya-mobile) |
| Feature | Game Data Extraction & Mobile Client Model Bridge |
| Branch | `T00001` (base `origin/main`) |
| Spec | [spec.md](./spec.md) v1.0 — Done |
| Plan | [plan.md](./plan.md) rev 1 — Done (5/5 tasks) |
| Summary Run | v1.0 — 2026-10-25 — initial |
| Sources | spec v1.0, plan rev 1, context v2.0, task.md, verify v1.0, code-review v1.1 |

---

## 1. Feature Purpose

Automates extraction of static Shaiya EP5.4 game definitions (`Items`, `Mobs`, `Skills`, `ProductList`) from MSSQL `PS_GameDefs` into an indexed, lightweight local SQLite database (`gamedefs.db`, 3.57 MB) and structured JSON caches for Unity 3D mobile clients ([spec §1–§3](./spec.md)). Eliminates network latency, bandwidth consumption, and remote SQL connection security risks by enabling sub-millisecond, zero-allocation local item, mob, and skill lookups on Android and iOS devices ([context §1](./context.md), [spec §1–§3](./spec.md)).

## 2. Status

- **Specify:** Spec v1.0 Done · plan rev 1, 5/5 tasks ([spec.md](./spec.md), [plan.md](./plan.md))
- **Implement:** 5/5 tasks completed ([plan.md](./plan.md))
- **Verify:** ✅ PASS · 0 blockers, 0 required fixes ([verify.md](./verify.md) v1.0)
- **Code Review:** APPROVED (after fix pass v1.1) · 0 open findings ([code-review.md](./code-review.md) v1.1)
- **Fix:** 2/2 findings fixed (DELETE journal mode, removed template test stub) ([code-review.md](./code-review.md) v1.1)
- **Done:** Ready for merge ([task.md §1](./task.md))

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| [`tools/data-extractor/Program.cs`](file:///c:/ShaiyaServer/shaiya-mobile/tools/data-extractor/Program.cs) | A | backend | CLI extractor querying MSSQL and generating SQLite & JSON | planned + changed ([plan TASK-02](./plan.md)) |
| [`tools/data-extractor/data-extractor.csproj`](file:///c:/ShaiyaServer/shaiya-mobile/tools/data-extractor/data-extractor.csproj) | A | backend | Extractor project definition with SqlClient and Sqlite | planned + changed ([plan TASK-01](./plan.md)) |
| [`Assets/StreamingAssets/gamedefs.db`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/StreamingAssets/gamedefs.db) | A | database | Bundled SQLite database with indexed static definitions | planned + changed ([plan TASK-02](./plan.md)) |
| [`Assets/StreamingAssets/Data/items.json`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/StreamingAssets/Data/items.json) | A | database | Bundled JSON cache for item definitions | planned + changed ([plan TASK-02](./plan.md)) |
| [`Assets/StreamingAssets/Data/mobs.json`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/StreamingAssets/Data/mobs.json) | A | database | Bundled JSON cache for monster definitions | planned + changed ([plan TASK-02](./plan.md)) |
| [`Assets/StreamingAssets/Data/skills.json`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/StreamingAssets/Data/skills.json) | A | database | Bundled JSON cache for skill definitions | planned + changed ([plan TASK-02](./plan.md)) |
| [`Assets/StreamingAssets/Data/products.json`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/StreamingAssets/Data/products.json) | A | database | Bundled JSON cache for Item Mall product definitions | planned + changed ([plan TASK-02](./plan.md)) |
| [`Assets/Scripts/Data/Models/ItemDef.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Data/Models/ItemDef.cs) | A | frontend | Strongly typed C# item definition data model | planned + changed ([plan TASK-03](./plan.md)) |
| [`Assets/Scripts/Data/Models/MobDef.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Data/Models/MobDef.cs) | A | frontend | Strongly typed C# monster definition data model | planned + changed ([plan TASK-03](./plan.md)) |
| [`Assets/Scripts/Data/Models/SkillDef.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Data/Models/SkillDef.cs) | A | frontend | Strongly typed C# skill definition data model | planned + changed ([plan TASK-03](./plan.md)) |
| [`Assets/Scripts/Data/Models/ProductDef.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Data/Models/ProductDef.cs) | A | frontend | Strongly typed C# product definition data model | planned + changed ([plan TASK-03](./plan.md)) |
| [`Assets/Scripts/Data/GameDatabase.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Scripts/Data/GameDatabase.cs) | A | frontend | In-memory lookup cache and query provider | planned + changed ([plan TASK-04](./plan.md)) |
| [`Assets/Tests/Data/DataParityTests.cs`](file:///c:/ShaiyaServer/shaiya-mobile/Assets/Tests/Data/DataParityTests.cs) | A | tests | Unity test file covering row count and query latency | planned + changed ([plan TASK-05](./plan.md)) |
| [`tests/DataBridge.Tests/DataBridge.Tests.csproj`](file:///c:/ShaiyaServer/shaiya-mobile/tests/DataBridge.Tests/DataBridge.Tests.csproj) | A | tests | Standalone .NET 9 xUnit test runner project | changed, not planned |
| [`tests/DataBridge.Tests/DataParityTests.cs`](file:///c:/ShaiyaServer/shaiya-mobile/tests/DataBridge.Tests/DataParityTests.cs) | A | tests | Automated parity and lookup latency tests | planned + changed ([plan TASK-05](./plan.md)) |
| [`README.md`](file:///c:/ShaiyaServer/shaiya-mobile/README.md) | M | docs | Repository overview and setup documentation | changed, not planned |
| [`CHANGELOG.md`](file:///c:/ShaiyaServer/shaiya-mobile/CHANGELOG.md) | A | meta | Version tracking for release 0.1.0 | changed, not planned |
| [`.gitignore`](file:///c:/ShaiyaServer/shaiya-mobile/.gitignore) | A | meta | Ignore rules for Unity build caches and .NET artifacts | changed, not planned |

## 4. Architecture Decisions

- **Zero-Network Client Policy:** All static definition reads execute against bundled local SQLite (`gamedefs.db`), eliminating SQL Server connections over TCP from the mobile client ([spec §1, §6](./spec.md)).
- **In-Memory Pre-Indexing:** `GameDatabase.cs` preloads definitions into memory, allowing $O(1)$ dictionary lookups without runtime GC allocations in `Update()` loops ([code-review v1.0](./code-review.md)).
- **Self-Contained SQLite Bundle:** Checkpoint configured with `PRAGMA journal_mode = DELETE;` ensuring no auxiliary `-wal` or `-shm` files remain in read-only mobile assets ([code-review v1.1 #1](./code-review.md)).
- **Dual Export Pipeline:** CLI extractor writes both indexed SQLite database and formatted JSON files for flexible tooling and inspector debugging ([plan TASK-02](./plan.md)).

## 5. Important Constraints

- **Standalone SQLite Assets:** Mobile assets placed in `Assets/StreamingAssets/` must never require write access or auxiliary WAL files during execution ([code-review v1.1 #1](./code-review.md)).
- **Database Credentials Boundary:** Remote SQL Server connection strings and credentials must remain strictly inside build-time extraction tooling and never be compiled into the client binary ([spec §6](./spec.md)).
- **Server Data Parity:** Extracted row counts must maintain 100% exact parity with `PS_GameDefs` (23,366 Items, 3,684 Mobs, 7,228 Skills, 89 Products) ([spec AC-01](./spec.md)).
- **Sub-Millisecond Query Latency:** Local query lookups must execute in under 2 milliseconds ([spec AC-02](./spec.md)).

## 6. Open Items

None.

**Optional, not scheduled:** None.

## 7. Future Improvements

- **Incremental Extraction:** Add diff-based extraction mode to re-export only modified records when `PS_GameDefs` updates ([context §5](./context.md)).
- **Addressables Packaging:** Package `gamedefs.db` and JSON files into downloadable Addressables for dynamic over-the-air game definition updates without full app rebuilds ([context §2](./context.md)).
- **Source-Generated Serialization:** Implement AOT-friendly source generators for models to optimize iOS IL2CPP binary size ([context §5](./context.md)).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.0 | Done | Exact functional requirements, schema columns, and acceptance criteria |
| [plan.md](./plan.md) | rev 1 | Done | Task breakdown, technical context, and build order |
| [context.md](./context.md) | v2.0 | Approved | Database connection references, project facts, and risk map |
| [verify.md](./verify.md) | v1.0 | ✅ PASS | Verification results, AC compliance evidence, and row counts |
| [code-review.md](./code-review.md) | v1.1 | APPROVED | Security review, zero-allocation design feedback, and fix pass v1.1 |

<!-- Run history -->
- v1.0 — 2026-10-25 — initial ticket summary — Done
