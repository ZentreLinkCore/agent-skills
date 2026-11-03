# Ticket Context — Mobile Card UI System

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00003 (shaiya-mobile) |
| Feature | Mobile Card UI System |
| Request | /webkit-context T00003 — map the remaining ROADMAP milestone, one ticket per number |
| Context Run | v1.0 — 2026-10-25 — initial |
| Graphify | used — no match for the Unity client layer (graph holds 0 C#/Unity nodes) · commands: `explain "VirtualJoystick" --all` ×1 (no node), graph composition scan ×1 |

---

## 1. Purpose (as requested)

Replace the legacy desktop client's multi-window clutter with a thumb-friendly, card-based mobile UI: a card inventory grid, a character equipment sheet, an Item Mall carousel, and an always-on HUD showing HP, MP and SP. The desktop client draws these as free-floating "sheets" positioned by absolute pixel coordinates per screen resolution; the mobile client presents the same information as animated card overlays sized to the safe area, with every interactive element meeting the 48×48 dp minimum touch target. This is the first ticket that puts the player's own data on screen, and it consumes the item, skill and Item Mall definitions T00001 exports and the canvas and input layer T00002 scaffolds.

## 2. Project Facts That Matter

- Project is `shaiya-mobile` (Unity 3D / C# Mobile); specs live in `.agents/specs/shaiya-mobile/` — [.agents/rules/core/project-gate.md:13](file:///C:/ShaiyaServer/.agents/rules/core/project-gate.md#L13)
- Mobile UI code belongs in `Assets/Scripts/UI/` with assets in `Assets/UI/` — [.agents/rules/conditional/mobile-game.md:15](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L15)
- Card modal contract: animated card overlays replace desktop windows; minimum touch target 48×48 dp with at least 8 dp margin — [.agents/rules/conditional/mobile-game.md:39-41](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L39-L41)
- Canvas contract: Scale With Screen Size, reference `1920×1080` (or `2400×1080`), Match `0.5`, with a `SafeAreaAdapter` on the root canvas — [.agents/rules/conditional/mobile-game.md:35-38](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L35-L38)
- Static item/skill/product data is read locally from the SQLite bridge; dynamic state (inventory contents, gold, HP/MP/SP) arrives only over authoritative network packets — [.agents/rules/conditional/mobile-game.md:44-48](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L44-L48)
- HUD text must not allocate per frame: `StringBuilder` or pre-allocated buffers for HP/MP/EXP updates — [.agents/rules/conditional/mobile-game.md:52-55](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L52-L55)
- Sprite UI is combined into Sprite Atlases to hold down draw calls — [.agents/rules/conditional/mobile-game.md:59-62](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L59-L62)

## 3. Key Findings

- **Entry point:** none exists — there is no Unity project, no `Assets/` tree and no UI code in this repository; every target path checked → `ABSENT`
- The legacy client's window set is enumerable: `SHEET_STATUS`, `SHEET_ITEM`, `SHEET_SKILL`, `SHEET_QUEST`, `SHEET_GUILD`, `SHEET_SUB` and `SHEET_OPTION`, each with absolute X/Y anchors per resolution — [Shaiya Core Client/CONFIG.INI:117-131](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L117-L131)
- Desktop HUD elements to fold into the mobile HUD: status info bar, status mini bar, party mini bar, quickslot, quickslot-plus, quickslot-potion, revolver slot, minimap, map board, chat, attack alert, quest mini — [Shaiya Core Client/CONFIG.INI:131-168](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L131-L168)
- Inventory presentation is already a user preference on desktop: `SHEET_TYPE=0`, `SHEET_TYPE_SKILL=3`, `SHEET_BACKPACK=1` select the sheet layout variants — [Shaiya Core Client/CONFIG.INI:26-28](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L26-L28)
- This server build adds custom panels beyond stock Shaiya — Reward, Roulette, Settings, NPC and Teleport buttons with their own panels — so the mobile card set is larger than the stock EP5.4 one — [Shaiya Core Client/CONFIG.INI:192-216](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L192-L216)
- The Reward bar and Roulette panels are server-toggled features, not always present: `RewardBar=1`, `Roulette=1` — [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:4-5](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L4-L5)
- Server caps that bound what the cards must render: `LevelCap=80`, `EnchantCap=20` — [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:2-3](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L2-L3)
- The item fields the inventory and equipment cards render are fixed by T00001's extraction contract: `Icon`, `Model`, `SlotCount`, `Attack`, `Defense`, `Resist`, `Weight`, `ReqLevel` and the six stat requirements — [.agents/specs/shaiya-mobile/T00001/spec.md:43](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L43)
- The Item Mall carousel's data contract is `ProductList` → `ProductCode`, `ItemType`, `ItemTypeID`, `ItemCount`, `BuyCost` — [.agents/specs/shaiya-mobile/T00001/spec.md:46](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L46)
- Items are addressed by a **composite key**, not a single id: `GetItem(byte type, byte typeId)`; mobs by `GetMob(short mobId)` and skills by `GetSkill(short skillId, byte level)` — [.agents/specs/shaiya-mobile/T00001/spec.md:47](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L47)
- Both upstream dependencies are unbuilt: T00001 is 0/5 tasks and T00002 has no spec yet, so neither `GameDatabase` nor the root canvas exists to build on — [.agents/specs/shaiya-mobile/T00001/task.md:31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/task.md#L31)
- Item and product **icon artwork** is not covered by T00001 (which exports the `Icon` index only) nor by T00004 (which the ROADMAP scopes to meshes, animations and character textures) — [.agents/specs/shaiya-mobile/ROADMAP.md:28](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L28)

## 4. Rules That Apply

- `conditional/mobile-game.md` §1 (UI folder layout), §2.B (safe area, canvas scaling, card modals, 48 dp targets), §2.D (zero-allocation HUD text, sprite atlases), §2.E (`UI.asmdef`, `.meta` files) — the governing rule.
- `conditional/ui-design.md` — the router row for `Assets/UI/**`; its written sections cover the Vue/React web design system only, so the mobile visual standards come from `mobile-game.md` §2.B.
- `conditional/code-quality.md` — C# naming, smallest diff, XML docstrings.
- `conditional/performance.md` — list and grid virtualisation for the inventory grid and Item Mall carousel.
- `conditional/testing.md` "Every Code Change Ships With a Test (MANDATORY)".
- `conditional/versioning.md` with `.agents/config/shaiya-mobile.yml`.
- `core/git-workflow.md` — branch `T00003` before the first edit (see Risks).

## 5. Risks

- **Blocked on two unbuilt tickets.** The cards read from T00001's `GameDatabase` and mount on T00002's safe-area canvas; T00001 is 0/5 implemented and T00002 is unspecified, so T00003 cannot start until both land — [.agents/specs/shaiya-mobile/T00001/task.md:31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/task.md#L31)
- **No icon art pipeline is owned by any ticket.** `ItemDef.Icon` is an index into client artwork packed in `data.saf`; T00001 exports the index and T00004 covers meshes and character textures, leaving UI icon extraction unassigned — [.agents/specs/shaiya-mobile/ROADMAP.md:28](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L28)
- **Dynamic data has no source yet.** Inventory contents, equipped items, gold and live HP/MP/SP arrive only over network packets, and the packet bridge is T00005 — so the cards can only be built against mock state until then — [.agents/rules/conditional/mobile-game.md:48](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L48)
- **Unknown inventory and equipment dimensions.** No row, column or slot count for the backpack, equipment sheet or Item Mall page was found on disk; `SHEET_BACKPACK=1` is a layout variant selector, not a capacity — [Shaiya Core Client/CONFIG.INI:28](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L28)
- **No git repository.** `git rev-parse --is-inside-work-tree` returns `fatal: not a git repository`, so the Mandatory Branch Gate cannot create branch `T00003` — `git rev-parse --is-inside-work-tree`
- **Prefabs are not reviewable as ordinary diffs.** Unity serialises `.prefab` and `.unity` files as YAML with GUID references, so card layout changes cannot be read as plain text diffs — [.agents/rules/conditional/mobile-game.md:66-68](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L66-L68)
- **Unity project root is undecided**, inherited from T00002: repository root versus a `shaiya-mobile/` subfolder — [.agents/specs/shaiya-mobile/T00002/context.md:51](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/context.md#L51)

## 6. Open Questions

- How many inventory slots, equipment slots and bag pages does this server build use, and where is that number authoritative — `PS_GameData` character tables, or hardcoded in `ps_game.exe`?
- Which of the legacy windows become cards in T00003, and which are deferred? The ROADMAP names inventory, character sheet, Item Mall and HUD, but the client also has quest, guild, options, sub, minimap, map board, chat, reward, roulette, teleport and NPC panels.
- Who extracts UI icon artwork from `data.saf`, and by which `ItemDef.Icon` index convention — this ticket, T00004, or a new one?
- Can the cards be built and reviewed against a mock dynamic-state provider before T00005 lands, or does T00003 wait for the real packet feed?
- Is the Item Mall carousel read-only browsing in this ticket, or does it include a purchase flow (which would need an authenticated server round trip from T00005)?
- Do the server-toggled Reward bar and Roulette panels (`RewardBar=1`, `Roulette=1`) need mobile cards in this ticket, and how does the client learn their enabled state?
- Does the HUD show SP as a third bar for every class, given `MobDef` carries `HP`, `SP` and `MP` and the ROADMAP names "HP/MP/SP"?

<!-- Run history -->
