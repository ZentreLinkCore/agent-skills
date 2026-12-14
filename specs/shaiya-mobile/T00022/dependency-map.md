# Dependency Map — Complete World Map, Teleportation & Portal System

| Field | Value |
| --- | --- |
| Ticket | T00022 (shaiya-mobile) |
| Context Run | v1 — 2026-12-07 |

## 1. Chains

```mermaid
flowchart LR
  hud["StatusHud / ShaiyaPcHudStyler"] --> mapBtn["MapButton (new)"]
  mapBtn --> worldMapUi["WorldMapModal (new Prefab)"]
  worldMapUi --> gameDb["GameDatabase (MapDef / PortalDef)"]
  worldMapUi --> client["GameClient"]

  portal["PortalTrigger (new)"] --> worldBoot["WorldBootstrap"]
  gatekeeper["GatekeeperModal"] --> worldBoot
  worldMapUi --> worldBoot

  worldBoot --> client
  client --> devServer["DevServer (dev_server.py / world.py)"]
  devServer --> svmap["Map *.svmap / Map.ini / Teleport.ini"]

  worldBoot --> mapLoader["MapRuntimeLoader (new)"]
  mapLoader --> wld["ShaiyaWldReader / ShaiyaSvmapReader"]
  worldBoot --> loco["PlayerLocomotion.Teleport()"]
  worldBoot --> overlay["ShaiyaLoadingOverlay"]
  worldBoot --> skyFx["ShaiyaSkyAndEffects"]
```

## 2. Edges

| From | To | Relation | Evidence |
| --- | --- | --- | --- |
| `StatusHud` | `ShaiyaPcHudStyler` | styled & wired by | `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:495,1337` |
| `ShaiyaPcHudStyler` | `ToggleMapModal` | opens map modal on click | `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:1294,1517` |
| `GatekeeperModal` | `GameClient.SendGatekeeperTeleport` | sends teleport request | `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs:321` |
| `GatekeeperModal` | `WorldBootstrap.TeleportTo` | executes local/arrived teleport | `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs:343` |
| `WorldBootstrap.TeleportTo` | `CrossMapTeleportTransitionRoutine` | runs cross-map loading flow | `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:1612,1692` |
| `WorldBootstrap` | `PlayerLocomotion.Teleport` | snaps player & preserves `_sequence` | `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:1566,1723` |
| `WorldBootstrap` | `ShaiyaSkyAndEffects.SyncForTeleport` | updates sky & pre-warms FX | `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:1854-1855` |
| `DevServer (world.py)` | `parse_svmap` / `get_world` | loads map spawns & heights | `shaiya-mobile/tools/DevServer/world.py:129,867` |
| `DevServer (world.py)` | `GatekeeperTeleportResponse` | authorizes & sends destination | `shaiya-mobile/tools/DevServer/world.py:2915` |

## 3. Callers That Must Keep Working

| Changed node | Caller | Evidence |
| --- | --- | --- |
| `StatusHud` | `CardUIPrefabBuilder.BuildStatusHudPrefab()` | `shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs:261-289` |
| `StatusHud` | `StatusHudTopLayoutTests` | `shaiya-mobile/Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs:43-45,116-118` |
| `StatusHud` | `ShaiyaPcHudStyler.StyleMenuButtons()` | `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs:1337` |
| `WorldBootstrap.TeleportTo` | `GatekeeperModal.ExecuteLocalTeleport()` | `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs:343` |
| `WorldBootstrap.TeleportTo` | `TeleportWorldLoadingTests` | `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs:170,183` |
| `WorldBootstrap` | `DeathRespawnTests` | `shaiya-mobile/Assets/Tests/PlayMode/Combat/DeathRespawnTests.cs:153` |
| `WorldBootstrap` | `ReconciliationTests` | `shaiya-mobile/Assets/Tests/PlayMode/Combat/ReconciliationTests.cs:177` |
| `GatekeeperTeleportResponsePacket` | `PacketSerializerTests` | `shaiya-mobile/Assets/Tests/EditMode/Network/PacketSerializerTests.cs:417-423` |
