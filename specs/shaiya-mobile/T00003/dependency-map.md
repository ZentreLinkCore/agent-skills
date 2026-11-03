# Dependency Map — Mobile Card UI System

| Field | Value |
| --- | --- |
| Ticket | T00003 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

## 1. Chains

Solid edges exist on disk today and are evidenced in §2. Dashed edges are the chain this ticket will create; no node in them exists yet (every path checked → `ABSENT`), so they carry no evidence and are drawn only to show where the new nodes attach and which unbuilt ticket owns each upstream.

```mermaid
flowchart LR
  cfgini["Shaiya Core Client/CONFIG.INI SHEET_* + [IMGUI]"] --> ctx["T00003/context.md"]
  srvcfg["ServerConfig.ini LevelCap/EnchantCap/RewardBar/Roulette"] --> ctx
  t1spec["T00001/spec.md FR-01, FR-04, FR-05"] --> ctx
  rules["rules/conditional/mobile-game.md §2.B"] --> ctx

  sqlite[("gamedefs.db · T00001")] -.-> gdb["GameDatabase.cs · T00001"]
  gdb -.-> inv["InventoryCard.cs"]
  gdb -.-> equip["CharacterSheetCard.cs"]
  gdb -.-> mall["ItemMallCard.cs"]
  canvas["HUDCanvas + SafeAreaAdapter · T00002"] -.-> cardmgr["CardModalController.cs"]
  cardmgr -.-> inv
  cardmgr -.-> equip
  cardmgr -.-> mall
  canvas -.-> hud["StatusHud.cs HP/MP/SP"]
  packets["GameClient packets · T00005"] -.-> state["PlayerState"]
  state -.-> hud
  state -.-> inv
  state -.-> equip
  atlas["UI Sprite Atlas"] -.-> inv
  icons["item icon art · unassigned"] -.-> atlas
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `CONFIG.INI` `SHEET_*` anchors | the card set this ticket replaces | enumerates the desktop windows | [Shaiya Core Client/CONFIG.INI:117-131](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L117-L131) |
| `CONFIG.INI` HUD anchors | mobile HUD element inventory | enumerates status bars, quickslots, minimap, chat | [Shaiya Core Client/CONFIG.INI:131-168](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L131-L168) |
| `CONFIG.INI` `[IMGUI]` | Reward / Roulette / Settings / NPC / Teleport cards | this build's extra panels beyond stock EP5.4 | [Shaiya Core Client/CONFIG.INI:192-216](file:///C:/ShaiyaServer/Shaiya%20Core%20Client/CONFIG.INI#L192-L216) |
| `ServerConfig.ini` `RewardBar`, `Roulette` | whether those cards are shown | server-side feature toggle | [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:4-5](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L4-L5) |
| `ServerConfig.ini` `LevelCap=80`, `EnchantCap=20` | value ranges the cards render | bounds stat and enchant display | [Server Files/PSM_Client/Bin/Data/ServerConfig.ini:2-3](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/ServerConfig.ini#L2-L3) |
| T00001 FR-01 `item_defs` columns | inventory and equipment card fields | defines what can be rendered | [.agents/specs/shaiya-mobile/T00001/spec.md:43](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L43) |
| T00001 FR-04 `product_defs` | Item Mall carousel rows | defines the carousel's data contract | [.agents/specs/shaiya-mobile/T00001/spec.md:46](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L46) |
| T00001 FR-05 `GetItem(byte type, byte typeId)` | every card's item lookup | composite-key lookup API the cards call | [.agents/specs/shaiya-mobile/T00001/spec.md:47](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L47) |
| `mobile-game.md` §2.B | card modal and 48 dp target rules | prescribes | [.agents/rules/conditional/mobile-game.md:39-41](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L39-L41) |
| `mobile-game.md` §2.D | `StringBuilder` HUD text, sprite atlases | prescribes | [.agents/rules/conditional/mobile-game.md:52-62](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L52-L62) |

No runtime code edge can be evidenced: `graphify explain "VirtualJoystick" --all` found no node and the graph contains 0 C#/Unity nodes — [graphify-out/graph.json](file:///C:/ShaiyaServer/graphify-out/graph.json).

## 3. Callers That Must Keep Working

None found. No C# or Unity node exists in the repository, so nothing can call the code this ticket creates: `graphify affected` has no node to run against, and every target path checked (`Assets/`, `Packages/`, `ProjectSettings/`) is `ABSENT`. The relationships that matter all run the other way — this ticket is a **consumer** of three unbuilt upstreams:

| Upstream (unbuilt) | What T00003 needs from it | Evidence |
| --- | --- | --- |
| T00001 Game Data Extraction | `GameDatabase.GetItem/GetSkill`, `item_defs`, `product_defs` | [.agents/specs/shaiya-mobile/T00001/spec.md:47](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L47) · 0/5 tasks at [task.md:31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/task.md#L31) |
| T00002 Scaffold & Touch Controls | root canvas, `SafeAreaAdapter`, `UI.asmdef`, input events for card open/close | [.agents/specs/shaiya-mobile/T00002/touched-files.md:28-31](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L28-L31) |
| T00005 Network Client | live inventory, equipment, gold and HP/MP/SP state | [.agents/specs/shaiya-mobile/ROADMAP.md:29](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/ROADMAP.md#L29) |
