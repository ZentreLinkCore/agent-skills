# Touched Files — Complete World Map, Teleportation & Portal System

| Field | Value |
| --- | --- |
| Ticket | T00022 (shaiya-mobile) |
| Context Run | v2 — 2026-12-07 |

## 1. Modify

| Path | Construct | Why | Evidence |
| --- | --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs` | `StatusHud` serialized buttons & listeners | Add `mapButton` beside `settingsButton`, `skillsButton`, `questsButton` | `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs:27-30,202-215` |
| `shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs` | `BuildStatusHudPrefab()` & `WriteOrientationPoses()` | Add `MapButton` to HUD prefab and landscape/portrait poses | `shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs:276-309` |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` | `StyleMenuButtons()`, `ToggleMapModal()`, `StyleMinimap()` | Style `MapButton`, support per-map minimap textures/scales, replace `Map1Modal` stub with World Map | `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:793,1337-1395,1517-1527` |
| `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs` | `TeleportTo()`, `CrossMapTeleportTransitionRoutine()`, `SyncWorldSystemsForTeleport()` | Load/swap destination map scene/terrain/props/portals/safe-zones/auction/BGM & preserve player state | `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:1544-1860` |
| `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs` | `DefaultDestinations`, `Open()` | Replace Map 1-only hardcoded list with per-map Gatekeeper destinations from PC data | `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs:72-79` |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs` | `EnsureInitialized()` | Remove `FawkesMap1Portals` reference; load Prime/Core/GX portals & per-map sky/FX | `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs:34-36` |
| `shaiya-mobile/Assets/Editor/World/PcCombatEffectsBuilder.cs` | `BuildFawkesMapOnePortals()` | Replace `FawkesInstalledAssets/Extracted` portal builder with Prime/Core/GX portal builder | `shaiya-mobile/Assets/Editor/World/PcCombatEffectsBuilder.cs:19-77` |
| `shaiya-mobile/Assets/Editor/World/TerrainBuilder.cs` | `TerrainBuilder` | Support multi-map `.wld` terrain extraction/building from Prime/Core/GX (not Fawkes) | `shaiya-mobile/Assets/Editor/World/TerrainBuilder.cs:364` |
| `shaiya-mobile/Assets/Scripts/Formats/ShaiyaSvmapReader.cs` | `Parse()` | Decode portal/gate and zone/spawn trailing blocks from `.svmap` | `shaiya-mobile/Assets/Scripts/Formats/ShaiyaSvmapReader.cs:160-170` |
| `shaiya-mobile/Assets/Scripts/Data/GameDatabase.cs` | Schema & queries | Load `MapDef` and `PortalDef` definitions from `gamedefs.db` | `shaiya-mobile/Assets/Scripts/Data/GameDatabase.cs` |
| `shaiya-mobile/Assets/Scripts/Network/OpcodeTable.cs` | Opcode constants | Add map-teleport & portal-teleport request/response opcodes | `shaiya-mobile/Assets/Scripts/Network/OpcodeTable.cs:74-75` |
| `shaiya-mobile/Assets/Scripts/Network/PacketSerializer.cs` | Packet structs & `Write`/`TryRead` | Serialize/deserialize map-teleport & portal-teleport packets | `shaiya-mobile/Assets/Scripts/Network/PacketSerializer.cs:609-621` |
| `shaiya-mobile/Assets/Scripts/Network/GameClient.cs` | Send/receive handlers & events | Send portal/world-map teleport requests & dispatch server responses | `shaiya-mobile/Assets/Scripts/Network/GameClient.cs:484-485,702-706` |
| `shaiya-mobile/tools/DevServer/world.py` | `PlayerSession`, `World`, `gatekeeper_teleport()` | Support multi-map `World` switching, portal triggers, validation, and all official maps | `shaiya-mobile/tools/DevServer/world.py:867-921,2894-2919` |
| `shaiya-mobile/tools/DevServer/dev_server.py` | Packet dispatch & DB persistence | Route new map/portal teleport opcodes & persist `Map`/position across map changes | `shaiya-mobile/tools/DevServer/dev_server.py:531-550` |

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/Data/Models/MapDef.cs` | No map definition model exists in `Data/Models` | `ls shaiya-mobile/Assets/Scripts/Data/Models` & `grep MapDef` → no match |
| `shaiya-mobile/Assets/Scripts/Data/Models/PortalDef.cs` | No portal/gate definition model exists in `Data/Models` | `ls shaiya-mobile/Assets/Scripts/Data/Models` & `grep PortalDef` → no match |
| `shaiya-mobile/Assets/Scripts/UI/Modals/WorldMapModal.cs` (or `Assets/Scripts/Combat/WorldMapModal.cs`) | Only a procedural `Map1Modal` stub exists; need prefab-first World Map UI | `grep WorldMap` in `Assets/Scripts` → no match |
| `shaiya-mobile/Assets/Resources/UI/WorldMapModal.prefab` | Prefab-first UI rule requires authored prefab for World Map screen | `ls shaiya-mobile/Assets/Resources/UI/` → no WorldMap prefab |
| `shaiya-mobile/Assets/Scripts/Combat/PortalTrigger.cs` | No runtime portal trigger / cooldown / anti-loop component exists | `grep Portal` in `Assets/Scripts/Combat` → only `ShaiyaSkyAndEffects` prop load |
| `shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs` | No runtime multi-map terrain/props/safe-zone/auction/BGM loader exists | `grep LoadMap\|ChangeMap` in `Assets/Scripts` → no match |
| `shaiya-mobile/tools/data-extractor/export_maps.py` (or extend existing extractor) | Need to export all official maps, portals, spawns from Core/GX/Prime into `gamedefs.db` & `StreamingAssets/World/` | `grep MapDef\|PortalDef` in `tools/data-extractor` → no match |

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/Combat/PlayerLocomotion.cs` | `Teleport(Vector3)` with monotonic `_sequence` preservation | Prevents post-teleport `"Out of range"` server rejections |
| `shaiya-mobile/Assets/Scripts/UI/Screens/ShaiyaLoadingOverlay.cs` | Full-screen Shaiya PC loading overlay & progress bar | Already wired into `WorldBootstrap.CrossMapTeleportTransitionRoutine` |
| `shaiya-mobile/Assets/Scripts/Formats/ShaiyaWldReader.cs` | Parses `.wld` terrain heightmap, textures, and object placements | Existing format reader for all official Shaiya `.wld` maps |
| `Shaiya Core Stable v1.4/Server Files/PSM_Client/Bin/Data/` | `82` `.svmap` files, `Map.ini`, `Teleport.ini`, `NpcQuest.SData`, `Obelisk.ini` | Authoritative Shaiya Core PC map/portal/spawn data |
| `Shaiya GX gx-v0.1.19 Portable/Client/data/` | `WorldMap.INI`, `DungeonMiniMaps.INI`, `MapScreens.INI`, `world/`, `interface/`, `Sound/` | Authoritative Shaiya GX world map layout, coordinates, and audio/textures |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `FawkesInstalledAssets/` | Read-only source data for updated maps/portals/world assets (never modify source files) |
| `shaiya-mobile/Assets/Scripts/UI/Screens/NetworkSessionManager.cs` | Shared login/character-select-to-world scene transition manager; unrelated to in-world map switching |
| `shaiya-mobile/Assets/Scripts/UI/Cards/ItemMallCard.cs` | Existing Item Mall card; only shares `Teleports` string filter |
| `shaiya-mobile/Assets/Scripts/Combat/SkillAudioPlayer.cs` | Skill SFX engine; unrelated to map BGM / portal transitions |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `shaiya-mobile/Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs` | exists — extend | `MapButton` wiring & landscape/portrait pose assertions |
| `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs` | exists — extend | Multi-map `TeleportTo`, map swap, portal arrival, anti-loop cooldown |
| `shaiya-mobile/Assets/Tests/EditMode/Network/PacketSerializerTests.cs` | exists — extend | New map-teleport & portal-teleport packet round-trips |
| `shaiya-mobile/tools/DevServer/test_world.py` | exists — extend | Multi-map `World` switching, portal triggers, faction/level restrictions |
| `shaiya-mobile/Assets/Tests/EditMode/Combat/WorldMapDataTests.cs` | new | 100% official map coverage, portal link integrity, zero Fawkes references |
