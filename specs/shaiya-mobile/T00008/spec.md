# Feature Specification — Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00008 |
| Feature Name | Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity |
| Created Date | 2026-11-18 |
| Specification Version | 1.2 |
| Status | Done |

---

## 1. Overview

- **What is being built:** Server-authoritative inventory and equipment mutations (`21` equipment slots `0..20` including cosmetics, `192`/`255` bag slots) with real-time Shaiya Prime/Core Ep 5.4 stat recalculation, full Map 1 NPC interaction (quests, merchant shops, blacksmith lapis/enchantment, warehouse vault, and gatekeeper teleportation), server-authoritative Skill Book & Core skill engine (`skill_book.py`, `skill_engine.py`, audio/VFX cues), Item Mall & Cosmetic Asset Library (`T00020` merge: 13-category mall, 3D preview, pets, wings, auras, costumes, titles, weapon/shield skins), character sit/world lifecycle & day/night VFX, multi-touch input, DevServer persistence/concurrency hardening (`T00021` merge), and full Shaiya Core PC visual effects parity (`Weapon.Seff` records `0..248`, weapon swing trails, and `.EFT`/`EF3` sequences with `1.0x` PC scale and packed mesh storage).
- **Problem it solves:** Mobile inventory actions currently mutate only local memory, `QuickPotionBar` and `QuestButton`/`CharacterButton` have no handlers, Map 1 NPCs cannot open shops/quests/blacksmithing, and PC VFX cover only Spear `Weapon.Seff` glow and three linear `.EFT` sequences.
- **Why this feature exists:** Players need authoritative gear/consumable progression, town NPC loops, and faithful PC combat/weapon visual feedback on mobile with zero noticeable gameplay divergence from Shaiya Core PC.

---

## 2. Objective

### Main Goals

1. Wire `ShaiyaPcInventoryModal`, `QuickPotionBar`, and a new `CharacterStatsModal` to authoritative server packets (`ItemUse`, `ItemMove`, `ItemEquip`, `ItemDrop`, `PlayerStatsUpdate`) with Shaiya PC requirement checks and stat recalculation.
2. Enable Map 1 NPC proximity interaction for Quests (`NpcQuest.SData` accept/progress/turn-in/abandon + Quest Log), Merchant Shops (buy, sell, single/all repair), and Blacksmith services (Lapis link/extract and `+0..+20` Lapisia enchantment using `ItemEnchant.ini`).
3. Extend the PC VFX pipeline (`Weapon.Seff`, `.EFT` `0xd4`/`0xd8`/`EF3`, and weapon swing trails) across all weapon types, playable skills, buffs, monsters, and Map 1 world effects at exact `1.0x` PC scale while preserving `0 B` per-frame `GC.Alloc`.

### Expected Outcome

In `World.unity`, players can loot, move, equip, consume, potion-hotbar, and drop items with live server persistence and recalculated stats; tap any Map 1 Merchant, Blacksmith, or Quest NPC to buy/sell/repair, socket Lapis, enchant gear up to `+20`, and complete quests; and see full PC weapon glows, swing trails, and skill/buff/monster/Map 1 `.EFT` effects at `1.0x` PC scale.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Inventory & equipment actions round-trip through server authority | 100% of Move/Equip/Unequip/Use/Drop/QuickSlot actions send packets and apply server responses | `PcInventoryModalTests` + `InventoryFlowTests` + `test_dev_server.py` |
| SC-02 | Real-time stat recalculation matches PC gear, lapis, set, and enchant bonuses | Exact match for `Attack`, `Defense`, `HPMax`, `MPMax`, `SPMax`, `STR..LUC` | `StatCalculatorTests` + `test_world.py` |
| SC-03 | Map 1 Merchants, Blacksmiths, and Quests execute PC rules end-to-end | Buy/Sell/Repair, Lapis Link/Extract, Enchant `+0..+20` (`ItemEnchant.ini`), and Quest lifecycle pass | `NpcInteractionFlowTests` + `BlacksmithTests` + `test_world.py` |
| SC-04 | Full PC VFX parity across `Weapon.Seff` (`0..248`), trails, and `.EFT` (`0xd4`/`0xd8`/`EF3`) | All `249` `Weapon.Seff` records and `638` `.EFT` files parse without error; non-spear glow, trails, and `1.0x` `MountSummon` verified | `PcWeaponGlowTests` + `PcCombatEffectsTests` + `PcVfxParityFlowTests` |
| SC-05 | Gameplay loop frame allocation budget preserved | `0 B` per-frame `GC.Alloc` in `Update()`/`LateUpdate()` during combat, glow, trails, and `.EFT` playback | `FrameBudgetTests` (`3/3` pass) |
| SC-06 | Item Mall, Cosmetics, Skill Book, Warehouse, Gatekeeper & Sit State operate end-to-end | All `13` Mall categories, `21` equip slots (`14..20` cosmetics isolated from combat stats), `SkillBookModal`, `WarehouseModal`, `GatekeeperModal`, and `SitRequest`/`EntitySitState` pass | `ItemMallCardTests` + `CosmeticMallFlowTests` + `SkillSystemParityTests` + `PlayerSitStateTests` + `test_skills.py` |

---

## 3. Background and Motivation

- **Current limitation:** `ServerPlayerStateProvider` delegates `MoveBagSlot`/`EquipFromBag`/`UnequipToBag`/`UseBagItem`/`DropBagItem` directly to `PlayerState` in memory (`ServerPlayerStateProvider.cs:30-34`); `QuickPotionBar` has no `QuickSlot` subscriber; `WorldBootstrap.TryTapTarget` locks NPCs (`TargetIsNpc`) with no dialogue/shop/quest/blacksmith trigger (`WorldBootstrap.cs:898-902`); `PcWeaponGlowBuilder` imports only records `1..90` (`blend == 0`) (`PcWeaponGlowBuilder.cs:29-43`); and `PcCombatEffectsBuilder` imports 3 sequences and throws on `0xd4 != 0 || 0xd8 != 0` (`PcCombatEffectsBuilder.cs:30-42,98-99`).
- **Business or technical reason:** Consolidating `T00009`, `T00010`, and `T00020` into `T00008` avoids building separate interim packet/UI scaffolding and delivers the complete town-to-combat gameplay loop in one coherent milestone.
- **Why this solution is needed:** Extending the existing `GameClient`, `PlayerState`, `GameDatabase`, `PcWeaponGlowPlayer`, `PcCombatEffectPlayer`, and `DevServer` foundations keeps every `T00001`–`T00006` contract intact while closing all PC parity gaps.

---

## 4. Scope

### Included

- Provisional packet definitions and handlers in `OpcodeTable`, `opcodes.json`, `PacketSerializer`, `GameClient`, `FakeShaiyaServer`, and `tools/DevServer/` (`dev_server.py`, `world.py`, `skill_book.py`, `skill_engine.py`) for inventory mutations, player stats, NPC shops, quests, blacksmithing, skill book/effects/status, sit state, Item Mall (`0x2601..0x2605`), and buff/skill VFX triggers.
- Extended `InventorySlotState` and `InventoryUpdatePacket` carrying `Quality`, `EnchantLevel`, and `Gem1..Gem6` (6 Lapis sockets) across `21` equipment slots (`0..20`) and up to `255` bag slots (`192` default), plus `PlayerStatsUpdatePacket`.
- `ServerPlayerStateProvider` server-authoritative mutation wiring, `ShaiyaPcInventoryModal` live sync & enhanced tooltips (enchant/lapis/durability/set) + `EquipVisualVisibility` toggles, `QuickPotionBar` consumable binding & use, and Prefab-first `CharacterStatsModal` (`CharacterButton`).
- Static data extraction/loading into `gamedefs.db` (and `DevServer` parser) for `NpcQuest.SData` (Map 1 merchants, quests, blacksmiths, warehouse, gatekeeper), `ItemEnchant.ini`, `SetItem.ini`, and `Item.SData` `effect1..4` (`MinAtk`, `AddAtk`, `Defense`, `MagicResist`).
- Map 1 NPC proximity interaction (`NpcDialogModal`), `MerchantShopModal` (Buy/Sell/Repair), `QuestDialogModal` & `QuestLogModal` (`QuestButton`), `BlacksmithModal` (Lapis Link, Lapis Extract, Lapisia Enchant `+0..+20`), `WarehouseModal` (6 tabs × 24 = 144 vault slots + Gold Vault), and `GatekeeperModal` (Map 1 destinations + teleport), all authored as Unity Prefabs with `[SerializeField]` bindings and `NpcModalResponsiveScaler`.
- Server-authoritative Skill Book & Core Skill Engine (`SkillBookModal`, `SkillBookState`, `SkillBookRequest`/`SkillBookUpdate`, `SkillEffectEvent`, `EntityStatusUpdate`, `SkillAudioPlayer`, `SkillCoreCueTable`, `tools/DevServer/skill_book.py`, `skill_engine.py`) with Shaiya Core v1.4 timing, toggle skills, `SkillPoint` cost/refund, and Prime Ep 5.4 damage/stat parity.
- Cosmetic Asset Library & Item Mall Expansion (`T00020` merged): `CosmeticCatalog`, `CosmeticTitleFrames`, `ItemMallCard` (13-category sidebar, `ItemMallCharacterPreview`, `ItemMallPreviewLoadout`, `ItemMallPreviewVisualBridge`, `ItemMallTorchFlameEffect`, `MallPointsUpdate`/`MallBuyRequest`/`MallBuyResponse`/`MallPointsRequest`/`MallMarkViewedRequest`, My Items badge), and 3D cosmetic visuals (`EquippedCosmeticVisuals`, `EquippedTitleVisual`, `PetFollowerVisual`, `LoopingCosmeticAura`, `WingPositionTable`, `PcCapeClothSimulator`, `EquipVisualVisibility`).
- Character Sit/Stand (`SitRequest`/`EntitySitState`), World Lifecycle VFX (`ShaiyaWorldVfx` for mob kill/respawn/player resurrection), `ShaiyaDayNightCycle` (real-clock/smooth 24h cycle), multi-touch `WorldTapInput` (simultaneous joystick + camera orbit + two-finger pinch zoom), `VirtualJoystick` alpha fade, `CombatActionWheel` cooldown/icon polish, contextual HUD dimming during active combat (`ShaiyaPcHudStyler` `CanvasGroup` `0.45f` / `1.0f`), `ShaiyaItemIconLoader`/`ShaiyaSkillIconLoader`, and DevServer concurrency/shutdown hardening + monotonic `PlayerLocomotion._sequence` (`T00021` merged).
- Full `Weapon.Seff` import (`0..248`, `blend == 0` and `blend == 3`), per-item weapon glow, non-spear weapon glow alignment, pooled `WeaponSwingTrail`, `.EFT` `0xd4`/`0xd8`/`EF3` playback across playable skills, active buffs, monsters, level-up, and Map 1 environment effects, `PcCombatEffectCatalog` GZip+Base64 packed mesh storage, and exact `1.0x` PC scale (`MountSummon.Emitters[0].EmitterScale = 1.0f`).

### Not Included

- ~~Warehouse Keeper item/gold storage and Gatekeeper map teleportation~~ — **Included in v1.1** (`WarehouseModal`, `GatekeeperModal`).
- ~~`SkillsButton` skill-tree allocation modal~~ — **Included in v1.1** (`SkillBookModal`, `SkillBookRequest`/`SkillBookUpdate`).
- Social chat, party, and player-to-player trade — owned by `T00011`.
- Audio/BGM/combat SFX playback (non-skill ambient/BGM) — owned by `T00012` (`SkillAudioPlayer` covers skill cues in v1.1).
- PvP zones, Bless of Teos gauge logic, and Battlefields — owned by `T00013`.
- Settings/graphics quality presets, CDN/Addressables chunked patching, and Android/iOS build pipeline — owned by `T00014`.

---

## 5. User Flow

### Flow 1 — Authoritative Inventory, Equipment & QuickPotionBar (Player)

**Entry point:** `InventoryButton` in `StatusHud` (`ShaiyaPcHudStyler.cs:878-882`) or a slot tap in `QuickPotionBar`.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Player opens `ShaiyaPcInventoryModal` and taps a bag item, then taps `Equip` / `Use` / `Move` (+ destination slot) / `Drop` | `ServerPlayerStateProvider` sends `ItemEquipRequest` / `ItemUseRequest` / `ItemMoveRequest` / `ItemDropRequest` via `GameClient`; no irreversible local state change occurs before server confirmation | Request enters flight; UI awaits server delta |
| 2 | Server (`DevServer` / `FakeShaiyaServer`) validates ownership, slot bounds, `ReqLevel`, `Country`, class flags, and `ReqStr..ReqLuc` | Server updates bag/equipment/gold, recalculates stats (base + gear + enchant + lapis + set), and emits `InventoryUpdate`, `ResourceUpdate`, `PlayerStatsUpdate`, and `PlayerInfoUpdate` | Client `PlayerState` updates; modal, `StatusHud`, `CharacterStatsModal`, 3D armor/weapon/cape/mount, and `PcWeaponGlowPlayer` refresh |
| 3 | Player taps a `QuickPotionBar` slot (`0..7`) bound to a bag consumable (`Type 25/44/100`) | `WorldBootstrap` handles `MobileInputManager.QuickSlot`, sends `ItemUseRequest` for the bound bag slot, and enforces the `1.0 s` consumable cooldown | Server decrements count, emits `InventoryUpdate` + `ResourceUpdate`; `QuickPotionBar` updates remaining count |

**Failure paths:**

- Step 2, when requirements fail (`ReqLevel`, faction, class, stats) or bag is full on unequip: server returns `ItemActionReject` with PC reason code → client keeps previous slots unchanged and displays HUD notice (`"Cannot equip"` or `"Inventory is full"`).
- Step 3, when the bound slot count is `0` or on cooldown: client blocks send on cooldown or empty slot and shows `"Item not available"` / cooldown state.

### Flow 2 — NPC Proximity Interaction: Merchant Shop, Quests & Blacksmith (Player)

**Entry point:** Tapping a spawned Map 1 NPC in `World.unity` (`WorldBootstrap.TryTapTarget`).

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Player taps a Map 1 NPC | If distance `<= 6.0 m`, `WorldBootstrap` opens `NpcDialogModal` immediately; if `> 6.0 m`, player auto-approaches to `4.5 m` then opens `NpcDialogModal` | NPC portrait (`NpcFace`), title/name (`Map1NpcLabels`), greeting text, and available action buttons (`Shop`, `Quests`, `Blacksmith`, `Warehouse`, `Gatekeeper`, `Close`) appear |
| 2 | Player selects `Shop` on a Merchant NPC | Client loads merchant catalog from `GameDatabase` (`NpcQuest.SData`), opens `MerchantShopModal` showing `Buy` items, player bag items (`Sell`), and `Repair` / `Repair All` | Player buys (`ItemBuyRequest`), sells (`ItemSellRequest`), or repairs (`ItemRepairRequest`); Gold and bag slots update from server `InventoryUpdate` |
| 3 | Player selects `Quests` (or taps `QuestButton` on HUD for active Quest Log) | Client displays available/in-progress/completable quests for that NPC (`QuestDialogModal`); Accept (`QuestAcceptRequest`), Turn-In (`QuestCompleteRequest`), or Abandon (`QuestAbandonRequest`) sent to server | Server validates prerequisites/counts, updates quest state (`QuestStateUpdate`), grants Gold/EXP/reward items, and updates Quest Log |
| 4 | Player selects `Blacksmith` (`Luisan Xiphos`, `Dober Dwellon`, `Duke Dephill`) | `BlacksmithModal` opens with 3 tabs: **Lapis Link**, **Lapis Extract**, and **Lapisia Enchant** (`+0..+20`) showing PC rates and Gold cost (`ItemEnchant.ini`, `sysmsg-uni.txt`) | Submitting sends `BlacksmithActionRequest`; server rolls/applies link, extraction, or `+1`/`0`/`-1`/break enchant, updates `Craftname`/`Gem1..Gem6`, stats, and weapon glow |
| 5 | Player selects `Warehouse` on a Warehouse Keeper or `Gatekeeper` on a Gatekeeper NPC | `WarehouseModal` opens with 6 vault tabs (`144` slots), Deposit mode, and Gold Vault; `GatekeeperModal` lists Map 1 destinations with Gold cost | Warehouse transfers items/Gold between bag and vault; Gatekeeper deducts Gold and teleports via `PlayerLocomotion.Teleport` (`_sequence` kept monotonic) |

**Failure paths:**

- Step 1, when player is dead (`!Death.CanAct`) or moves `> 7.5 m` away while a modal is open: interaction is blocked or modal closes cleanly.
- Step 2/4, when Gold, Lapis, Lapisia, or free bag slots are insufficient: server returns rejection (`"Not enough Gold"`, `"Inventory is full"`, `"Lapis cannot be linked"`, `"Already linked with the same type lapis"`) and mutates nothing.

### Flow 3 — Full PC VFX Parity in Combat & World (Player)

**Entry point:** Equipping any enchanted weapon (`+5..+20`), swinging a melee weapon, casting skills/buffs, taking monster hits, leveling up, or entering Map 1.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Player equips any weapon (`Type 1..15` or extended `Weapon.Seff` record) with `EnchantLevel >= 5` | `WorldBootstrap.LateUpdate` passes `Equipment[5]` item enchant & type to `PcWeaponGlowPlayer` using all `Weapon.Seff` records (`0..248`, `blend 0` and `3`) | Weapon glow particles render on the held weapon mount(s) (including dual-wield both hands) matching PC colors/drift |
| 2 | Player performs basic attack or weapon skill | `PlayerEntity.TriggerAttack` activates pooled `WeaponSwingTrail` during the active swing window (`sword00.dds`/`swordB00.dds`), while `PcCombatEffectPlayer` plays `attack.EFT`, skill `.EFT`, and buff `.EFT` (including `0xd4`/`0xd8` looping/orbiting emitters) | Trail sweeps cleanly along weapon arc; skill/buff/hit/mount/level-up `.EFT` effects play at `1.0x` PC scale with `0 B` per-frame `GC.Alloc` |

**Failure paths:**

- Step 1/2, when a weapon has `EnchantLevel < 5` or an unsupported record index: `PcWeaponGlowPlayer` displays no glow and throws no exception.

### Flow 4 — Skill Book & Shaiya Core Skill Execution (Player)

**Entry point:** `SkillsButton` in `StatusHud` (`ShaiyaPcHudStyler.cs:1420`) or tapping a skill slot on `CombatActionWheel`.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Player taps `SkillsButton` to open `SkillBookModal` | `SkillBookModal` loads class skills (`MaxSkillReqLevel = 70`), category tabs, and server-synced `SkillBookState` (`SkillPoint`, learned ranks, bar slots) | Player views learned/unlearned ranks with icons (`ShaiyaSkillIconLoader`) and SP/Point requirements |
| 2 | Player taps `Learn`, `Assign`, `Clear`, or `Reset` | Client sends `SkillBookRequest` (`Learn`/`Assign`/`Clear`/`Reset`); `DevServer` (`skill_book.py`) validates `SkillPoint` cost/refund via parameterized `sp_executesql` | Server updates `Chars.SkillPoint` and sends `SkillBookUpdate`; `CombatActionWheel` slots and `SkillBookModal` refresh |
| 3 | Player casts a skill on `CombatActionWheel` | `SkillCaster` validates range, cooldown, and MP/SP; `DevServer` (`skill_engine.py`) resolves 9×9 elemental matrix & `DamageType 0..11`, emitting `DamageResult`, `SkillEffectEvent`, `EntityStatusUpdate`, and `EntityBuffState` | Client plays 3-stage `.EFT` VFX (`PcCombatEffectPlayer`) and Core audio (`SkillAudioPlayer` + `SkillCoreCueTable`) |

**Failure paths:**

- Step 2, when `SkillPoint < cost`: `skill_book.py` rejects (`@result = 3`) and leaves `SkillBookState` unchanged.
- Step 3, when moving during a cast or toggling off an active toggle skill: movement cancels in-progress cast; toggle skills remain active until toggled off, out of resources, or dead.

### Flow 5 — Item Mall & Cosmetic Customization (Player)

**Entry point:** `ItemMallCard` (HUD / SideUtilityBar) and `ShaiyaPcInventoryModal` cosmetic slots `14..20`.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Player opens `ItemMallCard` and browses `13` sidebar categories | `ItemMallCard` loads `CosmeticCatalog` + `ProductDef` (`252×252` HD icons) and renders live 3D `ItemMallCharacterPreview` (`ItemMallPreviewLoadout` + `ItemMallPreviewVisualBridge`) | Player previews Costumes, Pets, Wings, Auras, Titles, Weapon/Shield Skins, and Mounts on their character |
| 2 | Player taps `Buy` on a priced product | Client sends `MallBuyRequest(ProductCode, Quantity, CurrencyType)`; server validates DP/SP balance and first empty bag slot, deducting points and issuing `MallBuyResponse` + `InventoryUpdate` + `MallPointsUpdate` | Item lands in first empty bag slot, My Items badge increments (`UnviewedMallItemsCount`), and opening Inventory clears unviewed badge via `MallMarkViewedRequest` |
| 3 | Player equips cosmetics into slots `14..20` (`Pet`, `Costume`, `Wings`, `Aura`, `Title`, `Weapon Skin`, `Shield Skin`) | `EquippedCosmeticVisuals`, `PetFollowerVisual`, `EquippedTitleVisual`, and `LoopingCosmeticAura` attach 3D visuals; `EquipVisualVisibility` controls per-slot show/hide | Character Select (`CharacterDaisPreview`) and `World.unity` display identical equipped cosmetics with zero combat stat contribution |

**Failure paths:**

- Step 2, when DP/SP is insufficient or product is preview-only/unpriced: server returns `MallBuyResponse` error or client disables purchase button.

---

## 6. Functional Requirements

### FR-01 — Server-Authoritative Inventory Actions

- **Requirement ID:** FR-01
- **Description:** `MoveBagSlot`, `EquipFromBag`, `UnequipToBag`, `UseBagItem`, and `DropBagItem` in `ServerPlayerStateProvider` must send packets to `GameClient` rather than mutating local state unilaterally, and `PlayerState` must apply authoritative server responses.
- **Expected Behavior:**
  - `ItemMoveRequest(byte FromBag, byte FromSlot, byte ToBag, byte ToSlot)` moves/swaps or merges matching stackable items (`CountVal > 1`, max stack `CountVal`).
  - `ItemEquipRequest(byte BagSlot, byte EquipSlot)` validates target slot (`ResolveEquipSlot`, `0..20`), `ReqLevel`, `Country`, class flags, and `ReqStr..ReqLuc`; swaps with any currently equipped item; updates `Equipment` (`21` slots: `0..13` combat gear, `14..20` cosmetics) and `Bag` (up to `255` slots, `192` default).
  - `ItemUnequipRequest(byte EquipSlot, byte TargetBagSlot)` moves equipped item to first free bag slot (or specified slot); fails with `"Inventory is full"` if all bag slots are occupied.
  - `ItemUseRequest(byte BagSlot)` consumes `1` unit of consumable (`Type 25/44/100`), applies HP/MP/SP restore (`ConstHP/MP/SP`) on server, and sends `InventoryUpdate` + `ResourceUpdate`.
  - `ItemDropRequest(byte BagSlot)` removes item from bag on server confirmation.
  - Rejections return `ItemActionRejectPacket(byte Action, byte Reason, string Message)` without altering `PlayerState`.
- **Verified by:** AC-01, AC-02, AC-03, AC-04, AC-05

### FR-02 — Extended Item Slot Metadata (`Quality`, `EnchantLevel`, `Gem1..Gem6`)

- **Requirement ID:** FR-02
- **Description:** `InventorySlotState`, `InventoryUpdatePacket`, `PlayerState`, and `ItemDetailFormatter` must carry and display per-item durability (`Quality`), enchant step (`0..20`), and 6 Lapis socket slots (`Gem1..Gem6`).
- **Expected Behavior:**
  - `InventoryUpdatePacket` extends the slot payload with `short Quality`, `byte EnchantLevel`, and `byte[6] Gems` (or equivalent fixed wire layout in `PacketSerializer`) and `DevServer` populates them from `CharItems.Quality`, `CharItems.Craftname[18:20]`, and `CharItems.Gem1..Gem6`.
  - `ShaiyaPcInventoryModal` tooltip (`ItemDetailFormatter`) displays `+EnchantLevel` prefix/line, `Durability: current/max`, socketed Lapis names from `GameDatabase`, and active `SetItem` piece bonus count.
- **Verified by:** AC-06, AC-07

### FR-03 — Real-Time Stat Recalculation & `CharacterStatsModal`

- **Requirement ID:** FR-03
- **Description:** Server and client must compute character combat stats in real time whenever equipment, enchant level, Lapis sockets, set bonuses, or buffs change, and expose them via HUD `CharacterButton`.
- **Expected Behavior:**
  - Server computes base class/level stats + equipped `ItemDef` (`ConstHP/SP/MP/Str/Dex/Rec/Int/Wis/Luc`, `Effect1..Effect4` `MinAtk/AddAtk/Defense/MagicResist` per Shaiya Prime/Core Ep 5.4) + `ItemEnchant.ini` weapon/defense bonus + `Gem1..Gem6` Lapis stats + `SetItem.ini` set-piece bonuses (`2/3/4/5` pieces), skipping cosmetic slots `>= 14` (`14..20`), clamping current `HP/MP/SP` to new maxes, and sending `PlayerStatsUpdatePacket` + `ResourceUpdatePacket`.
  - Clicking `CharacterButton` (`ShaiyaPcHudStyler`) toggles a Prefab-first `CharacterStatsModal` displaying Character Name, Level, Class, Faction, STR, DEX, REC, INT, WIS, LUC, Physical/Magic Attack, Physical/Magic Defense, HP/MP/SP, and Gold.
  - Legacy `CharacterSheetCard` and `InventoryCard` continue receiving `IPlayerStateProvider.StateChanged` updates without breakage.
- **Verified by:** AC-08, AC-09

### FR-04 — `QuickPotionBar` Server Integration

- **Requirement ID:** FR-04
- **Description:** `QuickPotionBar` slots `0..7` must bind to bag consumables and execute server-validated consumption on tap.
- **Expected Behavior:**
  - `WorldBootstrap` subscribes to `MobileInputManager.Instance.QuickSlot`, resolves the bound consumable `(Type, TypeId)` in `PlayerState.Bag`, sends `ItemUseRequest`, and enforces a `1.0 s` shared consumable cooldown.
  - `QuickPotionBar.SetCount(slot, totalBagCount)` refreshes event-driven on `PlayerState.Changed` with `0 B` per-frame `GC.Alloc`.
  - Players can assign a consumable selected in `ShaiyaPcInventoryModal` to a `QuickPotionBar` slot (`0..7`), with auto-binding of starting HP/MP/SP potions on world entry if slots are unbound.
- **Verified by:** AC-10, AC-11

### FR-05 — Map 1 NPC Proximity Trigger & `NpcDialogModal`

- **Requirement ID:** FR-05
- **Description:** Tapping a Map 1 NPC in `World.unity` must trigger proximity approach (`<= 6.0 m` open / `> 6.0 m` move to `4.5 m`) and open a Prefab-first `NpcDialogModal`.
- **Expected Behavior:**
  - `NpcDefs` loaded from `gamedefs.db` (exported from `NpcQuest.SData`) map each Map 1 NPC `(Type, TypeId)` / `Map1NpcLabels` entry to its role (`Merchant`, `Blacksmith`, `Quest`, `Guard`) and greeting text.
  - `NpcDialogModal` renders NPC face (`NpcFace/*.tga`), title/name, greeting, and only the actions valid for that NPC's role (`Shop`, `Repair`, `Blacksmith`, `Quests`, `Warehouse`, `Gatekeeper`, `Close`).
  - Moving further than `7.5 m` from the NPC or dying (`Death.IsDead`) closes any open NPC modal automatically.
- **Verified by:** AC-12, AC-13

### FR-06 — Merchant Shop (Buy, Sell, Single & All Repair)

- **Requirement ID:** FR-06
- **Description:** Merchant NPCs must open a Prefab-first `MerchantShopModal` supporting server-authoritative Buy, Sell, and Repair matching Shaiya Core PC pricing and rules.
- **Expected Behavior:**
  - **Buy (`NpcBuyRequest(uint NpcEntityId, byte ShopSlot, byte Count)`):** Validates NPC is a Merchant within interaction range, item exists in that Merchant's `NpcQuest.SData` shop list, `Gold >= Buy * Count`, and free/stackable bag space exists; deducts Gold and sends `InventoryUpdate`.
  - **Sell (`NpcSellRequest(uint NpcEntityId, byte BagSlot, byte Count)`):** Validates item is sellable (`Sell > 0`), removes `Count` from bag, adds `Sell * Count` Gold, and sends `InventoryUpdate`.
  - **Repair (`NpcRepairRequest(uint NpcEntityId, byte Container, byte Slot)` with `Slot == 255` for Repair All):** Restores `Quality` to `ItemDef.Quality` on damaged equipment/bag gear and deducts Gold cost proportional to missing durability.
- **Verified by:** AC-14, AC-15, AC-16

### FR-07 — Quest Lifecycle & `QuestLogModal`

- **Requirement ID:** FR-07
- **Description:** Quest NPCs and HUD `QuestButton` must support PC Quest Accept, Progress tracking, Turn-in with reward selection, Abandon, and Quest Log inspection.
- **Expected Behavior:**
  - `NpcQuest.SData` quests (ID, name, min/max level, faction, class mask, prerequisite quest, start NPC, end NPC, kill mob targets `1..2`, collect item targets `1..3`, reward Gold/EXP/items) are loaded into `GameDatabase` and `DevServer`.
  - NPCs with available quests show an indicator and list **Accept**; in-progress quests track mob kills and bag quest items (`QuestStateUpdatePacket`); completed objectives allow **Turn-In** (with reward choice when optional rewards exist), granting Gold, EXP (`PlayerInfoUpdate`/`ResourceUpdate`), and reward items (`InventoryUpdate`).
  - Clicking `QuestButton` (`ShaiyaPcHudStyler`) opens a Prefab-first `QuestLogModal` showing active quests, objective progress (`current/required`), and **Abandon** (`QuestAbandonRequest`).
- **Verified by:** AC-17, AC-18, AC-19

### FR-08 — Blacksmith: Lapis Linking, Lapis Extraction & Lapisia Enchantment (`+0..+20`)

- **Requirement ID:** FR-08
- **Description:** Blacksmith NPCs must open a Prefab-first `BlacksmithModal` implementing PC Lapis Linking, Lapis Extraction, and `+0..+20` Weapon/Armor Enchantment per `ItemEnchant.ini`.
- **Expected Behavior:**
  - **Lapis Link (`BlacksmithLinkRequest(uint NpcEntityId, byte GearBagSlot, byte LapisBagSlot, byte HammerBagSlot)`):** Validates gear `ItemDef.Slot > 0`, free socket in `Gem1..Gem6`, `Lapis.Type == 30`, gear-type/level eligibility, no duplicate Lapis TypeID already linked (`"Already linked with the same type lapis"`), and Gold cost; server rolls success, inserts `Lapis.TypeId` into first empty `Gem1..Gem6`, consumes Lapis (+ optional hammer), deducts Gold, and recalculates stats.
  - **Lapis Extract (`BlacksmithExtractRequest(uint NpcEntityId, byte GearBagSlot, byte SocketIndex, byte HammerBagSlot)`):** Removes `Gem[SocketIndex]` (`0..5`), consumes optional extraction hammer + Gold, returns extracted Lapis on success (if bag space) or clears socket, and recalculates stats.
  - **Lapisia Enchant (`BlacksmithEnchantRequest(uint NpcEntityId, byte GearBagSlot, byte LapisiaBagSlot, byte EnchantMaterialBagSlot)`):** Validates gear `EnchantLevel < 20` and matching Weapon/Defense Lapisia (`Type == 95`), applies `ItemEnchant.ini` exact `[LapisianEnchantPercentRate]` (`WeaponStep00..20` / `DefenseStep00..20`) and `[LapisianEnchantAddValue]` (`+7..+311` Attack / `+5..+100` Absorption), consumes Lapisia + Gold, updates `Craftname[18:20]`, recalculates stats, and updates `PcWeaponGlowPlayer` if equipped.
- **Verified by:** AC-20, AC-21, AC-22, AC-23

### FR-09 — Full `Weapon.Seff` Coverage (`0..248`, All Weapon Types & `blend=3`)

- **Requirement ID:** FR-09
- **Description:** Extend `PcWeaponGlowBuilder`, `PcWeaponGlowCatalog`, `PcWeaponGlowPlayer`, and `WorldBootstrap.LateUpdate` to support all `249` `Weapon.Seff` records (`0..248`), blend mode `3`, per-weapon enchant levels, and all playable weapon types.
- **Expected Behavior:**
  - `PcWeaponGlowBuilder` imports all non-empty records `0..248` from `Weapon.Seff` supporting `Blend == 0` (`SrcAlpha / One`) and `Blend == 3` (verified on record `169`).
  - `PcWeaponGlowCatalog.RecordFor` maps standard types `1..15` (`type * 6 + min(enchant, 10) - 10`) and extended `Weapon.Seff` records (`91..248`) cleanly without rejecting valid records.
  - `WorldBootstrap.LateUpdate` reads per-item `Equipment[5].EnchantLevel` (falling back to `PlayerState.EnchantLevel` only if slot metadata is `0` on legacy login packets), binding dual-wield weapons (`Type 5`) on both `WeaponMount` hands, left-hand bows/crossbows (`Type 13/14`), staves (`Type 12`), swords/axes/maces/daggers/claws/javelins.
- **Verified by:** AC-24, AC-25

### FR-10 — Pooled Weapon Swing Trails

- **Requirement ID:** FR-10
- **Description:** Add a zero-allocation `WeaponSwingTrail` renderer attached to melee weapon mounts during attack/skill swings using PC trail textures (`sword00.dds` / `swordB00.dds`).
- **Expected Behavior:**
  - During `PlayerEntity.TriggerAttack` (and melee skill animations) for melee weapon types (`Type 1..10, 15`), `WeaponSwingTrail` emits a dynamic ribbon mesh between weapon grip and blade tip bounds over the active swing window (`~0.25 s`–`0.45 s`) using an `ObjectPool`-managed buffer (`0 B` `GC.Alloc` after warmup).
  - Ranged/caster bows/crossbows (`Type 13/14`) and unequipped hands emit no melee ribbon trail.
- **Verified by:** AC-26, AC-27

### FR-11 — Full `.EFT` Parser & Playback Parity (`0xd4`/`0xd8`/`EF3` + `1.0x` PC Scale)

- **Requirement ID:** FR-11
- **Description:** Extend `ShaiyaEftReader`, `PcCombatEffectCatalog`, `PcCombatEffectPlayer`, and `PcCombatEffectsBuilder` to import and play looping (`0xd4 == 1`), circular/orbiting (`0xd8 in {1, 2, 3}`), and `EF3` sequences across skills, buffs, monsters, level-up, and Map 1 environment effects at exact `1.0x` PC scale.
- **Expected Behavior:**
  - `PcCombatEffectsBuilder.ConvertSequence` supports `0xd4 in {0, 1}` (finite vs looping emission) and `0xd8 in {0, 1, 2, 3}` (linear + circular/orbiting motion modes around emitter origin) without throwing across all `638` staged `.EFT` files.
  - `PcCombatEffectsBuilder` removes the temporary `0.22f` cap on `MountSummon.Emitters[0].EmitterScale` (`PcCombatEffectsBuilder.cs:41`), restoring `1.0f` exact PC scale and transform parity.
  - `PcCombatEffectCatalog` uses `ISerializationCallbackReceiver` bit-exact deduplicated GZip+Base64 packed mesh storage (`m_PackedMeshesBase64`, shrinking `PcCombatEffects.asset` from `152 MB` to `7.34 MB` with `[FormerlySerializedAs]` legacy fallback) and indexes named `.EFT` sequences for playable `SkillDef` casts/hits (`Skill.SData` / `TypeEffect`), active buff auras (looping until buff expires), monster attacks, `levelup.EFT`, and Map 1 ambient `.EFT` anchors (`A1_world.EFT` / `B1_world.EFT`), all executed via pre-warmed `ObjectPool` buffers without runtime shared `.mat` `renderQueue` mutation.
- **Verified by:** AC-28, AC-29, AC-30

### FR-12 — Warehouse Vault & Gatekeeper Teleportation

- **Requirement ID:** FR-12
- **Description:** Map 1 Warehouse Keepers and Gatekeeper NPCs must open Prefab-first `WarehouseModal` and `GatekeeperModal` with `NpcModalResponsiveScaler`.
- **Expected Behavior:**
  - `WarehouseModal` provides `6` vault tabs (`I..VI`, `24` slots/tab = `144` slots), Deposit mode for player bag items, HD item icons, stack counts, and a Gold Vault (`Deposit Gold` / `Withdraw Gold`).
  - `GatekeeperModal` lists Map 1 destinations (`Beika Village`, `Keolloseu`, `Erina (Aelbeogeu)`, `Silvershadow Outpost`, `South Frontier`) with level ranges and Gold costs, deducting Gold and teleporting via `PlayerLocomotion.Teleport` while keeping `_sequence` monotonic.
- **Verified by:** AC-31, AC-32

### FR-13 — Server-Authoritative Skill Book & Shaiya Core Skill Engine

- **Requirement ID:** FR-13
- **Description:** `SkillsButton` must open `SkillBookModal` backed by `SkillBookState`, `SkillBookRequest`/`SkillBookUpdate`, `tools/DevServer/skill_book.py`, and `tools/DevServer/skill_engine.py` with Shaiya Core v1.4 parity.
- **Expected Behavior:**
  - `SkillBookModal` filters by category tabs and learned-only toggle (`MaxSkillReqLevel = 70`), renders skill icons (`ShaiyaSkillIconLoader`), and sends `SkillBookRequest` (`Learn`, `Assign`, `Clear`, `Reset`); `skill_book.py` validates `Chars.SkillPoint` via parameterized `EXEC sys.sp_executesql` (`@result = 3` on insufficient points), deducts/refunds points, and syncs `SkillBookUpdate` to `CombatActionWheel`.
  - `skill_engine.py` resolves Shaiya Prime/Core Ep 5.4 9×9 elemental matrix and `DamageType 0..11`, hour-scaled buff durations (`fix_range == 1`), toggle skills, execution-time cooldowns, cast cancel on movement, and emits `SkillEffectEvent` / `EntityStatusUpdate` driving `PcCombatEffectPlayer` (3-stage Core EFT) and `SkillAudioPlayer` (`SkillCoreCueTable`).
- **Verified by:** AC-33, AC-34, AC-35

### FR-14 — Item Mall & Cosmetic Asset Library (`T00020` Merge)

- **Requirement ID:** FR-14
- **Description:** `ItemMallCard` and equipment slots `14..20` must support all `13` cosmetic categories, live 3D preview, server-authoritative purchases, and world/Character Select cosmetic rendering.
- **Expected Behavior:**
  - `ItemMallCard` loads `CosmeticCatalog` and `ProductDef` (`252×252` icons), renders `ItemMallCharacterPreview` (`ItemMallPreviewLoadout` + `ItemMallPreviewVisualBridge` + `ItemMallTorchFlameEffect`), and executes `MallBuyRequest` / `MallBuyResponse` / `MallPointsRequest` / `MallPointsUpdate` / `MallMarkViewedRequest`, placing items in first empty bag slot and updating the My Items badge (`UnviewedMallItemsCount`).
  - Equipment slots `14..20` render `PetFollowerVisual` (`14`), Costume tint (`15`), `EquippedCosmeticVisuals` wings (`16`, `WingPositionTable`), `LoopingCosmeticAura` (`17`), `EquippedTitleVisual` (`18`, static PNG / animated GIF / ornate banner / colored text via `CosmeticTitleFrames`), and Weapon/Shield skins (`19..20`, including Type `153`) identically in `World.unity` and `CharacterDaisPreview`, with `EquipVisualVisibility` toggles and zero combat stat bonus.
- **Verified by:** AC-36, AC-37, AC-38

### FR-15 — Sit State, World Lifecycle VFX, Day/Night Cycle & Multi-Touch Input

- **Requirement ID:** FR-15
- **Description:** Support character sit/stand synchronization, world lifecycle VFX, smooth 24-hour day/night lighting, and simultaneous multi-touch input.
- **Expected Behavior:**
  - `GameClient.SendSitRequest(bool)` sends `SitRequest` and receives `EntitySitState` to animate sitting/standing in world.
  - `ShaiyaWorldVfx` spawns pooled mob kill, mob respawn, and player resurrection (`da_target_resurrection.eft`) effects; `ShaiyaDayNightCycle` drives Sun/Moon orbit, starfield, sky crossfade, and directional/fog lighting (synced to real clock or `720 s` cycle).
  - `WorldTapInput` tracks up to `10` independent touches (`OverUi` per touch ID on `Began`) so holding `VirtualJoystick` (with dynamic idle/active alpha fade) never blocks simultaneous camera orbit or two-finger pinch zoom.
- **Verified by:** AC-39, AC-40

### FR-16 — DevServer Persistence, Concurrency & Locomotion Sequence Hardening (`T00021` Merge)

- **Requirement ID:** FR-16
- **Description:** `DevServer` and `PlayerLocomotion` must prevent DB persistence races, shutdown data loss, LAN exposure by default, and post-teleport sequence drops.
- **Expected Behavior:**
  - `dev_server.py` defaults `HOST` to `127.0.0.1` (`SHAIYA_HOST` opt-in), uses per-character `RLock` (`_get_char_lock(cid)` → `_db_queue_cond`), runs pre-read `flush_db_writes()`, discards superseded `pos`/`vitals` writes before synchronous exit saves, detaches `player.leave()` before saving, and drains client threads + DB writes cleanly in `stop_listeners(listeners, flush_timeout=10.0)`.
  - `PlayerLocomotion.Teleport()` keeps outbound `_sequence` strictly monotonic (`_lastAppliedSequence = _sequence`), and `WorldBootstrap` caches `_cachedTerrain` and unsubscribes `VisualMeshChanged` in `OnDestroy()`.
- **Verified by:** AC-41, AC-42

### FR-17 — Contextual HUD Dimming During Active Combat

- **Requirement ID:** FR-17
- **Description:** Non-combat utility menu buttons (`CharacterButton`, `InventoryButton`, `QuestButton`, `SkillsButton`, `SettingsButton`, `ItemMallButton` / `SideUtilityBar`) must dim via `CanvasGroup` during active combat so vital combat HUD remains visually dominant without blocking access or allocating per frame.
- **Expected Behavior:**
  - `ShaiyaPcHudStyler` caches a `CanvasGroup` on the non-combat utility menu group (`alpha = 1.0f` when idle, `alpha = 0.45f` during active combat), keeping `interactable = true` and `blocksRaycasts = true` at all times so any button remains tappable.
  - Vital combat controls (`StatusHud` HP/MP/SP bars, Target Frame, `CombatActionWheel`, `QuickPotionBar`, `VirtualJoystick`) are never dimmed.
  - `WorldBootstrap` triggers `ShaiyaPcHudStyler.SetCombatDimming(StatusHud, bool inCombat)` only on combat-state transitions (entering combat on attack/skill cast/damage taken; exiting after `4.0 s` without combat activity, or immediately on death, respawn, or teleport) with `0 B` per-frame `GC.Alloc`.
  - Opening any modal restores `alpha = 1.0f` while the modal is open.
- **Verified by:** AC-43, AC-44

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Server-authoritative validation on all inventory, gold, shop, quest, and blacksmith mutations | Client never trusts local gold/item deltas; `DevServer`/`FakeShaiyaServer` validate slot bounds, ownership, proximity (`<= 7.5 m`), and integer overflow |
| NFR-02 | Performance | Zero per-frame heap allocation in world gameplay, UI HUD updates, `WeaponSwingTrail`, `PcWeaponGlowPlayer`, and `PcCombatEffectPlayer` | `0 B` `GC.Alloc` per frame in `FrameBudgetTests`; pooled VFX capped (`PcCombatEffectPlayer`: `MaxParticlesPerEmitter = 64`, `WeaponSwingTrail` fixed ring buffer) |
| NFR-03 | Scalability | Static `gamedefs.db` load time and memory footprint with NPC, Shop, Quest, SetItem, and Enchant tables added | Single read-only SQLite pass in `GameDatabase.Initialize()` `< 500 ms`; O(1) dictionary lookups |
| NFR-04 | Maintainability | Prefab-first UI (`[SerializeField]` bindings via Editor builders), clean `.asmdef` boundaries, zero procedural production UI in C# | Follows `mobile-game.md` §2.B & §2.E; `PcInventoryModalBuilder` pattern |
| NFR-05 | Reliability | Double-tap / in-flight request protection and disconnect safety | In-flight modal action buttons lock or queue cleanly; socket disconnect clears pending callbacks and preserves server state |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Extends `Network` (`OpcodeTable`, `PacketSerializer`, `GameClient`, `PlayerState`, `ServerPlayerStateProvider`), `Data` (`GameDatabase` + new models), `Combat` (`WorldBootstrap`, `ShaiyaPcInventoryModal`, `PcCombatEffectCatalog/Player`, new NPC/Quest/Shop/Blacksmith/Stats/Trail components), `Entities` (`PlayerEntity`), `Formats` (`ShaiyaEftReader`), `Editor/World` (builders + prefabs), and `tools/DevServer/` (`dev_server.py`, `world.py`).
- **Pattern followed:** Request/response & server-push packet pattern in `GameClient.cs:163-170` & `PacketSerializer.cs:387-760`; Editor prefab authoring in `PcInventoryModalBuilder.cs`; pooled mesh batching in `PcCombatEffectPlayer.cs` and `PcWeaponGlowPlayer.cs`.

| Component | Status | Path |
| --- | --- | --- |
| Network Opcodes & Packets | Extended | `Assets/Scripts/Network/{OpcodeTable,PacketSerializer,GameClient}.cs`, `Assets/Resources/Network/opcodes.json` |
| Player & Inventory State | Extended | `Assets/Scripts/Network/State/{PlayerState,ServerPlayerStateProvider}.cs`, `Assets/Scripts/UI/State/IPlayerStateProvider.cs` |
| Static Data Bridge | Extended | `Assets/Scripts/Data/GameDatabase.cs`, `Assets/Scripts/Data/Models/{NpcDef,ShopDef,QuestDef,EnchantDef,SetItemDef}.cs` **(new)** |
| Inventory & Character Stats UI | Extended / New | `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs`, `CharacterStatsModal.cs` **(new)**, `ShaiyaPcHudStyler.cs`, `QuickPotionBar.cs` |
| NPC, Shop, Quest, Blacksmith, Warehouse & Gatekeeper UI | New | `Assets/Scripts/Combat/{NpcDialogModal,MerchantShopModal,QuestDialogModal,QuestLogModal,BlacksmithModal,WarehouseModal,GatekeeperModal,NpcModalResponsiveScaler}.cs` **(new)** + Prefabs in `Assets/Resources/UI/` **(new)** |
| Skill Book & Core Skill Audio/Cues | New | `Assets/Scripts/Combat/{SkillBookModal,SkillAudioPlayer,SkillCoreCueTable}.cs`, `Assets/Scripts/Network/SkillBookState.cs` **(new)** |
| Item Mall & Cosmetics (`T00020`) | Extended / New | `Assets/Scripts/UI/Cards/ItemMallCard.cs`, `Assets/Scripts/UI/Components/{ItemMallCharacterPreview,ItemMallPreviewLoadout,ItemMallTorchFlameEffect,ShaiyaItemIconLoader,ShaiyaSkillIconLoader}.cs`, `Assets/Scripts/Combat/{ItemMallPreviewVisualBridge,EquipVisualVisibility,LoopingCosmeticAura}.cs`, `Assets/Scripts/Data/{CosmeticCatalog,CosmeticTitleFrames}.cs`, `Assets/Scripts/Entities/{EquippedCosmeticVisuals,EquippedTitleVisual,PetFollowerVisual,WingPositionTable,PcCapeClothSimulator}.cs` |
| World VFX, Day/Night, Contextual HUD & Multi-Touch Input | Extended / New | `Assets/Scripts/Combat/{ShaiyaWorldVfx,ShaiyaDayNightCycle,ShaiyaPcHudStyler}.cs`, `Assets/Scripts/Input/{WorldTapInput,VirtualJoystick,CombatActionWheel}.cs` |
| PC VFX Parity (`Seff`, `EFT`, Trails) | Extended / New | `ShaiyaEftReader.cs`, `PcCombatEffect{Catalog,Player}.cs`, `PcCombatEffectsBuilder.cs`, `PcWeaponGlow{Catalog,Player,Builder}.cs`, `WeaponSwingTrail.cs` **(new)** |
| DevServer & Test Harness | Extended | `tools/DevServer/{dev_server.py,world.py,skill_book.py,skill_engine.py,npc_quest_parser.py}`, `Assets/Tests/Shared/FakeShaiyaServer.cs` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `ShaiyaPcInventoryModal` | `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs` | Extended | Server-backed Equip/Unequip/Use/Move/Drop, enhanced tooltip (Enchant, Quality, Lapis, Set), QuickSlot bind |
| `CharacterStatsModal` | `Assets/Scripts/Combat/CharacterStatsModal.cs` **(new)** | New | Prefab modal (`CharacterButton`) showing recalculated STR..LUC, Atk/Def, HP/MP/SP, Gold |
| `NpcDialogModal` | `Assets/Scripts/Combat/NpcDialogModal.cs` **(new)** | New | Prefab modal (`Resources/UI/NpcDialogModal.prefab`) showing NPC face, greeting, role actions |
| `MerchantShopModal` | `Assets/Scripts/Combat/MerchantShopModal.cs` **(new)** | New | Prefab modal (`Resources/UI/MerchantShopModal.prefab`) for Buy, Sell, Repair, Repair All |
| `QuestDialogModal` & `QuestLogModal` | `Assets/Scripts/Combat/{QuestDialogModal,QuestLogModal}.cs` **(new)** | New | Prefab modals for NPC quest accept/turn-in and HUD `QuestButton` active quest tracking/abandon |
| `BlacksmithModal` | `Assets/Scripts/Combat/BlacksmithModal.cs` **(new)** | New | Prefab modal (`Resources/UI/BlacksmithModal.prefab`) for Lapis Link, Lapis Extract, and Lapisia Enchant `+0..+20` |
| `WarehouseModal` & `GatekeeperModal` | `Assets/Scripts/Combat/{WarehouseModal,GatekeeperModal}.cs` **(new)** | New | Prefab modals for 6-tab (`144`-slot) Warehouse + Gold Vault and Map 1 Gatekeeper teleportation |
| `SkillBookModal` | `Assets/Scripts/Combat/SkillBookModal.cs` **(new)** | New | Prefab modal (`Resources/UI/SkillBookModal.prefab`) for class skill learning, bar assignment, and reset |
| `ItemMallCard` & 3D Cosmetics | `Assets/Scripts/UI/Cards/ItemMallCard.cs` + `EquippedCosmeticVisuals` | Extended / New | `13`-category Mall, `ItemMallCharacterPreview`, `21`-slot (`14..20`) Pet/Costume/Wing/Aura/Title/Skin visuals |
| `WeaponSwingTrail` | `Assets/Scripts/Combat/WeaponSwingTrail.cs` **(new)** | New | Pooled dynamic mesh ribbon trail driven by `PlayerEntity` attack windows |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `InventorySlotState` | `Assets/Scripts/UI/State/IPlayerStateProvider.cs` | `(Type, TypeId, Count, Quality, EnchantLevel, Gem1..Gem6)` | `InventoryUpdatePacket` applied in `PlayerState` |
| `PlayerStatsState` | `Assets/Scripts/Network/State/PlayerState.cs` | `STR..LUC`, `PhysAtkMin/Max`, `MagAtkMin/Max`, `PhysDef`, `MagDef` | `PlayerStatsUpdatePacket` applied in `PlayerState` |
| `QuestJournalState` | `Assets/Scripts/Network/State/PlayerState.cs` | `IReadOnlyList<ActiveQuestState>` `(QuestId, Status, KillCounts[], Complete)` | `QuestStateUpdatePacket` applied in `PlayerState` |

**API / Packet interaction**

| Trigger | Opcode Name | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Move/Equip/Unequip/Use/Drop | `ItemMoveRequest` / `ItemEquipRequest` / `ItemUnequipRequest` / `ItemUseRequest` / `ItemDropRequest` | Action button debounced | Server pushes `InventoryUpdate`, `ResourceUpdate`, `PlayerStatsUpdate` | `ItemActionReject` displays `ShaiyaPcHudStyler.ShowNotice` |
| Shop Buy/Sell/Repair | `NpcBuyRequest` / `NpcSellRequest` / `NpcRepairRequest` | Shop action locked | Server pushes `InventoryUpdate` (items + Gold) | `NpcActionReject` displays notice |
| Quest Accept/Complete/Abandon | `QuestAcceptRequest` / `QuestCompleteRequest` / `QuestAbandonRequest` | Quest button locked | `QuestStateUpdate` + `InventoryUpdate` + `PlayerInfoUpdate` | `NpcActionReject` displays notice |
| Blacksmith Link/Extract/Enchant | `BlacksmithLinkRequest` / `BlacksmithExtractRequest` / `BlacksmithEnchantRequest` | Blacksmith button locked | `BlacksmithResult` + `InventoryUpdate` + `PlayerStatsUpdate` | `NpcActionReject` displays notice |

### Backend (Game Server Protocol & `DevServer` / `FakeShaiyaServer`)

**Opcodes (all `"provisional": true` in `Assets/Resources/Network/opcodes.json`)**

| Opcode Name | Provisional Value | Direction | Handler | Access |
| --- | --- | --- | --- | --- |
| `ItemMoveRequest` / `ItemEquipRequest` / `ItemUnequipRequest` / `ItemUseRequest` / `ItemDropRequest` | `0x0202`, `0x0203`, `0x0205`, `0x0201`, `0x0204` (`514`..`518`? No: `513..514` already used by Login! Use `0x0601`..`0x0614` / `1537`..`1556` in `opcodes.json` to avoid colliding with `513`/`769`/`1025`/`1281`!) | Client → Server | `dev_server.py` / `FakeShaiyaServer` | InWorld authenticated session |
| `ItemActionReject` / `PlayerStatsUpdate` | `1553`, `1554` | Server → Client | `GameClient.OnPacket` | Local player |
| `NpcBuyRequest` / `NpcSellRequest` / `NpcRepairRequest` | `1569`, `1570`, `1571` | Client → Server | `dev_server.py` / `FakeShaiyaServer` | InWorld, NPC within `7.5 m` |
| `QuestAcceptRequest` / `QuestCompleteRequest` / `QuestAbandonRequest` / `QuestStateUpdate` | `1585`, `1586`, `1587`, `1588` | Bidirectional | `dev_server.py` / `GameClient` | InWorld |
| `BlacksmithLinkRequest` / `BlacksmithExtractRequest` / `BlacksmithEnchantRequest` / `BlacksmithResult` | `1601`, `1602`, `1603`, `1604` | Bidirectional | `dev_server.py` / `GameClient` | InWorld, Blacksmith within `7.5 m` |
| `EntityBuffState` / `NpcActionReject` | `1617`, `1618` | Server → Client | `GameClient.OnPacket` | InWorld |
| `SkillBookRequest` / `SkillBookUpdate` / `SkillEffectEvent` / `EntityStatusUpdate` | `1633`, `1634`, `1635`, `1636` | Bidirectional / Server → Client | `skill_book.py`, `skill_engine.py`, `GameClient.OnPacket` | InWorld |
| `SitRequest` / `EntitySitState` | `1292`, `1293` | Bidirectional | `dev_server.py`, `GameClient.OnPacket` | InWorld |
| `MallPointsUpdate` / `MallBuyRequest` / `MallBuyResponse` / `MallPointsRequest` / `MallMarkViewedRequest` | `9729`, `9730`, `9731`, `9733`, `9734` | Bidirectional | `dev_server.py`, `GameClient.OnPacket` | Authenticated / InWorld |

*(Note: Exact hex values in `opcodes.json` avoid all existing values `513–514`, `769–784`, `1025–1027`, `1281–1291`; live `ps_game.exe` values can replace them in `opcodes.json` without code changes per `T00005 D-09`.)*

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `PacketSerializer` | `Assets/Scripts/Network/PacketSerializer.cs` | Extended | Read/write methods for all new packet structs (little-endian, bounds-checked) |
| `GameClient` | `Assets/Scripts/Network/GameClient.cs` | Extended | Send methods and inbound dispatch (`StatsUpdated`, `QuestUpdated`, `ItemActionRejected`, `BlacksmithResulted`, `BuffUpdated`) |
| `WorldSession` & `dev_server.py` | `tools/DevServer/{world.py,dev_server.py}` | Extended | Authoritative inventory/equipment state, stat calculator, NPC shop/quest/blacksmith logic |

**Processing logic**

1. Client sends mutation packet with target container/slot/NPC entity ID.
2. `DevServer` verifies `self.user` & `self.player` are `InWorld` and `alive` (and NPC entity is within `7.5 m` for shop/quest/blacksmith), validates item definitions, gold, requirements, and free slots, mutates authoritative state, and emits minimal `InventoryUpdate` + `PlayerStatsUpdate` + `ResourceUpdate` + `QuestStateUpdate` deltas.
3. `GameClient` parses deltas into `PlayerState`, firing `Changed` so UI modals, `StatusHud`, `QuickPotionBar`, 3D equipment, and `PcWeaponGlowPlayer` refresh immediately.

### Database (`gamedefs.db` & `PS_GameDefs` Export)

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `item_defs`, `mob_defs`, `skill_defs`, `product_defs` | Reused | Existing `gamedefs.db` tables (`GameDatabase.cs:20-25`) |
| `npc_defs`, `npc_shop_items` | New | Map 1 NPC definitions, roles, greetings, and merchant inventory `(npc_type, npc_type_id, slot, item_type, item_type_id)` parsed from `NpcQuest.SData` |
| `quest_defs` | New | Quest metadata, prerequisites, objectives, and rewards parsed from `NpcQuest.SData` |
| `enchant_defs`, `set_item_defs` | New | `+0..+20` success rates and attack/defense bonuses from `ItemEnchant.ini`; set bonuses from `SetItem.ini` |

**Data backfill / seed:** `tools/DevServer/npc_quest_parser.py` **(new)** reads `Shaiya Core Stable v1.4/Server Files/PSM_Client/Bin/Data/{NpcQuest.SData,ItemEnchant.ini,SetItem.ini}` and populates the new SQLite tables in `Assets/StreamingAssets/gamedefs.db` cleanly without requiring a live Windows MSSQL server.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| `ps_game.exe` / `tools/DevServer/dev_server.py` | Authoritative TCP game server | Binary TCP via `GameClient` | Session token (`GameAuth`) | Existing `NetworkConfig` timeout & `ReconnectPolicy` | `ItemActionReject` / `NpcActionReject` or `ConnectionLost` notice |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | Player is in world with an armor piece in Bag slot `0` meeting `ReqLevel`/class/stats | Player taps `Equip` in `ShaiyaPcInventoryModal` | `GameClient` sends `ItemEquipRequest(0, 1)`; server sends `InventoryUpdate` placing item in Equipment slot `1`, `PlayerStatsUpdate` increases Defense, and 3D armor visual updates |
| AC-02 | FR-01 | Player has equipped Helmet in Equipment slot `0` and Bag has a free slot | Player taps `Unequip` | `ItemUnequipRequest(0, 255)` is sent; server moves item to first empty bag slot and reduces stats; when all bag slots (`192`/`255`) are full, server returns `ItemActionReject` with `"Inventory is full"` |
| AC-03 | FR-01 | Player has two stackable HP potions (`Count=5`, `Count=3`) in Bag slots `2` and `7` | Player moves slot `2` onto slot `7` | `ItemMoveRequest` merges stacks on server (`slot 7 Count=8`, `slot 2` cleared) and updates UI |
| AC-04 | FR-01 | Player has an Apple (`Type 25, TypeId 1, ConstHP 119`) in Bag slot `4` and `HP < HPMax` | Player taps `Use` | `ItemUseRequest(1, 4)` decrements count by `1`, server sends `ResourceUpdate` increasing `HP` by `119` (clamped to `HPMax`) |
| AC-05 | FR-01 | Player selects Bag slot `4` | Player taps `Drop` | `ItemDropRequest(1, 4)` clears Bag slot `4` upon server `InventoryUpdate` |
| AC-06 | FR-02 | Equipped or bagged sword has `Quality=120`, `EnchantLevel=7`, `Gem1=1` (`Craft Lapis LV1`) | `InventoryUpdate` arrives and player selects slot | `InventorySlotState` holds `Quality=120`, `EnchantLevel=7`, `Gem1=1`; `ItemDetailFormatter` renders `+7`, `Quality: 120`, and `Craft Lapis LV1` |
| AC-07 | FR-02 | Item has `EnchantLevel=0` and all `Gems=0` | Player selects slot | Tooltip shows base `Quality` and `Sockets: 0` with no `+0` prefix |
| AC-08 | FR-03 | Player equips a weapon with `Effect1=45` (`MinAtk`) and `+5` enchant (`WeaponStep05=41`) plus a cosmetic in slot `14..20` | Server recalculates stats and sends `PlayerStatsUpdate` | `CharacterStatsModal` (`CharacterButton`) displays updated `Attack` (`+86` from weapon + enchant), cosmetic slots `14..20` add `0` combat stats, and `HPMax`/`MPMax`/`SPMax` match `StatusHud` |
| AC-09 | FR-03 | Legacy `InventoryCard` and `CharacterSheetCard` bind `ServerPlayerStateProvider` | `PlayerState` applies `InventoryUpdate` and `PlayerStatsUpdate` | Both legacy cards refresh without throwing or requiring code edits |
| AC-10 | FR-04 | `QuickPotionBar` slot `0` is bound to Apple (`Type 25, TypeId 1`, bag total `10`) | Player taps `QuickPotionBar` slot `0` | `ItemUseRequest` sends, HP increases on `ResourceUpdate`, and `QuickPotionBar` label reads `"9"` |
| AC-11 | FR-04 | `QuickPotionBar` slot `0` was tapped `0.3 s` ago (`< 1.0 s` cooldown) | Player taps slot `0` again | Client suppresses second `ItemUseRequest` until `1.0 s` elapses; `FrameBudgetTests` remains `0 B` GC |
| AC-12 | FR-05 | Weapon Merchant `Erina Probicio` stands `4.0 m` from player | Player taps `Erina Probicio` | `NpcDialogModal` opens displaying NPC portrait, `"Weapon Merchant\nErina Probicio"`, and `Shop` + `Close` buttons |
| AC-13 | FR-05 | NPC stands `12.0 m` away; player taps NPC, or walks `> 7.5 m` away after modal opens | Auto-approach reaches `4.5 m`, or player walks away past `7.5 m` | Modal opens at `4.5 m`; walking past `7.5 m` or dying closes open NPC modals automatically |
| AC-14 | FR-06 | Player has `10,000` Gold and opens Merchant `Erina Probicio` (`Shop`) | Player buys 1 item costing `1,500` Gold | `NpcBuyRequest` succeeds; Gold becomes `8,500` and item appears in first empty bag slot; if Gold `< 1,500`, server rejects with `"Not enough Gold"` |
| AC-15 | FR-06 | Player has an item with `Sell=300` in Bag slot `0` | Player sells item in `MerchantShopModal` | `NpcSellRequest` clears Bag slot `0` and increases Gold by `300` |
| AC-16 | FR-06 | Player has damaged equipped armor (`Quality=50 < MaxQuality=200`) and enough Gold | Player taps `Repair All` | `NpcRepairRequest(..., 255)` restores `Quality` to `200` and deducts exact repair Gold |
| AC-17 | FR-07 | Map 1 Quest NPC offers Quest `Q` (kill `3` foxes) and player meets level/faction requirements | Player opens `Quests` and taps `Accept` | `QuestAcceptRequest` registers quest `Q` (`0/3`) in `QuestJournalState` and `QuestLogModal` (`QuestButton`) |
| AC-18 | FR-07 | Player has accepted Quest `Q` (`0/3` kills) | Player kills `3` target mobs in world | Server sends `QuestStateUpdate` incrementing progress `1/3 -> 2/3 -> 3/3` (`Ready to Turn In`) |
| AC-19 | FR-07 | Player has Quest `Q` `Ready to Turn In` at End NPC (`Abandon` also tested on active quest) | Player taps `Complete` (or `Abandon` in `QuestLogModal`) | `QuestCompleteRequest` grants reward Gold/EXP/Items and marks `Q` completed; `QuestAbandonRequest` removes active quest |
| AC-20 | FR-08 | Player opens Blacksmith (`Luisan Xiphos`) with sword (`Slot=2`, `Gem1=0, Gem2=0`) and `Craft Lapis LV1` (`Type 30, TypeId 1`) | Player submits **Lapis Link** | `BlacksmithLinkRequest` consumes Lapis + Gold, sets `Gem1=1` on success, and updates `PlayerStatsUpdate`; linking a second `TypeId 1` rejects with `"Already linked with the same type lapis"` |
| AC-21 | FR-08 | Sword has `Gem1=1` socketed | Player submits **Lapis Extract** on socket `0` | `BlacksmithExtractRequest` clears `Gem1=0`, deducts Gold/hammer, returns Lapis on success, and updates `PlayerStatsUpdate` |
| AC-22 | FR-08 | Sword is `+4` (`EnchantLevel=4`) with Weapon Lapisia (`Type 95`) and Gold | Player submits **Lapisia Enchant** | Server rolls using `ItemEnchant.ini` `WeaponStep04` (`800000 / 1000000 = 80%`); on success `EnchantLevel=5`, `Attack` gains `+41` (`WeaponStep05`), and `PcWeaponGlowPlayer` activates `+5` glow |
| AC-23 | FR-08, NFR-01 | Item is already `+20` (`EnchantLevel=20`) or client sends forged NPC entity ID `> 7.5 m` away | Request arrives at server | Server rejects with `NpcActionReject` and mutates zero state |
| AC-24 | FR-09 | `Weapon.Seff` is parsed by `PcWeaponGlowBuilder` | `PcWeaponGlowBuilder.Build()` runs | All `249` records (`0..248`, including `blend=3` on record `169`) import without throwing; `PcWeaponGlowCatalog` resolves types `1..15` and extended records |
| AC-25 | FR-09 | Player equips `+10` Dual Swords (`Type 5`), `+10` Bow (`Type 13`), or `+10` Staff (`Type 12`) with `Equipment[5].EnchantLevel=10` | `WorldBootstrap.LateUpdate` ticks | Duals emit glow on both hand mounts, Bow emits on left hand mount, Staff emits on right hand mount; unequipping or mounting clears glow |
| AC-26 | FR-10 | Player holds a melee Sword (`Type 1`) and triggers basic attack | `PlayerEntity.TriggerAttack` runs swing window | `WeaponSwingTrail` renders a pooled ribbon mesh along sword grip-to-tip using `sword00.dds` and retires after swing window |
| AC-27 | FR-10 | Player holds a Bow (`Type 13`) or empty hand and attacks | `PlayerEntity.TriggerAttack` runs | `WeaponSwingTrail` emits zero triangles; `FrameBudgetTests` reports `0 B` `GC.Alloc` |
| AC-28 | FR-11 | `PcCombatEffectsBuilder` parses all `638` staged `.EFT` files (`387` linear + `251` `0xd4`/`0xd8`, `19` `EF3`) | `PcCombatEffectsBuilder.Build()` runs | Zero exceptions on `0xd4 in {0, 1}`, `0xd8 in {0, 1, 2, 3}`, and `EF3` (`0x150`/`0x154`) |
| AC-29 | FR-11 | Player casts a skill with cast/hit `.EFT`, receives an active buff aura (`0xd4=1`), kills a mob (`levelup.EFT`), or enters Map 1 (`A1_world.EFT`) | Effects play in `World.unity` via `PcCombatEffectPlayer` | Looping buff emitters continue until buff expires; orbiting emitters (`0xd8 in 1..3`) rotate cleanly; `MountSummon.Emitters[0].EmitterScale == 1.0f` (`~17.74 m` native PC beam height) |
| AC-30 | NFR-02, NFR-05 | Combat runs with `PcWeaponGlowPlayer`, `WeaponSwingTrail`, `PcCombatEffectPlayer`, and `QuickPotionBar` active | `FrameBudgetTests` runs 65-frame warmup + measurement; or socket disconnects mid-request | `FrameBudgetTests` passes with `0 B` `GC.Alloc`; disconnect cancels pending modal lock cleanly |
| AC-31 | FR-12 | Player opens a Map 1 Warehouse Keeper (`Dana Druimos`) | Player switches tabs `I..VI`, deposits/withdraws an item, and deposits/withdraws Gold | `WarehouseModal` renders `144` vault slots (`6×24`), transfers item between bag and vault, and updates Bag/Stored Gold |
| AC-32 | FR-12 | Player opens a Map 1 Gatekeeper with `>= 150` Gold | Player selects `Keolloseu` (`150` Gold) and taps `Move` | Gold decreases by `150`, `PlayerLocomotion.Teleport` moves player to `(1000, y, 795)`, and subsequent walking/skills incur zero false `"Out of range"` |
| AC-33 | FR-13 | Player has `SkillPoint >= cost` and opens `SkillBookModal` (`SkillsButton`) | Player selects an unlearned skill rank and taps `Learn`, then `Assign` to slot `0`, or `Reset` | `SkillBookRequest` updates `Chars.SkillPoint` via `sp_executesql`, `SkillBookUpdate` syncs `SkillBookState` and `CombatActionWheel`; insufficient points reject with `@result = 3` |
| AC-34 | FR-13 | Player casts a Core skill (e.g., Whirlwind or hour-scaled buff `fix_range == 1`) | `skill_engine.py` processes cast and emits `SkillEffectEvent`/`EntityBuffState`/`DamageResult` | `PcCombatEffectPlayer` and `SkillAudioPlayer` play Core 3-stage `.EFT` + audio cues; hour-scaled buffs do not overflow 16-bit timers; moving cancels cast |
| AC-35 | FR-13 | Player activates a toggle skill | Player leaves it active, then toggles it off (or runs out of SP/MP or dies) | Toggle stays active until explicitly toggled off, resources deplete, or player dies |
| AC-36 | FR-14 | Player opens `ItemMallCard` | Player browses `13` sidebar categories and selects a priced cosmetic/mount | `ItemMallCharacterPreview` renders the selected cosmetic on the character; `MallBuyRequest` deducts DP/SP, places item in first empty bag slot, and increments `UnviewedMallItemsCount` |
| AC-37 | FR-14 | Player has unviewed Mall items (`UnviewedMallItemsCount > 0`) | Player opens `ShaiyaPcInventoryModal` | `MallMarkViewedRequest` sends and `UnviewedMallItemsCount` resets to `0` |
| AC-38 | FR-14 | Player equips cosmetics into slots `14..20` (Pet, Costume, Wings, Aura, Title, Weapon Skin `Type 153`, Shield Skin) | Visuals attach in `World.unity` and `CharacterDaisPreview`, or player toggles `EquipVisualVisibility` | 3D Pet/Wings/Aura/Title/Skins match across World and Character Select, `EquipVisualVisibility` hides/shows per slot, and `StatCalculator` ignores slots `14..20` |
| AC-39 | FR-15 | Player is in `World.unity` | Player sends `SitRequest(true)` or kills/respawns a mob or resurrects | `EntitySitState` updates sit/stand posture; `ShaiyaWorldVfx` plays mob kill/respawn/resurrection effects; `ShaiyaDayNightCycle` updates Sun/Moon/sky/fog |
| AC-40 | FR-15 | Player holds left-thumb `VirtualJoystick` on touch screen | Second finger drags world to orbit camera, or two non-UI fingers pinch | `WorldTapInput` tracks per-touch `OverUi` so joystick movement, camera orbit, and pinch zoom work simultaneously |
| AC-41 | FR-16 | `DevServer` runs with default config (`HOST = 127.0.0.1`) | Reconnect occurs while DB writes are queued, or server receives `SIGINT`/`SIGTERM` | `flush_db_writes()` prevents stale reads; `stop_listeners()` detaches players, joins client threads, and flushes DB writes cleanly |
| AC-42 | FR-16 | `PcCombatEffectsBuilder` packs `PcCombatEffects.asset` | `PackMeshesForStorage()` runs and `PcCombatEffectsTests` loads asset | `PcCombatEffects.asset` stays `< 10 MB` (`~7.34 MB`) and round-trips all mesh frames bit-exactly |
| AC-43 | FR-17 | Player is idle in `World.unity` (`alpha == 1.0f`) and enters combat (basic attack, skill cast, or takes damage) | `WorldBootstrap` transitions to active combat | Non-combat utility menu `CanvasGroup.alpha` transitions to `0.45f` with `interactable == true` and `blocksRaycasts == true`, while `StatusHud` HP/MP/SP, `CombatActionWheel`, `QuickPotionBar`, and `VirtualJoystick` remain at `1.0f` (`0 B` `GC.Alloc`) |
| AC-44 | FR-17 | Player is in active combat (`alpha == 0.45f`) | `4.0 s` elapses without combat activity, or player dies/respawns/teleports, or opens a utility modal | Non-combat utility menu `CanvasGroup.alpha` restores to `1.0f` |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | `ItemMoveRequest` / `ItemEquipRequest` names negative/out-of-range slot (`>= 120` or `>= 17`) or empty source slot | Server rejects with `ItemActionReject`; client never modifies `PlayerState` | AC-01, AC-03 |
| EC-02 | Empty data | Player has 0 active quests or opens a Merchant with no repairable items | `QuestLogModal` shows `"No active quests"`; `Repair All` disables or reports `"Nothing to repair"` | AC-16, AC-17 |
| EC-03 | Permission | Level 1 Fighter attempts to equip a Level 30 Mage Staff, or client sends shop/blacksmith request while NPC is `> 7.5 m` away | Server rejects with `ItemActionReject` (`"Cannot equip"`) / `NpcActionReject` (`"Too far from NPC"`) | AC-01, AC-23 |
| EC-04 | Failure | Socket disconnects after `ItemBuyRequest` or `BlacksmithEnchantRequest` before response arrives | `GameClient` clears pending wait, unlocks UI button, and surfaces `"Connection lost"` notice without ghost items/gold | AC-30 |
| EC-05 | Unexpected behavior | Player double-taps `Buy`, `Enchant`, or `Equip` rapidly while first request is in flight, or walks away from NPC mid-dialog | Pending action lock ignores duplicate submit; leaving `7.5 m` radius auto-closes NPC modal | AC-13, AC-23 |
| EC-06 | Invalid input | Player attempts `SkillBookRequest` Learn with `SkillPoint < cost`, or equips incompatible Weapon/Shield skin (`Type 153`) without base weapon/shield | `skill_book.py` rejects (`@result = 3`); `world.py` validates against `equipment[5]`/`equipment[6]` | AC-33, AC-38 |
| EC-07 | Concurrency | Player teleports via Gatekeeper/Town Portal (`SID 192`) or Charge (`SID 56`) while walking, or reconnects while DB writes are queued | `PlayerLocomotion` keeps `_sequence` monotonic; `dev_server.py` calls `flush_db_writes()` under per-character `RLock` | AC-32, AC-41 |
| EC-08 | Unexpected behavior | Player taps a dimmed utility button (`InventoryButton` / `SkillsButton`) mid-combat, or combat ends while a modal is open | `CanvasGroup.interactable` and `blocksRaycasts` stay `true` so tap succeeds and restores `alpha = 1.0f` | AC-43, AC-44 |

---

## 12. Testing Strategy

### Unit Testing (EditMode)

| Target | Cases | Covers |
| --- | --- | --- |
| `PacketSerializer` / `OpcodeTableTests` | Round-trip + malformed payload tests for all inventory, stats, NPC, quest, blacksmith, and buff packets; `opcodes.json` completeness | AC-01–AC-08, AC-14–AC-23 |
| `StatCalculator` / `PlayerState` | Base + equipment + `Craftname` enchant + `Gem1..Gem6` + `SetItem` calculation; stack merge; full-bag unequip guard | AC-02, AC-03, AC-06–AC-08 |
| `ItemEnchant` / `Blacksmith` rules | `ItemEnchant.ini` rate & bonus lookup (`+0..+20`), duplicate Lapis guard, max socket check | AC-20–AC-23 |
| `PcWeaponGlowTests` & `PcCombatEffectsTests` | All `249` `Weapon.Seff` records (`blend=0,3`), `638` `.EFT`s (`0xd4`/`0xd8`/`EF3`), `MountSummon` `1.0x` scale, `WeaponSwingTrail` 0 B GC, packed mesh round-trip | AC-24–AC-29, AC-42 |
| `SkillSystemParityTests` & `Cosmetic*Tests` | Core skill cues, `StatCalculator` Prime parity (`effect1..4`, cosmetic slot skip), `CosmeticCatalog`, `EquippedTitleVisual`, `WingBehaviorTests`, `ItemMallCardTests` | AC-08, AC-33–AC-38 |
| `WorldTapInputTests` & `CombatActionWheelTests` | Multi-touch per-finger `OverUi` tracking, cooldown overlays | AC-40 |

### Integration Testing (PlayMode & DevServer)

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `InventoryFlowTests` & `PcInventoryModalTests` | `NetFixture` + `FakeShaiyaServer` + `ShaiyaPcInventoryModal` + `QuickPotionBar` + `CharacterStatsModal` | Live Equip/Unequip/Move/Use/Drop/QuickSlot/Stats updates & rejections | AC-01–AC-11 |
| `NpcInteractionFlowTests` & `BlacksmithFlowTests` | `WorldBootstrap` + `FakeShaiyaServer` with Map 1 Merchant, Blacksmith, Quest NPC | Proximity open (`<= 6.0 m`), auto-approach, Buy/Sell/Repair, Quest Accept/Kill/Turn-in/Abandon, Lapis Link/Extract/Enchant | AC-12–AC-23 |
| `PcVfxParityFlowTests` & `FrameBudgetTests` | Populated `World.unity` scene with non-spear weapons, swing trails, skill/buff `.EFT`s | Active emitters, `1.0x` `MountSummon`, `0 B` `GC.Alloc` | AC-25–AC-30 |
| `tools/DevServer/test_dev_server.py`, `test_world.py` & `test_skills.py` | Python `unittest` against `DevServer` + `NpcQuest.SData` + `ItemEnchant.ini` + `skill_book.py` + `skill_engine.py` | Authoritative server handlers, stat math, skill point cost/refund, DB concurrency/shutdown, and state persistence | AC-01–AC-23, AC-33–AC-35, AC-41 |
| `CosmeticMallFlowTests` & `PlayerSitStateTests` | `ItemMallCard` + `PlayerEntity` sit state + `WorldVfxTests` | Mall purchase/equip/title/pet flow, sit state sync, world VFX | AC-36–AC-39 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Connected to `DevServer` in `World.unity` | Open Bag (`InventoryButton`), equip/unequip armor & weapon, drag/move stack, consume potion via `QuickPotionBar`, open `CharacterStatsModal` | All slots persist across reconnect, 3D gear & stats update immediately | AC-01–AC-11 |
| MT-02 | Near Map 1 Merchants, Blacksmith, and Quest NPC | Tap each NPC, buy/sell/repair, link/extract Lapis, enchant weapon to `+5`+, accept & complete a quest, check `QuestLogModal` | Dialogues, icons, Gold, and `+5` weapon glow match Shaiya Core PC | AC-12–AC-23 |
| MT-03 | Equipped `+10` Dual Swords / Bow / Staff / Spear in `World.unity` | Attack, cast skills, trigger buff aura, summon mount | Non-spear glows, blade swing trails, skill/buff `.EFT`s, and `1.0x` mount beam render cleanly at 60 FPS | AC-24–AC-29 |
| MT-04 | Near Warehouse Keeper & Gatekeeper in Map 1 | Deposit/withdraw items & Gold in `WarehouseModal`; teleport via `GatekeeperModal`; walk & cast skills after teleport | Vault/Gold update cleanly; Gatekeeper teleports to destination with zero `"Out of range"` errors | AC-31, AC-32 |
| MT-05 | In `World.unity` with `SkillBookModal` & `ItemMallCard` | Learn/assign/reset skills in `SkillBookModal`; browse 13 Mall categories, buy & equip Pet/Wings/Aura/Title/Skin (`14..20`) | Skill cues/audio/VFX match Core; cosmetics render identically in World and Character Select | AC-33–AC-38 |

**Test command:** `pwsh -File tools/run-tests.ps1 -Platform Both` (or `-Filter <TestClass>` while iterating) and `python3 -m unittest discover -s tools/DevServer -p "test_*.py"`

---

## 13. Security Considerations

### Authentication

- All world mutation packets (`Item*`, `Npc*`, `Quest*`, `Blacksmith*`) require `GameClient` session authenticated via `GameAuth` and `EnterCharacter` (`self.user` & `self.player` active on server). Unauthenticated packets are dropped or refused.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Authenticated InWorld Player (alive) | Mutate own `Bag`/`Equipment`, interact with NPCs within `7.5 m` | `ItemActionReject` / `NpcActionReject` |
| Dead / Disconnected / Out-of-range | Respawn only (if dead); zero shop/quest/blacksmith/equip mutations | `ItemActionReject` / `NpcActionReject` (`"Cannot act while dead"` / `"Too far from NPC"`) |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `BagSlot` / `EquipSlot` | `0 <= BagSlot < 120`, `0 <= EquipSlot < 17`, non-empty source | `ItemActionReject` (`InvalidSlot`) |
| `Count` (Buy/Sell/Drop) | `1 <= Count <= stack/max`, no integer overflow on `Price * Count` | `NpcActionReject` / `ItemActionReject` |
| `NpcEntityId` | Must resolve to live NPC of matching role (`Merchant`/`Quest`/`Blacksmith`) within `7.5 m` | `NpcActionReject` (`InvalidNpc` / `TooFar`) |
| `EnchantLevel` / `Gems` | `0 <= EnchantLevel <= 20`, `0 <= SocketIndex < 6`, unique Lapis TypeID | `NpcActionReject` (`MaxEnchant` / `DuplicateLapis`) |

### Data Protection

- **Sensitive fields:** `Account`, `Password`, `Token`, MSSQL credentials — never stored or accessed in Unity (`mobile-game.md` §2.C).
- **Exposure rules:** Only public character stats, inventory slots, and NPC/quest definitions are transmitted.
- **Write protection:** Only the server modifies Gold, EXP, `EnchantLevel`, `Gem1..Gem6`, and `Quality`.

### API Security

- **Object access (IDOR):** Every mutation operates exclusively on the socket's authenticated `self.player` character; clients cannot pass a foreign `CharID` or target another player's inventory.
- **Mass assignment:** Fixed-field binary packet structs parsed by `PacketSerializer`; unknown opcodes logged once and ignored.
- **Rate limits:** Client debounces in-flight modal actions and enforces `1.0 s` consumable cooldown; server validates cooldown and rejects invalid states.

---

## 14. Implementation Notes

- **Conventions to follow:** `.agents/rules/conditional/mobile-game.md` (Prefab-first `[SerializeField]` UI, 48dp touch targets, `ObjectPool<T>`, `0 B` `GC.Alloc` in `Update()`/`LateUpdate()`, `.asmdef` boundaries), `code-quality.md`, `testing.md`, `versioning.md`.
- **Do not change:** `AsyncSocketClient.cs`, `PacketReader.cs`, `PacketWriter.cs`, `IPacketCipher.cs`, `ReconnectPolicy.cs`, `SessionStore.cs`, `PlatformSecureStorage.cs`, `Shaiya Core Stable v1.4/**`, `LoginScreen.cs`, `CharacterCreateScreen.cs`. *(Note: `ItemMallCard.cs` and `CharacterSelectScreen.cs` were extended in v1.1 for `T00020` cosmetic/preview parity.)*
- **Known pitfalls:**
  - `T00007` branch (`Character Creation & Deletion`) also edits `OpcodeTable.cs`, `opcodes.json`, `PacketSerializer.cs`, and `GameClient.cs` (`T00007/touched-files.md`); coordinate opcode ranges cleanly when merging.
  - `FrameBudgetTests` fails on any per-frame string concatenation, LINQ, or `Mesh` allocation in `Update()`/`LateUpdate()`; pre-allocate all `WeaponSwingTrail` and `PcCombatEffectPlayer` buffers.
  - `ShaiyaPcInventoryModal.cs` has a `WorldSceneTests` pool/HUD check; keep HUD canvas hierarchy single-instance and clean up static caches on `Reset()`.
- **Config / environment:** `Assets/StreamingAssets/gamedefs.db` updated via `tools/DevServer/npc_quest_parser.py` (from `Shaiya Core Stable v1.4/Server Files/PSM_Client/Bin/Data/`).
- **Deployment / rollback:** Regenerate `gamedefs.db`, `PcWeaponGlow.asset`, `PcCombatEffects.asset`, and new UI Prefabs via Editor builders; rollback via `git checkout` on branch `T00008`.
- **Review findings:**
  - `verify v1 #1` — Warehouse item and Gold transfers must route through server-authoritative `Warehouse*` packets (`1619`–`1622`) and `InventoryUpdate` containers `3`/`4` with parameterized `sp_executesql` persistence; never mutate local static arrays for an authoritative session → fixed 2026-12-07.
  - `verify v1 #2` — Gatekeeper teleportation must route through `GatekeeperTeleportRequest`/`GatekeeperTeleportResponse` (`1623`–`1624`) validating `<= 7.5 m` proximity and deducting `CostGold` server-side before moving the player → fixed 2026-12-07.
  - `code-review v1 #1` — `world.py::equip_item` must validate `(src["type"], src["type_id"])` against `valid_equip_slots_for()` for slots `0..18` so items cannot be equipped into mismatched slots → fixed 2026-12-07.
  - `code-review v1 #2` — `world.py::blacksmith_enchant` must roll `(rng or random).randint(0, 999999)` rather than defaulting `roll = 0` when `rng` is omitted → fixed 2026-12-07.
  - `code-review v1 #3` — `world.py::blacksmith_link` and `blacksmith_enchant` must reject `gear_slot == material_slot`, zero-socket items (`idef["slot"] <= 0`), and non-gear items → fixed 2026-12-07.
  - `design-review v1 #1` — `ItemMallCard` preview zoom buttons and sub-category filter tabs must enforce `>= 48×48 dp` touch targets with `>= 8 dp` spacing (`mobile-game.md §2.B`) → fixed 2026-12-07.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | `InventoryCard` and `CharacterSheetCard` remain compatible by reading `IPlayerStateProvider` without requiring new card UI widgets (`ShaiyaPcInventoryModal` and `CharacterStatsModal` host the in-world PC windows). | If `InventoryCard` also needs new interactive buttons, extend `InventoryCard.cs` in a follow-up Minor. | Owner (`A3`) |
| A-02 | `1.0 s` shared consumable cooldown matches Map 1 potion pacing; exact per-item cooldown tables can be tuned via a single constant or `ItemDef` field later. | Adjusting constant updates both `WorldBootstrap` and `DevServer`. | Spec baseline |
| A-03 | `NpcQuest.SData` binary structure in `Shaiya Core Stable v1.4` contains all Map 1 Merchants, Quests, and Blacksmiths; any unparsed trailing flags default safely without crashing the parser. | Parser unit tests against the real `NpcQuest.SData` verify 100% of records before runtime use. | Verified `NpcQuest.SData` on disk |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Use provisional entries in `opcodes.json` + `tools/DevServer` + `FakeShaiyaServer` (`1537`–`1618`) | Waiting for live Windows `ps_game.exe`/`sdev.dll` packet capture | Matches `T00005 D-09` & `T00006 D-08`; keeps `opcodes.json` data-driven and immediately testable on macOS |
| D-02 | ~~Include Merchant Shops, Quests, and Blacksmith, excluding Warehouse & Gatekeeper~~ **Superseded in v1.1:** Include Merchant Shops, Quests, Blacksmith, **Warehouse** (`WarehouseModal`), and **Gatekeeper** (`GatekeeperModal`) | Deferring Warehouse & Gatekeeper | Implemented and integrated into `NpcDialogModal` in v1.1 |
| D-05 | **v1.1:** Include `SkillBookModal`, `skill_book.py`, `skill_engine.py`, and Core skill audio/VFX cues (`SkillAudioPlayer`, `SkillCoreCueTable`) | Leaving `SkillsButton` as a stub | Merged from `T00021` for full Core skill & Prime Ep 5.4 combat parity |
| D-06 | **v1.1:** Expand equipment to `21` slots (`0..13` combat, `14..20` cosmetics) and merge `T00020` Item Mall & Cosmetic Asset Library (`CosmeticCatalog`, `ItemMallCard`, `EquippedCosmeticVisuals`, `PetFollowerVisual`, `EquippedTitleVisual`) | Keeping `17` slots without 3D cosmetics | Merged from `T00020` and `ea4f38b` for full PC cosmetic/mall parity |
| D-07 | **v1.1:** Keep `PlayerLocomotion._sequence` monotonic across `Teleport()`, pack `PcCombatEffects.asset` via GZip+Base64 (`7.34 MB`), and serialize DevServer DB writes with per-character `RLock` + `flush_db_writes()` | Resetting `_sequence = 0` on teleport or storing 152 MB raw meshes | Merged from `T00021` to prevent post-teleport `"Out of range"`, GitHub >100 MB asset bloat, and shutdown/reconnect DB races |
| D-03 | Include `ShaiyaPcInventoryModal` + `QuickPotionBar` sync + Prefab-first `CharacterStatsModal` + real-time stat recalculation | Reusing `CharacterSheetCard` for in-world stats | Confirmed by owner (`A3`); matches PC `HUD` `CharacterButton` flow |
| D-04 | Full PC VFX parity (`Weapon.Seff` `0..248` with `blend 0,3`, `WeaponSwingTrail`, skill/buff/monster/Map-1 `.EFT`s incl. `0xd4`/`0xd8`/`EF3`, and exact `1.0x` PC scale on `MountSummon`) | Keeping `0.22f` cap on `MountSummon` or deferring monster/environment `.EFT`s | Confirmed by owner (`A4`) for 1:1 PC visual parity |

### Open Questions

None.

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-11-18 | Initial | Created specification | Consolidated `T00008`, `T00009`, `T00010`, and `T00020` per owner decisions | All |
| 1.1 | 2026-12-07 | Major | Synced specification with post-implementation additions & merged `T00020`/`T00021` features | Added Warehouse & Gatekeeper (`FR-12`), SkillBook & Core Skill Engine (`FR-13`), Item Mall & 21-slot Cosmetics (`FR-14`), Sit State / World & Day-Night VFX / Multi-Touch Input (`FR-15`), DevServer concurrency & packed mesh hardening (`FR-16`), and updated slot counts (`21` equip, `192`/`255` bag) & Prime `effect1..4` stat parity | Metadata, §1–§2, §4–§6, §8, §10–§12, §14–§16 |
| 1.1 | 2026-12-07 | Minor | Review findings recorded — `/webkit-fix T00008 --verify` (run v1): #1–#2 | Recorded authoritative Warehouse & Gatekeeper server rules from closed verify findings | §14 |
| 1.1 | 2026-12-07 | Minor | Review findings recorded — `/webkit-fix T00008 --code-review` (run v1): #1–#3 | Recorded equip slot validation, enchant RNG roll, and blacksmith material/socket validation rules from closed code-review findings | §14 |
| 1.1 | 2026-12-07 | Minor | Review findings recorded — `/webkit-fix T00008 --design-review` (run v1): #1 | Recorded Item Mall 48dp touch-target rule from closed design-review HIGH finding | §14 |
| 1.2 | 2026-12-07 | Major | Added contextual HUD dimming during active combat (`FR-17`) | Stakeholder requested design-review Enhancement Idea #1 (`CanvasGroup` dimming `0.45f` in combat / `1.0f` idle on non-combat utility menu) | Metadata, §4, §6, §8, §10, §11, §16 |
