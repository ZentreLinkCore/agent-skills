# Ticket Context — Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00008 (shaiya-mobile) — consolidated from T00008, T00009, T00010, and T00020 |
| Feature | Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity |
| Request | Verify Shaiya Core PC behavior first, then map and implement parity on shaiya-mobile for consolidated T00008 (T00009 Inventory/Equipment server integration, T00010 NPCs/Quests/Merchant Shops/Blacksmith, and T00020 PC VFX Parity Extension). |
| Context Run | v1 — 2026-11-18 — initial |
| Graphify | used — `shaiya-mobile/graphify-out/graph.json` (2026-11-18) & root `graphify-out/graph.json` (2026-11-18) · commands: `query ×3, explain ×4, affected ×5` |

---

## 1. Purpose (as requested)

Consolidate the remaining core gameplay and visual-parity pillars (`T00009`, `T00010`, and `T00020`) under `T00008` in `shaiya-mobile` so that mobile behavior, logic, timing, animations, interactions, and VFX match **Shaiya Core PC** (`Shaiya Core Stable v1.4`) as closely as possible. Before any specification or implementation, every PC mechanic — authoritative inventory/equipment mutations and stat recalculation, NPC proximity dialogue/quests/shops/blacksmithing, and remaining `Weapon.Seff`/`.EFT`/swing-trail VFX — must be verified against the PC server/client data and mapped onto the existing mobile architecture.

## 2. Project Facts That Matter

- **Project:** `shaiya-mobile` (Unity 3D / C# mobile client, `bundleVersion: 0.10.0` at `ProjectSettings/ProjectSettings.asset:152`; authoritative backend is Shaiya EP5.4 / Core Server `ps_game.exe` + `tools/DevServer/dev_server.py`) — `AGENTS.md` / `project-gate.md:12-14`.
- **No direct MSSQL access:** Static game defs live in `Assets/StreamingAssets/gamedefs.db` (`item_defs`, `mob_defs`, `product_defs`, `skill_defs`), extracted by `tools/data-extractor/Program.cs:63-88`; dynamic character/inventory/quest/shop state must flow through `GameClient` TCP packets — `mobile-game.md` §2.C; `GameDatabase.cs:15-26,90-100`.
- **Prefab-first UI & zero-allocation runtime:** Production screens/modals use authored Prefabs with `[SerializeField]` bindings (never procedural UI construction in C#), min 48dp touch targets, `SafeAreaAdapter`, and 0 B/frame GC in `Update()`/`LateUpdate()` with `ObjectPool<T>` — `mobile-game.md` §2.B, §2.D.
- **Provisional wire protocol:** All opcodes in `Assets/Resources/Network/opcodes.json:1-38` and `OpcodeTable.cs:8-56` are provisional until captured from `Shaiya Core Stable v1.4/Server Files/PSM_Client/Bin/ps_game.exe` / `sdev.dll`.
- **Shaiya Core PC reference sources on disk:** `Shaiya Core Stable v1.4/Server Files/PSM_Client/Bin/` holds compiled PC server binaries (`ps_game.exe`, `sdev.dll`) and `Data/` configs (`ItemEnchant.ini`, `SetItem.ini`, `Teleport.ini`, `NpcQuest.SData`, `Lua/`); `Shaiya Core Client/` holds `Game.exe`, `sdev.dll`, `data.sah`/`data.saf` (already extracted to `shaiya-mobile/tools/asset-extractor/staging/`).

## 3. Key Findings

- **Entry point (Inventory & Equipment UI):** `ShaiyaPcHudStyler.StyleMenuButtons` wires `InventoryButton` to `ShaiyaPcInventoryModal.Toggle(hud)` (`ShaiyaPcHudStyler.cs:878-882`); `ShaiyaPcInventoryModal` renders 5 bag tabs × 24 slots (`120` bag slots), `17` equipment slots, Total Gold, `ItemDetailFormatter` tooltips, 3D char preview, and Equip/Unequip/Use/Move/Drop buttons (`ShaiyaPcInventoryModal.cs:28-34,625-718,924-951`). Legacy `InventoryCard.cs:16-148` and `CharacterSheetCard.cs:18-160` also bind `IPlayerStateProvider`.
- **Inventory mutations are local-only today:** `ServerPlayerStateProvider` implements `IInventoryActionHandler` (`MoveBagSlot`, `EquipFromBag`, `UnequipToBag`, `UseBagItem`, `DropBagItem`) by delegating directly to `PlayerState` in-memory mutations (`ServerPlayerStateProvider.cs:11-34`; `PlayerState.cs:84-146`) with **no** outbound network packet and **no** stat/HP/MP/SP/attack/defense recalculation. `EnterCharacterRequest` in `dev_server.py:411-420` only pushes initial `InventoryUpdate` packets (`Container 0=bag, 1=equip, 2=gold`), and `world.py:868-879` sends drop/reward `InventoryUpdate` packets.
- **QuickPotionBar has no consumer:** `QuickPotionBar` raises `MobileInputManager.Instance.TriggerQuickSlot(index)` for 8 slots (`QuickPotionBar.cs:15-39,202-205`; `MobileInputManager.cs:197,338-347`), but no script in `Assets/Scripts/Combat/` subscribes to `QuickSlot`.
- **Entry point (NPCs, Quests & Shops):** `WorldBootstrap.OnEntitySpawned` spawns Map 1 NPCs from `1.svmap` with `Map1NpcLabels` (`WorldBootstrap.cs:1875-1891`; `Map1NpcLabels.cs:4-160`: Weapon/Protection/Accessory/Liquid Medicine/Professional Merchants, Blacksmiths, Warehouse Keepers, Guards, Quest NPCs) and `LookupEntityDefinition` maps model indices to roles (`WorldBootstrap.cs:1909-1972`). `TryTapTarget` locks an NPC (`TargetIsNpc`) in the top Target Frame and cancels combat (`WorldBootstrap.cs:879-902,1627`), with no proximity interact/dialogue/shop/quest/blacksmith trigger.
- **Quest & HUD buttons are unimplemented stubs:** `StatusHud.cs:204-214` logs `Skills clicked.` / `Quests clicked.`, and `ShaiyaPcHudStyler.StyleMenuButtons` styles `CharacterButton`, `SkillsButton`, `QuestButton`, `SettingsButton` (`ShaiyaPcHudStyler.cs:847-865`) without attaching modal handlers. `gamedefs.db` currently stores only `item_defs`, `mob_defs`, `skill_defs`, and `product_defs` (`GameDatabase.cs:20-25`) — NPC shops, quests, and set/enchant tables are not yet extracted from `NpcQuest.SData`, `SetItem.ini`, `ItemEnchant.ini`, or `PS_GameDefs.bak`.
- **Shaiya Core PC Blacksmith / Enchant / Shop / Quest data available:** `ItemEnchant.ini:5-101` defines exact `+0`–`+20` weapon/defense Lapisia success rates (`900000` down to `2000` per 1,000,000) and flat bonus attack (`+7` to `+311`) / absorption (`+5` to `+100`); `SetItem.ini:1-55` defines set bonuses (`SetItem_*_Effect_*`); `Teleport.ini:1-41` defines Gatekeeper destinations; `NpcQuest.SData` (4.46 MB) + `staging/Interface/` sprites (`quest.png`, `store.png`, `store240.png`, `rapis_button*.png`, `repair_button*.png`, `talk_button.png`, `NpcFace/*.tga`) hold PC UI and data; `staging/sysmsg-uni.txt` holds PC system feedback strings (lapis link/extract, enchant, repair, warehouse, quest).
- **PC VFX state & gaps (`Weapon.Seff` + `.EFT` + Trails):**
  - `PcWeaponGlowBuilder.cs:29-60` currently imports `Weapon.Seff` records `1..90` (`type 1..15`, tiers `+5..+10`) and throws if `e.Blend != 0` (`PcWeaponGlowBuilder.cs:41`), whereas `staging/Effect/Weapon.Seff` actually holds `249` records (`0..248`, including record `169` with `blend=3` and records `91..248` with additional emitters/textures). `PcWeaponGlowCatalog.RecordFor` rejects `type >= 16` (`PcWeaponGlowCatalog.cs:36-37`).
  - `WorldBootstrap.LateUpdate` reads only the single login scalar `state?.EnchantLevel` (`WorldBootstrap.cs:831-842`) rather than per-item enchant/craft state on equipped weapons, and only Spear (`type == 6`) has runtime/PlayMode visual verification (`PcWeaponGlowFlowTests.cs`).
  - `PcCombatEffectsBuilder.cs:30-42` imports only 3 `.EFT` sequences (`attack.EFT` `basicHit00`/`C_hit00` and `DA_target_transformation.EFT` `1`, with `MountSummon.Emitters[0].EmitterScale = 0.22f` capping `vertical021.3DE` from 17.74m to 3.9m). Staged `Effect/` holds `638` `.EFT` files (`619` `EFT`, `19` `EF3`): `387` parse as linear (`0xd4 == 0 && 0xd8 == 0`), while `251` use non-zero `0xd4` (loop) or `0xd8` (circular/orbiting motion), which `PcCombatEffectsBuilder.cs:98-99` currently rejects.
  - Weapon swing trails: `staging/Strip/` holds `Strip_{F,L}_01..05.MON` + `3DC/ANI/DDS`, and zero runtime trail classes exist in `Assets/Scripts/` (`grep WeaponTrail|TrailRenderer` returned 0 hits).

## 4. Rules That Apply

- `conditional/mobile-game.md` — Unity layout, touch-first ergonomics (48dp), Prefab-first UI (`[SerializeField]`), zero-allocation `Update()`, `ObjectPool<T>`, `.asmdef` boundaries, batched Unity compilation/tests.
- `conditional/ui-design.md` — follow existing Shaiya PC HUD/modal styling and card patterns.
- `conditional/database.md` & `conditional/system-awareness.md` — static defs in `gamedefs.db` via `data-extractor`; never connect Unity to MSSQL; reuse `ItemDef`/`SkillDef`/`MobDef` and `PlayerState` before creating parallel models.
- `conditional/code-quality.md` & `conditional/testing.md` — C# docstrings/naming, EditMode & PlayMode tests + DevServer `pytest`/`unittest` tests (`test_dev_server.py`, `test_world.py`) shipped with every code change.
- `conditional/branch-gate.md` & `conditional/versioning.md` — branch `T00008` and SemVer bump during `/webkit-implement`.

## 5. Risks

- **Open sibling branches touch the same network contract:** `T00007` (`Character Creation & Deletion`, branch `T00007`, 18/24 tasks) and `T00015` (`Toast Notifications`, Draft) modify `OpcodeTable.cs`, `opcodes.json`, `PacketSerializer.cs`, and `GameClient.cs` — `T00007/touched-files.md:15-18`. Implementing `T00008` before `T00007` merges risks opcode/serializer merge conflicts.
- **No C++ server source in `Shaiya Core Stable v1.4`:** `ps_game.exe`, `sdev.dll`, and `Game.exe` are compiled binaries (`Shaiya Core Client/`, `Server Files/PSM_Client/Bin/`), so exact retail wire opcodes and `sdev.dll` extensions cannot be read as source without a packet capture or disassembly; provisional `opcodes.json` + `DevServer` alignment must be decided before coding.
- **Large consolidated scope across 3 systems:** Merging `T00009` (Inventory/Equipment), `T00010` (NPCs/Quests/Shops/Blacksmith), and `T00020` (non-spear Seff + swing trails + 251 orbiting/looping `.EFT`s + native scale parity) touches Network, Data, Combat, Entities, UI Prefabs, Editor AssetPipeline, and DevServer. Splitting `/webkit-specify` into clear sub-phases/FR groups is essential to keep `FrameBudgetTests` (`0 B` GC) and `WorldSceneTests` green.
- **`ShaiyaPcInventoryModal` vs `InventoryCard`/`CharacterSheetCard` split:** `ShaiyaPcInventoryModal` is the active in-world PC-styled window (`ShaiyaPcHudStyler.cs:881`), while `InventoryCard`/`CharacterSheetCard` exist from `T00003`. Changing `IInventoryActionHandler` or `IPlayerStateProvider` affects both.

## 6. Open Questions

- **Wire opcodes — retail `ps_game.exe` vs provisional `opcodes.json` + `DevServer`:** Should `T00008` target `tools/DevServer` using provisional `opcodes.json` entries (extending the `T00005`/`T00006` pattern, including real-world packet structures modeled after Shaiya EP5.4 `0x0201`–`0x0204`, `0x07xx`/`0x09xx` shop/quest/enchant), or wait for live packet captures of `ps_game.exe` + `sdev.dll`?
- **Inventory & Equipment scope boundaries:**
  - Does `T00008` include **both** `ShaiyaPcInventoryModal` and legacy `InventoryCard`/`CharacterSheetCard` stat updates, or `ShaiyaPcInventoryModal` + `StatusHud` + a Character Stats window (`CharacterButton` in `ShaiyaPcHudStyler.cs:850`)?
  - Should `ServerPlayerStateProvider` switch from optimistic local mutation (`PlayerState.EquipFromBag` etc.) to server-acknowledged mutation (send request → apply server `InventoryUpdate` + `ResourceUpdate` + `PlayerInfoUpdate`), and how are item `Quality` (durability), `CraftName`/Lapis sockets (`Gem1`–`Gem6`), and `EnchantLevel` carried on `InventorySlotState` / `InventoryUpdatePacket`?
  - Should `QuickPotionBar` bind to bag consumables (tap-to-assign or auto-bind HP/MP/SP potions) and send consume packets?
- **NPC, Quest & Merchant Shop scope boundaries:**
  - Which Map 1 NPC services are in scope for `T00008`: Merchants (Buy/Sell + Repair), Quest NPCs (Accept/Progress/Turn-in + Quest Log via `QuestButton`), Blacksmith (Lapis link/extract + Lapisia Enchant per `ItemEnchant.ini` + Repair), Warehouse Keeper (`Dana Druimos` / `Donne Straider` / `Norman Diero` in `Map1NpcLabels.cs`), Gatekeeper (`Teleport.ini`), or a defined subset?
  - How will `NpcQuest.SData` (and `SetItem.ini` / `ItemEnchant.ini`) be exported to `gamedefs.db` or `Assets/StreamingAssets/` (`tools/data-extractor` vs Python `SData` parser against `staging/Npc/NpcQuest.SData`) since MSSQL may not be running locally on macOS?
- **PC VFX Parity scope boundaries:**
  - Which `.EFT` categories from the `638` staged `.EFT` files are required in `T00008` (player active skills in `Skill.SData`, buffs, monster attacks, map environment `A1_world.EFT`/`B1_world.EFT`, or a curated Map 1 + playable-class set), and how should `0xd4`/`0xd8` (loop/orbiting) and `EF3` fields (`0x150`, `0x154`) be interpreted?
  - Should `MountSummon.Emitters[0].EmitterScale` (`0.22f` cap in `PcCombatEffectsBuilder.cs:41`) revert to `1.0f` ("exact native EFT/Seff particle scale/transform parity" per `ROADMAP.md`) or keep a mobile camera-framing adjustment?
  - What do `Weapon.Seff` records `91..248` (`blend=3` on record `169`) map to in `Game.exe`, and how should weapon swing trails (`Strip/` vs runtime ribbon/trail) behave per weapon type?

<!-- Run history -->
