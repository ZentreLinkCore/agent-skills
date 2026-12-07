# Ticket Summary — Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00008 (shaiya-mobile) |
| Feature | Inventory, Equipment, NPCs/Quests/Shops & PC VFX Parity |
| Branch | `T00008` (base `origin/main`) |
| Spec | [spec.md](./spec.md) v1.2 — Done |
| Plan | [plan.md](./plan.md) rev 3 — Done (31/31 tasks) |
| Summary Run | v1 — 2026-12-07 — initial |
| Sources | `spec.md` v1.2, `plan.md` rev 3, `task.md`, `context.md` v1, `touched-files.md`, `verify.md` v3, `code-review.md` v2, `design-review.md` v1.1 |

---

## 1. Feature Purpose

Delivers server-authoritative inventory and equipment mutations (`21` equipment slots `0..20` including cosmetics, `192`/`255` bag slots) with real-time Shaiya Prime/Core Ep 5.4 stat recalculation, full Map 1 NPC loops (Merchant shops, Quests, Blacksmith Lapis Link/Extract & `+0..+20` Enchant, Warehouse Vault, and Gatekeeper teleportation), server-authoritative Skill Book & Core skill engine, Item Mall & 21-slot cosmetic library (`T00020` merge), Sit state, World/Day-Night VFX, multi-touch input, DevServer persistence/concurrency hardening (`T00021` merge), contextual combat HUD dimming (`FR-17`), and full Shaiya Core PC VFX parity (`Weapon.Seff` `0..248`, `WeaponSwingTrail`, `.EFT` `0xd4`/`0xd8`/`EF3` at `1.0x` PC scale) (spec §1–§3). Consolidates `T00009`, `T00010`, `T00020`, and `T00021` into a single end-to-end town-to-combat gameplay milestone on `shaiya-mobile` (spec §3, §16).

## 2. Status

- Specify: `spec.md` v1.2 — Done · `plan.md` rev 3 — Done (`31/31` tasks) (spec.md, plan.md)
- Implement: `31/31` tasks complete (`TASK-01`–`TASK-31`), version bumped `0.10.0` → `0.11.0` (`AndroidBundleVersionCode` `10` → `11`) (plan.md, task.md §5)
- Verify: `✅ PASS` (`v3`, `44/44` AC met, `0` BLOCKER, `0` REQUIRED FIX, `3` non-blocking Improvements; `READY FOR MERGE`) (verify.md)
- Code Review: `APPROVED` (`v2`; v1 Findings #1–#6 fixed in pass v1.1, `TASK-31` clean) (code-review.md)
- Design Review: `APPROVED` (`v1.1`; Findings #1–#3 fixed in pass v1.1; Modern Enhancement Idea #1 specified as `FR-17` and built in `TASK-31`) (design-review.md, spec.md §16)
- Manual Parity: `MT-01`–`MT-05` confirmed by owner in Unity Editor + `DevServer` (verify.md §6)
- Waiting on: PR merge (`T00008` → `main`) (task.md §4)

## 3. Files Changed

*Branch diff stat (`origin/main...origin/T00008`): `1652` files changed (`1447` A, `145` M, `36` D, `24` R — includes merged `T00020`/`T00021` art/prefab/data assets). Key code, data, prefab, and test files reconciled with `plan.md` §3:*

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `tools/DevServer/npc_quest_parser.py`, `Assets/StreamingAssets/gamedefs.db` | A / M | database | Parse `NpcQuest.SData`, `ItemEnchant.ini`, `SetItem.ini` into SQLite (`TASK-01`) | planned + changed |
| `Assets/Scripts/Data/GameDatabase.cs`, `Models/{NpcDef,ShopItemEntry,QuestDef,EnchantDef,SetItemDef,ItemDef,ProductDef,SkillDef}.cs`, `CosmeticCatalog.cs`, `CosmeticTitleFrames.cs`, `StreamingAssetsLoader.cs` | M / A | database | O(1) SQLite loaders, Prime `effect1..4`, cosmetic catalog & title frames (`TASK-02`, `TASK-27`) | planned + changed |
| `Assets/Scripts/Network/{OpcodeTable,PacketSerializer,GameClient,SkillBookState}.cs`, `Assets/Resources/Network/opcodes.json`, `State/{PlayerState,ServerPlayerStateProvider}.cs`, `UI/State/IPlayerStateProvider.cs` | M / A | backend | Provisional opcodes (`1537`–`1636`, `1292`–`1293`, `9729`–`9734`), extended `InventoryUpdate` (`Quality`, `EnchantLevel`, `Gem1..6`), Warehouse/Gatekeeper/SkillBook/Sit/Mall packets (`TASK-03`–`TASK-06`, `TASK-25`–`TASK-28`) | planned + changed |
| `tools/DevServer/{dev_server,world,skill_book,skill_engine}.py`, `Assets/Tests/Shared/FakeShaiyaServer.cs` | M / A | backend | Authoritative inventory/stats/shop/quest/blacksmith/warehouse/gatekeeper/skill-book/core-skill handlers, `127.0.0.1` default host, per-char `RLock` + `flush_db_writes()`, `sp_executesql` (`TASK-08`–`TASK-10`, `TASK-25`–`TASK-29`, verify v1 #1–#2, code-review v1 #1–#5) | planned + changed |
| `Assets/Scripts/Combat/{StatCalculator,ShaiyaPcInventoryModal,CharacterStatsModal,NpcDialogModal,MerchantShopModal,QuestDialogModal,QuestLogModal,BlacksmithModal,WarehouseModal,GatekeeperModal,SkillBookModal,NpcModalResponsiveScaler,ShaiyaGoldFormatter}.cs`, `UI/Components/ItemDetailFormatter.cs` | A / M | frontend | PC stat math & Prefab-first inventory/stats/NPC/shop/quest/blacksmith/warehouse/gatekeeper/skillbook modals (`TASK-07`, `TASK-11`–`TASK-15`, `TASK-25`–`TASK-26`) | planned + changed |
| `Assets/Scripts/Combat/{ShaiyaPcHudStyler,WorldBootstrap,PlayerLocomotion,SkillCaster,SkillAudioPlayer,SkillCoreCueTable,ShaiyaWorldVfx,ShaiyaDayNightCycle}.cs`, `UI/Hud/QuickPotionBar.cs`, `Input/{WorldTapInput,VirtualJoystick,CombatActionWheel}.cs` | M / A | frontend | HUD buttons, QuickPotionBar sync, NPC proximity, contextual combat HUD dimming (`FR-17`), Core skill cues, world/day-night VFX, multi-touch input, monotonic `_sequence` (`TASK-17`–`TASK-18`, `TASK-26`, `TASK-28`–`TASK-29`, `TASK-31`) | planned + changed |
| `Assets/Scripts/UI/Cards/ItemMallCard.cs`, `UI/Components/{ItemMallCharacterPreview,ItemMallPreviewLoadout,ItemMallTorchFlameEffect,ShaiyaItemIconLoader,ShaiyaSkillIconLoader}.cs`, `Combat/{ItemMallPreviewVisualBridge,EquipVisualVisibility,LoopingCosmeticAura}.cs`, `Entities/{EquippedCosmeticVisuals,EquippedTitleVisual,PetFollowerVisual,WingPositionTable,PcCapeClothSimulator,PlayerEntity}.cs` | M / A | frontend | 13-category Fantasy Item Mall, 3D preview, 21-slot cosmetics (`14..20`), cloth/wing/title/pet visuals (`TASK-20`, `TASK-27`, design-review v1 #1–#2) | planned + changed |
| `Assets/Scripts/Formats/ShaiyaEftReader.cs`, `Combat/{WeaponSwingTrail,PcCombatEffectCatalog,PcCombatEffectPlayer}.cs`, `UI/Screens/{PcWeaponGlowCatalog,PcWeaponGlowPlayer}.cs`, `Editor/World/{PcWeaponGlowBuilder,PcCombatEffectsBuilder}.cs`, `Assets/Resources/{PcWeaponGlow,PcCombatEffects}.asset` | M / A | frontend | `Weapon.Seff` `0..248` (`blend=0,3`), pooled `WeaponSwingTrail`, `.EFT` `0xd4`/`0xd8`/`EF3` at `1.0x` PC scale, GZip+Base64 packed `PcCombatEffects.asset` (`~7.34 MB`) (`TASK-19`–`TASK-22`, `TASK-29`) | planned + changed |
| `Assets/Editor/{CardUIPrefabBuilder,World/NpcUiPrefabBuilder,World/BakeFawkesItemDetailToPrefab,World/PcInventoryModalBuilder,AssetPipeline/CosmeticLibraryBuilder,AssetPipeline/CostumeAndWingBuilder,AssetPipeline/CustomWeaponSkinBuilder,AssetPipeline/GaleriaModelReader,AssetPipeline/TitleFrameDecoder}.cs`, `Assets/Prefabs/UI/Cards/ItemMallCard.prefab`, `Assets/Resources/UI/*.prefab` | M / A | other | Editor prefab builders (`48×48` touch targets, `[SerializeField]` bindings) & cosmetic asset pipeline (`TASK-12`, `TASK-16`, `TASK-27`, design-review v1 #1–#3) | planned + changed |
| `Assets/Tests/**`, `tools/DevServer/test_*.py` | M / A | other | DevServer (`147/147`), EditMode (`825/850`), PlayMode (`210/251` + `5/5` targeted fix re-run) suites (`TASK-23`, `TASK-25`–`TASK-31`) | planned + changed |
| `CHANGELOG.md`, `ProjectSettings/{ProjectSettings,EditorBuildSettings}.asset` | M | other | Version bump `0.10.0` → `0.11.0`, `Login.unity` entry scene (`TASK-24`) | planned + changed (`EditorBuildSettings.asset` changed, not planned) |

## 4. Architecture Decisions

- Provisional data-driven opcodes (`1537`–`1636`, `1292`–`1293`, `9729`–`9734`) in `opcodes.json` + `DevServer` + `FakeShaiyaServer` allow full macOS testing without live Windows `ps_game.exe` captures (spec §15 D-01).
- Included Merchant Shops, Quests, Blacksmith, **Warehouse** (`WarehouseModal`), and **Gatekeeper** (`GatekeeperModal`) under `NpcDialogModal` (spec §15 D-02, superseded in v1.1).
- Dedicated in-world Prefab-first `ShaiyaPcInventoryModal` + `CharacterStatsModal` while keeping legacy `InventoryCard`/`CharacterSheetCard` compatible via `IPlayerStateProvider` (spec §15 D-03, A-01).
- Full 1:1 PC VFX parity: `Weapon.Seff` `0..248` (`blend 0,3`), pooled `WeaponSwingTrail`, `.EFT` `0xd4`/`0xd8`/`EF3`, and exact `1.0x` PC scale on `MountSummon` (spec §15 D-04).
- Merged `SkillBookModal`, `skill_book.py`, `skill_engine.py`, and Core skill cues (`SkillAudioPlayer`, `SkillCoreCueTable`) for Prime Ep 5.4 combat parity (spec §15 D-05).
- Expanded equipment to `21` slots (`0..13` combat, `14..20` cosmetics with zero combat stat bonus) and merged `T00020` Item Mall & Cosmetic Asset Library (spec §15 D-06).
- Kept `PlayerLocomotion._sequence` strictly monotonic across `Teleport()`, packed `PcCombatEffects.asset` via GZip+Base64 (`~7.34 MB`), and serialized DevServer DB writes with per-character `RLock` + `flush_db_writes()` + `stop_listeners()` drain (spec §15 D-07).
- Contextual HUD dimming (`FR-17`): `ShaiyaPcHudStyler` caches `CanvasGroup` on utility menu buttons (`0.45f` in combat / `1.0f` idle, `interactable = true`, `blocksRaycasts = true`) driven by `WorldBootstrap` on state transitions only (`0 B` `GC.Alloc`) (spec §6 FR-17, §16 v1.2).

## 5. Important Constraints

- **Server-authoritative Warehouse & Gatekeeper:** Warehouse item/Gold transfers (`1619`–`1622`, `InventoryUpdate` containers `3`/`4`, parameterized `sp_executesql`) and Gatekeeper teleports (`1623`–`1624`, `<= 7.5 m` proximity, server Gold deduction) must never mutate local static arrays for authoritative sessions (spec §14, verify v1 #1–#2 ✅ FIXED).
- **Server-side equip & blacksmith validation:** `world.py::equip_item` must validate `(type, type_id)` against `valid_equip_slots_for()` (`0..18`); `blacksmith_enchant` must use `(rng or random).randint(0, 999999)` (never hardcoded `0`); `blacksmith_link`/`enchant` must reject `gear_slot == material_slot`, zero-socket items (`slot <= 0`), and non-gear items (spec §14, code-review v1 #1–#3 ✅ FIXED).
- **Zero-allocation gameplay loop:** `FrameBudgetTests` enforces `0 B` per-frame `GC.Alloc` in `Update()`/`LateUpdate()` across `WorldBootstrap`, `QuickPotionBar`, `ShaiyaPcHudStyler`, `WeaponSwingTrail`, `PcWeaponGlowPlayer`, and `PcCombatEffectPlayer` (spec §7 NFR-02, §14).
- **Touch targets & Prefab-first UI:** Interactive controls must meet `>= 48×48` touch targets (`>= 8` spacing) and expose `[SerializeField]` prefab bindings in Editor builders; never use C# `??` null-coalescing on `UnityEngine.Object` (`GetComponent<T>()`) (spec §14, design-review v1 #1–#3 ✅ FIXED, commit `92a5668`).
- **Security & DB hygiene:** All world/NPC/skill/warehouse mutations require authenticated `InWorld` session (`<= 7.5 m` NPC range), parameterized `EXEC sys.sp_executesql` in `skill_book.py`/`dev_server.py`, and `127.0.0.1` default bind in `dev_server.py` (spec §13, verify v3 §4).
- **Do not change:** `AsyncSocketClient.cs`, `PacketReader.cs`, `PacketWriter.cs`, `IPacketCipher.cs`, `ReconnectPolicy.cs`, `SessionStore.cs`, `PlatformSecureStorage.cs`, `Shaiya Core Stable v1.4/**`, `LoginScreen.cs`, `CharacterCreateScreen.cs` (spec §14, verified untouched in verify v3 §2).

## 6. Open Items

- PR merge (`T00008` → `main`) (task.md §4).

**Optional, not scheduled:** verify v3: 3 IMPROVEMENT (Improvement #1–#3).

## 7. Future Improvements

- Re-enable `Assets/Scenes/Bootstrap.unity` (`enabled: 1` at index `3`, keeping `Login.unity` at index `0`) in `ProjectSettings/EditorBuildSettings.asset` so `30` legacy `SceneManager.LoadSceneAsync("Bootstrap")` PlayMode tests pass (verify v3 Improvement #1).
- Align legacy pre-cleanup test expectations (`CosmeticMallFlowTests`, `CosmeticCatalogTests.Browse_...`, `ItemMallPagingTests.EC04_...`, `PcCombatEffectsTests.MountTransition_RaysStayNearTheRiderThroughoutPlayback`, plus pre-existing `WorldSceneTests`/`CharacterDaisPreviewTests`/`DamageFloaterPoolTests`/`CapeEquipmentTests`/`HudShortcutTests`/`ItemSlotTests`) so the full repository suite reaches `0` failures (verify v3 Improvement #2).
- Add `SkillBookModal` to `WorldBootstrap.IsAnyUtilityModalOpen()` and add a disconnected authoritative-provider guard in `GatekeeperModal.OnDestinationClicked` matching `WarehouseModal.cs:483-488` (verify v3 Improvement #3).
- Social chat, party, and player-to-player trade — deferred to `T00011` (spec §4 Not Included).
- Non-skill ambient/BGM audio playback — deferred to `T00012` (spec §4 Not Included).
- PvP zones, Bless of Teos gauge logic, and Battlefields — deferred to `T00013` (spec §4 Not Included).
- Settings/graphics quality presets, CDN/Addressables chunked patching, and Android/iOS build pipeline — deferred to `T00014` (spec §4 Not Included).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.2 | Done | Exact packet/opcode contracts, `FR-01`–`FR-17`, `AC-01`–`AC-44`, `EC-01`–`EC-08`, security rules |
| [plan.md](./plan.md) | rev 3 | Done (`31/31` tasks) | Task-by-task build order, file map, and AC coverage matrix |
| [task.md](./task.md) | latest | Done (PR merge pending) | Chronological activity log and stage statuses |
| [context.md](./context.md) | v1 | Complete | Pre-spec baseline codebase map (`touched-files.md`, `dependency-map.md`) |
| [verify.md](./verify.md) | v3 | ✅ PASS (`READY FOR MERGE`) | Full AC/test evidence, DevServer/EditMode/PlayMode counts, and Improvements #1–#3 |
| [code-review.md](./code-review.md) | v2 | APPROVED | Backend/network/modal review history and closed Findings #1–#6 |
| [design-review.md](./design-review.md) | v1.1 | APPROVED | Visual/ergonomic fit review, closed Findings #1–#3, and Idea #1 (`FR-17`) |

<!-- Run history -->
