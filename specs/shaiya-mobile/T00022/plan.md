# Implementation Plan — Complete World Map, Teleportation & Portal System

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00022 |
| Feature Name | Complete World Map, Teleportation & Portal System |
| Specification | `.agents/specs/shaiya-mobile/T00022/spec.md` |
| Based on Spec Version | 1.0 |
| Plan Revision | 5 |
| Created Date | 2026-12-07 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | `shaiya-mobile` (Unity 3D / C# Mobile + Python `DevServer`) — `.agents/rules/core/project-gate.md:12-14` |
| Backend | Python `DevServer` (`tools/DevServer/dev_server.py`, `world.py`) + SQLite extractor (`tools/data-extractor/`) |
| Frontend | Unity C# (`Assets/Scripts/{Data,Formats,Network,UI,Combat}/`, `Assets/Editor/`) |
| HTTP client | `N/A — TCP socket client GameClient (Assets/Scripts/Network/GameClient.cs)` |
| State | `WorldBootstrap.CurrentMapId`, `_isTeleporting`, `GameDatabase.Instance`, `PlayerLocomotion` |
| Database conventions | Static definitions in `Assets/StreamingAssets/gamedefs.db` (SQLite); dynamic player state over TCP packets (`mobile-game.md §2.C`) |
| Design system | Prefab-first UI (`Assets/Resources/UI/`), `1920x1080` Canvas Scaler, `SafeAreaAdapter`, `>= 48x48 dp` (`mobile-game.md §2.B`) |
| Reference implementation | `Assets/Scripts/Combat/GatekeeperModal.cs` & `Assets/Scripts/Combat/WorldBootstrap.cs:1544-1840` |
| Checks | Unity Editor batch compile check (`-batchmode -quit -logFile`) · `python3 -m py_compile shaiya-mobile/tools/DevServer/*.py` |
| Tests | DevServer: `python3 -m unittest shaiya-mobile/tools/DevServer/test_world.py` · Unity EditMode/PlayMode filtered to affected test classes |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Map & Portal data models | `context.md v2 — ls Assets/Scripts/Data/Models` | `NONE` | CREATE `MapDef.cs`, `PortalDef.cs` |
| Map & Portal SQLite bridge | `context.md v2 — GameDatabase.cs` | `Assets/Scripts/Data/GameDatabase.cs` | EXTEND — add `Maps`, `Portals`, `GatekeeperDestinations` queries |
| `.svmap` parser | `context.md v2 — ShaiyaSvmapReader.cs` | `Assets/Scripts/Formats/ShaiyaSvmapReader.cs` | EXTEND — decode trailing portal/zone block |
| Map data extractor | `context.md v2 — tools/data-extractor` | `NONE` for maps/portals | CREATE `tools/data-extractor/export_maps.py` |
| Multi-world DevServer | `context.md v2 — tools/DevServer/world.py` | `tools/DevServer/world.py`, `dev_server.py` | EXTEND — multi-map `World` switching & portal validation |
| Network opcodes & packets | `context.md v2 — Assets/Scripts/Network/` | `OpcodeTable.cs`, `PacketSerializer.cs`, `GameClient.cs`, `opcodes.json` | EXTEND — add `MapTeleport*` & `PortalTeleport*` |
| HUD Map button | `context.md v2 — StatusHud.cs`, `CardUIPrefabBuilder.cs`, `ShaiyaPcHudStyler.cs` | `StatusHud.cs`, `CardUIPrefabBuilder.cs`, `ShaiyaPcHudStyler.cs` | EXTEND — add `MapButton` beside Settings/Quest/Skills |
| World Map Modal | `context.md v2 — ShaiyaPcHudStyler.cs:1517-1565` | Procedural `Map1Modal` stub | CREATE `WorldMapModal.cs` + `WorldMapModal.prefab` (replace stub) |
| Runtime map & portal loader | `context.md v2 — WorldBootstrap.cs:1544-1860` | `WorldBootstrap.CrossMapTeleportTransitionRoutine` | CREATE `MapRuntimeLoader.cs`, `PortalTrigger.cs`; EXTEND `WorldBootstrap.cs`, `GatekeeperModal.cs` |
| Fawkes maps, portals & terrain | `context.md v2 — ShaiyaSkyAndEffects.cs:34-36`, `PcCombatEffectsBuilder.cs` | `FawkesMap1Portals` (Map 1 only) | EXTEND `ShaiyaSkyAndEffects.cs`, `PcCombatEffectsBuilder.cs`, `TerrainBuilder.cs` to load all updated Fawkes maps & portals dynamically |

---

## 3. File Change Map

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `shaiya-mobile/tools/data-extractor/export_maps.py` | Create | TASK-01 | FR-03 |
| 2 | `shaiya-mobile/Assets/Scripts/Formats/ShaiyaSvmapReader.cs` | Modify | TASK-02 | FR-03 |
| 3 | `shaiya-mobile/Assets/Scripts/Data/Models/MapDef.cs` | Create | TASK-03 | FR-03 |
| 4 | `shaiya-mobile/Assets/Scripts/Data/Models/PortalDef.cs` | Create | TASK-03 | FR-03 |
| 5 | `shaiya-mobile/Assets/Scripts/Data/GameDatabase.cs` | Modify | TASK-03 | FR-03 |
| 6 | `shaiya-mobile/tools/DevServer/world.py` | Modify | TASK-04 | FR-04, FR-05, FR-06, NFR-01 |
| 7 | `shaiya-mobile/tools/DevServer/dev_server.py` | Modify | TASK-04 | FR-04, FR-05, NFR-01 |
| 8 | `shaiya-mobile/Assets/Resources/Network/opcodes.json` | Modify | TASK-05 | FR-04, FR-05 |
| 9 | `shaiya-mobile/Assets/Scripts/Network/OpcodeTable.cs` | Modify | TASK-05 | FR-04, FR-05 |
| 10 | `shaiya-mobile/Assets/Scripts/Network/PacketSerializer.cs` | Modify | TASK-05 | FR-04, FR-05 |
| 11 | `shaiya-mobile/Assets/Scripts/Network/GameClient.cs` | Modify | TASK-05 | FR-04, FR-05 |
| 12 | `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs` | Modify | TASK-06 | FR-01 |
| 13 | `shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs` | Modify | TASK-06 | FR-01 |
| 14 | `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` | Modify | TASK-06 | FR-01, FR-02 |
| 15 | `shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs` | Create | TASK-07 | FR-02, FR-04, NFR-04 |
| 16 | `shaiya-mobile/Assets/Resources/UI/WorldMapModal.prefab` | Create | TASK-07 | FR-02, NFR-04 |
| 17 | `shaiya-mobile/Assets/Editor/World/PcCombatEffectsBuilder.cs` | Modify | TASK-08 | FR-03, FR-05 |
| 18 | `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs` | Modify | TASK-08 | FR-03, FR-05 |
| 19 | `shaiya-mobile/Assets/Editor/World/TerrainBuilder.cs` | Modify | TASK-08 | FR-03, FR-06 |
| 20 | `shaiya-mobile/Assets/Scripts/Combat/PortalTrigger.cs` | Create | TASK-09 | FR-05, NFR-02, NFR-05 |
| 21 | `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs` | Modify | TASK-10 | FR-04 |
| 22 | `shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs` | Create | TASK-11 | FR-06, NFR-02, NFR-03 |
| 23 | `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs` | Modify | TASK-12 | FR-04, FR-05, FR-06, NFR-05 |
| 24 | `shaiya-mobile/Assets/Tests/EditMode/Combat/WorldMapDataTests.cs` | Create | TASK-13 | AC-05, AC-07 |
| 25 | `shaiya-mobile/Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs` | Modify | TASK-13 | AC-01 |
| 26 | `shaiya-mobile/Assets/Tests/EditMode/Network/PacketSerializerTests.cs` | Modify | TASK-13 | AC-08, AC-11 |
| 27 | `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs` | Modify | TASK-13 | AC-12, AC-14, AC-15 |
| 28 | `shaiya-mobile/tools/DevServer/test_world.py` | Modify | TASK-13 | AC-08..AC-16 |

---

## 4. Phase 1 — Preparation

- **Goal:** Extract 100% official map, portal, and Gatekeeper data from Shaiya Prime, Core, and GX into `gamedefs.db` and `StreamingAssets/World/Maps/`, and decode `.svmap` portal/zone blocks.
- **Exit check:** `export_maps.py` populates `gamedefs.db` with all official maps/portals; `ShaiyaSvmapReader` decodes portal blocks without unparsed portal bytes.

- [x] **TASK-01 — Build Fawkes + Core/GX/Prime map & portal extractor (`export_maps.py`)**
  - **Files:** `shaiya-mobile/tools/data-extractor/export_maps.py` (Create)
  - **Change:** Parse `FawkesInstalledAssets/Extracted/` (`world/*.wld`, `world/*.svmap`, `worldmap.cfg`, `dungeon_minimap.cfg`, `generalmovetowns_client.xml`, `battlefieldmoveinfo_client.ini`) as the primary updated map set, cross-referenced with `Shaiya Core Stable v1.4` (`Map.ini`, `Teleport.ini`, `NpcQuest.SData`) and `Shaiya GX`, into `Maps`, `Portals`, `GatekeeperDestinations` in `gamedefs.db` and per-map runtime bundles (`.wld` + `.svmap` for NPC/mob spawns) in `StreamingAssets/World/Maps/<id>/`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Combat/WorldMapDataTests.cs` — asserts every canonical map & portal exists with valid destination coordinates.
  - **Covers:** FR-03, AC-05
  - **Depends on:** None
  - **Done when:** `gamedefs.db` contains all official maps, portals, and Gatekeeper destinations with zero broken links.

- [x] **TASK-02 — Decode `.svmap` trailing portal/zone block in `ShaiyaSvmapReader.cs`**
  - **Files:** `shaiya-mobile/Assets/Scripts/Formats/ShaiyaSvmapReader.cs` (Modify)
  - **Change:** Parse the trailing `u32` count and portal/zone records into structured `SvmapPortalEntry` / `SvmapZoneEntry` lists on `ShaiyaSvmap`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Combat/WorldMapDataTests.cs` — parses real Core `.svmap` files and asserts `Portals.Count > 0` for Map 1.
  - **Covers:** FR-03, AC-06
  - **Depends on:** None
  - **Done when:** `ShaiyaSvmapReader.Parse` decodes `.svmap` portal entries cleanly.

- [x] **TASK-03 — Add `MapDef`, `PortalDef`, and `GameDatabase` queries**
  - **Files:** `shaiya-mobile/Assets/Scripts/Data/Models/MapDef.cs` (Create), `shaiya-mobile/Assets/Scripts/Data/Models/PortalDef.cs` (Create), `shaiya-mobile/Assets/Scripts/Data/GameDatabase.cs` (Modify)
  - **Change:** Define `MapDef`, `PortalDef`, `GatekeeperDestDef` models and load `Maps`, `Portals`, `GatekeeperDestinations` tables in `GameDatabase.Initialize`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Combat/WorldMapDataTests.cs` — queries `GetAllMaps()`, `GetMap(id)`, `GetPortalsForMap(id)`, `GetGatekeeperDestinations(npcId, mapId)`.
  - **Covers:** FR-03, AC-05
  - **Depends on:** TASK-01
  - **Done when:** `GameDatabase` loads and indexes all map/portal/gatekeeper tables with O(1) lookups.

---

## 5. Phase 2 — Backend (`DevServer` & Network Protocol)

- **Goal:** Support multi-world switching, portal teleport validation, World Map direct teleport validation, and per-map Gatekeeper teleportation in `DevServer` and `GameClient`.
- **Exit check:** `python3 -m unittest shaiya-mobile/tools/DevServer/test_world.py` passes all multi-map and portal tests; `PacketSerializerTests` passes.

- [x] **TASK-04 — Implement multi-world switching, `map_teleport`, and `portal_teleport` in `DevServer`**
  - **Files:** `shaiya-mobile/tools/DevServer/world.py` (Modify), `shaiya-mobile/tools/DevServer/dev_server.py` (Modify)
  - **Change:** Load `Maps`/`Portals`/`GatekeeperDestinations` in `world.py`; resolve `.svmap`/`.wld` from `StreamingAssets/World/Maps/<id>/` (and `FawkesInstalledAssets/Extracted/world/`) so `get_world(project, map_id, ...)` spawns all NPCs and mobs for every map; add `PlayerSession.map_teleport(map_id)` and `PlayerSession.portal_teleport(portal_id)` with alive/level/faction/proximity checks; update `gatekeeper_teleport` to switch `self.world = get_world(project, map_id, ...)` and persist `Map` + coords; preserve buffs/inventory/quests/equipment/party/pets/mounts; wire opcodes `1294..1297` in `dev_server.py`.
  - **Test:** `shaiya-mobile/tools/DevServer/test_world.py` — tests cross-map switching, NPC/mob spawning on destination maps, level/faction/proximity rejections, state preservation, and multiplayer visibility.
  - **Covers:** FR-04, FR-05, FR-06, NFR-01, AC-08..AC-16
  - **Depends on:** TASK-01
  - **Done when:** `test_world.py` passes all new multi-map & portal test cases.

- [x] **TASK-05 — Add `MapTeleport` & `PortalTeleport` opcodes and packet serialization in `GameClient`**
  - **Files:** `shaiya-mobile/Assets/Resources/Network/opcodes.json` (Modify), `shaiya-mobile/Assets/Scripts/Network/OpcodeTable.cs` (Modify), `shaiya-mobile/Assets/Scripts/Network/PacketSerializer.cs` (Modify), `shaiya-mobile/Assets/Scripts/Network/GameClient.cs` (Modify)
  - **Change:** Register `MapTeleportRequest` (`1294`), `MapTeleportResponse` (`1295`), `PortalTeleportRequest` (`1296`), `PortalTeleportResponse` (`1297`); add structs, `Write`/`TryRead`, `SendMapTeleport`, `SendPortalTeleport`, and events.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Network/PacketSerializerTests.cs` — round-trip serialization assertions for all 4 packets.
  - **Covers:** FR-04, FR-05, AC-08, AC-11
  - **Depends on:** None
  - **Done when:** `PacketSerializerTests` passes for all new packets.

---

## 6. Phase 3 — Frontend Integration (Unity Client)

- **Goal:** Add the HUD Map button, build the prefab-first `WorldMapModal`, replace Fawkes portals/terrain with Prime/Core/GX assets, and wire `PortalTrigger`, `GatekeeperModal`, `MapRuntimeLoader`, and `WorldBootstrap`.
- **Exit check:** All EditMode/PlayMode affected tests pass; `WorldMapModal.prefab` and `HUDCanvas.prefab` compile and pass layout/SafeArea checks.

- [x] **TASK-06 — Add `MapButton` beside Settings, Quest, and Skills in `StatusHud`**
  - **Files:** `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs` (Modify), `shaiya-mobile/Assets/Editor/CardUIPrefabBuilder.cs` (Modify), `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` (Modify)
  - **Change:** Add `mapButton` serialized field & `MapButton` property in `StatusHud`; add `MapButton` to `CardUIPrefabBuilder` top-right menu & landscape/portrait poses; style `MapButton` in `ShaiyaPcHudStyler.StyleMenuButtons` and wire click to `WorldMapModal.Toggle()`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs` — asserts `MapButton != null`, `>= 48x48 dp`, and valid landscape/portrait poses.
  - **Covers:** FR-01, AC-01, AC-02
  - **Depends on:** None
  - **Done when:** `StatusHudTopLayoutTests` passes with `MapButton` wired and styled.

- [x] **TASK-07 — Create prefab-first `WorldMapModal` & `WorldMapModal.prefab`**
  - **Files:** `shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs` (Create), `shaiya-mobile/Assets/Resources/UI/WorldMapModal.prefab` (Create), `shaiya-mobile/Assets/Scripts/Combat/ShaiyaPcHudStyler.cs` (Modify)
  - **Change:** Build `WorldMapModal` with `[SerializeField]` prefab bindings for region tabs (`Town`, `Field`, `Dungeon`, `PvP`, `Auction`, `Instance`, `Event`), world map canvas/pins, map details, and Teleport button calling `GameClient.SendMapTeleport`; remove procedural `BuildMapModal` stub in `ShaiyaPcHudStyler.cs`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs` (or new `WorldMapModalTests`) — asserts prefab loads, lists all `MapDef` entries, and meets `>= 48dp` & `SafeArea`.
  - **Covers:** FR-02, FR-04, NFR-04, AC-02, AC-03, AC-04
  - **Depends on:** TASK-03, TASK-05, TASK-06
  - **Done when:** `WorldMapModal` opens from `MapButton`, renders all official maps, and sends `MapTeleportRequest`.

- [x] **TASK-08 — Generalize portal/terrain builders for all maps & remove `Fawkes` from `Assets/` filenames**
  - **Files:** `shaiya-mobile/Assets/Editor/World/PcCombatEffectsBuilder.cs` (Modify), `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs` (Modify), `shaiya-mobile/Assets/Editor/World/TerrainBuilder.cs` (Modify)
  - **Change:** Generalize `PcCombatEffectsBuilder`, `ShaiyaSkyAndEffects`, and `TerrainBuilder` from Map 1-only to load portal VFX/placements and `.wld` terrain dynamically for any `MapId` from the updated map set; rename `FawkesMap1Portals.prefab` → `MapPortals.prefab`, `FawkesMap1PortalEffect.asset` → `MapPortalEffect.asset`, and remove `Fawkes` from any `shaiya-mobile/Assets/` filenames (updating `.meta`/references cleanly).
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Combat/WorldMapDataTests.cs` — asserts multi-map portal & terrain loading and `0` `*Fawkes*` filenames in `shaiya-mobile/Assets/`.
  - **Covers:** FR-03, FR-05, AC-07
  - **Depends on:** TASK-01
  - **Done when:** All maps load portals and terrain dynamically and no file in `shaiya-mobile/Assets/` contains `Fawkes` in its name.

- [x] **TASK-09 — Implement `PortalTrigger` with anti-loop cooldown**
  - **Files:** `shaiya-mobile/Assets/Scripts/Combat/PortalTrigger.cs` (Create)
  - **Change:** Zero-GC trigger component checking player distance `<= portal.Radius`, `WorldBootstrap.IsTeleporting == false`, and `Time.unscaledTime >= _cooldownUntil` (`3.0s` arrival grace), calling `GameClient.SendPortalTeleport(portalId)` or offline `WorldBootstrap.TeleportTo`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs` — verifies trigger fires once and blocks re-trigger within `3.0s`.
  - **Covers:** FR-05, NFR-02, NFR-05, AC-11, AC-12, AC-13
  - **Depends on:** TASK-03, TASK-05, TASK-08
  - **Done when:** Walking into a portal transitions cleanly without loops or duplicate loads.

- [x] **TASK-10 — Extend `GatekeeperModal` for multi-map destinations**
  - **Files:** `shaiya-mobile/Assets/Scripts/Combat/GatekeeperModal.cs` (Modify)
  - **Change:** Load per-map/NPC destinations from `GameDatabase.GetGatekeeperDestinations(npcTypeId, currentMapId)` instead of Map 1-only `DefaultDestinations`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs` — verifies Gatekeeper destinations populate per map.
  - **Covers:** FR-04, AC-10
  - **Depends on:** TASK-03
  - **Done when:** Gatekeepers on every map show and execute their authentic PC destinations.

- [x] **TASK-11 — Implement `MapRuntimeLoader` for dynamic map assets, zones & BGM**
  - **Files:** `shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs` (Create)
  - **Change:** Unload previous map's terrain, props, portals, and audio; load destination map's `.wld` terrain, props/buildings, `PortalTrigger` instances, safe zones, auction areas, sky/water, and per-map BGM from `StreamingAssets/World/Maps/<id>/`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs` — verifies map swap unloads old map and activates destination terrain/portals/zones.
  - **Covers:** FR-06, NFR-02, NFR-03, AC-14
  - **Depends on:** TASK-02, TASK-03, TASK-08, TASK-09
  - **Done when:** `MapRuntimeLoader` cleanly swaps any official map in `World.unity`.

- [x] **TASK-12 — Wire `WorldBootstrap` to `MapRuntimeLoader`, `MapTeleportResponse`, and `PortalTeleportResponse`**
  - **Files:** `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs` (Modify)
  - **Change:** Subscribe to `GameClient.MapTeleported` and `GameClient.PortalTeleported`; invoke `MapRuntimeLoader.LoadMap(destMap)` inside `CrossMapTeleportTransitionRoutine`; update `ShaiyaPcHudStyler` minimap for `destMap`; set `3.0s` portal arrival cooldown; preserve buffs, inventory, quests, equipment, party, pets, mounts, and monotonic `_sequence`.
  - **Test:** `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs` — verifies cross-map transition, camera snap, and state preservation.
  - **Covers:** FR-04, FR-05, FR-06, NFR-05, AC-08..AC-16
  - **Depends on:** TASK-05, TASK-07, TASK-09, TASK-10, TASK-11
  - **Done when:** All teleportation flows execute end-to-end with state and multiplayer sync intact.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and all affected Unity EditMode/PlayMode and `DevServer` tests pass.
- **Exit check:** `test_world.py`, `WorldMapDataTests`, `StatusHudTopLayoutTests`, `PacketSerializerTests`, and `TeleportWorldLoadingTests` all green; manual MT-01..MT-03 documented.

- [x] **TASK-13 — Add cross-system tests and run full affected verification suite**
  - **Files:** `shaiya-mobile/Assets/Tests/EditMode/Combat/WorldMapDataTests.cs` (Create), `shaiya-mobile/Assets/Tests/EditMode/UI/StatusHudTopLayoutTests.cs` (Modify), `shaiya-mobile/Assets/Tests/EditMode/Network/PacketSerializerTests.cs` (Modify), `shaiya-mobile/Assets/Tests/EditMode/Combat/TeleportWorldLoadingTests.cs` (Modify), `shaiya-mobile/tools/DevServer/test_world.py` (Modify)
  - **Change:** Implement all unit/integration tests for `AC-01`..`AC-16` and run the affected Unity EditMode/PlayMode suites plus `python3 -m unittest shaiya-mobile/tools/DevServer/test_world.py`.
  - **Covers:** AC-01..AC-16
  - **Depends on:** TASK-01..TASK-12
  - **Done when:** All automated suites pass with 0 failures and MT-01..MT-03 are ready for owner Play Mode check.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | Unity EditMode `StatusHudTopLayoutTests` | TASK-06, TASK-13 |
| AC-02 | Automated + Manual | `StatusHudTopLayoutTests` + MT-01 | TASK-06, TASK-07, TASK-13 |
| AC-03 | Automated + Manual | `WorldMapDataTests` + MT-01 | TASK-07, TASK-13 |
| AC-04 | Automated | `StatusHudTopLayoutTests` / `WorldMapModal` prefab test | TASK-07, TASK-13 |
| AC-05 | Automated | Unity EditMode `WorldMapDataTests` | TASK-01, TASK-03, TASK-13 |
| AC-06 | Automated | Unity EditMode `WorldMapDataTests` | TASK-02, TASK-13 |
| AC-07 | Automated | Unity EditMode `WorldMapDataTests` | TASK-08, TASK-13 |
| AC-08 | Automated + Manual | `test_world.py` + `PacketSerializerTests` + MT-02 | TASK-04, TASK-05, TASK-12, TASK-13 |
| AC-09 | Automated | `test_world.py` | TASK-04, TASK-13 |
| AC-10 | Automated | `test_world.py` + `TeleportWorldLoadingTests` | TASK-04, TASK-10, TASK-13 |
| AC-11 | Automated + Manual | `test_world.py` + `PacketSerializerTests` + MT-03 | TASK-04, TASK-05, TASK-09, TASK-13 |
| AC-12 | Automated + Manual | `TeleportWorldLoadingTests` + MT-03 | TASK-09, TASK-12, TASK-13 |
| AC-13 | Automated | `test_world.py` | TASK-04, TASK-09, TASK-13 |
| AC-14 | Automated + Manual | `TeleportWorldLoadingTests` + MT-02 | TASK-11, TASK-12, TASK-13 |
| AC-15 | Automated + Manual | `TeleportWorldLoadingTests` + `test_world.py` + MT-02 | TASK-04, TASK-12, TASK-13 |
| AC-16 | Automated | `test_world.py` | TASK-04, TASK-13 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `python3 shaiya-mobile/tools/data-extractor/export_maps.py` | After TASK-01 | `git -C shaiya-mobile checkout -- Assets/StreamingAssets/gamedefs.db` |
| 2 | Unity Menu `Shaiya > Build World Scene` / rebuild `HUDCanvas.prefab` | After TASK-06 / TASK-08 | `git -C shaiya-mobile checkout -- Assets/Prefabs/UI/HUDCanvas.prefab` |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-12-07 | 1.0 | Created plan | All |
| 2 | 2026-12-07 | 1.0 | Unblocked TASK-01, TASK-04, TASK-10, TASK-11 after Q-01..Q-03 resolved; Plan Status Ready | TASK-01, TASK-04, TASK-10, TASK-11 |
| 3 | 2026-12-07 | 1.0 | Updated TASK-01 and TASK-08 to apply `FawkesInstalledAssets/Extracted/world/` as primary updated map set | TASK-01, TASK-08 |
| 4 | 2026-12-07 | 1.0 | Added copyright-safe filename cleanup to TASK-08 (remove `Fawkes` from `shaiya-mobile/Assets/` filenames) | TASK-08 |
| 5 | 2026-12-07 | 1.0 | Ensured `.svmap` NPC & mob spawns export and load per map in TASK-01 and TASK-04 | TASK-01, TASK-04 |
