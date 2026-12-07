# Touched Files — Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity

| Field | Value |
| --- | --- |
| Ticket | T00008 (shaiya-mobile) |
| Context Run | v1 — 2026-11-18 |

Paths are relative to `shaiya-mobile/` unless noted otherwise.

## 1. Modify

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| `Assets/Scripts/Network/OpcodeTable.cs` | `OpcodeNames`, `All` | register inventory, shop, quest, blacksmith, and buff/VFX opcodes | `Assets/Scripts/Network/OpcodeTable.cs:8-56` |
| `Assets/Resources/Network/opcodes.json` | `entries` | map new provisional opcode names to values | `Assets/Resources/Network/opcodes.json:4-37` |
| `Assets/Scripts/Network/PacketSerializer.cs` | packet structs, `Write()`, `TryRead()` | serialize inventory mutations, stat updates, NPC/quest/shop/enchant packets | `Assets/Scripts/Network/PacketSerializer.cs:387-760` |
| `Assets/Scripts/Network/GameClient.cs` | packet handlers & send methods | send inventory/NPC/quest/shop/enchant requests; apply server responses | `Assets/Scripts/Network/GameClient.cs:38-126` |
| `Assets/Scripts/UI/State/IPlayerStateProvider.cs` | `InventorySlotState`, `IInventoryActionHandler` | carry per-item enchant/lapis/durability & stats if confirmed by spec | `Assets/Scripts/UI/State/IPlayerStateProvider.cs:10-48,129-137` |
| `Assets/Scripts/Network/State/PlayerState.cs` | `Apply()`, mutation methods | store server-authoritative item metadata, stats, quests, and sync | `Assets/Scripts/Network/State/PlayerState.cs:8-147` |
| `Assets/Scripts/Network/State/ServerPlayerStateProvider.cs` | `IInventoryActionHandler` methods | route UI actions through `GameClient` instead of local-only mutation | `Assets/Scripts/Network/State/ServerPlayerStateProvider.cs:11-41` |
| `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs` | `OnPrimaryAction()`, `OnMoveAction()`, `OnDropAction()`, `UpdateDetailBox()` | bind live server responses, item enchant/lapis/set details, rejection notices | `Assets/Scripts/Combat/ShaiyaPcInventoryModal.cs:625-718` |
| `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` | `StyleMenuButtons()` | wire `CharacterButton`, `SkillsButton`, `QuestButton` modals & buff/quick-bar icons | `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:847-884` |
| `Assets/Scripts/Combat/WorldBootstrap.cs` | `TryTapTarget()`, `LateUpdate()`, `QuickSlot`, `OnDamageApplied()` | NPC proximity interact trigger, QuickPotionBar consume, per-item weapon glow & skill/buff VFX | `Assets/Scripts/Combat/WorldBootstrap.cs:787-921,826-843` |
| `Assets/Scripts/Entities/PlayerEntity.cs` | `SetWeaponType()`, attack/trail hooks | weapon swing trail lifecycle and skill/cast animation timing parity | `Assets/Scripts/Entities/PlayerEntity.cs:272-366` |
| `Assets/Scripts/Data/GameDatabase.cs` | `Initialize()`, lookup dictionaries | load NPC, shop, quest, set-item, and enchant definitions if stored in SQLite | `Assets/Scripts/Data/GameDatabase.cs:20-113` |
| `Assets/Scripts/Formats/ShaiyaEftReader.cs` | `Parse()` | interpret `EF3` (`0x150`/`0x154`) & motion/loop (`0xd4`/`0xd8`) fields for remaining `.EFT`s | `Assets/Scripts/Formats/ShaiyaEftReader.cs:40-112` |
| `Assets/Scripts/Combat/PcCombatEffectCatalog.cs` | `PcCombatEffectCatalog`, `PcEffectEmitterData` | store skill/buff/monster/environment `.EFT` sequences and loop/orbit flags | `Assets/Scripts/Combat/PcCombatEffectCatalog.cs:30-102` |
| `Assets/Scripts/Combat/PcCombatEffectPlayer.cs` | `Playback`, `Emitter.Tick()` | play looping/orbiting `.EFT` sequences and native scale/transform parity | `Assets/Scripts/Combat/PcCombatEffectPlayer.cs:95-250` |
| `Assets/Editor/World/PcCombatEffectsBuilder.cs` | `Build()`, `ConvertSequence()` | import remaining `.EFT` sequences (`0xd4`/`0xd8` + native scale parity) | `Assets/Editor/World/PcCombatEffectsBuilder.cs:18-156` |
| `Assets/Scripts/UI/Screens/PcWeaponGlowCatalog.cs` | `RecordFor()`, `Profiles` | support remaining `Weapon.Seff` records (`91..248`) & blend modes (`0`, `3`) | `Assets/Scripts/UI/Screens/PcWeaponGlowCatalog.cs:31-45` |
| `Assets/Scripts/UI/Screens/PcWeaponGlowPlayer.cs` | `Bind()`, `Emitter.Tick()` | non-spear mount offsets, dual-wield/bow/staff parity, blend mode `3` | `Assets/Scripts/UI/Screens/PcWeaponGlowPlayer.cs:51-74,203-269` |
| `Assets/Editor/World/PcWeaponGlowBuilder.cs` | `Build()` | import all verified `Weapon.Seff` records and blend modes without throwing | `Assets/Editor/World/PcWeaponGlowBuilder.cs:16-61` |
| `Assets/Resources/PcCombatEffects.asset` & `Assets/Resources/PcWeaponGlow.asset` | serialized catalogs | regenerate updated PC VFX catalogs via Editor builders | `Assets/Editor/World/PcCombatEffectsBuilder.cs:15`; `PcWeaponGlowBuilder.cs:22` |
| `tools/DevServer/dev_server.py` & `tools/DevServer/world.py` | `handle()`, `WorldSession` | authoritative inventory/equipment, stat calc, NPC/quest/shop/blacksmith handlers | `tools/DevServer/dev_server.py:369-483`; `tools/DevServer/world.py:783-938` |
| `CHANGELOG.md` & `ProjectSettings/ProjectSettings.asset` | `bundleVersion` | version bump at end of implementation per `conditional/versioning.md` | `ProjectSettings/ProjectSettings.asset:152` (`0.10.0`) |

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `Assets/Scripts/UI/Modals/` or `Assets/Scripts/Combat/` (`NpcDialogModal.cs`, `MerchantShopModal.cs`, `QuestLogModal.cs`, `BlacksmithModal.cs`) + `Assets/Resources/UI/*.prefab` + `Assets/Editor/World/*Builder.cs` | no NPC dialogue, quest, shop, or blacksmith UI/prefab exists (`mobile-game.md` §2.B requires Prefab-first `[SerializeField]` UI) | `ls Assets/Prefabs/UI/Cards/ Assets/Resources/UI/` → only `ShaiyaPcInventoryModal`, `InventoryCard`, `CharacterSheetCard`, `ItemMallCard` |
| `Assets/Scripts/Data/Models/{NpcDef,QuestDef,ShopDef,EnchantDef}.cs` | `Assets/Scripts/Data/Models/` only has `ItemDef`, `MobDef`, `ProductDef`, `SkillDef` | `ls Assets/Scripts/Data/Models/` → 4 models |
| `Assets/Scripts/Combat/WeaponSwingTrail.cs` (or pooled trail component) | no weapon swing trail runtime component exists | `grep -rn "WeaponTrail\|TrailRenderer" Assets/Scripts/` → 0 hits |
| `tools/DevServer/npc_quest_parser.py` (or `tools/data-extractor/` extension) | nothing parses `NpcQuest.SData` / `ItemEnchant.ini` / `SetItem.ini` for runtime & DevServer yet | `grep -rn "NpcQuest\|ItemEnchant" Assets/Scripts/ tools/` → only `Map1NpcLabels.cs` comment |
| `Assets/Tests/EditMode/{Network,Combat,Data}/*Tests.cs`, `Assets/Tests/PlayMode/Combat/*Tests.cs`, `tools/DevServer/test_inventory_npc.py` | unit/PlayMode/DevServer coverage for new packets, NPC/shop/quest/enchant, and VFX | `ls Assets/Tests/EditMode/Combat/ Assets/Tests/PlayMode/Combat/` |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `Assets/Scripts/Entities/Map1NpcLabels.cs` | Map 1 NPC coordinates, model IDs, titles, and names (`1.svmap` + `NpcQuest.SData`) | already resolves all Map 1 NPCs at spawn (`WorldBootstrap.cs:1883`) |
| `Assets/Scripts/UI/Components/ItemDetailFormatter.cs` | centralized item stat tooltip formatting | reuse/extend for shop, blacksmith, and inventory tooltips (`ShaiyaPcInventoryModal.cs:651`) |
| `Assets/Scripts/UI/Screens/WeaponArming.cs` | weapon hand/shield/dual-wield/bow/spear mount rules | authoritative weapon hold classification (`WeaponArming.cs:37-80`) |
| `Assets/Scripts/Formats/ShaiyaSeffReader.cs` | binary `Weapon.Seff` format-7 parser (all 249 records) | already parses all 249 records cleanly; only the builder filtered `1..90` |
| `Assets/Scripts/UI/Hud/StatusHud.cs` & `QuickPotionBar.cs` | HUD resource bars, target frame, menu buttons, 8-slot quick bar | existing HUD shell and 0 B GC char-buffer pattern |
| `Assets/Editor/World/PcInventoryModalBuilder.cs` | Editor prefab-authoring pattern with `[SerializeField]` bindings | template for authoring new PC-styled UI prefabs (`mobile-game.md` §2.B) |
| `tools/asset-extractor/staging/{Interface,Intf_epi6,Effect,Strip,Npc,Item,Character}/` | extracted PC textures, `.EFT`, `Weapon.Seff`, `Strip/`, `NpcQuest.SData`, `sysmsg-uni.txt` | verified PC source data for parity without re-extracting `data.saf` |
| `Shaiya Core Stable v1.4/Server Files/PSM_Client/Bin/Data/{ItemEnchant,SetItem,Teleport}.ini` | exact PC enchant rates/bonuses, set bonuses, and gatekeeper destinations | authoritative PC formulas and tables |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `Assets/Scripts/Network/AsyncSocketClient.cs`, `PacketReader.cs`, `PacketWriter.cs`, `IPacketCipher.cs`, `ReconnectPolicy.cs`, `SessionStore.cs`, `PlatformSecureStorage.cs` | shared T00005 transport/security primitives verified by `ReceiveAllocationTests`, `DrainBudgetTests`, `PacketReaderTests`, `PacketWriterTests` |
| `Assets/Scripts/UI/Screens/{LoginScreen,CharacterSelectScreen,CharacterCreateScreen,CharacterDaisPreview,NetworkSessionManager}.cs` *(except merge-safe coordination with `T00007`)* | out-of-world login/faction/roster/create screens; `T00007` is actively editing creation on branch `T00007` |
| `Assets/Scripts/UI/Cards/ItemMallCard.cs` | T00003 Item Mall card; separate from NPC merchant shops |
| `Shaiya Core Stable v1.4/**` | authoritative PC server/client reference archive; read-only |
| `Library/`, `Temp/`, `obj/`, `Logs/`, `Assets/Art/Generated/**` *(as hand-edited output)* | generated/machine-managed; regenerate via Editor pipeline only |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `Assets/Tests/EditMode/Network/OpcodeTableTests.cs` | exists — extend | assert new opcode names load from `opcodes.json` |
| `Assets/Tests/EditMode/Network/PacketSerializerTests.cs` | exists — extend | round-trip encoding/decoding for inventory, NPC, quest, shop, enchant packets |
| `Assets/Tests/EditMode/Combat/PcWeaponGlowTests.cs` | exists — extend | all `Weapon.Seff` weapon types/records (`91..248`), blend `3`, non-spear glow & 0 B GC |
| `Assets/Tests/EditMode/Combat/PcCombatEffectsTests.cs` | exists — extend | `0xd4`/`0xd8` looping/orbiting `.EFT`s, `EF3`, native scale parity, 0 B GC |
| `Assets/Tests/PlayMode/Combat/PcInventoryModalTests.cs` | exists — extend | server-backed equip/unequip/use/move/drop, stat updates, QuickPotionBar |
| `Assets/Tests/PlayMode/Combat/PcWeaponGlowFlowTests.cs` & `SpearImpactFlowTests.cs` | exists — keep green + extend | in-world non-spear weapon glow, swing trails, skill/buff `.EFT` playback |
| `Assets/Tests/PlayMode/Combat/FrameBudgetTests.cs` | exists — keep green | `0 B` per-frame GC allocation budget with new VFX/UI systems |
| `Assets/Tests/EditMode/Combat/WorldSceneTests.cs` | exists — keep green | `World.unity` pool caps and single HUD controls |
| `tools/DevServer/test_dev_server.py` & `tools/DevServer/test_world.py` | exists — extend | DevServer inventory mutations, stat recalculation, NPC/quest/shop/enchant simulation |
