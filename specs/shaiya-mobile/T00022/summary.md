# Ticket Summary — Complete World Map, Teleportation & Portal System

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00022 (shaiya-mobile) |
| Feature | Complete World Map, Teleportation & Portal System |
| Branch | `T00022` (base `main`) |
| Spec | `spec.md` v1.1 — Done |
| Plan | `plan.md` rev 6 — Done (`19/19` tasks) |
| Summary Run | v2 — 2026-12-14 — updated spec status to Done |
| Sources | `spec.md` v1.1, `plan.md` rev 6, `task.md`, `context.md` v2, `verify.md` v2, `code-review.md` v1.1, `design-review.md` v1.1, `investigation.md` v8.1 |

---

## 1. Feature Purpose

Replaces the Map 1-only (`Erina`) client stub with a complete HUD `MapButton`, prefab-first `WorldMapModal` (curated AoL/UoF TP List across `Normal`, `PvP`, and `Boss`), dynamic multi-map world loading (`98` canonical Prime/Core/GX/Essentials maps, `27` curated TP maps, `348` portals, `579` gatekeeper destinations), `.dg` dungeon geometry, custom Map 42 Auction House (`ShaiyaAuctionHubEnhancer`), `MapEnvManifest` sky/fog/water/grass/VFX/BGM, cancellable 5s departure casts, Town Portal (`detail == 125`), and automatic walk-in `PortalTrigger` transitions with full state preservation (`spec.md` §1–§3).

## 2. Status

- Specify: `spec.md` v1.1 (`Done`), `plan.md` rev 6 (`Done`) (`spec.md`, `plan.md`)
- Implement: `19/19` tasks ticked (`279/279` automated tests passed across DevServer `95/95`, `AssetConverter.Tests` `20/20`, Unity EditMode `153/153`, Unity PlayMode `11/11`; `WorldMapDataTests` `38/38` after design fixes) (`plan.md`, `task.md`)
- Verify: `✅ PASS` (`v2`, `20/20` AC met, `0` blockers, `0` required fixes; `v1` Finding #1 fixed in `v1.1` and re-checked) (`verify.md`)
- Code review: `APPROVED (after fix pass v1.1)` (`0` CRITICAL, `0` HIGH; `Findings #1–#3` fixed) (`code-review.md`)
- Design review: `APPROVED (after fix pass v1.1)` (`0` CRITICAL, `0` HIGH; `Findings #1–#2` fixed) (`design-review.md`)
- Investigation: `✅ ROOT CAUSE CONFIRMED (after fix pass v8.1; PARTIALLY COMPLETED)` (`investigation.md`)
- Waiting on: Live/device visual acceptance, Android/iOS profiling, distributed Addressables player build, DE67 Obelisk/Lua encounter integration, and missing Essentials source assets/stats listed in `investigation.md` §9 (`task.md` §3–§4).

## 3. Files Changed

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `shaiya-mobile/tools/data-extractor/export_maps.py` | A | backend | Canonical map, portal, gatekeeper & `MobArtAliases` SQLite extractor (`plan` TASK-01, TASK-14) | planned + changed |
| `shaiya-mobile/tools/data-extractor/export_world_env.py` | A | backend | Per-map `MapEnvManifest` & `EffectsV2` environment exporter (`plan` TASK-14) | planned + changed |
| `shaiya-mobile/tools/DevServer/world.py`, `dev_server.py` | M | backend | Multi-world switching, `map_teleport`, `portal_teleport` (`1.0s` cooldown), `gatekeeper_teleport`, Town Portal (`detail == 125`), `DamageResult` interrupt (`plan` TASK-04, TASK-15; `verify` v1 #1) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Formats/ShaiyaSvmapReader.cs`, `ShaiyaWldReader.cs`, `ShaiyaVaniReader.cs` | M / A | frontend | Decode `.svmap` portals/zones, 44B `MAni` & `FLD`/`DUN` tail, `.VANI` (`plan` TASK-02, TASK-14) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Data/Models/MapDef.cs`, `PortalDef.cs`, `GameDatabase.cs`, `LocalArt.cs` | A / M | frontend | Map/portal/gatekeeper models, faction spawns, curated TP fields, `_indexed` LocalArt guard (`plan` TASK-03, TASK-14, TASK-18) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Network/OpcodeTable.cs`, `PacketSerializer.cs`, `GameClient.cs`, `opcodes.json` | M | frontend | Opcodes `1294..1297` and local-player `DamageApplied` routing (`plan` TASK-05, TASK-15) | planned + changed |
| `shaiya-mobile/Assets/Scripts/UI/Hud/StatusHud.cs`, `ShaiyaPcHudStyler.cs`, `CardUIPrefabBuilder.cs` | M | frontend | `MapButton` beside Settings/Quest/Skills in landscape & portrait (`plan` TASK-06) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/WorldMapModal.cs`, `GatekeeperModal.cs`, `NpcModernPalette.cs`, `WorldMapModal.prefab`, `WorldMapPrefabBuilder.cs` | A / M | frontend | Curated TP List modal (`48dp` targets), shared `NpcModernPalette`, cancellable 5s cast callbacks & `ResolveWorld()` (`plan` TASK-07, TASK-10, TASK-16; `code-review` #2–#3; `design-review` #1–#2) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/PortalTrigger.cs`, `MapRuntimeLoader.cs`, `MapEnvManifest.cs`, `MapRuntimeCatalog.cs`, `WorldMapInstance.cs`, `WorldBootstrap.cs` | A / M | frontend | Walk-in portals (`3.0s` cooldown), dynamic map/dungeon loading (`ActiveMapFocalPoint`, `fallbackInteriorY`), Addressables release, 5s cancellable cast, `SetupReferences` `LocalPlayerEntity` sync (`plan` TASK-09, TASK-11, TASK-12, TASK-16..TASK-18) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs`, `ShaiyaDayNightCycle.cs`, `WorldVaniEffectManager.cs`, `ShaiyaAuctionHubEnhancer.cs`, `AuctionShorelineTerrain.cs`, `AuctionTreeClimbMotor.cs` | M / A | frontend | Per-map environment, cached `_mainCamera` + distance-faded lamps, dungeon starfield/moon guard, quality-tiered VANI manager, custom Map 42 Auction House (`plan` TASK-08, TASK-17, TASK-18; `code-review` #1) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/PlayerLocomotion.cs`, `WorldMountPresenter.cs`, `PlayerEntity.cs`, `GlassBackdrop.cs` | M | frontend | `IsMounted` water/cast rules and `SubsystemRegistration` static cache resets (`plan` TASK-18) | planned + changed |
| `shaiya-mobile/Assets/Editor/World/DungeonMapBuilder.cs`, `TerrainBuilder.cs`, `WorldPropBuilder.cs`, `NativeWorldEffectsBuilder.cs`, `PcCombatEffectsBuilder.cs` | A / M | editor | `.dg` dungeon builder, `IsRoadLayer`/`IsTopOverlayLayer` splatmaps, `.SMOD` normal sanitization, zero `*Fawkes*` filenames (`plan` TASK-08, TASK-17) | planned + changed |
| `shaiya-mobile/Assets/Scripts/Combat/SkillAudioPlayer.cs` | M | frontend | 2-line `source.loop = false;` guard preventing looping SFX bleed (`verify` v2 §2) | changed, not planned |
| `shaiya-mobile/tools/DevServer/test_world.py`, `Assets/Tests/EditMode/**`, `Assets/Tests/PlayMode/**`, `tools/asset-converter/tests/ShaiyaVaniReaderTests.cs` | A / M | tests | Regression & conformance coverage (`279/279` + `38/38` passed) (`plan` TASK-13, TASK-19) | planned + changed |
| `shaiya-mobile/ProjectSettings/ProjectSettings.asset`, `CHANGELOG.md`, `Assets/StreamingAssets/gamedefs.db`, generated assets/prefabs | M / A | data/config | Version `0.11.1 → 0.12.0` (`AndroidBundleVersionCode` `12 → 13`), exported world DB & assets (`versioning.md`, `plan` TASK-01, TASK-08, TASK-14) | planned + changed |

## 4. Architecture Decisions

- Dynamic single-scene map streaming inside `World.unity` via `MapRuntimeLoader` instead of 82+ separate `.unity` scenes (`spec.md` §15 D-01).
- Prefab-first `WorldMapModal.prefab` using shared `NpcModern` skin and `NpcModernPalette` (`spec.md` §15 D-02; `design-review.md` v1.1 #2).
- World Map direct teleport is Free (`cost = 0`) for level/faction-qualified maps while Gatekeeper NPCs charge `CostGold` (`spec.md` §15 D-03; `verify.md` v1 Case 1).
- Canonical `Shaiya Prime Ep 5.4`, `Shaiya Core Stable v1.4`, `Shaiya GX`, and `Shaiya Essentials` sources plus custom Map 42 Auction House supersede historical Fawkes assets (`0` `*Fawkes*` filenames) (`spec.md` §15 D-04; `investigation.md` v8.1).
- Per-map BGM hook (`MapBgmPlayer`) in `T00022`; full audio mixer/SFX deferred to `T00012` (`spec.md` §15 D-05).
- Online World Map and Gatekeeper teleports run a cancellable 5s departure cast (`StartCancellableTeleportCast`) before sending the server packet (`spec.md` §15 D-06).
- Curated AoL/UoF TP List (`27` maps via `TpCategory`/`TpOrder`) shown in `WorldMapModal` while retaining all `98` maps in `Maps` (`spec.md` §15 D-07; `verify.md` v1 Case 1).

## 5. Important Constraints

- Server-side `1.0s` teleport cooldown must be enforced on both `WorldSession.map_teleport` and `WorldSession.portal_teleport` (`spec.md` §13, §14 `verify v1 #1`).
- Never reset `PlayerLocomotion._sequence` to `0` on in-session teleport; always unload previous map terrain/props/Addressables handles before loading destination map (`spec.md` §14; `MapRuntimeLoader.cs`).
- `.SMOD` vertex normals must be sanitized (`NaN`, `Infinity`, zero, `>1e6`) with `_SPECULAR_COLOR` disabled to prevent URP Metal/GLES HDR Bloom orb blowouts (`spec.md` §14 `investigation v2`).
- `WorldBootstrap.ResolveWalkableTeleportPosition` must keep `fallbackInteriorY` floor rescue for `.dg` dungeons, and `ShaiyaDayNightCycle` must hide starfield/moon when `_isDungeonAtmosphere` is true (`spec.md` §14 `investigation v4`).
- `WorldBootstrap` and `GlassBackdrop` static caches and `PortalTrigger._globalCooldownUntil` must reset on `RuntimeInitializeLoadType.SubsystemRegistration` (`spec.md` §6 FR-06; `mobile-game.md` §2.F).
- Do not modify `FawkesInstalledAssets/`, `NetworkSessionManager.cs`, or `ItemMallCard.cs`; keep `0` `*Fawkes*` filenames in `shaiya-mobile/Assets/` (`spec.md` §14).

## 6. Open Items

- Investigation v8.1 §7 steps 2–7 & 9–10: unsupported `MAni` mesh animation playback, map75 effect decoding, missing Essentials client WLDs `98/99/110`, spawn IDs `3777/5132/29876` missing exported stats, DE67 Obelisk/Lua encounter chain, matched PC/mobile captures, fresh distributed Addressables player build, and Android/iOS live profiling (`investigation.md` §9; `task.md` §3–§4).
- Manual Play Mode walkthrough (`MT-01`..`MT-03`) on target Android/iOS device (`verify.md` §6; `task.md` §4).

**Optional, not scheduled:** `verify.md`: 1 IMPROVEMENT (`test_dev_server.py` sandbox socket guard).

## 7. Future Improvements

- Full Audio/SFX Settings Mixer UI & 3D Combat SFX — deferred to `T00012` (`spec.md` §4 Not Included).
- PvP Relic Capture & Bless of Teos gameplay mechanics — deferred to `T00013` (`spec.md` §4 Not Included).
- Mobile Chat Drawer, Party Invite UI, and Player-to-Player Trade — deferred to `T00011` (`spec.md` §4 Not Included).
- Guard `test_dev_server.py` `StartAndStop` loopback socket tests for sandboxed CI (`verify.md` v2 Improvement #1).
- Shared `NpcModernTheme` ScriptableObject and category badge tint + `"Move to cancel"` cast-bar hint (`design-review.md` v1 Modern Enhancement Ideas #1–#2).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](spec.md) | `v1.1` | Done | Exact packet contracts, DB schema, acceptance criteria (`AC-01`..`AC-20`), §14 review rules |
| [plan.md](plan.md) | `rev 6` | Done (`19/19`) | File-by-file task history (`TASK-01`..`TASK-19`), reuse map, operator commands |
| [task.md](task.md) | — | Active (open `investigation.md` §9 items) | Live checklist, waiting-on items, chronological activity log |
| [verify.md](verify.md) | `v2` | ✅ PASS (`READY FOR MERGE`) | Full AC conformance evidence (`20/20` met) and `279/279` test results |
| [code-review.md](code-review.md) | `v1.1` | APPROVED (`READY TO MERGE`) | Code-quality findings `#1–#3` and fix pass resolutions |
| [design-review.md](design-review.md) | `v1.1` | APPROVED (`READY TO MERGE`) | Fit findings `#1–#2` (fixed) and optional Modern Enhancement Ideas |
| [investigation.md](investigation.md) | `v8.1` | ✅ ROOT CAUSE CONFIRMED (PARTIALLY COMPLETED) | Source decoding/content parity evidence and remaining §9 device/encounter limits |
| [context.md](context.md) | `v2` | — | Original pre-spec codebase map and `touched-files.md` / `dependency-map.md` |

<!-- Run history -->
- v1 — 2026-12-14 — initial summary (spec Approved)
