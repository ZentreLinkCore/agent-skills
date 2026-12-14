# Ticket Context — Complete World Map, Teleportation & Portal System

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00022 (shaiya-mobile) |
| Feature | Complete World Map, Teleportation & Portal System |
| Request | Implement the complete Map and Teleportation system (World Map HUD button + full World Map UI, 100% official Shaiya maps, direct/Gatekeeper teleportation, and automatic portal/gate teleportation) matching Shaiya Prime / Core / GX PC behavior (never Fawkes). |
| Context Run | v2 — 2026-12-07 — added Fawkes Map 1 origin findings (`PcCombatEffectsBuilder`, `TerrainBuilder`, `FawkesMap1Portals`) |
| Graphify | used (partially stale — built 2026-11-18 at root, 2026-12-07 in `shaiya-mobile/graphify-out`) · commands: `explain "WorldBootstrap" --all` ×1, `affected "StatusHud" --depth 1` ×2, `affected "GatekeeperModal" --depth 1` ×1, `affected "WorldBootstrap" --depth 1` ×1 |

---

## 1. Purpose (as requested)

Deliver a complete, PC-faithful Map and Teleportation system for `shaiya-mobile` referencing **Shaiya Prime**, **Shaiya Core**, and **Shaiya GX** (explicitly excluding Fawkes). This adds a **Map** button beside the existing **Settings**, **Quest**, and **Skills** HUD buttons to open a full **World Map** interface covering 100% of official Shaiya maps (towns, fields, dungeons, PvP zones, Auction House maps, instances, and special event maps), enables selecting and teleporting to unlocked/available maps with proper validation, and implements automatic **portal/gate teleportation** (dungeon entrances/exits, town gates, map-to-map transitions, instances, event portals) with loading transitions, scene/terrain/NPC/monster/portal/safe-zone/auction/BGM loading, full player state preservation (buffs, inventory, quests, equipment, party, pets, mounts), and stable multiplayer synchronization.

## 2. Project Facts That Matter

- Project is `shaiya-mobile` (Unity 3D / C# Mobile + Python `DevServer`); specs live in `.agents/specs/shaiya-mobile/` — `.agents/rules/core/project-gate.md:12-14`
- UI screens and modals must follow **Prefab-First Architecture** (`Assets/Prefabs/UI/` or `Assets/Resources/UI/` with `[SerializeField]` bindings; no procedural C# UI construction for production screens), `1920x1080` Canvas Scaler (Match `0.5`), `SafeAreaAdapter`, and `>= 48x48 dp` touch targets — `.agents/rules/conditional/mobile-game.md:34-45`
- Static game data lives in `Assets/StreamingAssets/gamedefs.db` (SQLite) and `Assets/StreamingAssets/World/`; dynamic state (position, map, gold, buffs, inventory, quests, party) flows over authoritative TCP packets (`GameClient` ↔ `DevServer`) — `.agents/rules/conditional/mobile-game.md:48-52`
- Zero-allocation `Update()` loops, `ObjectPool<T>` for runtime entities/VFX, and `.asmdef` module boundaries (`Core`, `Data`, `Formats`, `Network`, `Entities`, `Input`, `UI`, `Combat`, `World.Editor`) — `.agents/rules/conditional/mobile-game.md:56-101`
- Official PC references available on disk: `Shaiya Core Stable v1.4/Server Files/PSM_Client/Bin/Data/` (`82` `.svmap` files, `Map.ini`, `Teleport.ini`, `NpcQuest.SData`, `Obelisk.ini`), `Shaiya GX gx-v0.1.19 Portable/` (`WorldMap.INI`, `DungeonMiniMaps.INI`, `MapScreens.INI`, `Client/data/world/`, `Server/data/maps/`, `rapture.sqlite`), and `Shaiya Prime Ep 5.4/` (`Data.sah`/`Data.saf`) — verified on disk

## 3. Key Findings

- **Entry point (HUD Menu):** `StatusHud` exposes `settingsButton`, `skillsButton`, and `questsButton` alongside `inventoryButton`, `characterButton`, and `itemMallButton`, and `ShaiyaPcHudStyler.StyleMenuButtons` lays them out in a 3×2 grid beside the top-right minimap (`ItemMall`, `Character`, `Inventory` on row 0; `Settings`, `Quest`, `Skills` on row 1) — `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs:27-30`, `shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs:271-288`, `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:1337-1395`
- **Entry point (Map Modal stub):** `ShaiyaPcHudStyler.ToggleMapModal` / `BuildMapModal` currently builds only a procedural single-map `Map1Modal` (`1.png` / `minimap_1.png`) wired to the minimap scroll button — `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:1294,1517-1565`
- **Entry point (Teleportation & Loading):** `WorldBootstrap.TeleportTo` and `CrossMapTeleportTransitionRoutine` already implement same-map instant warp vs. cross-map `ShaiyaLoadingOverlay` transition, server TCP sync (`NotifyPlayerTeleported`), creature mesh preloading, and `PlayerLocomotion.Teleport` (monotonic `_sequence` preservation) — `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:1544-1840,1923-1934`, `shaiya-mobile/Assets/Scripts/Combat/PlayerLocomotion.cs:390-405`
- **Single-map scene limitation:** `World.unity` and `StreamingAssets/World/` currently contain only Map 1 (`Erina`: `Map1_Effects.bin`, `Map1_Grass.bin`, `Map1_Lamps.bin`). `SyncWorldSystemsForTeleport` refreshes sky/grass/day-night on the existing `Terrain.activeTerrain` and does **not** swap or load destination terrain, `.wld` props/buildings/water, portals, safe zones, auction areas, or BGM for other `MapId`s — `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:1842-1860`, `shaiya-mobile/Assets/Editor/World/WorldSceneBuilder.cs:28-46`
- **Legacy Fawkes map/portal origin confirmed:** Both `ShaiyaSkyAndEffects.EnsureInitialized` (`Resources.Load<GameObject>("FawkesMap1Portals")`) and `PcCombatEffectsBuilder.BuildFawkesMapOnePortals` directly import `FawkesInstalledAssets/Extracted` to generate `FawkesMap1Portals.prefab` and `FawkesMap1PortalEffect.asset`, and `TerrainBuilder.cs` also references Fawkes Map 1 terrain — all map/portal/terrain pipelines for `T00022` must re-source from Prime/Core/GX instead — `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs:34-36`, `shaiya-mobile/Assets/Editor/World/PcCombatEffectsBuilder.cs:19-77`, `shaiya-mobile/Assets/Editor/World/TerrainBuilder.cs:364`
- **Gatekeeper & Network protocol:** `OpcodeTable`, `PacketSerializer`, and `GameClient` already implement `GatekeeperTeleportRequest` / `GatekeeperTeleportResponse`, and `GatekeeperModal` executes local or server-authoritative teleports; `DevServer` (`world.py`) currently hardcodes 5 Map 1 `GATEKEEPER_DESTINATIONS`, updates `self.map_id`, and streams from the *same* `self.world` rather than switching to `get_world(project, map_id, ...)` — `shaiya-mobile/Assets/Scripts/Network/GameClient.cs:484-485,702-706`, `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs:72-79`, `shaiya-mobile/tools/DevServer/world.py:867-921,2894-2919`
- **Unparsed `.svmap` portal/zone block & missing map tables:** `ShaiyaSvmapReader` parses the 1-bit-per-cell grid and leaves the trailing block (`"a u32 count followed by float triples..."`) in `Unparsed`; `GameDatabase.cs` / `gamedefs.db` currently has no `Maps` or `Portals` tables — `shaiya-mobile/Assets/Scripts/Formats/ShaiyaSvmapReader.cs:160-170`, `shaiya-mobile/Assets/Scripts/Data/GameDatabase.cs`

## 4. Rules That Apply

- `conditional/mobile-game.md` — Prefab-first UI (`Assets/Resources/UI/` or `Assets/Prefabs/UI/`), SafeArea, `>= 48dp` touch targets, zero-GC `Update()`, `.asmdef` boundaries, batched Unity Editor verification
- `conditional/ui-design.md` — Consistent styling with existing PC-reskinned HUD and card/modal system
- `conditional/database.md` — `gamedefs.db` static map/portal/spawn schema conventions vs. authoritative server packets
- `conditional/testing.md` — Every code change ships with affected EditMode/PlayMode/DevServer tests (`StatusHudTopLayoutTests`, `TeleportWorldLoadingTests`, `PacketSerializerTests`, `test_world.py`)
- `conditional/code-quality.md` — C# naming, docstrings, no duplicated teleport/loading logic

## 5. Risks

- **82+ maps memory & APK size on mobile:** Loading all official maps' `.wld` terrains, textures, `.SMOD` buildings, and BGM into a single scene or `Resources/` would exceed mobile RAM/APK limits — requires on-demand per-map asset loading/unloading and caching strategy — `shaiya-mobile/Assets/StreamingAssets/World/`
- **Fawkes contamination:** `ShaiyaSkyAndEffects.cs:34-36` currently loads `FawkesMap1Portals`; any new portal/map extraction must strictly source from `Shaiya Core Stable v1.4`, `Shaiya GX gx-v0.1.19 Portable`, and `Shaiya Prime Ep 5.4` — `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs:34-36`
- **Teleport loops & duplicate triggers:** Entering a portal trigger on arrival or receiving a delayed server `RespawnResponse` / `MoveIntent` packet could re-trigger a return portal or cause a loading loop without cooldown/arrival-grace gating and sequence/map-id guards — `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:1184-1210,1692-1840`
- **HUD layout regression:** Adding the Map button beside Settings, Quest, and Skills changes `StatusHud`'s top-right menu cluster (`CardUIPrefabBuilder`, `ShaiyaPcHudStyler`, `StatusHudTopLayoutTests`) across both landscape and portrait orientations — `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:1337-1395`

## 6. Open Questions

- **Direct World Map teleportation vs. Gatekeeper/Portal rules:** The prompt states *"Players should be able to select any unlocked/available map and teleport to it"* via the World Map UI. In original Shaiya PC (Prime/Core/GX), the World Map (`M` key) is read-only for viewing maps/pins, while teleportation happens via Gatekeeper NPCs, Teleportation Stones/Scrolls, or Walk-in Portals. Should World Map direct-teleport be enabled for all unlocked maps (or via an unlock/GM/teleport-stone rule), and what defines an "unlocked/available" map (level, faction, discovery, or all official maps)?
- **Official map list scope (Ep 5.4 vs. later episodes):** `Shaiya Core Stable v1.4` contains `82` `.svmap` files and `Shaiya GX` contains `77` server maps. Should the canonical map list be the intersection/union of Prime Ep 5.4 + Core v1.4 + GX v0.1.19 (e.g., excluding unused/test `.svmap` IDs if any), and how should faction-locked maps (Light vs. Fury) behave when selected?
- **Scene/Asset delivery format:** Should each map load dynamically into `World.unity` from converted `StreamingAssets/World/Map<id>/` (or Addressables/AssetBundles) rather than creating 80+ separate `.unity` scenes?
- **BGM & Audio scope:** `T00012` (Audio & Sound System) is currently `PENDING` on `ROADMAP.md`. Should T00022 implement per-map BGM playback directly (using `Shaiya GX/Client/data/Sound/` or `Core` audio) or expose a map-audio hook that `T00012` extends?

<!-- Run history -->
- v1 — 2026-12-07 — initial context map for T00022 — complete
