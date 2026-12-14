# Feature Specification — Complete World Map, Teleportation & Portal System

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00022 |
| Feature Name | Complete World Map, Teleportation & Portal System |
| Created Date | 2026-12-07 |
| Specification Version | 1.1 |
| Status | Approved |

---

## 1. Overview

- **What is being built:** A complete World Map HUD button and prefab-first World Map modal (curated AoL/UoF TP List across `Normal`, `PvP`, and `Boss` categories), full Shaiya map coverage (`98` maps / `27` curated TP maps across towns, fields, dungeons, PvP zones, custom Auction House Map 42, instances, and event maps) using canonical **Shaiya Prime Ep 5.4**, **Shaiya Core Stable v1.4**, **Shaiya GX**, and **Shaiya Essentials** map/portal/environment data, full direct/Gatekeeper/Town Portal teleportation with cancellable 5s departure cast, Gatekeeper Gold fee, faction-aware spawns & level/faction checks, and automatic walk-in portal/gate teleportation with dynamic terrain, `.dg` dungeon geometry, `MapEnvManifest` sky/fog/water/grass/VFX/BGM, safe-zone, and auction-hub loading.
- **Problem it solves:** `shaiya-mobile` previously contained only Map 1 (`Erina`), lacked a Map button beside Settings/Quest/Skills, had only a procedural `Map1Modal` stub, hardcoded 5 Map 1 Gatekeeper destinations in `DevServer`, had no portal trigger or `.dg` dungeon/environment system, and referenced `FawkesMap1Portals` / Fawkes terrain assets.
- **Why this feature exists:** Players need the complete Shaiya world with seamless map browsing, cancellable Gatekeeper/World Map/Town Portal teleportation, custom Auction House (Map 42) hub, and authentic walk-in portal transitions matching Shaiya Prime, Core, GX, and Essentials PC behavior.

---

## 2. Objective

### Main Goals

1. Add a **Map** button beside **Settings**, **Quest**, and **Skills** in `StatusHud` matching the existing PC-reskinned HUD style, spacing, and `>= 48x48 dp` touch target in both landscape and portrait layouts.
2. Replace `Map1Modal` with a prefab-first **World Map** interface organized like the Shaiya Prime/Core/GX PC World Map (`WorldMap.INI`, `DungeonMiniMaps.INI`), displaying every official map (towns, fields, dungeons, PvP zones, Auction House, instances, event maps).
3. Implement complete **Teleportation** (World Map direct teleport for unlocked/available maps and per-map Gatekeeper teleportation) with server validation, loading transitions, camera/ground snapping, and player synchronization.
4. Implement **Portal Teleportation** for all official portal types (dungeon entrances/exits, town gates, map-to-map transitions, instances, event portals) with anti-loop cooldowns, spawn placement, and full state preservation (buffs, inventory, quests, equipment, party, pets, mounts).
5. Extend the terrain/portal/environment pipeline (`PcCombatEffectsBuilder`, `NativeWorldEffectsBuilder`, `TerrainBuilder`, `DungeonMapBuilder`, `ShaiyaSkyAndEffects`, `ShaiyaDayNightCycle`, `WorldVaniEffectManager`) to support canonical Prime/Core/GX/Essentials maps, `.dg` dungeons, custom Map 42 Auction House (`ShaiyaAuctionHubEnhancer`), and `MapEnvManifest` sky/clouds/fog/water/grass/VFX/BGM dynamically, with `0` `*Fawkes*` filenames in `shaiya-mobile/Assets/`.

### Expected Outcome

A player on `shaiya-mobile` can tap the **Map** button beside Settings/Quest/Skills to open the full Shaiya World Map, inspect or teleport to any unlocked/available official map, use any Gatekeeper NPC for that map's authentic destinations, or walk into any portal/gate in the world and automatically transition to the linked destination map and spawn point with all entities, terrain, safe zones, auction areas, BGM, and player/multiplayer state intact.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Official map, NPC & mob coverage | 100% of canonical maps defined in `gamedefs.db` and `DevServer`; every map with `.svmap` spawns loads its NPCs and mobs | `WorldMapDataTests` + `test_world.py` |
| SC-02 | Portal link integrity | 100% of `.svmap` / `Map.ini` portals resolve to valid `(DestMapId, X, Y, Z)` with zero broken links | `WorldMapDataTests` + `test_world.py` |
| SC-03 | Clean asset naming & canonical map coverage | Canonical Prime/Core/GX/Essentials maps, `.dg` dungeons, and `MapEnvManifest` environments load dynamically; `0` files in `shaiya-mobile/Assets/` named `*Fawkes*` (copyright hygiene) | `WorldMapDataTests` + filename check |
| SC-04 | HUD & World Map touch targets | Every HUD menu button and World Map interactive pin/button `>= 48x48 dp` within `SafeArea` | `StatusHudTopLayoutTests` + `WorldMapModalTests` |
| SC-05 | Teleport & portal state preservation | Player buffs, inventory, quests, equipment, party, pets, mounts, and monotonic locomotion `_sequence` remain intact after every teleport | `TeleportWorldLoadingTests` + `test_world.py` |

---

## 3. Background and Motivation

- **Current limitation:** `World.unity` and `Assets/StreamingAssets/World/` only ship Map 1 (`Erina`) (`WorldSceneBuilder.cs:28-46`). `ShaiyaPcHudStyler.BuildMapModal` renders a procedural single-map `1.png` window (`ShaiyaPcHudStyler.cs:1527-1565`). `DevServer` (`world.py:2894-2919`) hardcodes 5 Map 1 Gatekeeper destinations and never switches `PlayerSession.world` to `get_world(project, map_id, ...)`. `ShaiyaSvmapReader.cs:160-170` leaves the trailing portal/zone block unparsed, and `ShaiyaSkyAndEffects.cs:34-36` loads `FawkesMap1Portals`.
- **Business or technical reason:** A single-map client cannot deliver Shaiya's progression across starter maps, leveling fields, dungeons, PvP battlegrounds, or Auction House hubs, and Fawkes assets violate the Prime/Core/GX parity requirement.
- **Why this solution is needed:** Extending `gamedefs.db`, `ShaiyaSvmapReader`, `MapRuntimeLoader` **(new)**, `PortalTrigger` **(new)**, `WorldMapModal` **(new)**, and `DevServer` multi-world switching enables all official maps to stream dynamically into `World.unity` without bloating APK size or duplicating scene hierarchies.

---

## 4. Scope

### Included

- **HUD Map Button:** Add `mapButton` to `StatusHud`, `CardUIPrefabBuilder`, and `ShaiyaPcHudStyler` beside `settingsButton`, `skillsButton`, and `questsButton` in both landscape and portrait poses.
- **World Map UI (`WorldMapModal`):** Prefab-first World Map modal (`Assets/Resources/UI/WorldMapModal.prefab`) displaying the curated AoL/UoF TP List (`Normal`, `PvP`, `Boss` categories via `TpCategory`/`TpOrder`), player current-map marker, map details, and cancellable teleport trigger.
- **Static Map, Portal & Environment Extraction:** Extend `tools/data-extractor/` (`export_maps.py`, `export_world_env.py`) to export all `98` maps (`27` curated TP maps), faction-aware spawn points (`SpawnLightX/Y/Z`, `SpawnFuryX/Y/Z`), safe zones, auction areas, BGM cues, environment manifests (`MapEnvManifest`), `.EFT`/`VANI` effects, and portals from `Shaiya Prime Ep 5.4`, `Shaiya Core Stable v1.4`, `Shaiya GX`, and `Shaiya Essentials` into `gamedefs.db` (`Maps`, `Portals`, `GatekeeperDestinations`, `MobArtAliases`) and `StreamingAssets/World/Maps/<id>/`.
- **`.svmap`, `.wld` & `.dg` Parsing:** Decode the trailing portal/zone block in `ShaiyaSvmapReader.cs` and `tools/DevServer/world.py`, 44-byte `MAni` & `FLD`/`DUN` environment tail in `ShaiyaWldReader.cs`, `.VANI` in `ShaiyaVaniReader.cs`, and `.dg` dungeon geometry in `DungeonMapBuilder.cs`.
- **Runtime Map Loader (`MapRuntimeLoader`) & Custom Auction House:** Load/unload destination map terrain (`.wld` with `IsRoadLayer`/`IsTopOverlayLayer` splatmaps), `.dg` dungeon meshes (`ActiveMapFocalPoint`, `fallbackInteriorY` floor rescue), sanitized `.SMOD` props, `MapEnvManifest` sky/clouds/fog/water/grass/VFX/BGM, distance-faded `ShaiyaDayNightCycle` lamps, quality-tiered `WorldVaniEffectManager`, custom Map 42 Auction House (`ShaiyaAuctionHubEnhancer`, `AuctionShorelineTerrain`, `AuctionTreeClimbMotor`), NPCs, monsters, portals, safe zones, and starter NPC labels (`Map1NpcLabels`).
- **Direct, Gatekeeper & Town Portal Teleportation:** Cancellable 5s departure cast (`StartCancellableTeleportCast` / `CancelTeleportCast`) for online World Map and Gatekeeper teleports; server-validated `MapTeleportRequest`/`Response`, `GatekeeperTeleportRequest`/`Response`, and cross-map Town Portal (`SkillID 192`, `detail == 125`) interrupted on non-miss `DamageResult`, plus `Map 0` `RespawnResponse` handling.
- **Portal Teleportation (`PortalTrigger` & Server Validation):** Walk-in portal detection, `PortalTeleportRequest` / `PortalTeleportResponse`, arrival spawn placement, and anti-loop cooldown using canonical portal placements & VFX.
- **State, Mount & Performance Preservation:** Preserve buffs, inventory, quests, equipment, party state, pets, mounts (`PlayerLocomotion.IsMounted` water/cast rules), and monotonic locomotion `_sequence`; isolate Addressables dependencies (`GeneratedAssetSharing`, `MapRuntimeCatalog`, `WorldMapInstance`, `LocalArt`), add `URP-Mobile-Low`/`Medium` profiles, and reset static caches on `SubsystemRegistration`.

### Not Included

- **Non-map Fawkes UI/skill rewrites** — `FawkesInstalledAssets/` is read-only source data for maps/portals/world assets; existing Item Mall, Skill Audio, and NetworkSessionManager remain untouched.
- **Full Audio/SFX Settings Mixer UI & 3D Combat SFX** — deferred to `T00012` (Audio & Sound System); `T00022` implements per-map BGM playback/hook on map entry.
- **PvP Relic Capture & Bless of Teos Gameplay Mechanics** — deferred to `T00013`; `T00022` loads PvP maps and enforces entry level/faction rules.
- **Mobile Chat Drawer, Party Invite UI, and Player-to-Player Trade** — deferred to `T00011`; `T00022` preserves existing server `party_id` / party state across teleports.
- **Item Mall Card & Skill Audio Engine** — `ItemMallCard.cs`, `SkillAudioPlayer.cs`, and `NetworkSessionManager.cs` remain untouched.

---

## 5. User Flow

### Flow 1 — Open World Map and Teleport to an Unlocked Map (Player)

**Entry point:** In-world HUD (`StatusHud`), tapping the **Map** button beside **Settings**, **Quest**, and **Skills**.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Tap the **Map** button on `StatusHud` | `StatusHud` invokes `WorldMapModal.Open()` | Full-screen `WorldMapModal` opens showing the curated AoL/UoF TP List (`All`, `Normal`, `PvP`, `Boss`), current player marker, and map details |
| 2 | Select a destination map | `WorldMapModal` displays map name, level range, faction restriction, zone type, and Teleport button | Destination details and availability status are shown |
| 3 | Tap **Teleport** | If online in Play Mode, `WorldBootstrap.StartCancellableTeleportCast` closes the modal and runs a cancellable 5s departure cast; if not cancelled by movement or damage, client sends `MapTeleportRequest(mapId)` to `DevServer`, which validates level, faction, unlock state, and alive state, switches `PlayerSession.world`, persists `Map`/coords, and sends `MapTeleportResponse` | Cast completes cleanly without sending premature packets if cancelled; on server approval, `MapTeleportResponse` arrives |
| 4 | Wait for transition | `WorldBootstrap.CrossMapTeleportTransitionRoutine` shows `ShaiyaLoadingOverlay`, unloads old map, loads destination terrain/props/`MapEnvManifest`/NPCs/monsters/portals/safe zones/auction/BGM, snaps player & camera, and syncs entities | Loading overlay fades out; player spawns at faction-aware destination spawn point with all buffs, gear, quests, party, pets, and mounts intact |

**Failure paths:**

- Step 3, when player moves or takes damage during the 5s departure cast: `WorldBootstrap.CancelTeleportCast` aborts the cast, resets animation/HUD cast bar, shows `"Teleport cancelled"`, and sends no `MapTeleportRequest`.
- Step 3, when player is dead, level/faction-restricted, or map is locked: `DevServer` sends `MapTeleportResponse(accepted=false, message)` → `WorldMapModal` displays the exact server rejection reason and player does not move.
- Step 3, when offline in Editor preview: `WorldBootstrap.TeleportTo` loads the local map definition from `GameDatabase` and transitions locally.

### Flow 2 — Gatekeeper NPC Teleportation (Player)

**Entry point:** Interacting with any Gatekeeper NPC (`NpcType == 2`) in any map and tapping the Gatekeeper button in `NpcDialogModal`.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Tap Gatekeeper option in `NpcDialogModal` | `GatekeeperModal.Open` queries `GameDatabase` for destinations belonging to `CurrentMapId` and `npcDef` | `GatekeeperModal` displays that NPC's authentic destinations and Gold costs |
| 2 | Select a destination | Online in Play Mode, `GatekeeperModal` closes and invokes `WorldBootstrap.StartCancellableTeleportCast` (5s cancellable cast); on completion, client sends `GatekeeperTeleportRequest(npcEntityId, destIndex)` and `DevServer` verifies proximity, Gold, and destination validity, deducts Gold, switches `World` if cross-map, and sends `GatekeeperTeleportResponse` | Departure cast completes (or cancels cleanly on movement/damage before packet send); server approves and responds |
| 3 | Wait for transition | Same-map executes instant warp VFX; cross-map runs `CrossMapTeleportTransitionRoutine` | Player arrives at exact destination coordinates in the target map |

**Failure paths:**

- Step 2, when Gold is insufficient or NPC is out of range: `DevServer` sends `NpcActionReject` → `GatekeeperModal` displays `"Not enough Gold"` or `"Too far from NPC"`.

### Flow 3 — Automatic Portal / Gate Teleportation (Player)

**Entry point:** Walking or riding into any active portal/gate trigger volume (`PortalTrigger`) in the world.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Move character into a portal's trigger radius | `PortalTrigger` checks `IsTeleporting == false` and arrival cooldown (`>= 3.0s`), then sends `PortalTeleportRequest(portalId)` | Departure VFX plays; movement input is locked during transition |
| 2 | Server validates portal | `DevServer` verifies player proximity to `PortalDef`, level range (`MinLevel..MaxLevel`), and faction (`Light`/`Fury`/`Both`) | `DevServer` moves `PlayerSession` to destination `World` & spawn point, resets aggro, streams entities, and sends `PortalTeleportResponse` |
| 3 | Client transitions | `WorldBootstrap` executes same-map warp or `CrossMapTeleportTransitionRoutine`, sets arrival portal cooldown (`3.0s`), snaps camera, and reveals destination | Player stands at destination exit/entrance facing the arrival direction with zero teleport loop |

**Failure paths:**

- Step 2, when level or faction requirement is not met: `DevServer` sends `PortalTeleportResponse(accepted=false, message)` → `ShowHudNotice(message)` displays the exact restriction and applies a `2.0s` trigger cooldown to prevent spam.
- Step 3, when arrival position is near a return portal: `PortalTrigger` arrival grace timer (`3.0s`) and exit-radius hysteresis prevent immediate re-triggering.

---

## 6. Functional Requirements

### FR-01 — HUD Map Button Beside Settings, Quest, and Skills

- **Requirement ID:** FR-01
- **Description:** Add a `MapButton` to `StatusHud`, `CardUIPrefabBuilder`, and `ShaiyaPcHudStyler` positioned beside `SettingsButton`, `QuestButton`, and `SkillsButton` in the top-right HUD cluster, matching existing icon styling, spacing, and `>= 48x48 dp` touch targets in both landscape and portrait layouts.
- **Expected Behavior:** Tapping `MapButton` toggles `WorldMapModal` open/closed. `StatusHud.MapButton` is exposed as a public property and serialized in `HUDCanvas.prefab`.
- **Verified by:** AC-01, AC-02

### FR-02 — Complete Official World Map UI (`WorldMapModal`)

- **Requirement ID:** FR-02
- **Description:** Implement a prefab-first `WorldMapModal` (`Assets/Resources/UI/WorldMapModal.prefab`) displaying the curated AoL/UoF TP List (`All`, `Normal`, `PvP`, `Boss` via `MapDef.TpCategory` and `MapDef.TpOrder`), player current-map highlight, map details (name, level range, faction, zone type), and a Teleport action button.
- **Expected Behavior:** Every curated TP map in `GameDatabase.GetAllMaps()` with a non-empty `TpCategory` is selectable in `WorldMapModal` with faction-aware arrival coordinates (`SpawnLightX/Y/Z`, `SpawnFuryX/Y/Z`) and zero placeholder entries.
- **Verified by:** AC-03, AC-04

### FR-03 — Canonical Map, Portal & Environment Extraction (Prime/Core/GX/Essentials)

- **Requirement ID:** FR-03
- **Description:** Extract all `98` maps, faction-aware spawn points, safe zones, auction areas, BGM IDs, Gatekeeper destinations, environment manifests (`MapEnvManifest` via `export_world_env.py`), and portals from `Shaiya Prime Ep 5.4`, `Shaiya Core Stable v1.4`, `Shaiya GX`, and `Shaiya Essentials` into `gamedefs.db` (`Maps`, `Portals`, `GatekeeperDestinations`, `MobArtAliases`) and `StreamingAssets/World/Maps/<id>/`. Decode the trailing portal/zone block in `ShaiyaSvmapReader.cs` and `tools/DevServer/world.py`, 44-byte `MAni` & `FLD`/`DUN` tail in `ShaiyaWldReader.cs`, and `.VANI` in `ShaiyaVaniReader.cs`.
- **Expected Behavior:** `GameDatabase` loads all `MapDef` and `PortalDef` records on startup; `ShaiyaSvmapReader` parses portals without leaving portal bytes unparsed; all map/portal/UI asset and script filenames in `shaiya-mobile/Assets/` are free of the `Fawkes` brand name (`0` `*Fawkes*` files).
- **Verified by:** AC-05, AC-06, AC-07

### FR-04 — Direct, Gatekeeper & Town Portal Teleportation (with Cancellable Departure Cast)

- **Requirement ID:** FR-04
- **Description:** Support server-validated World Map direct teleportation (`MapTeleportRequest` / `MapTeleportResponse`, Free / `cost = 0`), per-map Gatekeeper teleportation (`GatekeeperTeleportRequest` / `GatekeeperTeleportResponse`, deducting `CostGold`), and cross-map Town Portal (`SkillID 192`, `detail == 125` resolving nearest-town / `Map.ini` `RebirthMapPos` / capital fallback, interrupted on non-miss `DamageResult`), plus `Map 0` `RespawnResponse` support. Online World Map and Gatekeeper teleports execute a cancellable 5s departure cast (`WorldBootstrap.StartCancellableTeleportCast` / `CancelTeleportCast`) before sending the request packet.
- **Expected Behavior:** Selecting an available map in `WorldMapModal` or a Gatekeeper destination runs the cancellable 5s departure cast (aborting on movement/damage with no packet sent), validates restrictions on `DevServer`, deducts Gold for Gatekeeper teleports (World Map direct teleport is Free), switches `PlayerSession.world`, persists `Map`/position, and teleports the player to the faction-aware destination spawn point.
- **Verified by:** AC-08, AC-09, AC-10, AC-17, AC-18

### FR-05 — Automatic Portal / Gate Teleportation & Anti-Loop Guard

- **Requirement ID:** FR-05
- **Description:** Spawn `PortalTrigger` volumes for every `PortalDef` in the active map (dungeon entrances/exits, town gates, map-to-map transitions, instances, event portals) using Prime/Core/GX portal VFX. Entering a portal automatically sends `PortalTeleportRequest(portalId)` to `DevServer`, validates proximity/level/faction, teleports to the linked destination `(DestMapId, DestX, DestY, DestZ)`, and enforces a `3.0s` arrival cooldown + `_isTeleporting` lock to prevent teleport loops or duplicate loading.
- **Expected Behavior:** Walking into any portal automatically transitions to its linked map and spawn point; standing at the arrival spot does not re-trigger a return portal.
- **Verified by:** AC-11, AC-12, AC-13

### FR-06 — Dynamic Destination World Loading & State Preservation

- **Requirement ID:** FR-06
- **Description:** Implement `MapRuntimeLoader` **(new)** inside `WorldBootstrap.CrossMapTeleportTransitionRoutine` to unload the previous map's terrain/props/portals/safe-zones/BGM and load the destination map's terrain (`.wld` with `IsRoadLayer`/`IsTopOverlayLayer` splatmaps), `.dg` dungeon geometry (`DungeonMapBuilder`, `ActiveMapFocalPoint`, `fallbackInteriorY` floor rescue), sanitized `.SMOD` props, NPCs, monsters, portals, safe zones (`IsSafeZone`, 2-pass aurora curtains), auction areas (`IsAuctionZone`, custom Map 42 `ShaiyaAuctionHubEnhancer`), `MapEnvManifest` sky/clouds/fog/water/grass/VFX/BGM, distance-faded `ShaiyaDayNightCycle` lamps & dungeon starfield/moon guard, and quality-tiered `WorldVaniEffectManager`, while preserving player buffs, inventory, quests, equipment, party state, pets, mounts (`PlayerLocomotion.IsMounted` water/cast rules), camera framing, and multiplayer synchronization, and resetting static caches on `SubsystemRegistration`.
- **Expected Behavior:** After any cross-map teleport, all destination world systems, NPCs, and mobs are active and rendered, player state is unchanged, `PlayerLocomotion._sequence` remains monotonic, and `DevServer` streams only destination-map entities.
- **Verified by:** AC-14, AC-15, AC-16, AC-19, AC-20

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | Server-authoritative teleport & portal validation on `DevServer` | 100% of map/gatekeeper/portal teleports validated server-side for alive state, level, faction, proximity, and Gold; invalid requests rejected |
| NFR-02 | Performance | Zero-GC `Update()` loops & bounded mobile memory | `0 B` heap allocation per frame in `PortalTrigger` and `StatusHud` updates; at most `1` active map's terrain/props loaded in memory at a time (previous map unloaded on transition) |
| NFR-03 | Scalability | On-demand asset loading for 80+ official maps | Map terrain/prop/audio data loaded per `MapId` from `StreamingAssets/World/Maps/<id>/` rather than preloaded in `World.unity` |
| NFR-04 | Maintainability | Prefab-first UI & `.asmdef` boundaries | `WorldMapModal` authored as `Assets/Resources/UI/WorldMapModal.prefab` with `[SerializeField]` bindings; scripts placed in `Data`, `Formats`, `Network`, `UI`, `Combat`, `World.Editor` |
| NFR-05 | Reliability | Teleport loop & duplicate load prevention | `_isTeleporting` guard blocks concurrent requests; `3.0s` arrival portal cooldown prevents immediate re-trigger; ordered TCP ACK ensures entity stream completes before overlay hides |

---

## 8. Technical Design

### Architecture

- **Where it fits:** `shaiya-mobile` layered Unity client (`Data`, `Formats`, `Network`, `UI`, `Combat`, `World.Editor`) + Python `DevServer` (`tools/DevServer/`).
- **Pattern followed:** Prefab-first UI (`GatekeeperModal` / `CardUIPrefabBuilder`), SQLite static bridge (`GameDatabase`), ordered TCP packet sync (`WorldBootstrap.CrossMapTeleportTransitionRoutine` + `PlayerLocomotion.Teleport`), multi-world `DevServer` (`world.py`).

| Component | Status | Path |
| --- | --- | --- |
| `StatusHud` | Extended | `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs` |
| `CardUIPrefabBuilder` | Extended | `shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs` |
| `ShaiyaPcHudStyler` | Extended | `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` |
| `WorldMapModal` | New | `shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs` **(new)** |
| `WorldMapModal.prefab` | New | `shaiya-mobile/Assets/Resources/UI/WorldMapModal.prefab` **(new)** |
| `MapDef` / `PortalDef` | New | `shaiya-mobile/Assets/Scripts/Data/Models/MapDef.cs` **(new)**, `PortalDef.cs` **(new)** |
| `GameDatabase` | Extended | `shaiya-mobile/Assets/Scripts/Data/GameDatabase.cs` |
| `ShaiyaSvmapReader` / `ShaiyaWldReader` / `ShaiyaVaniReader` | Extended / New | `shaiya-mobile/Assets/Scripts/Formats/` |
| `MapRuntimeLoader` / `MapEnvManifest` / `MapRuntimeCatalog` / `WorldMapInstance` | New | `shaiya-mobile/Assets/Scripts/Combat/` |
| `PortalTrigger` | New | `shaiya-mobile/Assets/Scripts/Combat/PortalTrigger.cs` **(new)** |
| `WorldBootstrap` | Extended | `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs` |
| `GatekeeperModal` | Extended | `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs` |
| `ShaiyaSkyAndEffects` / `ShaiyaDayNightCycle` / `WorldVaniEffectManager` | Extended / New | `shaiya-mobile/Assets/Scripts/Combat/` |
| `ShaiyaAuctionHubEnhancer` / `AuctionShorelineTerrain` / `AuctionTreeClimbMotor` | New | `shaiya-mobile/Assets/Scripts/Combat/` |
| `PcCombatEffectsBuilder` / `NativeWorldEffectsBuilder` / `DungeonMapBuilder` / `TerrainBuilder` | Extended / New | `shaiya-mobile/Assets/Editor/World/` |
| `LocalArt` / `GeneratedAssetSharing` / `MobileContentBake` | New | `shaiya-mobile/Assets/Scripts/Data/LocalArt.cs`, `Assets/Editor/AssetPipeline/` |
| `OpcodeTable` / `PacketSerializer` / `GameClient` | Extended | `shaiya-mobile/Assets/Scripts/Network/` |
| `DevServer` (`world.py`, `dev_server.py`) | Extended | `shaiya-mobile/tools/DevServer/` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `StatusHud` | `Assets/Scripts/UI/Hud/StatusHud.cs` | Extended | Serialize `mapButton` (`MapButton` property), wire click to `WorldMapModal` toggle |
| `ShaiyaPcHudStyler` | `Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` | Extended | Style `MapButton` beside `SettingsButton`/`QuestButton`/`SkillsButton`, load per-map minimap textures, remove `Map1Modal` stub |
| `WorldMapModal` | `Assets/Scripts/Combat/WorldMapModal.cs` **(new)** | New | Prefab-first World Map UI: region tabs/categories, map pins/list, restriction display, Teleport button |
| `PortalTrigger` | `Assets/Scripts/Combat/PortalTrigger.cs` **(new)** | New | Trigger collider + Prime/Core/GX portal VFX + `3.0s` anti-loop cooldown + `GameClient.SendPortalTeleport` |
| `MapRuntimeLoader` | `Assets/Scripts/Combat/MapRuntimeLoader.cs` **(new)** | New | Unload old map terrain/props/portals/audio and instantiate/load destination map assets from `StreamingAssets/World/Maps/<id>/` |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| `CurrentMapId` | `WorldBootstrap` | `ushort` | Character login, `MapTeleportResponse`, `GatekeeperTeleportResponse`, `PortalTeleportResponse`, cross-map `RespawnResponse` |
| `IsTeleporting` / `IsTeleportCasting` | `WorldBootstrap` | `bool` | Set during 5s departure cast and cross-map loading transition; cleared on cancel or `finally` |
| `_portalCooldownUntil` | `PortalTrigger` / `WorldBootstrap` | `float` (`Time.unscaledTime`) | Set to `+3.0f` on arrival or rejection |
| `ActiveSafeZones` / `ActiveAuctionZones` / `ActiveMapFocalPoint` | `MapRuntimeLoader` | `IReadOnlyList<ZoneBounds>` / `Vector2?` | On map load complete (`ActiveMapFocalPoint` set for rectangular `.dg` dungeons like DE 2F Map 67) |

**API interaction (TCP Packets)**

| Trigger | Packet | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Tap Teleport in `WorldMapModal` | `MapTeleportRequest(ushort mapId)` | `WorldMapModal` status `"Teleporting..."` + `_isTeleporting` | `MapTeleportResponse(accepted=true, mapId, x, y, z, yaw)` → `WorldBootstrap` transitions | `MapTeleportResponse(accepted=false, message)` → show rejection in `WorldMapModal` |
| Enter `PortalTrigger` | `PortalTeleportRequest(uint portalId)` | Lock movement + departure VFX | `PortalTeleportResponse(accepted=true, portalId, mapId, x, y, z, yaw)` → `WorldBootstrap` transitions | `PortalTeleportResponse(accepted=false, message)` → `ShowHudNotice(message)` + `2.0s` cooldown |
| Tap Gatekeeper destination | `GatekeeperTeleportRequest(uint npcEid, byte index)` | `GatekeeperModal` `"Teleporting..."` | `GatekeeperTeleportResponse(...)` → `WorldBootstrap.TeleportTo` | `NpcActionReject` → `GatekeeperModal` status |

### Backend (`DevServer` — Python)

**Packet Handlers (`dev_server.py` / `world.py`)**

| Opcode Name | Provisional Value | Handler | Access |
| --- | --- | --- | --- |
| `MapTeleportRequest` | `1294` | `PlayerSession.map_teleport(map_id)` | Authenticated InWorld |
| `MapTeleportResponse` | `1295` | Sent by `PlayerSession.map_teleport` | Server → Client |
| `PortalTeleportRequest` | `1296` | `PlayerSession.portal_teleport(portal_id)` | Authenticated InWorld |
| `PortalTeleportResponse` | `1297` | Sent by `PlayerSession.portal_teleport` | Server → Client |

**Request / response contract** — `MapTeleport` & `PortalTeleport`

```text
MapTeleportRequest:   <H           (ushort map_id)
MapTeleportResponse:  <BHffffI64s  (byte accepted, ushort map_id, float x, float y, float z, float yaw, uint cost, utf8[64] message)
PortalTeleportRequest: <I          (uint portal_id)
PortalTeleportResponse: <BIHffff64s (byte accepted, uint portal_id, ushort map_id, float x, float y, float z, float yaw, utf8[64] message)
```

**Processing logic (`DevServer`)**

1. Validate `self.alive` and target `map_id` / `portal_id` existence in loaded `MapDef` / `PortalDef` catalog.
2. For `portal_teleport`, verify distance `<= portal.radius + 4.0f` from `self.x, self.z` on `self.map_id`.
3. Validate `self.level` within `[min_level, max_level]` and `self.faction` matches `allowed_faction` (`0=Both`, `1=Light`, `2=Fury`).
4. Remove player from old `self.world`, acquire `dest_world = get_world(project, dest_map_id, ...)`, update `self.world = dest_world`, `self.map_id = dest_map_id`, `self.x, self.y, self.z`, `self.sequence = 0`, `self.drop_aggro()`.
5. Persist `Map`, `PosX`, `PosY`, `PosZ` via `save_character_position(...)`.
6. Send response packet and stream destination entities via `self.stream(dest_world, time.monotonic(), force_refresh=True)` while preserving `buffs`, `inventory`, `quests`, `equipment`, `party_id`, `pet`, `mount`.

### Database (`gamedefs.db` SQLite)

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| `Maps` | New | Static metadata, faction-aware spawn points, level/faction rules, curated TP List fields, type, weather, BGM for all `98` maps (`27` curated TP maps) |
| `Portals` | New | All official portal triggers, coordinates, radii, destination map/coords, level/faction rules |
| `GatekeeperDestinations` | New | Per-map/NPC Gatekeeper destination lists, coordinates, and Gold costs |
| `MobArtAliases` | New | Canonical creature art alias deduplication table |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `Maps.MapId` | `INTEGER` | No | — | `PRIMARY KEY` | Official Shaiya map ID |
| `Maps.Name` | `TEXT` | No | — | — | Official map name |
| `Maps.Category` | `TEXT` | No | `'Field'` | `INDEX` | `Town`, `Field`, `Dungeon`, `PvP`, `Auction`, `Instance`, `Event` |
| `Maps.AllowedFaction` | `INTEGER` | No | `0` | — | `0=Both`, `1=Light`, `2=Fury` |
| `Maps.MinLevel` | `INTEGER` | No | `1` | — | Minimum entry level |
| `Maps.MaxLevel` | `INTEGER` | No | `80` | — | Maximum entry level |
| `Maps.SpawnX/Y/Z` | `REAL` | No | `0.0` | — | Default arrival spawn coordinates |
| `Maps.SpawnLightX/Y/Z` | `REAL` | No | `0.0` | — | Alliance of Light arrival spawn coordinates |
| `Maps.SpawnFuryX/Y/Z` | `REAL` | No | `0.0` | — | Union of Fury arrival spawn coordinates |
| `Maps.TpCategory` | `TEXT` | Yes | `''` | — | Curated TP List group (`Normal`, `PvP`, `Boss`, or empty) |
| `Maps.TpOrder` | `INTEGER` | No | `999` | — | Sort order within `TpCategory` |
| `Maps.Dimension` | `INTEGER` | No | `2048` | — | Map world dimension |
| `Maps.TeleportCostGold` | `INTEGER` | No | `100` | — | Direct World Map teleport Gold fee |
| `Maps.WorldMapX/Y` | `REAL` | No | `256.0` | — | World map pin coordinates |
| `Maps.MobRegionCount` / `NpcCount` | `INTEGER` | No | `0` | — | Exported `.svmap` region & NPC counts |
| `Maps.HasSafeZone` | `INTEGER` | No | `0` | — | `1` if safe zone bounds apply |
| `Maps.IsAuctionMap` | `INTEGER` | No | `0` | — | `1` for Auction House maps |
| `Maps.BgmAsset` | `TEXT` | Yes | `NULL` | — | BGM track name/path |
| `Portals.PortalId` | `INTEGER` | No | — | `PRIMARY KEY` | Unique portal ID |
| `Portals.SourceMapId` | `INTEGER` | No | — | `INDEX` | Origin map ID |
| `Portals.PortalType` | `TEXT` | No | — | — | `DungeonEntrance`, `DungeonExit`, `TownGate`, `MapTransition`, `Instance`, `Event` |
| `Portals.SrcX/Y/Z` | `REAL` | No | — | — | Trigger center |
| `Portals.Radius` | `REAL` | No | `4.0` | — | Trigger radius (m) |
| `Portals.DestMapId` | `INTEGER` | No | — | — | Target map ID |
| `Portals.DestX/Y/Z/Yaw` | `REAL` | No | — | — | Arrival position & facing |
| `Portals.MinLevel` / `MaxLevel` | `INTEGER` | No | `1` / `80` | — | Entry level bounds |
| `Portals.AllowedFaction` | `INTEGER` | No | `0` | — | `0=Both`, `1=Light`, `2=Fury` |
| `GatekeeperDestinations.NpcTypeId` | `INTEGER` | No | — | `INDEX` | Gatekeeper NPC ID |
| `GatekeeperDestinations.MapId` | `INTEGER` | No | — | `INDEX` | Origin map ID |
| `GatekeeperDestinations.DestIndex` | `INTEGER` | No | — | — | 0-based destination index |
| `GatekeeperDestinations.DestMapId` | `INTEGER` | No | — | — | Destination map ID |
| `GatekeeperDestinations.DestX/Y/Z` | `REAL` | No | — | — | Destination coordinates |
| `GatekeeperDestinations.CostGold` | `INTEGER` | No | `0` | — | Gold fee |

**Relationships:** `Maps` 1–N `Portals` via `Portals.SourceMapId`; `Maps` 1–N `GatekeeperDestinations` via `GatekeeperDestinations.MapId`.

**Migrations:** `N/A — gamedefs.db is rebuilt by tools/data-extractor/export_maps.py from Shaiya Core/GX/Prime source files.`

**Data backfill / seed:** `tools/data-extractor/export_maps.py` populates `Maps`, `Portals`, and `GatekeeperDestinations` into `Assets/StreamingAssets/gamedefs.db`.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| `N/A — self-contained TCP DevServer` | `—` | `—` | `—` | `—` | `—` |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | `StatusHud` is built in `HUDCanvas.prefab` | Inspecting `StatusHud` serialized fields and layout | `StatusHud.MapButton` is non-null, positioned beside `SettingsButton`, `QuestButton`, and `SkillsButton`, with size `>= 48x48 dp` in landscape and portrait |
| AC-02 | FR-01 | Player is in `World.unity` with `WorldMapModal` closed | Tapping `MapButton` | `WorldMapModal.IsOpen` becomes `true`; tapping again closes it |
| AC-03 | FR-02 | `WorldMapModal` is open | Viewing TP List categories | Curated TP List categories (`All`, `Normal`, `PvP`, `Boss`) and every `MapDef` with non-empty `TpCategory` are listed with faction-aware spawns and zero placeholder entries |
| AC-04 | FR-02, NFR-04 | `WorldMapModal.prefab` is instantiated | Inspecting component bindings | `WorldMapModal` uses serialized prefab bindings (`[SerializeField]`), stays within `SafeArea`, and every button is `>= 48x48 dp` |
| AC-05 | FR-03 | `gamedefs.db` is loaded by `GameDatabase` | Querying `GetAllMaps()` and `GetPortalsForMap(id)` | All `98` canonical Prime/Core/GX/Essentials maps (`27` curated TP maps) and `348` portals are present with valid coordinates |
| AC-06 | FR-03 | Any `.svmap` file from `Shaiya Core` | Parsed by `ShaiyaSvmapReader.Parse` and `world.py:parse_svmap` | Portal/zone trailing block is decoded into structured entries |
| AC-07 | FR-03 | `PcCombatEffectsBuilder`, `TerrainBuilder`, `ShaiyaSkyAndEffects`, and `shaiya-mobile/Assets/` | Loading any map ID and scanning `shaiya-mobile/Assets/` filenames | Portal placements/VFX, `MapEnvManifest`, and `.wld`/`.dg` geometry load dynamically for that `MapId`, and `0` files in `shaiya-mobile/Assets/` contain `Fawkes` in their filename |
| AC-08 | FR-04, NFR-01 | Player is online in Map 1 at Lv. 1 | Sending `MapTeleportRequest` to an unlocked map | `DevServer` returns `MapTeleportResponse(accepted=true, mapId, x, y, z, yaw)`, updates `PlayerSession.world`, and persists `Map` |
| AC-09 | FR-04, EC-03 | Player is Lv. 5 (or wrong faction) | Requesting teleport to a Lv. 31+ or opposing-faction map | `DevServer` returns `MapTeleportResponse(accepted=false)` with restriction message and player remains on origin map |
| AC-10 | FR-04 | Player opens `GatekeeperModal` on any map | Selecting a valid Gatekeeper destination | `DevServer` deducts `CostGold`, switches `World` if cross-map, and teleports player to exact destination coordinates |
| AC-11 | FR-05 | Player walks into any `PortalTrigger` (dungeon, town gate, map transition, instance, event) | Distance `<= portal.Radius` and cooldown expired | Client sends `PortalTeleportRequest(portalId)`; `DevServer` returns `PortalTeleportResponse(accepted=true)` and transitions player to linked `(DestMapId, DestX, DestY, DestZ)` |
| AC-12 | FR-05, NFR-05, EC-05 | Player just arrived via portal at destination spawn | Remaining inside or near a return portal for `< 3.0s` | `PortalTrigger` arrival cooldown (`3.0s`) and `_isTeleporting` lock prevent duplicate requests and teleport loops |
| AC-13 | FR-05, EC-03 | Player does not meet portal level/faction requirements | Entering `PortalTrigger` | `DevServer` returns `PortalTeleportResponse(accepted=false, message)`, HUD displays the message, and `2.0s` cooldown prevents spam |
| AC-14 | FR-06, NFR-02, NFR-03 | Player teleports from Map 1 to Map 2 (or any Field/Dungeon/Auction map with `.svmap` spawns) | `CrossMapTeleportTransitionRoutine` completes | `MapRuntimeLoader` unloads Map 1 terrain/props/portals and loads destination terrain, props, `.svmap` NPCs, monsters, portals, safe zones, auction areas, and BGM |
| AC-15 | FR-06 | Player has active buffs, items, quests, equipment, party ID, pet, and mount | Completing any cross-map teleport | All buffs, inventory, quests, equipment, party state, pets, mounts, and monotonic `PlayerLocomotion._sequence` remain intact |
| AC-16 | FR-06 | Two clients connected to `DevServer` | Client A teleports from Map 1 to Map 2 | Client A is removed from Map 1 players' view and streamed cleanly to Map 2 players without stale ghosts |
| AC-17 | FR-04, EC-06 | Online player in Play Mode starts World Map or Gatekeeper teleport | Player moves or takes damage during the 5s departure cast | `WorldBootstrap.CancelTeleportCast` aborts the cast, resets animation/HUD cast bar, shows `"Teleport cancelled"`, and sends no `MapTeleportRequest` or `GatekeeperTeleportRequest` |
| AC-18 | FR-04 | Player casts Town Portal (`SkillID 192`, `detail == 125`) | Cast completes unharmed vs. interrupted by non-miss hit | Unharmed cast resolves nearest-town / `Map.ini` `RebirthMapPos` / faction capital cross-map teleport; non-miss hit sends `DamageResult` and cancels the cast (`reject_cast(192, 9)`) |
| AC-19 | FR-06 | `MapRuntimeLoader` loads `.dg` dungeons (including DE 2F Map 67) or custom Map 42 Auction House | Entering Map 67, Map 42, or resetting subsystems | `ActiveMapFocalPoint` & `fallbackInteriorY` prevent roof stranding; `ShaiyaAuctionHubEnhancer` loads Map 42 hub; `WorldVaniEffectManager` enforces quality-tiered distance/cap/deadzone; static caches reset on `SubsystemRegistration` |
| AC-20 | FR-06 | Mounted player rides across deep water or casts; or player enters dungeon / night outdoor map | Moving over water or inspecting night/dungeon lighting | `PlayerLocomotion.IsMounted` keeps mounted riders out of swimming and blocks standing cast animations; `ShaiyaDayNightCycle` distance-fades point lights and hides stars/moon in dungeons |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | `MapTeleportRequest` or `PortalTeleportRequest` with unknown `mapId` / `portalId` | `DevServer` rejects with `accepted=false` and `"Unknown destination"` | AC-08 |
| EC-02 | Empty data | Map has 0 portals, 0 NPCs, or missing optional BGM | `MapRuntimeLoader` loads terrain/safe-zones cleanly without throwing `NullReferenceException` | AC-14 |
| EC-03 | Permission | Player attempts teleport/portal to opposing-faction, level-gated, or dead-state restricted map | `DevServer` rejects with `accepted=false` and exact reason (`"Requires Level X"`, `"Restricted to opposite faction"`, `"Cannot teleport while dead"`) | AC-09, AC-13 |
| EC-04 | Failure | `DevServer` ACK times out (`> 4.0s`) or asset missing in `StreamingAssets/World/Maps/<id>/` | `CrossMapTeleportTransitionRoutine` hides overlay in `finally`, resets `_isTeleporting = false`, and logs/shows notice | AC-14 |
| EC-05 | Unexpected behavior | Player rapidly taps Teleport twice or walks back and forth across portal edge | `_isTeleporting` guard drops second request; `3.0s` arrival cooldown blocks immediate return portal loop | AC-12 |
| EC-06 | Unexpected behavior | Player moves or takes damage during the 5s World Map / Gatekeeper / Town Portal departure cast | `CancelTeleportCast` / server `take_damage` aborts cast cleanly before sending or executing teleport | AC-17, AC-18 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `StatusHudTopLayoutTests` | `MapButton` non-null, touch target `>= 48dp`, landscape & portrait poses | AC-01 |
| `WorldMapDataTests` | 100% official map coverage, valid portal links, zero Fawkes map/portal references | AC-05, AC-07 |
| `ShaiyaSvmapReaderTests` | Trailing portal/zone block parsed cleanly | AC-06 |
| `PacketSerializerTests` | `MapTeleportRequest`/`Response` and `PortalTeleportRequest`/`Response` round-trips | AC-08, AC-11 |
| `TeleportWorldLoadingTests` | `MapRuntimeLoader` swap, state preservation, `_isTeleporting` & `3.0s` cooldown, cancellable teleport cast | AC-12, AC-14, AC-15, AC-17 |
| `DungeonMapBuilderTests` / `AuctionHouseVisualTests` | `.dg` dungeon geometry, `ActiveMapFocalPoint`, `fallbackInteriorY`, Map 42 Auction House visuals | AC-19 |
| `MobilePerformanceTests` / `MapPerformanceTests` | `WorldVaniEffectManager` quality tiers, `LocalArt` `_indexed`, `SubsystemRegistration` resets, `URP-Mobile` budgets | AC-19 |
| `PlayerLocomotionTests` | `IsMounted` water traversal & cast animation suppression | AC-20 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| `DevServer` `test_world.py` | Multi-map `World` instances (`Map 1`, `Map 2`, Dungeon, Auction) | `map_teleport`, `gatekeeper_teleport`, `portal_teleport` switch `PlayerSession.world`, enforce level/faction/proximity, preserve buffs/inventory/quests/party, and update multiplayer visibility | AC-08..AC-16 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | Logged into Map 1 in Unity Play Mode | Tap **Map** button beside Settings/Quest/Skills | World Map modal opens with all official maps organized like Prime/Core/GX | AC-01, AC-03 |
| MT-02 | World Map open | Select Dungeon / Auction House / opposite-region map and tap Teleport | Loading overlay appears, destination terrain/NPCs/monsters/BGM load, player state intact | AC-08, AC-14, AC-15 |
| MT-03 | Standing near Map 1 dungeon portal | Walk into portal trigger | Auto-teleports to dungeon entrance without looping; walking out return portal returns to Map 1 | AC-11, AC-12 |

**Test command:** `python3 -m unittest shaiya-mobile/tools/DevServer/test_world.py` (DevServer) and Unity EditMode/PlayMode Test Runner filtered to affected classes (`StatusHudTopLayoutTests`, `TeleportWorldLoadingTests`, `PacketSerializerTests`, `WorldMapDataTests`).

---

## 13. Security Considerations

### Authentication

- All `MapTeleportRequest`, `GatekeeperTeleportRequest`, and `PortalTeleportRequest` packets require an authenticated `InWorld` `PlayerSession` on `DevServer`.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| `InWorld` Player | Teleport to unlocked/level-valid/faction-valid maps and nearby portals | `MapTeleportResponse` / `PortalTeleportResponse` with `accepted=false` and reason |
| Dead / Disconnected | None | Rejected with `"Cannot teleport while dead"` |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| `mapId` | Must exist in `Maps` catalog; level & faction checked | `accepted=false`, `"Unknown or restricted map"` |
| `portalId` | Must exist on `self.map_id`; player within `portal.Radius + 4.0f` | `accepted=false`, `"Too far from portal"` / level/faction message |

### Data Protection

- **Sensitive fields:** `N/A — no PII in map or portal packets.`
- **Exposure rules:** `N/A — public static world geometry.`
- **Write protection:** Only `DevServer` updates `PS_GameData.dbo.Chars.Map` and `PosX/PosY/PosZ`.

### API Security

- **Object access (IDOR):** Portal teleport verifies `portal.SourceMapId == session.map_id` and player proximity.
- **Mass assignment:** `N/A — fixed binary packet structs.`
- **Rate limits:** `_isTeleporting` client lock + server-side `1.0s` teleport cooldown per `PlayerSession`.

---

## 14. Implementation Notes

- **Conventions to follow:** `.agents/rules/conditional/mobile-game.md` (Prefab-first UI, SafeArea, zero-GC `Update()`, `.asmdef` boundaries), `.agents/rules/conditional/code-quality.md`.
- **Do not change:** `FawkesInstalledAssets/` (read-only source data — never modify), `NetworkSessionManager.cs`, `ItemMallCard.cs`, `SkillAudioPlayer.cs`.
- **Known pitfalls:** Never reset `PlayerLocomotion._sequence` to `0` on teleport (`PlayerLocomotion.cs:395-398`); always unload previous map's `Terrain`/props before loading destination map to stay within mobile RAM budgets.
- **Config / environment:** `Assets/Resources/Network/opcodes.json` updated with `MapTeleportRequest`/`Response` and `PortalTeleportRequest`/`Response`.
- **Deployment / rollback:** Rebuild `gamedefs.db` and `StreamingAssets/World/Maps/` via `tools/data-extractor/export_maps.py`; rollback by reverting `opcodes.json` and `gamedefs.db`.
- **Review findings:**
  - `verify v1 #1` — `WorldSession.map_teleport` and `WorldSession.portal_teleport` must both enforce a `1.0s` server-side teleport cooldown (`world.py:3313,3334-3337`) → fixed 2026-12-14
  - `investigation v8.1` — selected Essentials SData/MON identities must stay exact; world source staging must remain isolated from Core character/NPC data; DE Boss TP must select source map67 faction arrivals and original geometry; dungeon RGB must come from the PC manifest; original VANI/EFT frames, alpha and placements must replace synthetic content where supported; terrain builds must apply source field masks and exact foliage resources → implemented 2026-12-12, focused checks and partial completion limits recorded in investigation.md §9. A later Editor run completed the strict native rebuild with125 retained components and16 unsupported; focused direct Unity assertions passed. The full Test Runner suite and live/device acceptance remain pending. The user's current no-Fawkes source instruction supersedes the historical reference requirement; no requirement section rewritten by this fix pass.
  - `investigation v1` — `ShaiyaSkyAndEffects` must forward `_map1DecorationsAllowed` to `ShaiyaDayNightCycle.SetNightLampsEnabled`, guard `SyncForTeleport` pre-warming on `_map1DecorationsAllowed`, and keep additive world torch/forge/portal emitters faded and size-clamped so URP Bloom (`WorldSkillGlow.asset`) never saturates them into glowing orbs → fixed 2026-12-10
  - `investigation v2` — `WorldPropBuilder.ToUnityMesh` must sanitize `.SMOD` vertex normals (`NaN`, `Infinity`, `(0,0,0)`, `> 1e6`, non-unit) and disable `_SPECULAR_COLOR` on URP `Simple Lit` world prop materials so corrupt prop normals never poison Metal/GLES HDR Bloom into glowing orbs across maps → fixed 2026-12-10 (136 existing `.SMOD` meshes repaired; 0/1,558 corrupt remaining)
  - `investigation v3` — `ShaiyaWldReader` must read 44-byte `MAni` records, decode the `FLD`/`DUN` `.wld` environment tail, and drive per-map sky/dual-clouds, linear fog ranges, `.wtr` water profiles, multi-map GPU grass, distance-culled `.EFT` world effects/portals (fixing Map 1 `eid 13/14` vs `25` and restoring Maps 2/36/51/52), biome weather, wildlife, and OGG BGM via `MapEnvManifest` instead of Map-1-only hardcodes → fixed 2026-12-10 (Phases 1–5, 7 & `VAni1` wildlife landed; full `.VANI`/`.MANI` mesh players & unbuilt `FLD`/`DUN` `.dg` geometry deferred pending APK/RAM budget)
  - `investigation v4` — `WorldBootstrap.ResolveWalkableTeleportPosition` must re-probe around `ActiveMap.SpawnY` (`fallbackInteriorY`) when `!hasTerrain` finds no floor near `target.y` so characters with elevated/stale `PosY` never stay stranded above `DUN` roofs (while preserving valid upper-balcony positions), and `ShaiyaDayNightCycle.ApplyAtmosphere` must hide `_starfieldRoot` and `_moonBillboard` when `_isDungeonAtmosphere` is true → fixed 2026-12-10 (traced; EditMode tests written, pending Unity Test Runner run)
  - `investigation v5` — `export_maps.py` and `DevServer/world.py` must store and select faction-specific spawns (`SpawnLightX/Y/Z`, `SpawnFuryX/Y/Z`), include GX/Essentials `.svmap` fallbacks (`3, 12, 15, 40, 58`), implement nearest-town / `Map.ini` `RebirthMapPos` / capital-fallback cross-map Town Portal (`SkillID 192`, `detail == 125`), and `WorldBootstrap.cs` must accept `p.Map == 0` (D-Water) on `RespawnResponse` → fixed 2026-12-11 (`27/27` DevServer tests passed; Unity `WorldMapDataTests` written, pending Unity Test Runner run)
  - `investigation v6` — `PcCombatEffect.shader` must apply `_MainTex_ST`, `ShaiyaSkyAndEffects` must render daylight-visible 2-pass Safe-Zone aurora curtains and prefer `Shaiya/PcCombatEffect` for runtime particles, `MapRuntimeLoader` must attach `ShaiyaSkyAndEffects` if missing, and `DungeonMapBuilder` must parse `.dg` dungeon geometry (`IndexFormat.UInt32`) for all 11 TP Dungeon/Boss maps (`3, 9, 11, 12, 15, 40, 53, 54, 58, 65, 66`) → fixed 2026-12-11 (`155` Env manifests + `150` `EffectsV2` maps exported; `DungeonMapBuilderTests` written, pending Unity Editor `Shaiya > Build All TP Dungeon & Boss Maps` run)

- **investigation v7 — monster motion recovery:** monster controller health/cache checks must validate each expected state’s actual clip reference, recover null/wrong motions without changing controller GUIDs, and retain longer-model-prefix ownership filtering → implemented 2026-12-12; 11/11 focused EditMode tests passed, Hydra/humf1 assets repaired; live World visual verification pending.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | `Shaiya Core Stable v1.4` (`82` `.svmap` + `Map.ini` + `Teleport.ini`), `Shaiya GX` (`WorldMap.INI` + `DungeonMiniMaps.INI`), and `Shaiya Prime Ep 5.4` together define the complete canonical official map list | If additional custom maps are desired, they must be added to `export_maps.py` | Unconfirmed |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Load destination maps dynamically into `World.unity` via `MapRuntimeLoader` from `StreamingAssets/World/Maps/<id>/` | Creating 82+ separate `.unity` scenes | Keeps `World.unity` single-scene architecture intact, avoids 82× scene duplication, and bounds mobile RAM/APK size |
| D-02 | Author `WorldMapModal` as `Assets/Resources/UI/WorldMapModal.prefab` | Extending procedural C# `BuildMapModal` in `ShaiyaPcHudStyler.cs` | Required by `mobile-game.md §2.B` Prefab-First Architecture |
| D-03 | World Map direct-teleport allowed for any level/faction-qualified map at zero Gold cost (`cost = 0`, Free), while Gatekeeper NPCs charge `CostGold` (resolves Q-01) | Discovery-only unlock or read-only World Map | Confirmed by user on 2026-12-07; Free World Map TP aligned with code/tests in verify v1 (Case 1) |
| D-04 | Use canonical `Shaiya Prime Ep 5.4`, `Shaiya Core Stable v1.4`, `Shaiya GX`, and `Shaiya Essentials` map/portal/environment sources plus custom Map 42 Auction House (supersedes historical Fawkes source; resolves Q-02) | Using `FawkesInstalledAssets/Extracted/world/` | Superseded per user's no-Fawkes instruction recorded in §14 (`investigation v8.1`) |
| D-05 | Implement a simple per-map BGM hook (`MapBgmPlayer`) on map entry; defer full audio mixer/SFX to `T00012` (resolves Q-03) | Building full audio system in `T00022` | Confirmed by user on 2026-12-07 |
| D-06 | Run a cancellable 5s departure cast (`StartCancellableTeleportCast`) before sending online World Map or Gatekeeper teleport packets | Sending teleport packet immediately on button click | Matches Shaiya PC cast-before-warp behavior and avoids premature server state changes if player moves or is hit |
| D-07 | Display curated AoL/UoF TP List (`27` maps via `TpCategory`: `Normal`, `PvP`, `Boss`, `TpOrder`) in `WorldMapModal` while keeping all `98` maps in `Maps` | Exposing all 98 raw/internal maps in the TP UI | Keeps mobile TP list clean and faithful to AoL/UoF progression |

### Open Questions

None.

---

## 16. Change Log

> **Versioning**
>
> - **Minor** (UI adjustment, naming correction, validation improvement, bug fix, missing edge case, spec error correction): edit the affected sections in place and add a row under the **current** version. No new version.
> - **Major** (different feature behavior, new user flow, database redesign, breaking API change, different business requirement): increment the version (`1.0` → `1.1`), update **Specification Version** in Metadata, and record the reason, impact, and changed sections.
> - Implementation review never creates a version on its own. Findings go to §14 as a Minor change.

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-12-07 | Initial | Created specification | — | All |
| 1.0 | 2026-12-07 | Minor | Resolved Q-01..Q-03 into D-03..D-05; set Status to Approved | User answered Open Questions | Metadata, §1, §6, §15, §16 |
| 1.0 | 2026-12-07 | Minor | Set `FawkesInstalledAssets/Extracted/world/` as primary updated map/portal source | User confirmed Fawkes maps are the updated maps to apply | §1, §2, §4, §6, §10, §14, §15, §16 |
| 1.0 | 2026-12-07 | Minor | Added copyright-safe asset naming requirement (remove `Fawkes` from `shaiya-mobile/Assets/` filenames) | User requested removing `Fawkes` from filenames | §2, §6 FR-03, §10 AC-07, §16 |
| 1.0 | 2026-12-07 | Minor | Explicitly verified `.svmap` NPC & mob loading on all destination maps | User requested ensuring maps have NPCs and mobs | §2 SC-01, §6 FR-06, §10 AC-14, §16 |
| 1.0 | 2026-12-10 | Minor | Review findings recorded — `/webkit-fix T00022 --investigation` (run v1): world VFX/portal Bloom blowout and non-Map-1 night lamp startup race | Prevent glowing orb artifacts and Map 1 lamp leaks across maps | §14, §16 |
| 1.0 | 2026-12-10 | Minor | Review findings recorded — `/webkit-fix T00022 --investigation` (run v2): `.SMOD` `NaN`/zero/`1e+34` vertex normal HDR Bloom orb blowout across 136 world prop meshes | Prevent blinding yellow-white glowing orb/pillar artifacts on every outdoor map | §14, §16 |
| 1.0 | 2026-12-10 | Minor | Review findings recorded — `/webkit-fix T00022 --investigation` (run v3): `ShaiyaWldReader` 44-byte `MAni`/tail/DUN parsing + per-map sky, dual clouds, linear fog ranges, `.wtr` water, multi-map grass, distance-culled 22-archetype `.EFT` world effects/portals, weather, wildlife & OGG BGM | Restore PC-faithful environmental effects across all built maps and export manifests for all 130 maps | §14, §16 |
| 1.0 | 2026-12-10 | Minor | Review findings recorded — `/webkit-fix T00022 --investigation` (run v4): `WorldBootstrap` interior `fallbackInteriorY` floor rescue + `ShaiyaDayNightCycle` dungeon starfield/moon guard | Prevent characters with elevated saved `PosY` from stranding above `DUN` roofs (Map 42 Auction House) and hide night stars/moon indoors | §14, §16 |
| 1.0 | 2026-12-11 | Minor | Review findings recorded — `/webkit-fix T00022 --investigation` (run v5): faction-aware teleport spawns, GX/Essentials `.svmap` fallback, Town Portal (`detail == 125`) nearest-town/rebirth/capital cross-map resolution, `Map 0` `RespawnResponse` fix, and curated AoL/UoF TP List | Fix enemy-base / map-center / Map 42 void spawns, broken Town Portal, and missing/mislabeled TP List maps | §14, §16 |
| 1.0 | 2026-12-11 | Minor | Review findings recorded — `/webkit-fix T00022 --investigation` (run v6): `PcCombatEffect.shader` `_MainTex_ST`, 2-pass Safe-Zone aurora barriers, `Shaiya/PcCombatEffect` particle preference, `MapRuntimeLoader` `sky` fallback, `.dg` dungeon parser & batch builder (`11` maps), and `export_world_env.py` re-export | Make PvP Safe-Zone aurora barriers & map effects visible and enable real `.dg` Dungeon/Boss map building | §14, §16 |

| 1.0 | 2026-12-12 | Minor | Review findings recorded — `/webkit-fix T00022 --investigation` (run v7): monster controller null-motion recovery and cache validation | Restore affected monster walking clips and preserve controller GUIDs; 11/11 focused tests passed | §14 |

| 1.0 | 2026-12-12 | Minor | Review findings recorded — `/webkit-fix T00022 --investigation` (run v8): exact Essentials identities, DE67, original lighting/environment and road/foliage imports; partial completion limits remain in investigation.md §9 | Preserve PC identities and record actual fix evidence without claiming live/device release acceptance | §14 |
| 1.1 | 2026-12-14 | Major | Updated spec from PR changes on `T00022`: superseded Fawkes source with canonical Prime/Core/GX/Essentials + `export_world_env.py`, added curated TP List (`TpCategory`/`TpOrder`) & faction-aware spawns, Town Portal (`detail == 125`) & `DamageResult` interrupt, cancellable 5s teleport departure cast, `.dg` dungeon geometry (`ActiveMapFocalPoint`, `fallbackInteriorY`), custom Map 42 Auction House, `IsMounted` water/cast rules, distance-faded lamps, quality-tiered `WorldVaniEffectManager`, and `SubsystemRegistration` resets | Align `spec.md` with the actual PR requirements, flows, DB schema, and contracts | Metadata, §1–§6, §8, §10–§12, §15, §16 |
| 1.1 | 2026-12-14 | Minor | Aligned `gamedefs.db` map/TP counts (`98` maps / `27` TP maps / `348` portals), Free World Map direct TP vs Gatekeeper Gold fee, and wire structs `<BHffffI64s` / `<BIHffff64s` | Spec error found by verify run v1 (Case 1) | §1, §4, §6, §8, §10, §15, §16 |
| 1.1 | 2026-12-14 | Minor | Review findings recorded — `/webkit-fix T00022 --verify` (run v1): #1 | Enforce `1.0s` server-side teleport cooldown in `map_teleport` and `portal_teleport` | §14 |
