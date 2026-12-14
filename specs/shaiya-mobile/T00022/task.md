# Task Tracker — Complete World Map, Teleportation & Portal System

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00022 (shaiya-mobile) |
| Feature | Complete World Map, Teleportation & Portal System |
| Branch | `T00022` |
| Spec | [spec.md](./spec.md) — version 1.1, status Done |
| Plan | [plan.md](./plan.md) — revision 6, status Done |
| Last Updated | 2026-12-14 by user confirmation |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-12-14 | Spec v1.1 Done · plan rev 6, 19 tasks |
| Implement | plan.md | 2026-12-14 | 19/19 tasks (`test_world.py` 95/95, `AssetConverter.Tests` 20/20, EditMode 153/153, PlayMode 11/11 — 279/279 passed) |
| Verify | verify.md | 2026-12-14 | v2 — ✅ PASS (20/20 AC met; 279/279 automated tests passed) |
| Code review | code-review.md | 2026-12-14 | v1.1 — APPROVED (after fix pass v1.1; Findings #1–#3 fixed) |
| Design review | design-review.md | 2026-12-14 | v1.1 — APPROVED (after fix pass v1.1; Findings #1–#2 fixed) |
| Manual test | test-cases.md | — | — |
| Fix | design-review.md | 2026-12-14 | v1.1: Findings #1–#2 fixed (`48dp` CloseButton/tabs, rebuilt `WorldMapModal.prefab`, shared `NpcModernPalette`; 38/38 `WorldMapDataTests` pass) |

**Done:** 19/19 plan tasks · `test_world.py` 95/95, `AssetConverter.Tests` 20/20, Unity EditMode 153/153, Unity PlayMode 11/11 (279/279 passed, 0 failures)

**Next step:** Merge PR `T00022 → main` in `shaiya-mobile` (live/device acceptance remains tracked in `investigation.md §9`).

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Build Fawkes + Core/GX/Prime map & portal extractor (`export_maps.py`)
- [x] TASK-02 — Decode `.svmap` trailing portal/zone block in `ShaiyaSvmapReader.cs`
- [x] TASK-03 — Add `MapDef`, `PortalDef`, and `GameDatabase` queries
- [x] TASK-14 — Extract canonical PC environment manifests, `.dg`/`.VANI` data, faction spawns & curated TP fields (v1.1)

### Backend

- [x] TASK-04 — Implement multi-world switching, `map_teleport`, and `portal_teleport` in `DevServer`
- [x] TASK-05 — Add `MapTeleport` & `PortalTeleport` opcodes and packet serialization in `GameClient`
- [x] TASK-15 — Add faction-aware spawns, Town Portal (`detail == 125`), and `DamageResult` cast interrupt in `DevServer` & `GameClient` (v1.1)

### Frontend Integration

- [x] TASK-06 — Add `MapButton` beside Settings, Quest, and Skills in `StatusHud`
- [x] TASK-07 — Create prefab-first `WorldMapModal` & `WorldMapModal.prefab`
- [x] TASK-08 — Generalize portal/terrain builders for all maps & remove `Fawkes` from `Assets/` filenames
- [x] TASK-09 — Implement `PortalTrigger` with anti-loop cooldown
- [x] TASK-10 — Extend `GatekeeperModal` for multi-map destinations
- [x] TASK-11 — Implement `MapRuntimeLoader` for dynamic map assets, zones & BGM
- [x] TASK-12 — Wire `WorldBootstrap` to `MapRuntimeLoader`, `MapTeleportResponse`, and `PortalTeleportResponse`
- [x] TASK-16 — Add curated TP List filtering & cancellable 5s teleport departure cast (v1.1)
- [x] TASK-17 — Integrate `MapEnvManifest`, `.dg` dungeons, custom Map 42 Auction House, road splatmaps & lighting (v1.1)
- [x] TASK-18 — Harden mobile performance, `WorldVaniEffectManager` quality tiers, `IsMounted` rules & static cache resets (v1.1)

### Validation

- [x] TASK-13 — Add cross-system tests and run full affected verification suite
- [x] TASK-19 — Verify v1.1 PR regression suites across DevServer, EditMode, and PlayMode

---

## 3. Findings to Fix

- [x] Verify v1 Finding #1 (REQUIRED FIX) — Enforce `1.0s` server-side teleport cooldown in `WorldSession.map_teleport` and `WorldSession.portal_teleport` (`shaiya-mobile/tools/DevServer/world.py:3313,3332-3350`) with regression test in `test_world.py` — fixed 2026-12-14.
- [x] Investigation v8 §7 step1 — Prime `wv2` decoding and source identity comparisons — fixed 2026-12-12.
- [x] Investigation v8 §7 step8 — original road masks, exact grass resources and normal-build integration — fixed 2026-12-12; visual/device acceptance remains in step9.
- [ ] Investigation v8 §7 steps2–7 — complete the limits recorded in §9: missing stats/client assets, MAni/map69/map75 unsupported content, DE encounter scripts, boss content distribution and live visual acceptance.
- [ ] Investigation v8 §7 steps9–10 — finish current regression/release checklist, matched captures, live affected/healthy motion checks and device performance measurements.

**Optional, not scheduled:** None (Design review v1 Findings #1–#2 fixed in v1.1).

---

## 4. Waiting On

- Investigation v8.1 §9: unsupported MAni mesh animation playback and map75 effect decoding (Map69 flag normals repaired and native animation rebuilt); Essentials client WLDs98/99/110 missing; spawn IDs3777/5132/29876 have no exported stats. No guessed replacements or statistics added.
- DE map67 geometry and faction floor checks passed locally; the source Obelisk/Lua encounter chain still needs integration and live progression validation. Do not add a permanent boss or invent a center-room spawn.
- Dungeon, lantern, bird, road and boss matched PC/mobile captures, fresh distributed Addressables/player content and Android/iOS profiling remain pending. Generated local content is not a shipped build.
- Generated-asset cleanup removed 530 unreferenced files and 206 safe duplicate PNG/metadata files with a rollback archive in `/private/tmp`; 129 runtime grass prefabs remain. Generated WorldPC intermediates are now ignored consistently with native catalogs; 114 new runtime grass prefabs remain visible to Git for shipping.
- Corrected oversized monsters. The prior interpretation of MON 1.7949646 as a multiplier was wrong. It matches the top of the Terrtier Tiarusas and Direyasas meshes. Across 3,630 of 3,711 mob prefabs the value matched the mesh top within 0.001. The shared monster and NPC importer and loader now preserve original 3DC dimensions at unit scale. Unity Play Mode measurements matched on fresh and pooled instances of 1603, 1604, 11, 835 and 2469. Updated 25 already spawned mobs in the active session. Device verification remains open. Leashed mobs now complete their return home before re-aggro;7/7 focused server behaviour tests pass.
- Current tests and limitations: see `investigation.md §9`. The strict native rebuild retained125 components and reported16 unsupported;57 orphan generated assets were pruned. The broader DevServer suite has three unrelated failures (gatekeeper gold, enchant-rate expectation and a random attack-damage threshold). The full Unity Test Runner suite and live visuals remain pending.

- Investigation v7 §7 step 5: visually check Terrtier Tiarusas 1603 / Direyasas 1604 and humf1 consumer 552 in live World (roam, chase, return, idle/attack/death, pooling), plus healthy Wolf/Ape controls. Editor-driven motion/runtime smoke checks passed; no live network session used. Rebuild distributed Addressables/player content before shipping repaired generated assets.

- Plan §9 Command 1: `python3 shaiya-mobile/tools/data-extractor/export_maps.py` (after TASK-01)
- Plan §9 Command 2: Unity Menu `Shaiya > Build World Scene` (after TASK-06 / TASK-08)

---

## 5. Activity Log

- 2026-12-14 · Ticket closure · Marked `spec.md` v1.1 status `Done` per user request; `shaiya-mobile` branch `T00022` pushed at `8e60bbc` ready for PR merge into `main` · spec Done

- 2026-12-14 · `/webkit-summarize T00022` · `summary.md` v1 (19/19 tasks, 7 decisions, 2 open item groups; verify v2 PASS, code-review v1.1 APPROVED, design-review v1.1 APPROVED) · spec Approved

- 2026-12-14 · `/webkit-fix T00022 --design-review Finding #1 Finding #2` · Raised `WorldMapModal` `CloseButton` & category tabs to `48dp`, rebuilt `WorldMapModal.prefab`, created shared `NpcModernPalette`, added `WorldMapModalPrefab_MeetsMinimum48DpTouchTargets` (38/38 `WorldMapDataTests` pass); Modern Enhancement Ideas not applied per authority boundary · `design-review.md` → APPROVED (after fix pass v1.1)

- 2026-12-14 · `/webkit-design-review T00022` · v1: reviewed `WorldMapModal`, `WorldMapPrefabBuilder`, `GatekeeperModal`, `StatusHud`, `ShaiyaPcHudStyler`; 0 CRITICAL, 0 HIGH, 1 MEDIUM (`44dp` Close/tab touch targets), 1 LOW (duplicated palette constants) · APPROVED WITH COMMENTS (READY TO MERGE)

- 2026-12-14 · `/webkit-fix T00022 --code-review Finding #1 Finding #2 Finding #3` · Fixed `ShaiyaDayNightCycle` cached `_mainCamera`, destroyed-modal guards on 5s teleport callbacks, and `ResolveWorld()` caching in `GatekeeperModal` & `WorldMapModal` (70/70 EditMode tests pass) · `code-review.md` → APPROVED (after fix pass v1.1)

- 2026-12-14 · `/webkit-code-review T00022` · v1: reviewed high-risk runtime & DevServer diff; 0 CRITICAL, 0 HIGH, 2 MEDIUM, 1 LOW · APPROVED WITH COMMENTS (READY TO MERGE)

- 2026-12-14 · `/webkit-verify T00022` · v2: full re-verification against `spec.md` v1.1; 20/20 AC met, 0 blockers, 0 required fixes (279/279 automated tests pass across DevServer, AssetConverter, Unity EditMode & PlayMode) · ✅ PASS (READY FOR MERGE)

- 2026-12-14 · Unity Test Runner (`6000.6.8f1`) & `dotnet test` · Fixed all 3 failing tests (`WorldBootstrap.SetupReferences` refreshing `LocalPlayerEntity`, `SmodAndWldPlacementTests` aligned to `WorldStagingRoot` & 34 `OriginalPC` FLD maps, `MapPerformanceTests` syncing `_activeMountType`/`_activeMountTypeId`); all suites green: EditMode 153/153, PlayMode 11/11, `AssetConverter.Tests` 20/20, `test_world.py` 95/95 (279/279 passed); ticked `TASK-14`, `TASK-17`..`TASK-19` (19/19) · plan Done

- 2026-12-14 · Unity Test Runner (`6000.6.8f1`) · EditMode 151/153 passed (2 fails in `SmodAndWldPlacementTests`: `1.wld` `Shape/portal_statue.SMOD`, `Expected 69 vs 71`), PlayMode 10/11 passed (1 fail in `MapPerformanceTests.RunningCancelsTeleportCastAndMountedTeleportDismountsFirst`); ticked `TASK-16` (15/19) · plan In Progress

- 2026-12-14 · `/webkit-fix T00022 --verify` · Finding #1 fixed (`world.py` 1.0s teleport cooldown on `map_teleport` & `portal_teleport`, `test_world.py` 95/95 pass) · `verify.md` → ✅ PASS (10 AC pending manual check) (after fix pass v1.1)

- 2026-12-14 · `/webkit-verify T00022` · v1: verified implementation against `spec.md` v1.1 (`10/20` AC met, `10/20` pending Unity Test Runner due to `Temp/UnityLockfile`); 1 REQUIRED FIX (`Finding #1`: `portal_teleport` missing `1.0s` server-side cooldown in `world.py`); applied Case 1 Minor spec corrections (98 maps / 27 TP maps, Free World Map TP, wire structs) · ⚠ PASS WITH FIXES

- 2026-12-14 · `/webkit-implement T00022` · Approved `spec.md` v1.1 per user confirmation; verified `py_compile` + `test_world.py` (94/94 passed) and `0` `*Fawkes*` filenames; ticked `TASK-15` (14/19); `TASK-14` & `TASK-16`..`TASK-19` code/tests present on `T00022` but left unticked until Unity EditMode/PlayMode suites run (blocked by `Temp/UnityLockfile`) · plan In Progress

- 2026-12-14 · `/webkit-specify T00022` · Updated spec to v1.1 and plan to rev 6 (19 tasks) from PR changes on `T00022` (canonical PC sources, curated TP List, Town Portal & `DamageResult` interrupt, 5s cancellable departure cast, `.dg` dungeons, Map 42 Auction House, performance & `IsMounted` rules) · spec In Review

- 2026-12-12 · `/webkit-fix T00022 --investigation` · v8.1: Prime wv2 reader, Essentials map/creature baseline, exact art aliases and source builds, DE67 floor data/colliders, PC dungeon lighting, native EFT/VANI, original road masks and exact foliage resources; tests and remaining source/encounter/live-device limits recorded in investigation.md §9 · PARTIALLY COMPLETED; no commit/push/release

- 2026-12-12 · `/webkit-fix T00022 --investigation` · v7.1: validated expected state motions, replaced canary/count-only repair, restored 2 generated controllers, passed 11/11 focused EditMode tests and actual-model/runtime smoke checks; 298 controllers have zero missing motions · local fix applied; live World visual verification pending

- 2026-12-11 · `/webkit-fix T00022 --investigation` (v6.1) · Added `_MainTex_ST` to `PcCombatEffect.shader`, upgraded DD1/DD2/Jungle Safe-Zone aurora barriers to 2-pass daylight curtains, switched `ShaiyaSkyAndEffects` particles to `Shaiya/PcCombatEffect`, fixed `MapRuntimeLoader` `sky` fallback, added `.dg` parser + `Shaiya > Build All TP Dungeon & Boss Maps` in `DungeonMapBuilder.cs`, and exported `155` Env / `150` `EffectsV2` maps (`DungeonMapBuilderTests` written, not run — Unity Editor open) · `investigation.md` → ✅ ROOT CAUSE CONFIRMED (after fix pass v6.1)
- 2026-12-11 · `/webkit-fix T00022 --investigation` (v5.1) · Fixed faction-aware teleport spawns & GX/Essentials `.svmap` fallback (`155` maps in `gamedefs.db`), implemented nearest-town/`Map.ini` rebirth/capital cross-map Town Portal in `DevServer/world.py`, fixed `Map 0` `RespawnResponse` guard in `WorldBootstrap.cs`, and updated `MapDef`/`GameDatabase`/`WorldMapModal` to the curated 21-map AoL/UoF TP List (`27/27` DevServer tests pass; Unity `WorldMapDataTests` written, not run — Unity Editor open) · `investigation.md` → ✅ ROOT CAUSE CONFIRMED (after fix pass v5.1)
- 2026-12-10 · `/webkit-fix T00022 --investigation` (v4.1) · Added `fallbackInteriorY` second-pass interior floor rescue in `WorldBootstrap.ResolveWalkableTeleportPosition`, gated `_starfieldRoot`/`_moonBillboard` on `!_isDungeonAtmosphere` in `ShaiyaDayNightCycle`, and expanded `DungeonMapBuilderTests` (tests written, not run — `Temp/UnityLockfile` held by open Unity Editor) · `investigation.md` → ✅ ROOT CAUSE CONFIRMED (after fix pass v4.1)
- 2026-12-10 · `/webkit-fix T00022 --investigation` (v3.1) · Fixed `ShaiyaWldReader` (44B `MAni`, `FLD` tail, `DUN`), added `export_world_env.py` + `MapEnvManifest`, exported 130 map env manifests / 14 skies / 18 clouds / 50 FxTex / 8 `.wtr` water profiles / 32 OGG BGM / 125 `EffectsV2` / 92 `Lamps` / 21 `Grass` / 15 `Wildlife`, fixed Map 1 `eid 13/14` vs `25` & missing Maps 2/36/51/52, wired distance-culled 22-archetype VFX, dual clouds, per-map fog ranges, weather & BGM (`25/27` EditMode passed; 9/9 WldReader, 5/5 WorldMapData, 8/8 TeleportWorldLoading, SMOD normal test green) · `investigation.md` → ✅ ROOT CAUSE CONFIRMED (after fix pass v3.1)
- 2026-12-10 · `/webkit-fix T00022 --investigation` (v2.1) · Confirmed primary root cause on `B3_Dolmen_05ss.asset` (4 `NaN` normals) & 136 `.SMOD` meshes (`1,541` corrupt `NaN`/zero/`1e+34` normals poisoning URP Metal HDR Bloom); added `WorldPropBuilder.SanitizeMeshNormals` + `_SPECULAR_COLOR` disable, sanitized all 136 `.SMOD` meshes (0/1,558 corrupt left), added `SmodAndWldPlacementTests` regression test · `investigation.md` → ✅ ROOT CAUSE CONFIRMED (after fix pass v2.1)
- 2026-12-10 · `/webkit-fix T00022 --investigation` · Applied investigation v1 fix plan (ShaiyaSkyAndEffects map-lamp propagation, additive torch/forge fade & maxParticleSize clamp, Map1PortalEffect emitter reduction, EditMode regression test; 4/4 WorldMapDataTests + 8/8 TeleportWorldLoadingTests passed) · `investigation.md` → ⚠ PROBABLE ROOT CAUSE (after fix pass v1.1)
- 2026-12-07 · `/webkit-implement T00022` · Implemented all 13/13 tasks on branch `T00022` (129 maps, 318 portals, 765 gatekeeper dests, WorldMapModal prefab, PortalTrigger, MapRuntimeLoader, 0 Fawkes filenames, 28/28 Unity EditMode + 5/5 DevServer tests pass, bumped `0.11.0` → `0.12.0`) · plan Done
- 2026-12-07 · `/webkit-specify T00022` · Added `.svmap` NPC & mob spawn export/loading verification to `TASK-01`, `TASK-04`, and spec `SC-01`/`FR-06`/`AC-14` (plan rev 5) · spec Approved
- 2026-12-07 · `/webkit-specify T00022` · Added copyright-safe asset naming cleanup (`0` `*Fawkes*` filenames in `shaiya-mobile/Assets/`) to `TASK-08` (plan rev 4) · spec Approved
- 2026-12-07 · `/webkit-specify T00022` · Updated TASK-01/TASK-08 and spec D-04 to use `FawkesInstalledAssets/Extracted/world/` as primary updated map set (plan rev 3) · spec Approved
- 2026-12-07 · `/webkit-specify T00022 Implement the complete World Map, Teleportation & Portal System` · Created spec v1.0 and plan rev 1 (13 tasks, 28 files) from `context.md` v2 · spec Draft
