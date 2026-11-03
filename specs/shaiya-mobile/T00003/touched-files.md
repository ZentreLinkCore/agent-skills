# Touched Files — Mobile Card UI System

| Field | Value |
| --- | --- |
| Ticket | T00003 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

Paths assume the Unity project sits at the **repository root**, matching T00001 and T00002. Unresolved — see `context.md` §6; if `/webkit-specify` places the project in `shaiya-mobile/`, every row gains that prefix.

## 1. Modify

None. No Unity project, UI script or prefab exists: `Assets/`, `Assets/Scripts/UI/`, `Assets/UI/`, `Assets/Prefabs/` all checked → `ABSENT`. The canvas this ticket mounts cards on is itself a T00002 Create candidate, so T00003 extends files that do not yet exist — `/webkit-specify` must sequence it after T00002.

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `Assets/Scripts/UI/Cards/CardModalController.cs` | Opens, closes, stacks and animates card overlays; nothing manages modal state | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/Cards/InventoryCard.cs` | Card inventory grid bound to `GameDatabase` item lookups | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/Cards/CharacterSheetCard.cs` | Equipment sheet and stat panel replacing `SHEET_STATUS` | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/Cards/ItemMallCard.cs` | Item Mall carousel over `product_defs` | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/Hud/StatusHud.cs` | Always-on HP / MP / SP bars with zero-allocation text updates | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/Hud/ResourceBar.cs` | Reusable fill bar shared by the three HUD resources | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/Components/ItemSlot.cs` | 48 dp item slot cell: icon, stack count, rarity frame | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/Components/VirtualizedGrid.cs` | Recycles slot cells so a large bag does not instantiate per item | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Scripts/UI/UI.asmdef` | UI assembly module — created by T00002 if it lands first, otherwise here | `Test-Path Assets/Scripts/UI` → False |
| `Assets/Prefabs/UI/Cards/InventoryCard.prefab` | Card shell, grid viewport and close affordance | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/UI/Cards/CharacterSheetCard.prefab` | Equipment slot layout and stat rows | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/UI/Cards/ItemMallCard.prefab` | Horizontal carousel with paged product tiles | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/UI/Hud/StatusHud.prefab` | HP / MP / SP bar cluster anchored inside the safe area | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/UI/Components/ItemSlot.prefab` | Pooled slot cell used by the grid and the carousel | `Test-Path Assets/Prefabs` → False |
| `Assets/UI/Atlases/UI-Cards.spriteatlas` | Sprite atlas keeping card and slot draw calls down | `Test-Path Assets/UI` → False |

Every new asset also ships its generated `.meta` file ([.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)); `.meta` files are not listed row by row.

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `Shaiya Core Client/CONFIG.INI` `[INTERFACE_1920X1200]` | Every desktop window and HUD element with its pixel anchor | The authoritative inventory of what must be re-homed into cards — [Shaiya Core Client/CONFIG.INI:116-168](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L116-L168) |
| `Shaiya Core Client/CONFIG.INI` `[INTERFACE]` | Sheet layout variants (`SHEET_TYPE`, `SHEET_TYPE_SKILL`, `SHEET_BACKPACK`) | Shows inventory presentation is already a player preference — [Shaiya Core Client/CONFIG.INI:26-28](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L26-L28) |
| `Shaiya Core Client/CONFIG.INI` `[IMGUI]` | Reward, Roulette, Settings, NPC and Teleport panels | This build's extra panels, beyond stock EP5.4 — [Shaiya Core Client/CONFIG.INI:192-216](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L192-L216) |
| `Server Files/PSM_Client/Bin/Data/ServerConfig.ini` | `LevelCap=80`, `EnchantCap=20`, `RewardBar=1`, `Roulette=1` | Value ranges and feature toggles the cards must respect — [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:2-5](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L2-L5) |
| `.agents/specs/shaiya-mobile/T00001/spec.md` | `item_defs` / `product_defs` columns and the `GetItem` / `GetSkill` lookup signatures | The data contract every card binds to — [.agents/specs/shaiya-mobile/T00001/spec.md:43-47](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L43-L47) |
| `.agents/specs/shaiya-mobile/T00002/touched-files.md` | Canvas, `SafeAreaAdapter` and `UI.asmdef` paths | Prevents T00003 re-creating the scaffold's files — [.agents/specs/shaiya-mobile/T00002/touched-files.md:28-31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L28-L31) |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `Assets/Scripts/Data/**`, `Assets/StreamingAssets/gamedefs.db` | T00001 owns the data bridge; cards consume it read-only — [.agents/specs/shaiya-mobile/T00001/touched-files.md:15-22](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/touched-files.md#L15-L22) |
| `Assets/Scripts/Input/**`, `Assets/Scripts/Core/**`, `Assets/Settings/URP-*` | T00002 owns the input layer, game manager and render pipeline assets — [.agents/specs/shaiya-mobile/T00002/touched-files.md:24-33](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L24-L33) |
| `Assets/Scripts/Network/**` | T00005 owns the packet bridge that feeds dynamic state |
| `Assets/Scripts/Combat/**`, `Assets/Scripts/Entities/**` | T00006 owns floating damage numbers and world-space health bars |
| `Shaiya Core Client/` | Legacy desktop client: `Game.exe`, `sdev.dll`, `data.saf`/`data.sah` and `CONFIG.INI` are reference only |
| `Server Files/PSM_Client/Bin/` and `Bin/Config/` | Server binaries and production configuration must not be modified |
| `Database/*.bak` | Immutable server reference backups |
| `Tools/`, `tools/` | Vendored third-party Shaiya editors |
| `graphify-out/` | Generated code graph; refreshed with `graphify update .`, never hand-edited |
| `.agents/specs/shaiya-mobile/ROADMAP.md` | Read-only to this skill; a scope change belongs to `/webkit-specify` |
| `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, `.vs/` | Unity caches and build output: never tracked — [.agents/rules/conditional/mobile-game.md:69-70](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L69-L70) |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `Assets/Tests/EditMode/UI/VirtualizedGridTests.cs` | new | Cell recycling: visible-window maths, no allocation past the pool size, correct item index per cell on scroll |
| `Assets/Tests/EditMode/UI/ItemSlotTests.cs` | new | Composite-key binding `(type, typeId)` → icon and stack count; empty-slot and unknown-item fallback |
| `Assets/Tests/EditMode/UI/StatusHudTests.cs` | new | HP / MP / SP fill fractions at zero, full and over-max; `StringBuilder` reuse produces no per-update allocation |
| `Assets/Tests/EditMode/UI/CardModalControllerTests.cs` | new | Open / close / stack ordering, back-navigation closes the topmost card only |
| `Assets/Tests/PlayMode/UI/CardSafeAreaTests.cs` | new | Cards and HUD stay inside a simulated `Screen.safeArea` (notch, home bar, none) and every interactive rect is ≥ 48 dp |

`testing.md` records no Unity Test Framework convention (its tables are PHPUnit and web-frontend only — [.agents/rules/conditional/testing.md:11](file:///C:/ShaiyaServer/.agents/rules/conditional/testing.md#L11)), so this EditMode/PlayMode split is a proposal for `/webkit-specify` to confirm, inherited from T00002's map.
