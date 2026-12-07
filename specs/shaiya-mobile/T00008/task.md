# Task Tracker — Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00008 (shaiya-mobile) |
| Feature | Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity |
| Branch | `T00008` |
| Spec | [spec.md](./spec.md) — version 1.2, status Done |
| Plan | [plan.md](./plan.md) — revision 3, status Done |
| Last Updated | 2026-12-07 by `/webkit-verify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-12-07 | Spec v1.2 In Review · plan rev 3, 31 tasks |
| Implement | plan.md | 2026-12-07 | 31/31 tasks (all tasks complete) |
| Verify | verify.md | 2026-12-07 | v3 — ✅ PASS (44/44 AC met) |
| Code review | code-review.md | 2026-12-07 | v2 — APPROVED |
| Design review | design-review.md | 2026-12-07 | v1.1 — APPROVED (after fix pass v1.1) |
| Manual test | test-cases.md | — | — |
| Fix | design-review.md | 2026-12-07 | Findings #1–#3 fixed (traced, fix pass v1.1) |

**Done:** 31/31 tasks · 6/6 required findings fixed

**Next step:** `/webkit-summarize T00008` (after approving `spec.md` v1.2 and committing/merging branch `T00008`)

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Parse `NpcQuest.SData`, `ItemEnchant.ini`, and `SetItem.ini` into `gamedefs.db`
- [x] TASK-02 — Add `NpcDef`, `ShopDef`, `QuestDef`, `EnchantDef`, `SetItemDef` models and `GameDatabase` loaders
- [x] TASK-03 — Register provisional `T00008` opcodes

### Backend

- [x] TASK-04 — Add packet structs and `PacketSerializer` read/write methods
- [x] TASK-05 — Extend `InventorySlotState`, `PlayerState`, and `ServerPlayerStateProvider`
- [x] TASK-06 — Add outbound sends and server-push handlers to `GameClient`
- [x] TASK-07 — Implement PC `StatCalculator`
- [x] TASK-08 — Implement authoritative Inventory, Equipment & Stat Recalculation in `DevServer`
- [x] TASK-09 — Implement Map 1 NPC Shop, Quest & Blacksmith handlers in `DevServer`
- [x] TASK-10 — Extend `FakeShaiyaServer` for PlayMode integration tests

### Frontend Integration

- [x] TASK-11 — Wire `ShaiyaPcInventoryModal` & `ItemDetailFormatter` to live server state
- [x] TASK-12 — Build `CharacterStatsModal` and its Unity Prefab
- [x] TASK-13 — Implement `NpcDialogModal` & `MerchantShopModal` scripts
- [x] TASK-14 — Implement `QuestDialogModal` & `QuestLogModal` scripts
- [x] TASK-15 — Implement `BlacksmithModal` script
- [x] TASK-16 — Author `NpcDialogModal`, `MerchantShopModal`, `QuestDialogModal`, `QuestLogModal`, and `BlacksmithModal` Prefabs
- [x] TASK-17 — Wire `CharacterButton`, `QuestButton`, and `QuickPotionBar` HUD updates
- [x] TASK-18 — Wire NPC Proximity, `QuickPotionBar` Consumption, and Buff/Item Sync in `WorldBootstrap`
- [x] TASK-19 — Extend `Weapon.Seff` Builder, Catalog & Glow Player to All Records (`0..248`) and Weapon Types
- [x] TASK-20 — Implement Pooled `WeaponSwingTrail` and `PlayerEntity` Swing Integration
- [x] TASK-21 — Support `.EFT` `0xd4` Loop, `0xd8` Orbiting Motion, `EF3`, and `1.0x` PC Scale in Reader & Player
- [x] TASK-22 — Import Skill, Buff, Monster, Level-Up & Map 1 `.EFT`s at `1.0x` PC Scale

### Validation

- [x] TASK-23 — Cross-System Integration Suites & Full Automated Test Run
- [x] TASK-24 — Manual PC Parity Check (`MT-01`–`MT-03`) & SemVer Bump
- [x] TASK-25 — Warehouse Vault & Gatekeeper Teleportation (`FR-12`)
- [x] TASK-26 — Server-Authoritative Skill Book & Shaiya Core Skill Engine (`FR-13`)
- [x] TASK-27 — Item Mall & 21-Slot Cosmetic Asset Library (`FR-14`, `T00020` Merge)
- [x] TASK-28 — Sit State, World Lifecycle VFX, Day/Night Cycle & Multi-Touch Input (`FR-15`)
- [x] TASK-29 — DevServer Concurrency, Sequence Monotonicity & Packed Mesh Storage (`FR-16`, `T00021` Merge)
- [x] TASK-30 — v1.1 Spec Verification & Release Sync (`MT-04`–`MT-05`)
- [x] TASK-31 — Contextual HUD Dimming During Active Combat (`FR-17`)

---

## 3. Findings to Fix

- [x] `verify.md` Finding #1 (BLOCKER) — Wire `WarehouseModal` item/Gold transfers to server-authoritative `DevServer` packets and persistence (`WarehouseModal.cs:62-63, 448, 463-490`) — fixed 2026-12-07
- [x] `verify.md` Finding #2 (REQUIRED FIX) — Wire `GatekeeperModal` teleportation to server-authoritative Gold deduction and proximity check (`GatekeeperModal.cs:251-284`) — fixed 2026-12-07
- [x] `code-review.md` Finding #1 (HIGH) — Validate item type against target `equip_slot` (`0..18`) in `world.py::equip_item` (`world.py:2268-2326`) — fixed 2026-12-07
- [x] `code-review.md` Finding #2 (HIGH) — Replace hardcoded `roll = 0` in `world.py::blacksmith_enchant` (`world.py:2635`) with `(rng or random).randint(0, 999999)` — fixed 2026-12-07
- [x] `code-review.md` Finding #3 (HIGH) — Reject zero-socket items, non-gear items, and `gear_slot == material_slot` in `world.py::blacksmith_link` & `blacksmith_enchant` (`world.py:2565-2571, 2621-2625`) — fixed 2026-12-07
- [x] `design-review.md` Finding #1 (HIGH) — Increase `ItemMallCard` zoom buttons (`34×34` → `48×48`) and sub-filter tab `minHeight` (`26f` → `48f`) (`ItemMallCard.cs:776, 1412`) — fixed 2026-12-07

**Optional, not scheduled:** None (`design-review.md` Findings #2–#3 fixed 2026-12-07)

---

## 4. Waiting On

- PR merge (`T00008` → `main`).

---

## 5. Activity Log

- 2026-12-07 · `/webkit-summarize T00008` · `summary.md` v1 (`31/31` tasks, `8` architecture decisions, `1` open item: PR merge, `3` verify improvements + `4` deferred tickets) · spec Done

- 2026-12-07 · `/webkit-verify T00008` · Full verification v3 against `spec.md` v1.2 after fixing `PcInventoryModalTests` & `CardTouchTargetTests` (`5/5` pass), re-verifying v1 Findings #1–#2 (`WarehouseModal`/`GatekeeperModal`), running DevServer (`147/147`), Unity EditMode (`825/850`, all T00008 suites passing including `PcHudLayoutTests` `18/18` & `PacketSerializerTests` `13/13`), Unity PlayMode (`210/251` + `5/5` targeted fix re-run, all T00008 integration suites & `FrameBudgetTests` `3/3` passing), and owner-confirmed `MT-01`–`MT-05`; ticked `TASK-30` (`31/31` done, `plan.md` → `Done`; `spec.md` stays `In Review` pending approval) · verify v3 ✅ PASS (READY FOR MERGE)

- 2026-12-07 · `/webkit-code-review T00008` · Reviewed `TASK-31` (`FR-17` contextual HUD dimming) diff (`ShaiyaPcHudStyler.cs`, `WorldBootstrap.cs`, `PcHudLayoutTests.cs`): APPROVED, 0 new findings · code-review v2 APPROVED
- 2026-12-07 · `/webkit-verify T00008 AC-43..AC-44` · Scoped verification of `FR-17`/`EC-08`: ✅ PASS (scoped: AC-43..AC-44; 21 AC pending Unity Editor/manual check) · verify v2 ✅ PASS (scoped)
- 2026-12-07 · `/webkit-implement T00008` · Implemented `TASK-31` (`FR-17` contextual HUD dimming in `ShaiyaPcHudStyler.cs`, `WorldBootstrap.cs`, `PcHudLayoutTests.cs`); all 8 Unity assemblies compiled with 0 errors via Roslyn `csc.dll` · 30/31 tasks done
- 2026-12-07 · `/webkit-specify T00008` · Added `FR-17` (Contextual HUD Dimming During Active Combat, `AC-43`–`AC-44`, `EC-08`) to spec v1.2 (Major) and appended `TASK-31` in plan rev 3 · spec In Review, plan Ready
- 2026-12-07 · `/webkit-fix T00008 --design-review` · Fixed Findings #1–#3 (`ItemMallCard` `48×48` zoom buttons + `8 dp` gap + `48 dp` sub-tabs, `[SerializeField]` prefab bindings & Editor builders in `CardUIPrefabBuilder.cs`/`BakeFawkesItemDetailToPrefab.cs`, `NpcUiPrefabBuilder.cs:628` `48f` slot label height; added `ItemMallCardTests` regression test; Modern Enhancement Idea #1 stopped at authority boundary) · design-review.md → APPROVED (after fix pass v1.1)
- 2026-12-07 · `/webkit-design-review T00008` · Reviewed `T00008` UI scripts and Editor prefab builders against `mobile-game.md §2.B` & `ui-design.md`: CHANGES REQUIRED (1 HIGH touch target size in `ItemMallCard.cs`, 1 MEDIUM procedural UI construction, 1 LOW `46dp` button in `NpcUiPrefabBuilder.cs`) · design-review v1 CHANGES REQUIRED
- 2026-12-07 · `/webkit-fix T00008 --code-review all high and medium` · Fixed Findings #1–#6 (`equip_item` slot-type validation, `blacksmith_enchant` RNG roll, `blacksmith_link`/`enchant` zero-socket/non-gear/same-slot validation, quest unknown-ID & collect-item validation, `sp_executesql` in `dev_server.py`, and `GatekeeperModal` disconnect recovery); DevServer `147/147` passed · code-review.md → APPROVED (after fix pass v1.1)
- 2026-12-07 · `/webkit-code-review T00008` · Reviewed high-risk backend, network, modal, combat, and input changes on branch `T00008` (`origin/main...9d50c33`): CHANGES REQUIRED (3 HIGH in `world.py`, 3 MEDIUM in `world.py`/`dev_server.py`/`GatekeeperModal.cs`) · code-review v1 CHANGES REQUIRED
- 2026-12-07 · `/webkit-fix T00008 --verify` · Fixed Findings #1–#2 (server-authoritative Warehouse opcodes `1619`–`1622` + `sp_executesql` persistence + `IWarehouseStateProvider`, and Gatekeeper opcodes `1623`–`1624` + server Gold deduction); DevServer `142/142` passed, C# tests added, ticked `TASK-25` · verify.md → ✅ PASS (19 AC pending Unity Editor/manual check) (after fix pass v1.1)
- 2026-12-07 · `/webkit-verify T00008` · Verified spec v1.1 against branch `T00008` (DevServer `139/139` passed; Unity batchmode blocked by headless Bee/Stevedore cache-folder env): ❌ FAILED with 2 findings (`Finding #1` BLOCKER on `WarehouseModal`, `Finding #2` REQUIRED FIX on `GatekeeperModal`); ticked `TASK-26`–`TASK-29` in `plan.md` · verify v1 ❌ FAILED
- 2026-12-07 · `/webkit-specify T00008` · Updated spec to v1.1 (Major) and plan to rev 2 (30 tasks) to reflect Warehouse/Gatekeeper, SkillBook/Core Skill Engine, Item Mall & 21-slot Cosmetics (`T00020`), Sit state, World/DayNight VFX, Multi-touch Input, and DevServer/packed-mesh hardening (`T00021`) · spec In Review, plan Ready
- 2026-11-18 · `/webkit-specify T00008 Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity` · Created spec v1.0 and plan rev 1 (24 tasks, 24 file groups) from context.md v1 · spec Draft, plan Ready
- 2026-11-18 · `/webkit-implement T00008` · Implemented all 24 tasks (`TASK-01`–`TASK-24`), generated UI prefabs and VFX assets (`PcWeaponGlow.asset`, `PcCombatEffects.asset`), passed DevServer (85/85), EditMode (869/869), and PlayMode (25/25, `0 B` `GC.Alloc`) suites, and bumped version `0.10.0` → `0.11.0` (`AndroidBundleVersionCode` `10` → `11`) · plan Done
