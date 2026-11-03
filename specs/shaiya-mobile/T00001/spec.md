# Feature Specification — Game Data Extraction & Mobile Client Model Bridge

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00001 |
| Feature Name | Game Data Extraction & Mobile Client Model Bridge |
| Created Date | 2026-10-25 |
| Specification Version | 1.0 |
| Status | Done |

---

## 1. Overview

- **What is being built:** A CLI extraction utility and C# data layer that exports Shaiya static game definitions (`Items`, `Mobs`, `Skills`, `ProductList`) from MSSQL `PS_GameDefs` into a high-performance local SQLite database (`gamedefs.db`) and corresponding C# model classes for Unity 3D.
- **Problem it solves:** Mobile clients cannot and must not connect directly to SQL Server database instances due to network latency, cellular packet drop, security vulnerabilities, and platform connection limits.
- **Why this feature exists:** Mobile game players require instant, lag-free UI rendering for item tooltips, inventory cards, mob information, and skill descriptions without waiting for round-trip network queries.

---

## 2. Objective

### Main Goals
1. Provide automated extraction of `Items`, `Mobs`, `Skills`, and `ProductList` from `PS_GameDefs`.
2. Generate an optimized SQLite database schema with indexes on primary lookup keys (`(Type, TypeId)`, `MobID`, `(SkillID, SkillLevel)`).
3. Produce strongly typed C# model classes ready to be compiled directly into the Unity mobile project.

### Expected Outcome
The Unity mobile project can query any item, mob, or skill definition locally on Android/iOS in under 1 millisecond using native SQLite C# bindings.

### Success Criteria
- Extraction executes cleanly via a one-step command.
- Generated SQLite file size is under 5 megabytes.
- 100% of rows from `PS_GameDefs.dbo.Items`, `PS_GameDefs.dbo.Mobs`, and `PS_GameDefs.dbo.Skills` are captured without data truncation.

---

## 3. Functional Requirements

- **FR-01 (Item Extraction):** The extractor must query `PS_GameDefs.dbo.Items` and populate `item_defs` in SQLite with columns: `Type`, `TypeId`, `ItemName`, `ReqLevel`, `ReqStr`, `ReqDex`, `ReqRec`, `ReqInt`, `ReqWis`, `ReqLuc`, `ReqGrade`, `ItemType`, `Attack`, `Defense`, `Resist`, `Weight`, `BuyPrice`, `SellPrice`, `SlotCount`, `Speed`, `Range`, `Icon`, `Model`.
- **FR-02 (Mob Extraction):** The extractor must query `PS_GameDefs.dbo.Mobs` and populate `mob_defs` with: `MobID`, `MobName`, `Level`, `HP`, `SP`, `MP`, `Grade`, `Attribute`, `Attack`, `Defense`, `Magic`, `Exp`, `Model`.
- **FR-03 (Skill Extraction):** The extractor must query `PS_GameDefs.dbo.Skills` and populate `skill_defs` with: `SkillID`, `SkillLevel`, `SkillName`, `ReqLevel`, `TypeShow`, `TypeAttack`, `CastTime`, `CoolTime`, `UseHP`, `UseSP`, `UseMP`, `Range`, `Damage`, `Description`, `Icon`.
- **FR-04 (ProductList Extraction):** The extractor must query `PS_GameDefs.dbo.ProductList` and populate `product_defs` with: `ProductCode`, `ItemType`, `ItemTypeID`, `ItemCount`, `BuyCost`.
- **FR-05 (C# Data Bridge):** Generate corresponding C# classes (`ItemDef.cs`, `MobDef.cs`, `SkillDef.cs`, `ProductDef.cs`, `GameDatabase.cs`) adhering to Unity C# conventions with indexed lookup methods (`GetItem(byte type, byte typeId)`, `GetMob(short mobId)`, `GetSkill(short skillId, byte level)`).

---

## 4. Acceptance Criteria

- **AC-01 (Complete Row Parity):**
  - *Given* the active `PS_GameDefs` database in SQL Server,
  - *When* the extractor runs,
  - *Then* the row count of `item_defs` in SQLite matches `SELECT COUNT(*) FROM PS_GameDefs.dbo.Items`.

- **AC-02 (Sub-millisecond Local Lookup):**
  - *Given* the extracted `gamedefs.db` loaded in Unity C#,
  - *When* calling `GameDatabase.GetItem(1, 1)` or custom item IDs,
  - *Then* the matching `ItemDef` object is returned in < 2ms with all attributes matching the server definitions.

- **AC-03 (Indexed SQLite Schema):**
  - *Given* the generated SQLite database,
  - *When* inspecting schema indexes,
  - *Then* unique indexes exist on `item_defs(Type, TypeId)`, `mob_defs(MobID)`, and `skill_defs(SkillID, SkillLevel)`.

---

## 5. Technical Design

```text
Tools/DataExtractor (C# CLI / Powershell)
  ├── 1. Connects to MSSQL Server: localhost; Database: PS_GameDefs
  ├── 2. Creates SQLite Database: Assets/StreamingAssets/gamedefs.db
  ├── 3. Executes batch reads with SqlDataReader
  ├── 4. Inserts into SQLite with transaction batching
  └── 5. Generates C# Models: Assets/Scripts/Data/Models/*.cs
```

---

## 6. Security & Validation

- No credentials or IP addresses are hardcoded into the compiled client binary.
- The extraction tool operates strictly at build/asset-pipeline time.
- All text strings (Item names, descriptions) are sanitized and encoded in UTF-8.

<!-- Changelog -->
- 2026-10-25 · Minor: Review findings recorded — /webkit-fix T00001 --code-review (run v1.1): Findings #1–#2 fixed (DELETE journal mode for mobile bundle, removed test stub).
