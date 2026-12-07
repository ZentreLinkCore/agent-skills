# Implementation Plan — Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00008 |
| Feature Name | Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity |
| Specification | `.agents/specs/shaiya-mobile/T00008/spec.md` |
| Based on Spec Version | 1.2 |
| Plan Revision | 3 |
| Created Date | 2026-11-18 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile` — Unity 6 LTS / C# client (`shaiya-mobile/`, git branch `T00008` from `main` at `0.10.0`) |
| Backend | Authoritative binary TCP protocol via `tools/DevServer/dev_server.py` + `world.py` and `Assets/Tests/Shared/FakeShaiyaServer.cs` (provisional opcodes in `opcodes.json` matching `ps_game.exe`) |
| Frontend | Unity C# modules (`Core`, `Data`, `Formats`, `Network`, `Entities`, `Input`, `UI`, `Combat`, `Editor/World`); Prefab-first `[SerializeField]` modals under `Assets/Resources/UI/` |
| HTTP client | N/A — binary TCP through `GameClient` (`Assets/Scripts/Network/GameClient.cs`) |
| State | `PlayerState` + `ServerPlayerStateProvider` (`Assets/Scripts/Network/State/`) implementing `IPlayerStateProvider` & `IInventoryActionHandler` |
| Database conventions | Read-only SQLite `Assets/StreamingAssets/gamedefs.db` via `GameDatabase` (`Assets/Scripts/Data/GameDatabase.cs`); snake_case SQL columns, PascalCase C# models |
| Design system | Shaiya PC reskinned HUD (`ShaiyaPcHudStyler.cs`) + Editor-authored Prefabs (`PcInventoryModalBuilder.cs` pattern) |
| Reference implementation | `Assets/Scripts/Network/PacketSerializer.cs` + `GameClient.cs` (T00005/T00006 packets); `Assets/Editor/World/PcInventoryModalBuilder.cs` (authored UI prefab); `Assets/Combat/PcCombatEffectPlayer.cs` (pooled VFX) |
| Checks | Unity Editor console: `0` errors, `0` warnings from project scripts; `FrameBudgetTests` `0 B` `GC.Alloc` |
| Tests | `pwsh -File tools/run-tests.ps1 -Platform Both` (`-Fast` / `-Filter <Name>` while iterating) · `python3 -m unittest discover -s tools/DevServer -p "test_*.py"` |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Opcodes table | `context.md v1` — `OpcodeTable.cs:8-56`, `opcodes.json` | 31 existing entries (`Login..SkillCastReject`) | EXTEND — add inventory, stats, shop, quest, blacksmith, buff opcodes |
| Packet structs & serializer | `context.md v1` — `PacketSerializer.cs:387-760` | `InventoryUpdate`, `ResourceUpdate`, `PlayerInfoUpdate` | EXTEND — add new packet structs + extend `InventoryUpdate` with `Quality`, `EnchantLevel`, `Gems` |
| `GameClient` dispatch | `context.md v1` — `GameClient.cs:38-126` | `SendAndWait` + `OnPacket` dispatch | EXTEND — add inventory/shop/quest/blacksmith send methods & server-push events |
| `PlayerState` & `ServerPlayerStateProvider` | `context.md v1` — `PlayerState.cs:8-147`, `ServerPlayerStateProvider.cs:11-41` | Local-only `IInventoryActionHandler` | EXTEND — route mutations via `GameClient` + store `Stats` & `QuestJournal` |
| Static data bridge (`gamedefs.db`) | `context.md v1` — `GameDatabase.cs:20-113` | `item_defs`, `mob_defs`, `skill_defs`, `product_defs` | EXTEND — add `npc_defs`, `npc_shop_items`, `quest_defs`, `enchant_defs`, `set_item_defs` |
| PC data models | `context.md v1` — `ls Assets/Scripts/Data/Models/` | `ItemDef`, `MobDef`, `ProductDef`, `SkillDef` | CREATE — `NpcDef.cs`, `ShopDef.cs`, `QuestDef.cs`, `EnchantDef.cs`, `SetItemDef.cs` (nothing covers NPC/Quest/Enchant/Set data) |
| PC `NpcQuest.SData` & INI exporter | `context.md v1` — `grep -rn "NpcQuest\|ItemEnchant" tools/` | Only `Map1NpcLabels.cs` comment | CREATE — `tools/DevServer/npc_quest_parser.py` (no parser exists on disk) |
| `ShaiyaPcInventoryModal` & `ItemDetailFormatter` | `context.md v1` — `ShaiyaPcInventoryModal.cs:625-718`, `ItemDetailFormatter.cs:10-50` | Prefab-driven bag/equip UI + stat formatter | EXTEND — server confirmation feedback, QuickSlot bind, Enchant/Quality/Lapis/Set tooltips |
| `QuickPotionBar` & `MobileInputManager.QuickSlot` | `context.md v1` — `QuickPotionBar.cs:202-205`, `MobileInputManager.cs:338-347` | Publishes `QuickSlot` with zero subscribers | EXTEND — wire `WorldBootstrap` QuickSlot handler + cooldown + count sync |
| Character Stats & NPC/Shop/Quest/Blacksmith UI | `context.md v1` — `ls Assets/Prefabs/UI/Cards/ Assets/Resources/UI/` | Only `ShaiyaPcInventoryModal.prefab`, `DeathRespawnPopup.prefab`, `LoadingOverlay.prefab` | CREATE — `CharacterStatsModal`, `NpcDialogModal`, `MerchantShopModal`, `QuestDialogModal`, `QuestLogModal`, `BlacksmithModal` + Prefabs + Editor builder (nothing covers these screens) |
| Map 1 NPC labels | `context.md v1` — `Map1NpcLabels.cs:4-160` | 204 Map 1 NPC positions, models, titles, names | REUSE — resolves NPC display names and coordinates |
| `PcWeaponGlowBuilder` / `Catalog` / `Player` | `context.md v1` — `PcWeaponGlowBuilder.cs:16-61`, `PcWeaponGlowCatalog.cs:31-45`, `PcWeaponGlowPlayer.cs:51-269` | Supports records `1..90`, `blend == 0` only, single login `EnchantLevel` | EXTEND — import records `0..248` (`blend 0,3`), per-item enchant, all weapon mounts |
| Weapon swing trails | `context.md v1` — `grep -rn "WeaponTrail\|TrailRenderer" Assets/Scripts/` | None | CREATE — `Assets/Scripts/Combat/WeaponSwingTrail.cs` (pooled melee ribbon trail) |
| `ShaiyaEftReader`, `PcCombatEffectsBuilder`, `PcCombatEffectPlayer` | `context.md v1` — `ShaiyaEftReader.cs:40-112`, `PcCombatEffectsBuilder.cs:18-156`, `PcCombatEffectPlayer.cs:95-250` | Linear `.EFT` only (`0xd4=0, 0xd8=0`), 3 sequences, `0.22f` mount cap | EXTEND — support `0xd4=1` loop, `0xd8=1..3` orbit, `EF3`, all skill/buff/monster/Map-1 `.EFT`s, `1.0x` PC scale |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `tools/DevServer/npc_quest_parser.py` **(new)** | Create | TASK-01 | FR-05, FR-06, FR-07, FR-08, NFR-03 |
| 2 | `Assets/StreamingAssets/gamedefs.db` | Modify | TASK-01 | FR-05, FR-06, FR-07, FR-08, NFR-03 |
| 3 | `Assets/Scripts/Data/Models/{NpcDef,ShopDef,QuestDef,EnchantDef,SetItemDef}.cs` **(new)** | Create | TASK-02 | FR-02, FR-03, FR-05, FR-06, FR-07, FR-08 |
| 4 | `Assets/Scripts/Data/GameDatabase.cs` | Modify | TASK-02 | FR-05, FR-06, FR-07, FR-08, NFR-03 |
| 5 | `Assets/Scripts/Network/OpcodeTable.cs` & `Assets/Resources/Network/opcodes.json` | Modify | TASK-03 | FR-01..FR-08, FR-11 |
| 6 | `Assets/Scripts/Network/PacketSerializer.cs` | Modify | TASK-04 | FR-01..FR-08, FR-11 |
| 7 | `Assets/Scripts/UI/State/IPlayerStateProvider.cs` | Modify | TASK-05 | FR-01, FR-02, FR-03 |
| 8 | `Assets/Scripts/Network/State/PlayerState.cs` & `ServerPlayerStateProvider.cs` | Modify | TASK-05 | FR-01, FR-02, FR-03, FR-07 |
| 9 | `Assets/Scripts/Network/GameClient.cs` | Modify | TASK-06 | FR-01..FR-08, FR-11, NFR-05 |
| 10 | `Assets/Scripts/Combat/StatCalculator.cs` **(new)** | Create | TASK-07 | FR-03, FR-08 |
| 11 | `tools/DevServer/world.py` & `tools/DevServer/dev_server.py` | Modify | TASK-08, TASK-09 | FR-01..FR-08, NFR-01 |
| 12 | `Assets/Tests/Shared/FakeShaiyaServer.cs` | Modify | TASK-10 | FR-01..FR-08, NFR-01, NFR-05 |
| 13 | `Assets/Scripts/UI/Components/ItemDetailFormatter.cs` | Modify | TASK-11 | FR-02, FR-08 |
| 14 | `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs` | Modify | TASK-11 | FR-01, FR-02, FR-04, NFR-05 |
| 15 | `Assets/Scripts/Combat/CharacterStatsModal.cs` **(new)** + `Assets/Resources/UI/CharacterStatsModal.prefab` **(new)** | Create | TASK-12 | FR-03, NFR-04 |
| 16 | `Assets/Scripts/Combat/{NpcDialogModal,MerchantShopModal,QuestDialogModal,QuestLogModal,BlacksmithModal}.cs` **(new)** | Create | TASK-13, TASK-14, TASK-15 | FR-05, FR-06, FR-07, FR-08, NFR-04, NFR-05 |
| 17 | `Assets/Editor/World/NpcUiPrefabBuilder.cs` **(new)** + `Assets/Resources/UI/{NpcDialogModal,MerchantShopModal,QuestDialogModal,QuestLogModal,BlacksmithModal}.prefab` **(new)** | Create | TASK-16 | FR-05, FR-06, FR-07, FR-08, NFR-04 |
| 18 | `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` & `Assets/Scripts/UI/Hud/QuickPotionBar.cs` | Modify | TASK-17 | FR-03, FR-04, FR-07 |
| 19 | `Assets/Scripts/Combat/WorldBootstrap.cs` (NPC, QuickPotionBar, Stats, VFX hooks) | Modify | TASK-18 | FR-04, FR-05, FR-09, FR-11, NFR-02 |
| 20 | `Assets/Scripts/UI/Screens/PcWeaponGlowCatalog.cs`, `PcWeaponGlowPlayer.cs`, `Assets/Editor/World/PcWeaponGlowBuilder.cs`, `Assets/Resources/PcWeaponGlow.asset` | Modify | TASK-19 | FR-09, NFR-02 |
| 21 | `Assets/Scripts/Combat/WeaponSwingTrail.cs` **(new)** & `Assets/Scripts/Entities/PlayerEntity.cs` | Create / Modify | TASK-20 | FR-10, NFR-02 |
| 22 | `Assets/Scripts/Formats/ShaiyaEftReader.cs`, `Assets/Scripts/Combat/PcCombatEffectCatalog.cs`, `PcCombatEffectPlayer.cs`, `Assets/Editor/World/PcCombatEffectsBuilder.cs`, `Assets/Resources/PcCombatEffects.asset` | Modify | TASK-21, TASK-22 | FR-11, NFR-02 |
| 23 | EditMode, PlayMode, and DevServer Test Suites (`Assets/Tests/**`, `tools/DevServer/test_*.py`) | Create / Modify | TASK-23 | SC-01..SC-05, AC-01..AC-30 |
| 24 | `CHANGELOG.md` & `ProjectSettings/ProjectSettings.asset` | Modify | TASK-24 | NFR-04 (SemVer bump) |

---

## 4. Phase 1 — Preparation

- **Goal:** Export PC NPC/Quest/Shop/Enchant/Set data into `gamedefs.db`, define `Data` models and `GameDatabase` queries, and lock the provisional opcode table.
- **Exit check:** `GameDatabase` loads all 9 SQLite tables in `< 500 ms` and `OpcodeTableTests` passes.

- [x] **TASK-01 — Parse `NpcQuest.SData`, `ItemEnchant.ini`, and `SetItem.ini` into `gamedefs.db`**
  - **Files:** `tools/DevServer/npc_quest_parser.py` **(new)** (Create), `Assets/StreamingAssets/gamedefs.db` (Modify)
  - **Change:** Implement Python parser reading `Shaiya Core Stable v1.4/Server Files/PSM_Client/Bin/Data/{NpcQuest.SData,ItemEnchant.ini,SetItem.ini}` and writing `npc_defs`, `npc_shop_items`, `quest_defs`, `enchant_defs`, and `set_item_defs` tables into `gamedefs.db`.
  - **Test:** `tools/DevServer/test_world.py` — asserts Map 1 Merchant/Blacksmith/Quest counts, `ItemEnchant.ini` `WeaponStep05 == 41` / `800000` at `Step04`, and non-empty `set_item_defs`.
  - **Covers:** FR-05, FR-06, FR-07, FR-08, NFR-03
  - **Depends on:** None
  - **Done when:** Parser runs cleanly on PC files and `test_world.py` passes.

- [x] **TASK-02 — Add `NpcDef`, `ShopDef`, `QuestDef`, `EnchantDef`, `SetItemDef` models and `GameDatabase` loaders**
  - **Files:** `Assets/Scripts/Data/Models/{NpcDef,ShopDef,QuestDef,EnchantDef,SetItemDef}.cs` **(new)** (Create), `Assets/Scripts/Data/GameDatabase.cs` (Modify)
  - **Change:** Add immutable data models and O(1) dictionary loaders (with native `sqlite3` fallback matching `GameDatabase.LoadWithNativeSqlite`) for `npc_defs`, `npc_shop_items`, `quest_defs`, `enchant_defs`, and `set_item_defs`.
  - **Test:** `Assets/Tests/EditMode/Data/GameDatabaseTests.cs` (Modify/Create) — asserts `TryGetNpc`, `GetShopItems`, `TryGetQuest`, `GetEnchantBonus`, and `TryGetSetItem` load in `< 500 ms` without errors.
  - **Covers:** FR-02, FR-03, FR-05, FR-06, FR-07, FR-08, NFR-03
  - **Depends on:** TASK-01
  - **Done when:** `GameDatabaseTests` passes in EditMode.

- [x] **TASK-03 — Register provisional `T00008` opcodes**
  - **Files:** `Assets/Scripts/Network/OpcodeTable.cs` (Modify), `Assets/Resources/Network/opcodes.json` (Modify)
  - **Change:** Add `ItemUseRequest`, `ItemMoveRequest`, `ItemEquipRequest`, `ItemUnequipRequest`, `ItemDropRequest`, `ItemActionReject`, `PlayerStatsUpdate`, `NpcBuyRequest`, `NpcSellRequest`, `NpcRepairRequest`, `QuestAcceptRequest`, `QuestCompleteRequest`, `QuestAbandonRequest`, `QuestStateUpdate`, `BlacksmithLinkRequest`, `BlacksmithExtractRequest`, `BlacksmithEnchantRequest`, `BlacksmithResult`, `EntityBuffState`, `NpcActionReject` (`1537..1618`, `"provisional": true`).
  - **Test:** `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` (Modify) — asserts all `OpcodeNames.All` entries resolve from `opcodes.json`.
  - **Covers:** FR-01..FR-08, FR-11
  - **Depends on:** None
  - **Done when:** `OpcodeTableTests` passes in EditMode.

---

## 5. Phase 2 — Backend (Protocol, State, Stat Calculator, `DevServer` & `FakeShaiyaServer`)

- **Goal:** Build and test the full server-authoritative packet serialization, `PlayerState` / `GameClient`, PC stat calculator, `DevServer`, and `FakeShaiyaServer` before touching UI screens.
- **Exit check:** All Network EditMode tests (`PacketSerializerTests`, `StatCalculatorTests`) and Python `DevServer` tests (`test_dev_server.py`, `test_world.py`) pass.

- [x] **TASK-04 — Add packet structs and `PacketSerializer` read/write methods**
  - **Files:** `Assets/Scripts/Network/PacketSerializer.cs` (Modify)
  - **Change:** Extend `InventoryUpdatePacket` with `Quality` (`short`), `EnchantLevel` (`byte`), and `Gems` (`byte[6]`), and add `ItemMoveRequestPacket`, `ItemEquipRequestPacket`, `ItemUnequipRequestPacket`, `ItemUseRequestPacket`, `ItemDropRequestPacket`, `ItemActionRejectPacket`, `PlayerStatsUpdatePacket`, `NpcBuyRequestPacket`, `NpcSellRequestPacket`, `NpcRepairRequestPacket`, `QuestAcceptRequestPacket`, `QuestCompleteRequestPacket`, `QuestAbandonRequestPacket`, `QuestStateUpdatePacket`, `BlacksmithLinkRequestPacket`, `BlacksmithExtractRequestPacket`, `BlacksmithEnchantRequestPacket`, `BlacksmithResultPacket`, `EntityBuffStatePacket`, `NpcActionRejectPacket`.
  - **Test:** `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` (Modify) — round-trips every new struct and verifies malformed/truncated payloads return `false`.
  - **Covers:** FR-01..FR-08, FR-11
  - **Depends on:** TASK-03
  - **Done when:** `PacketSerializerTests` passes in EditMode.

- [x] **TASK-05 — Extend `InventorySlotState`, `PlayerState`, and `ServerPlayerStateProvider`**
  - **Files:** `Assets/Scripts/UI/State/IPlayerStateProvider.cs` (Modify), `Assets/Scripts/Network/State/PlayerState.cs` (Modify), `Assets/Scripts/Network/State/ServerPlayerStateProvider.cs` (Modify)
  - **Change:** Add `Quality`, `EnchantLevel`, and `Gems` (`byte` fields `Gem1..Gem6`) to `InventorySlotState` (preserving 3-arg constructor overload for existing callers); add `PlayerStatsState` and `QuestJournalState` to `PlayerState`; wire `ServerPlayerStateProvider` `MoveBagSlot`/`EquipFromBag`/`UnequipToBag`/`UseBagItem`/`DropBagItem` to delegate outbound sends via registered `GameClient` callbacks instead of mutating local lists unilaterally.
  - **Test:** `Assets/Tests/EditMode/Network/PlayerStateTests.cs` **(new)** (Create) + `Assets/Tests/PlayMode/Network/StateBridgeTests.cs` (Modify) — verifies extended slot equality, stats/quest state application, and outbound dispatch.
  - **Covers:** FR-01, FR-02, FR-03, FR-07
  - **Depends on:** TASK-04
  - **Done when:** `PlayerStateTests` and `StateBridgeTests` pass.

- [x] **TASK-06 — Add outbound sends and server-push handlers to `GameClient`**
  - **Files:** `Assets/Scripts/Network/GameClient.cs` (Modify)
  - **Change:** Add `SendItemMove`, `SendItemEquip`, `SendItemUnequip`, `SendItemUse`, `SendItemDrop`, `SendNpcBuy`, `SendNpcSell`, `SendNpcRepair`, `SendQuestAccept`, `SendQuestComplete`, `SendQuestAbandon`, `SendBlacksmithLink`, `SendBlacksmithExtract`, `SendBlacksmithEnchant`; handle `PlayerStatsUpdate`, `QuestStateUpdate`, `ItemActionReject`, `BlacksmithResult`, `EntityBuffState`, `NpcActionReject` in `OnPacket` with events and disconnect cleanup.
  - **Test:** `Assets/Tests/PlayMode/Network/WorldPacketFlowTests.cs` (Modify) — asserts round-trip events, rejection callbacks, and clean disconnect cancel.
  - **Covers:** FR-01..FR-08, FR-11, NFR-05
  - **Depends on:** TASK-05
  - **Done when:** `WorldPacketFlowTests` passes in PlayMode.

- [x] **TASK-07 — Implement PC `StatCalculator`**
  - **Files:** `Assets/Scripts/Combat/StatCalculator.cs` **(new)** (Create)
  - **Change:** Pure C# static calculator computing base stats + equipped `ItemDef` bonuses + `EnchantDef` (`ItemEnchant.ini`) + Lapis (`Gem1..Gem6`) + `SetItemDef` (`SetItem.ini`) bonuses (`STR..LUC`, `PhysAtkMin/Max`, `MagAtkMin/Max`, `PhysDef`, `MagDef`, `HPMax`, `MPMax`, `SPMax`) with requirement validation helpers (`CanEquip`).
  - **Test:** `Assets/Tests/EditMode/Combat/StatCalculatorTests.cs` **(new)** (Create) — verifies `+5` weapon attack (`+41`), Lapis stats, SetItem thresholds, and `ReqLevel`/`Country`/class/stat requirement gates.
  - **Covers:** FR-03, FR-08
  - **Depends on:** TASK-02
  - **Done when:** `StatCalculatorTests` passes in EditMode.

- [x] **TASK-08 — Implement authoritative Inventory, Equipment & Stat Recalculation in `DevServer`**
  - **Files:** `tools/DevServer/world.py` (Modify), `tools/DevServer/dev_server.py` (Modify)
  - **Change:** Add authoritative per-session bag/equipment/gold state loaded on `EnterCharacterRequest` (including `Quality`, `Craftname[18:20]`, `Gem1..Gem6`); handle `ItemMoveRequest` (swap/merge), `ItemEquipRequest` (PC requirement checks + swap), `ItemUnequipRequest` (full-bag check), `ItemUseRequest` (consume + HP/MP/SP restore), and `ItemDropRequest`; recalculate stats and push `InventoryUpdate`, `PlayerStatsUpdate`, `ResourceUpdate`, and `ItemActionReject`.
  - **Test:** `tools/DevServer/test_dev_server.py` (Modify) — tests Move/Merge, Equip/Unequip/FullBag, Use potion HP restore, Drop, and invalid slot/requirement rejections.
  - **Covers:** FR-01, FR-02, FR-03, FR-04, NFR-01
  - **Depends on:** TASK-01, TASK-04
  - **Done when:** `test_dev_server.py` passes.

- [x] **TASK-09 — Implement Map 1 NPC Shop, Quest & Blacksmith handlers in `DevServer`**
  - **Files:** `tools/DevServer/world.py` (Modify), `tools/DevServer/dev_server.py` (Modify)
  - **Change:** Load `npc_defs`/`npc_shop_items`/`quest_defs`/`enchant_defs` via `npc_quest_parser.py`; enforce `<= 7.5 m` proximity & alive checks; handle `NpcBuyRequest`, `NpcSellRequest`, `NpcRepairRequest` (single + all), `QuestAcceptRequest`, mob-kill quest progress hooks in `WorldSession.cast`, `QuestCompleteRequest`, `QuestAbandonRequest`, `BlacksmithLinkRequest`, `BlacksmithExtractRequest`, and `BlacksmithEnchantRequest` (`ItemEnchant.ini` probabilities & bonuses).
  - **Test:** `tools/DevServer/test_world.py` (Modify) — tests Buy/Sell/Repair, Quest accept/kill/turn-in/abandon, Lapis link/duplicate-guard/extract, `+0..+20` enchant, and `> 7.5 m` proximity rejection.
  - **Covers:** FR-05, FR-06, FR-07, FR-08, NFR-01
  - **Depends on:** TASK-08
  - **Done when:** `test_world.py` passes.

- [x] **TASK-10 — Extend `FakeShaiyaServer` for PlayMode integration tests**
  - **Files:** `Assets/Tests/Shared/FakeShaiyaServer.cs` (Modify)
  - **Change:** Add scriptable handlers and assertions for inventory mutations, stats push, NPC shop/quest/blacksmith requests, and rejection overrides (`ForceRejectReason`, `ForceEnchantOutcome`, `DropNpcRequests`).
  - **Test:** Exercised by TASK-23 PlayMode suites (`InventoryFlowTests`, `NpcInteractionFlowTests`, `BlacksmithFlowTests`).
  - **Covers:** FR-01..FR-08, NFR-01, NFR-05
  - **Depends on:** TASK-06
  - **Done when:** `FakeShaiyaServer` compiles cleanly with existing PlayMode tests green.

---

## 6. Phase 3 — Frontend Integration (UI Modals, World Hooks & PC VFX Parity)

- **Goal:** Wire Inventory/Stats/QuickPotionBar, build Prefab-first NPC/Shop/Quest/Blacksmith UIs, and complete full `Weapon.Seff`, `WeaponSwingTrail`, and `.EFT` VFX parity.
- **Exit check:** All EditMode & PlayMode tests for UI, NPCs, Combat, and PC VFX (`0 B` GC) pass.

- [x] **TASK-11 — Wire `ShaiyaPcInventoryModal` & `ItemDetailFormatter` to live server state**
  - **Files:** `Assets/Scripts/UI/Components/ItemDetailFormatter.cs` (Modify), `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs` (Modify)
  - **Change:** Display `+EnchantLevel`, `Quality`, socketed Lapis (`Gem1..Gem6`), and active `SetItem` bonus in `ItemDetailFormatter`; update `ShaiyaPcInventoryModal` to lock action buttons while awaiting server confirmation, react to `ItemActionReject`, add QuickSlot assignment for consumables, and sync 3D equipment/glow on server `InventoryUpdate`.
  - **Test:** `Assets/Tests/PlayMode/Combat/PcInventoryModalTests.cs` (Modify) — verifies server-backed Equip/Unequip/Use/Move/Drop, enhanced tooltip strings, and rejection feedback.
  - **Covers:** FR-01, FR-02, FR-04, NFR-05
  - **Depends on:** TASK-05, TASK-06
  - **Done when:** `PcInventoryModalTests` passes in PlayMode.

- [x] **TASK-12 — Build `CharacterStatsModal` and its Unity Prefab**
  - **Files:** `Assets/Scripts/Combat/CharacterStatsModal.cs` **(new)** (Create), `Assets/Resources/UI/CharacterStatsModal.prefab` **(new)** (Create)
  - **Change:** Create Prefab-first `[SerializeField]` `CharacterStatsModal` rendering character name, level, class, faction, `STR..LUC`, `Phys/Mag Atk`, `Phys/Mag Def`, `HP/MP/SP`, and Gold from `PlayerState.Stats`, authored via Editor builder.
  - **Test:** `Assets/Tests/PlayMode/Combat/CharacterStatsModalTests.cs` **(new)** (Create) — verifies prefab loads and updates values immediately on `PlayerStatsUpdate`.
  - **Covers:** FR-03, NFR-04
  - **Depends on:** TASK-05, TASK-07
  - **Done when:** `CharacterStatsModalTests` passes in PlayMode.

- [x] **TASK-13 — Implement `NpcDialogModal` & `MerchantShopModal` scripts**
  - **Files:** `Assets/Scripts/Combat/NpcDialogModal.cs` **(new)** (Create), `Assets/Scripts/Combat/MerchantShopModal.cs` **(new)** (Create)
  - **Change:** Implement `[SerializeField]` Prefab-first `NpcDialogModal` (NPC face, name/title, greeting, role buttons) and `MerchantShopModal` (Buy tab from `GameDatabase.GetShopItems`, Sell tab from `PlayerState.Bag`, Repair / Repair All, Gold readout, in-flight lock).
  - **Test:** `Assets/Tests/EditMode/Combat/NpcShopModalTests.cs` **(new)** (Create) — validates role button visibility, Buy/Sell affordability gating, and Repair cost formatting.
  - **Covers:** FR-05, FR-06, NFR-04, NFR-05
  - **Depends on:** TASK-02, TASK-06
  - **Done when:** `NpcShopModalTests` passes in EditMode.

- [x] **TASK-14 — Implement `QuestDialogModal` & `QuestLogModal` scripts**
  - **Files:** `Assets/Scripts/Combat/QuestDialogModal.cs` **(new)** (Create), `Assets/Scripts/Combat/QuestLogModal.cs` **(new)** (Create)
  - **Change:** Implement `[SerializeField]` Prefab-first `QuestDialogModal` (available/in-progress/completable quests, reward choice, Accept/Turn-in) and `QuestLogModal` (active quests, objective counters, Abandon button, `"No active quests"` empty state).
  - **Test:** `Assets/Tests/EditMode/Combat/QuestModalTests.cs` **(new)** (Create) — verifies quest status transitions, reward selection, and empty state.
  - **Covers:** FR-07, NFR-04, NFR-05
  - **Depends on:** TASK-02, TASK-06
  - **Done when:** `QuestModalTests` passes in EditMode.

- [x] **TASK-15 — Implement `BlacksmithModal` script**
  - **Files:** `Assets/Scripts/Combat/BlacksmithModal.cs` **(new)** (Create)
  - **Change:** Implement `[SerializeField]` Prefab-first `BlacksmithModal` with 3 tabs (**Lapis Link**, **Lapis Extract**, **Lapisia Enchant `+0..+20`**), PC success rate & gold display from `GameDatabase.GetEnchantBonus`, socket slot picker (`0..5`), duplicate Lapis pre-check, and `BlacksmithResult` feedback.
  - **Test:** `Assets/Tests/EditMode/Combat/BlacksmithModalTests.cs` **(new)** (Create) — verifies tab switching, `+0..+20` rate/cost preview, duplicate Lapis block, and in-flight lock.
  - **Covers:** FR-08, NFR-04, NFR-05
  - **Depends on:** TASK-02, TASK-06
  - **Done when:** `BlacksmithModalTests` passes in EditMode.

- [x] **TASK-16 — Author `NpcDialogModal`, `MerchantShopModal`, `QuestDialogModal`, `QuestLogModal`, and `BlacksmithModal` Prefabs**
  - **Files:** `Assets/Editor/World/NpcUiPrefabBuilder.cs` **(new)** (Create), `Assets/Resources/UI/{NpcDialogModal,MerchantShopModal,QuestDialogModal,QuestLogModal,BlacksmithModal}.prefab` **(new)** (Create)
  - **Change:** Build PC-styled Prefabs using `staging/Interface/` sprites (`store.png`, `quest.png`, `rapis_button*.png`, `repair_button*.png`, `talk_button.png`, `NpcFace`) with `>= 48dp` touch targets and wired `[SerializeField]` references (also generates `CharacterStatsModal.prefab`).
  - **Test:** `Assets/Tests/EditMode/Combat/WorldSceneTests.cs` (Modify) — asserts all 6 new UI Prefabs exist in `Resources/UI/` with valid non-null `[SerializeField]` bindings.
  - **Covers:** FR-03, FR-05, FR-06, FR-07, FR-08, NFR-04
  - **Depends on:** TASK-12, TASK-13, TASK-14, TASK-15
  - **Done when:** Builder runs cleanly and `WorldSceneTests` passes.

- [x] **TASK-17 — Wire `CharacterButton`, `QuestButton`, and `QuickPotionBar` HUD updates**
  - **Files:** `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` (Modify), `Assets/Scripts/UI/Hud/QuickPotionBar.cs` (Modify)
  - **Change:** Attach `CharacterStatsModal.Toggle(hud)` to `CharacterButton` and `QuestLogModal.Toggle(hud)` to `QuestButton` in `ShaiyaPcHudStyler.StyleMenuButtons`; add icon sprite binding + zero-allocation bag count refresh to `QuickPotionBar`.
  - **Test:** `Assets/Tests/EditMode/Combat/PcHudLayoutTests.cs` (Modify) — asserts button listeners and zero-allocation `QuickPotionBar.SetCount` updates.
  - **Covers:** FR-03, FR-04, FR-07
  - **Depends on:** TASK-12, TASK-14, TASK-16
  - **Done when:** `PcHudLayoutTests` passes in EditMode.

- [x] **TASK-18 — Wire NPC Proximity, `QuickPotionBar` Consumption, and Buff/Item Sync in `WorldBootstrap`**
  - **Files:** `Assets/Scripts/Combat/WorldBootstrap.cs` (Modify)
  - **Change:** On NPC tap (`TargetIsNpc`), open `NpcDialogModal` immediately at `<= 6.0 m` or auto-approach to `4.5 m`, auto-closing if distance `> 7.5 m` or dead; subscribe to `MobileInputManager.QuickSlot` with `1.0 s` cooldown and `ItemUseRequest`; sync `PlayerState.Changed` to `QuickPotionBar`, 3D equipment, and per-item `Equipment[5].EnchantLevel` in `LateUpdate`; trigger `levelup.EFT` and active buff `.EFT`s on server updates.
  - **Test:** `Assets/Tests/PlayMode/Combat/NpcInteractionFlowTests.cs` **(new)** (Create) — verifies proximity open, auto-approach, out-of-range close, and QuickSlot cooldown/consume.
  - **Covers:** FR-04, FR-05, FR-09, FR-11, NFR-02
  - **Depends on:** TASK-06, TASK-16, TASK-17
  - **Done when:** `NpcInteractionFlowTests` passes in PlayMode.

- [x] **TASK-19 — Extend `Weapon.Seff` Builder, Catalog & Glow Player to All Records (`0..248`) and Weapon Types**
  - **Files:** `Assets/Editor/World/PcWeaponGlowBuilder.cs` (Modify), `Assets/Scripts/UI/Screens/PcWeaponGlowCatalog.cs` (Modify), `Assets/Scripts/UI/Screens/PcWeaponGlowPlayer.cs` (Modify), `Assets/Resources/PcWeaponGlow.asset` (Modify)
  - **Change:** Import all `249` `Weapon.Seff` records (`0..248`), add `Blend == 3` material support (`PcCombatEffectsBuilder.Blend`), lift `type < 16` limit in `PcWeaponGlowCatalog`, verify dual-wield (`Type 5`), bow/crossbow (`Type 13/14`), staff (`Type 12`), and 1H/2H weapon mount orientation in `PcWeaponGlowPlayer`, and regenerate `PcWeaponGlow.asset`.
  - **Test:** `Assets/Tests/EditMode/Combat/PcWeaponGlowTests.cs` (Modify) + `Assets/Tests/PlayMode/Combat/PcWeaponGlowFlowTests.cs` (Modify) — asserts all `249` records import, dual-wield/bow/staff glow placement, and `0 B` `GC.Alloc`.
  - **Covers:** FR-09, NFR-02
  - **Depends on:** TASK-18
  - **Done when:** `PcWeaponGlowTests` and `PcWeaponGlowFlowTests` pass.

- [x] **TASK-20 — Implement Pooled `WeaponSwingTrail` and `PlayerEntity` Swing Integration**
  - **Files:** `Assets/Scripts/Combat/WeaponSwingTrail.cs` **(new)** (Create), `Assets/Scripts/Entities/PlayerEntity.cs` (Modify)
  - **Change:** Implement pre-allocated ribbon mesh trail (`sword00.dds` / `swordB00.dds`) driven by `PlayerEntity.TriggerAttack` active swing windows for melee weapon types (`1..10, 15`), emitting zero triangles for bows/crossbows (`13, 14`) or empty hands.
  - **Test:** `Assets/Tests/EditMode/Combat/WeaponSwingTrailTests.cs` **(new)** (Create) — asserts melee trail vertex emission, zero emission for bows/unarmed, and `0 B` `GC.Alloc` after warmup.
  - **Covers:** FR-10, NFR-02
  - **Depends on:** TASK-19
  - **Done when:** `WeaponSwingTrailTests` passes in EditMode.

- [x] **TASK-21 — Support `.EFT` `0xd4` Loop, `0xd8` Orbiting Motion, `EF3`, and `1.0x` PC Scale in Reader & Player**
  - **Files:** `Assets/Scripts/Formats/ShaiyaEftReader.cs` (Modify), `Assets/Scripts/Combat/PcCombatEffectCatalog.cs` (Modify), `Assets/Scripts/Combat/PcCombatEffectPlayer.cs` (Modify)
  - **Change:** Parse `EF3` fields (`0x150`/`0x154`) and scene loop (`0xd4 in {0,1}`) + orbiting/circular motion (`0xd8 in {1,2,3}`) fields into `PcEffectEmitterData`; update `PcCombatEffectPlayer.Emitter` to support continuous looping (until explicit `StopLoop` for buffs/environment) and orbiting trajectories with pre-allocated pooled meshes (`0 B` `GC.Alloc`).
  - **Test:** `Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs` (Modify) — asserts `0xd4=1` loop persistence/stop, `0xd8 in 1..3` circular trajectories, and `0 B` `GC.Alloc`.
  - **Covers:** FR-11, NFR-02
  - **Depends on:** None
  - **Done when:** `PcCombatEffectsTests` passes in EditMode.

- [x] **TASK-22 — Import Skill, Buff, Monster, Level-Up & Map 1 `.EFT`s at `1.0x` PC Scale**
  - **Files:** `Assets/Editor/World/PcCombatEffectsBuilder.cs` (Modify), `Assets/Resources/PcCombatEffects.asset` (Modify)
  - **Change:** Remove `0xd4`/`0xd8` rejection throw in `PcCombatEffectsBuilder.ConvertSequence`; restore `MountSummon.Emitters[0].EmitterScale = 1.0f` (`PcCombatEffectsBuilder.cs:41`); import skill, buff, monster, `levelup.EFT`, and Map 1 (`A1_world.EFT` / `B1_world.EFT`) sequences into `PcCombatEffects.asset` and verify all `638` staged `.EFT` files parse without error.
  - **Test:** `Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs` (Modify) + `Assets/Tests/PlayMode/Combat/SpearImpactFlowTests.cs` (Modify) — asserts all `638` `.EFT` files parse, `MountSummon.Emitters[0].EmitterScale == 1.0f`, and skill/buff/levelup playback works in world.
  - **Covers:** FR-11, NFR-02
  - **Depends on:** TASK-21
  - **Done when:** `PcCombatEffectsBuilder.Build()` completes cleanly and tests pass.

---

## 7. Phase 4 — Validation

- **Goal:** Run cross-system PlayMode flows, verify `0 B` per-frame `GC.Alloc`, execute full automated suites, complete manual parity verification, and apply the SemVer bump.
- **Exit check:** Full `EditMode`, `PlayMode`, and `DevServer` suites pass with `0` failures and `FrameBudgetTests` `0 B` `GC.Alloc`.

- [x] **TASK-23 — Cross-System Integration Suites & Full Automated Test Run**
  - **Files:** `Assets/Tests/PlayMode/Combat/{InventoryFlowTests,BlacksmithFlowTests,PcVfxParityFlowTests}.cs` **(new)** (Create), `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` (Modify)
  - **Change:** Add end-to-end PlayMode flows (`FakeShaiyaServer` + `WorldBootstrap`) covering Inventory/Stats/QuickPotionBar, Merchant/Quest/Blacksmith `+0..+20` + Lapis, and non-spear glow/trail/`.EFT` parity; run full EditMode, PlayMode, and DevServer suites (`pwsh -File tools/run-tests.ps1 -Platform Both` + `python3 -m unittest discover -s tools/DevServer -p "test_*.py"`).
  - **Test:** All automated EditMode, PlayMode (`FrameBudgetTests` `0 B` `GC.Alloc`), and DevServer tests pass.
  - **Covers:** SC-01..SC-05, AC-01..AC-30
  - **Depends on:** TASK-10, TASK-11, TASK-18, TASK-19, TASK-20, TASK-22
  - **Done when:** Full EditMode, PlayMode, and DevServer suites report 0 failures.

- [x] **TASK-24 — Manual PC Parity Check (`MT-01`–`MT-03`) & SemVer Bump**
  - **Files:** `CHANGELOG.md` (Modify), `ProjectSettings/ProjectSettings.asset` (Modify)
  - **Change:** Verify `MT-01`–`MT-03` in Unity Editor against `DevServer` and `Shaiya Core PC`, then bump `bundleVersion` (`0.10.0` → `0.11.0`) and append `CHANGELOG.md` per `conditional/versioning.md`.
  - **Test:** None — release metadata & manual parity check (`MT-01`–`MT-03`).
  - **Covers:** NFR-04, MT-01..MT-03
  - **Depends on:** TASK-23
  - **Done when:** `MT-01`–`MT-03` confirmed and `CHANGELOG.md` / `ProjectSettings.asset` updated.

- [x] **TASK-25 — Warehouse Vault & Gatekeeper Teleportation (`FR-12`)**
  - **Files:** `Assets/Scripts/Combat/{WarehouseModal,GatekeeperModal,NpcModalResponsiveScaler,NpcDialogModal}.cs`
  - **Change:** Verify/maintain `WarehouseModal` (`6×24` = `144` slots + Gold Vault), `GatekeeperModal` (Map 1 destinations + `PlayerLocomotion.Teleport`), and `NpcDialogModal` Warehouse/Gatekeeper buttons.
  - **Test:** `Assets/Tests/EditMode/` + manual `MT-04` check.
  - **Covers:** FR-12, AC-31, AC-32
  - **Depends on:** TASK-16, TASK-18
  - **Done when:** Warehouse and Gatekeeper modals operate cleanly and `AC-31`–`AC-32` pass.

- [x] **TASK-26 — Server-Authoritative Skill Book & Shaiya Core Skill Engine (`FR-13`)**
  - **Files:** `Assets/Scripts/Combat/{SkillBookModal,SkillAudioPlayer,SkillCoreCueTable,StatCalculator}.cs`, `Assets/Scripts/Network/SkillBookState.cs`, `Assets/Scripts/Data/Models/ItemDef.cs`, `tools/DevServer/{skill_book.py,skill_engine.py}`, `tools/data-extractor/Program.cs`
  - **Change:** Verify/maintain `SkillBookModal` (`SkillsButton`), `SkillBookRequest`/`SkillBookUpdate` (`sp_executesql` `SkillPoint` cost/refund), `skill_engine.py` (`DamageType 0..11`, 9×9 matrix, `fix_range == 1` buffs, toggle skills), and `ItemDef.Effect1..4` Prime/Core stat parity.
  - **Test:** `Assets/Tests/EditMode/Combat/SkillSystemParityTests.cs` + `tools/DevServer/test_skills.py`.
  - **Covers:** FR-03, FR-13, AC-08, AC-33, AC-34, AC-35
  - **Depends on:** TASK-07, TASK-08
  - **Done when:** `SkillSystemParityTests` and `test_skills.py` pass.

- [x] **TASK-27 — Item Mall & 21-Slot Cosmetic Asset Library (`FR-14`, `T00020` Merge)**
  - **Files:** `Assets/Scripts/UI/Cards/ItemMallCard.cs`, `Assets/Scripts/UI/Components/{ItemMallCharacterPreview,ItemMallPreviewLoadout,ItemMallTorchFlameEffect,ShaiyaItemIconLoader,ShaiyaSkillIconLoader}.cs`, `Assets/Scripts/Combat/{ItemMallPreviewVisualBridge,EquipVisualVisibility,LoopingCosmeticAura}.cs`, `Assets/Scripts/Data/{CosmeticCatalog,CosmeticTitleFrames}.cs`, `Assets/Scripts/Entities/{EquippedCosmeticVisuals,EquippedTitleVisual,PetFollowerVisual,WingPositionTable,PcCapeClothSimulator}.cs`
  - **Change:** Verify/maintain `13`-category `ItemMallCard`, `MallBuyRequest`/`MallPointsUpdate`/`MallMarkViewedRequest`, `21` equipment slots (`14..20` cosmetics isolated from `StatCalculator`), and identical World/Character Select rendering.
  - **Test:** `Assets/Tests/EditMode/UI/{ItemMallCardTests,CosmeticCatalogTests,CosmeticEquipmentTests,EquippedTitleVisualTests}.cs` + `Assets/Tests/PlayMode/UI/CosmeticMallFlowTests.cs`.
  - **Covers:** FR-01, FR-14, AC-02, AC-36, AC-37, AC-38
  - **Depends on:** TASK-05, TASK-11
  - **Done when:** Cosmetics EditMode/PlayMode tests and `MT-05` pass.

- [x] **TASK-28 — Sit State, World Lifecycle VFX, Day/Night Cycle & Multi-Touch Input (`FR-15`)**
  - **Files:** `Assets/Scripts/Combat/{ShaiyaWorldVfx,ShaiyaDayNightCycle}.cs`, `Assets/Scripts/Input/{WorldTapInput,VirtualJoystick,CombatActionWheel}.cs`, `Assets/Scripts/Network/{OpcodeTable,PacketSerializer,GameClient}.cs`
  - **Change:** Verify/maintain `SitRequest`/`EntitySitState`, `ShaiyaWorldVfx`, `ShaiyaDayNightCycle`, `WorldTapInput` per-touch `OverUi` tracking, `VirtualJoystick` alpha fade, and `CombatActionWheel` cooldown polish.
  - **Test:** `Assets/Tests/EditMode/Input/{WorldTapInputTests,CombatActionWheelTests,CombatActionWheelCooldownTests}.cs` + `Assets/Tests/PlayMode/Entities/PlayerSitStateTests.cs` + `Assets/Tests/PlayMode/Combat/WorldVfxTests.cs`.
  - **Covers:** FR-15, AC-39, AC-40
  - **Depends on:** TASK-06, TASK-18
  - **Done when:** Input, Sit, and WorldVfx tests pass.

- [x] **TASK-29 — DevServer Concurrency, Sequence Monotonicity & Packed Mesh Storage (`FR-16`, `T00021` Merge)**
  - **Files:** `tools/DevServer/dev_server.py`, `Assets/Scripts/Combat/{PlayerLocomotion,WorldBootstrap,PcCombatEffectCatalog}.cs`, `Assets/Editor/World/PcCombatEffectsBuilder.cs`, `Assets/Resources/PcCombatEffects.asset`
  - **Change:** Verify/maintain `127.0.0.1` default `HOST`, `_get_char_lock` + `flush_db_writes()` + `stop_listeners()` drain, monotonic `PlayerLocomotion._sequence` across `Teleport()`, `WorldBootstrap` cached terrain/unsubscribe, and GZip+Base64 packed `PcCombatEffects.asset` (`7.34 MB`).
  - **Test:** `tools/DevServer/test_dev_server.py` + `Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs`.
  - **Covers:** FR-16, AC-41, AC-42
  - **Depends on:** TASK-08, TASK-21
  - **Done when:** `test_dev_server.py` and `PcCombatEffectsTests` packed-mesh round-trip pass.

- [x] **TASK-30 — v1.1 Spec Verification & Release Sync (`MT-04`–`MT-05`)**
  - **Files:** `CHANGELOG.md` (Modify if needed)
  - **Change:** Run full verification (`/webkit-verify T00008`) against v1.1 spec and confirm manual checks `MT-04`–`MT-05`.
  - **Test:** Full EditMode, PlayMode, and DevServer suites (`0` failures).
  - **Covers:** SC-01..SC-06, AC-01..AC-42
  - **Depends on:** TASK-25..TASK-29
  - **Done when:** All v1.1 acceptance criteria verified.

- [x] **TASK-31 — Contextual HUD Dimming During Active Combat (`FR-17`)**
  - **Files:** `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` (Modify), `Assets/Scripts/Combat/WorldBootstrap.cs` (Modify)
  - **Change:** Cache a `CanvasGroup` on the non-combat utility menu group (`CharacterButton`, `InventoryButton`, `QuestButton`, `SkillsButton`, `SettingsButton`, `ItemMallButton`) in `ShaiyaPcHudStyler`, expose `SetCombatDimming(StatusHud, bool inCombat)` (`0.45f` in combat / `1.0f` idle, `interactable = true`, `blocksRaycasts = true`), and invoke it from `WorldBootstrap` on combat-state transitions (`4.0 s` idle timeout, death/respawn/teleport, or modal open) with `0 B` per-frame `GC.Alloc`.
  - **Test:** `Assets/Tests/EditMode/UI/PcHudLayoutTests.cs` (Modify) — asserts `CanvasGroup.alpha` toggles `0.45f`/`1.0f`, `interactable == true`, and vital combat HUD stays at `1.0f`.
  - **Covers:** FR-17, AC-43, AC-44, EC-08
  - **Depends on:** TASK-17, TASK-18
  - **Done when:** `PcHudLayoutTests` passes and `FrameBudgetTests` remains `0 B` `GC.Alloc`.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `InventoryFlowTests`, `PcInventoryModalTests`, `test_dev_server.py` | TASK-08, TASK-11, TASK-23 |
| AC-02 | Automated | `InventoryFlowTests`, `PlayerStateTests`, `test_dev_server.py` | TASK-05, TASK-08, TASK-23 |
| AC-03 | Automated | `PcInventoryModalTests`, `PlayerStateTests`, `test_dev_server.py` | TASK-05, TASK-08, TASK-11 |
| AC-04 | Automated | `InventoryFlowTests`, `test_dev_server.py` | TASK-08, TASK-23 |
| AC-05 | Automated | `PcInventoryModalTests`, `test_dev_server.py` | TASK-08, TASK-11 |
| AC-06 | Automated | `PacketSerializerTests`, `PlayerStateTests`, `PcInventoryModalTests` | TASK-04, TASK-05, TASK-11 |
| AC-07 | Automated | `PcInventoryModalTests` | TASK-11 |
| AC-08 | Automated | `StatCalculatorTests`, `CharacterStatsModalTests`, `test_dev_server.py` | TASK-07, TASK-08, TASK-12 |
| AC-09 | Automated | `StateBridgeTests` | TASK-05 |
| AC-10 | Automated | `NpcInteractionFlowTests` (QuickSlot flow), `InventoryFlowTests`, `PcHudLayoutTests` | TASK-17, TASK-18, TASK-23 |
| AC-11 | Automated | `NpcInteractionFlowTests`, `FrameBudgetTests` | TASK-18, TASK-23 |
| AC-12 | Automated | `NpcInteractionFlowTests` | TASK-13, TASK-18 |
| AC-13 | Automated | `NpcInteractionFlowTests` | TASK-18 |
| AC-14 | Automated | `NpcShopModalTests`, `NpcInteractionFlowTests`, `test_world.py` | TASK-09, TASK-13, TASK-23 |
| AC-15 | Automated | `NpcInteractionFlowTests`, `test_world.py` | TASK-09, TASK-13, TASK-23 |
| AC-16 | Automated | `NpcShopModalTests`, `NpcInteractionFlowTests`, `test_world.py` | TASK-09, TASK-13, TASK-23 |
| AC-17 | Automated | `QuestModalTests`, `NpcInteractionFlowTests`, `test_world.py` | TASK-09, TASK-14, TASK-23 |
| AC-18 | Automated | `NpcInteractionFlowTests`, `test_world.py` | TASK-09, TASK-14, TASK-23 |
| AC-19 | Automated | `QuestModalTests`, `NpcInteractionFlowTests`, `test_world.py` | TASK-09, TASK-14, TASK-23 |
| AC-20 | Automated | `BlacksmithModalTests`, `BlacksmithFlowTests`, `test_world.py` | TASK-09, TASK-15, TASK-23 |
| AC-21 | Automated | `BlacksmithFlowTests`, `test_world.py` | TASK-09, TASK-15, TASK-23 |
| AC-22 | Automated | `BlacksmithFlowTests`, `PcWeaponGlowFlowTests`, `test_world.py` | TASK-09, TASK-15, TASK-23 |
| AC-23 | Automated | `BlacksmithFlowTests`, `test_world.py` | TASK-09, TASK-23 |
| AC-24 | Automated | `PcWeaponGlowTests` | TASK-19 |
| AC-25 | Automated | `PcWeaponGlowFlowTests`, `PcVfxParityFlowTests` | TASK-19, TASK-23 |
| AC-26 | Automated | `WeaponSwingTrailTests`, `PcVfxParityFlowTests` | TASK-20, TASK-23 |
| AC-27 | Automated | `WeaponSwingTrailTests`, `FrameBudgetTests` | TASK-20, TASK-23 |
| AC-28 | Automated | `PcCombatEffectsTests` | TASK-21, TASK-22 |
| AC-29 | Automated + Manual | `PcCombatEffectsTests`, `PcVfxParityFlowTests`, `MT-03` | TASK-21, TASK-22, TASK-23, TASK-24 |
| AC-30 | Automated | `FrameBudgetTests`, `WorldPacketFlowTests` | TASK-06, TASK-23 |
| AC-31 | Automated + Manual | `WarehouseModal`, `MT-04` | TASK-25, TASK-30 |
| AC-32 | Automated + Manual | `test_skills.py`, `MT-04` | TASK-25, TASK-29, TASK-30 |
| AC-33 | Automated | `SkillSystemParityTests`, `test_skills.py` | TASK-26 |
| AC-34 | Automated | `SkillSystemParityTests`, `test_skills.py` | TASK-26 |
| AC-35 | Automated | `test_skills.py` | TASK-26 |
| AC-36 | Automated | `ItemMallCardTests`, `CosmeticMallFlowTests`, `test_dev_server.py` | TASK-27 |
| AC-37 | Automated | `PlayerStateTests`, `test_dev_server.py` | TASK-27 |
| AC-38 | Automated | `CosmeticEquipmentTests`, `EquippedTitleVisualTests`, `WingBehaviorTests`, `test_world.py` | TASK-27 |
| AC-39 | Automated | `PlayerSitStateTests`, `WorldVfxTests` | TASK-28 |
| AC-40 | Automated | `WorldTapInputTests` | TASK-28 |
| AC-41 | Automated | `test_dev_server.py` | TASK-29 |
| AC-42 | Automated | `PcCombatEffectsTests` | TASK-29 |
| AC-43 | Automated | `PcHudLayoutTests`, `FrameBudgetTests` | TASK-31 |
| AC-44 | Automated | `PcHudLayoutTests` | TASK-31 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `python3 tools/DevServer/npc_quest_parser.py` | After TASK-01 (already executed if regenerated during TASK-01) | `git checkout -- Assets/StreamingAssets/gamedefs.db` |
| 2 | Unity Menu: `Shaiya > Build NPC UI Prefabs`, `Shaiya > Build PC Weapon Glow`, `Shaiya > Build PC Combat Effects` | After TASK-16 / TASK-19 / TASK-22 (if not invoked in batchmode by Editor tests) | `git checkout -- Assets/Resources/` |
| 3 | `pwsh -File tools/run-tests.ps1 -Platform Both` | After TASK-23 | N/A — verification command |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-11-18 | 1.0 | Created plan | All |
| 2 | 2026-12-07 | 1.1 | Added TASK-25..TASK-30 and AC-31..AC-42 for v1.1 spec sync (Warehouse/Gatekeeper, SkillBook/Core Engine, Item Mall & Cosmetics, Sit/World/DayNight/Input, DevServer & Packed Mesh hardening) | TASK-25..TASK-30, Metadata, §8, §10 |
| 3 | 2026-12-07 | 1.2 | Added TASK-31 and AC-43..AC-44 for contextual HUD dimming during active combat (`FR-17`) | TASK-31, Metadata, §8, §10 |
