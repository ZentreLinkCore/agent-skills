# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00022 (shaiya-mobile) |
| Investigation Type | Bug / Data Integrity |
| Severity | HIGH — incorrect boss art, widespread creature substitutions and wrong DE floor selection |
| Affected Area | Maps, dungeons, environmental rendering, creature art and teleport data · Unity / Editor / Python export / DevServer |
| Branch Analyzed | Local T00022 at f9574e169cff8d2b203f13f8d8e1fc913d3e1b59 including pre-existing dirty files; fetched origin/T00022 at e6ca2a14571662ef0105d6e9bcbb61e90fdaf294 and inspected origin/main...origin/T00022 first. No checkout or source/data changes. |
| Investigation Date | 2026-12-12 |
| Investigation Run | v8.1 — fix pass 2026-12-12 by /webkit-fix: original identities, DE floor data, lighting, VANI/EFT and road/foliage imports applied; partially completed; not re-reviewed |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED (after fix pass v8.1; PARTIALLY COMPLETED) — incorrect boss aliases, wrong DE floor identity and ignored dungeon lighting data. Individual visual symptoms have the confidence limits in §3; this status does not mean every visual complaint was reproduced.

### Summary

Fix pass v8.1 (2026-12-12): source-backed data/rendering corrections applied and focused scenarios tested; unsupported animation/effect content, encounter integration, live visuals, distributed builds and mobile profiling remain open. Historical investigation evidence below is unchanged.

The pipeline substitutes unrelated creature art, selects Caelum Sacra first floors as the boss destination, and replaces original environment data with fixed lighting and synthetic effects. Restore verified PC identities through existing readers/builders, regenerate affected content, then verify player visuals and mobile performance. This investigation applies no fixes; Prime reference verification remains a prerequisite under the user's requirement to compare the references before fixes.

---

## 2. Issue Description

- **Reported Symptom:** Dark dungeons; unrealistic/misplaced lantern fire; repeated monsters across maps; poor environment animation/effects; grass obscuring roads; square flying objects; DE teleport arriving on floor one; incorrect Kimu, Sera and Dios appearances.
- **Expected Behavior:** Match Shaiya PC Essentials, compare Prime/Core/GX individually before fixing, exclude Fawkes references, preserve gameplay/atmosphere, avoid placeholders/guessed mappings, and remain smooth on mobile. User clarified `Shaiya Essentials` when asked for missing Core sources and directed inspection of `shaiya-mobile/tools` for Prime tooling.
- **Actual Behavior:** Code/data defects detailed in §3. The exact square renderer, lantern offset, specific all-grass TerrainData and frame-time impact remain unmeasured in a live World session.
- **Steps to Reproduce:**
  1. Enter maps 11/58/65/66 in a fresh World session; record map, player position, quality settings and time; inspect lighting, lanterns and creature identities against identical PC locations.
  2. Select DE from the Boss TP list; record server destination map/coordinates and compare against verified floor layouts and faction portals.
  3. Capture an offending field-road and flying-object location, including renderer/mesh/material identity; compare PC and mobile at matching viewpoints.
- **Reproduced:** YES through source/reference/SQLite reads for aliases and floor identity; source proves hardcoded dungeon palette and synthetic wildlife. NO live visual reproduction, Unity tests/build, or mobile profiling in this run.
- **Frequency and Reach:** Deterministic wherever the affected mappings/runtime branches are used; all-map visual reach needs per-map validation.
- **First Seen:** Exact introduction not isolated. Current exporter creates heuristic aliases; ticket history records the TP-list change in the 2026-12-11 fix pass. Historical test passes do not validate current species/visual accuracy.

**Error / log excerpt:**

```text
Read-only audit, 2026-12-12:
MobArtAliases: 3684 rows, 2841 non-identity aliases, 843 distinct canonical targets.
835 Kimuraku -> 574 Dead Field Wyvern
1259 Greendieta Seraphim -> 583 KibaTul
2469 Dios Exiel -> 574 Dead Field Wyvern
2470 Dios Exiel -> 677 Whittard River Hydra
2471 Dios Exiel -> 583 KibaTul
2472/2473 Dios Exiel -> 677 Whittard River Hydra
All seven requested boss Mob_<id>.prefab files are absent locally.
Prime Data.sah header: 77 76 32 00 (wv2), incompatible with existing SAH reader.
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | Missing art is replaced by unrelated creatures | `tools/data-extractor/export_maps.py:742–808`; SQLite results above; `EntityMeshLoader.cs:57–68` consumes aliases | Confirmed, High |
| H2 | Server universally reuses the same spawn IDs across maps | Distinct IDs/regions parsed per map; `tools/DevServer/world.py:590–605` iterates those entries; current source resolver selects Essentials when earlier directories are absent | Ruled out as universal explanation; distribution must be compared per map |
| H3 | Essentials and GX spawn configs are identical | Parsed 98 numeric Essentials maps and 75 GX maps; 19 shared maps have different region arrays | Ruled out; no silent configuration union |
| H4 | DE's configured 65/66 are floor two | Essentials map list, sampled Essentials/Core/GX WLD layouts and Essentials/GX portal records identify 65/66 as floor one and 67 as floor two | Confirmed defect, High |
| H5 | Dungeon runtime honors PC light/ambient | `ShaiyaDayNightCycle.cs:544–566` assigns a fixed darker palette despite light/ambient manifest fields | Confirmed deviation, High; visual contribution unmeasured |
| H6 | Lantern path has chamber fire and flickering point light | `ShaiyaDayNightCycle.cs:281–325` uses aura/sparks, `:994` changes intensity by map/day factor only | Confirmed implementation gap; exact placement unverified |
| H7 | Wildlife uses original animated bird assets | `export_world_env.py:1088–1117` discards asset identity/orientation; `ShaiyaSkyAndEffects.cs:811–897,1200–1216` builds a synthetic wing and circular motion | Confirmed fidelity defect; square-texture renderer unverified |
| H8 | Normal terrain builds apply original smooth masks | `TerrainBuilder.cs:227,248–301` paints one-hot indices; separate mask menu `:500` uses prohibited source paths `:573–574` | Confirmed split pipeline; precise all-grass cause unverified |
| H9 | Static world-prop builder covers PC animated groups | `WorldPropBuilder.cs:51–65,857` builds static SMOD categories; WLD separates VAni1/VAni2/MAni (`ShaiyaWldReader.cs:19–22`) | Confirmed builder coverage gap; audit other consumers before implementation |
| H10 | Tools already supply compatible Prime archive extraction | Standard C# SAH reader, Python icon/skill SAH readers, cosmetic-only prime_38_skins.json; actual Prime is wv2 | No compatible reader found; Prime cross-check blocked |

### Root Cause

The common failure is loss of PC map/asset identity through export, generation and runtime. The eight issues have distinct defects and limits:

1. **Dungeon lighting — confirmed deviation.** `Assets/Scripts/Combat/ShaiyaDayNightCycle.cs:544–566` gives every non-AH dungeon sun `(0.68,0.66,0.72)` at intensity `0.58`, ambient sky `(0.28,0.28,0.32)`, equator `(0.23,0.22,0.26)` and ground `(0.15,0.14,0.16)`. Sampled Essentials/GX and staged Core WLDs 11/58/65/66/67 specify light `(255,255,255)` and ambient `(128,128,128)`; local Map11 manifest preserves those values. `MapEnvManifest.cs:24–29` carries the fields, but this dungeon branch ignores them. PC-to-Unity color-space/exposure equivalence and actual road readability require visual validation; merely raising brightness is not a proven complete fix.
2. **Lantern effects — confirmed missing flame/flicker, position unverified.** `ShaiyaDayNightCycle.cs:281–325` uses lamp-glow particles and sparks, separate from the fire003 torch path (`ShaiyaSkyAndEffects.cs:248,1443–1504`). Dynamic light intensity at `:994` has no local fire flicker. Placement uses exported chamber positions and a +4.1m special case for kind 0 (`ShaiyaDayNightCycle.cs:189–193`). No offending chamber/model was measured, so no corrective offset is justified yet. Keep magical/purple lantern behavior distinct from ordinary fire.
3. **Monster spawns — confirmed unverified art substitution, per-map distribution differences.** Export aliases use exact names, name fragments, then nearest size/level (`export_maps.py:773–808`) rather than proven MON mesh/material/animation equivalence. Of 1,839 positive-count mob IDs referenced by Essentials regions, 1,089 map to a different art ID; IDs 3777/5132/29876 lack aliases. These are audit populations, not proof that every substitution is visually wrong. Map1 has 94 unique IDs/zero non-identity aliases; map2 has 100/two; map11 five/four; map58 seven/seven; maps65/66 five/five; map67 one/one. Essentials/GX region differences occur on maps 0,1,2,5,13,18,20,21,25,29,30,33,43,46,50,64,104,105,108. Repeated actual species may be correct PC behavior; compare IDs/counts/bounds, not names alone. Current server `_server_data_dir` resolves Essentials, not Fawkes, for available maps; exporter and server provenance can diverge.
4. **Environment animation/effects — confirmed lossy conversion.** `export_world_env.py:596–742` reduces EFT sequences to 22 archetypes and maps unknown sequences to smoke. Wildlife export drops original model/orientation/frame data and samples at most 48 placements. The static prop builder does not import original animated groups. This proves fidelity gaps, not universal poor frame pacing. Inventory all runtime consumers and source formats before adding players; validate original animation cadence, transparency, pooling/culling and mobile budgets.
5. **Terrain/pathways — probable symptom mechanism, confirmed provenance/fallback defects.** Normal `TerrainBuilder.cs:248–301` paints one-hot WLD indices and maps unresolved slots to layer zero; the separate smooth-mask menu reads Fawkes files (`:573–574`) and cannot satisfy this request. `ShaiyaGrassRenderer.cs:246–284` replaces missing foliage with named/hash-selected grass. Actual affected TerrainData/masks/road samples were not inspected in Unity: do not assert every all-grass map has the same cause or repaint unmeasured maps.
6. **Flying birds — confirmed synthetic replacement, exact square source not found.** Runtime uses a four-vertex mesh, no eagle/seabird texture or PC vertex animation, arbitrary height offsets and circular motion. GX original eagle/seabird DDS alpha exists (256×256, alpha range 0–255). Missing source alpha is therefore not a universal explanation. Identify the exact square object's renderer/material/texture/animation asset; preserve original VANI geometry and animation rather than adding another billboard/wing placeholder.
7. **DE teleport — confirmed wrong floor identity.** TP list `export_maps.py:75–76` and names `:142–143` call 65/66 DE 2F. Their WLD layout is `B5_Dun_Caelumchakra_1F_final.dg`; map67 is `B5_Dun_Caelumchakra_2F_final.dg`, and Essentials names it the Exiel room. Local Maps67 is incorrectly named Raigo Castle and omitted from the TP list; Maps65/66 spawn `(313,29,341)` on floor one. Essentials/GX agree on floor-one-to-67 destinations: Light `(18.9799995,27,81.0999985)`, Fury `(605.1599731,27,82.0999985)`. These prove second-floor entry positions, not an exact boss-center destination. Further internal portals lead Light to `(106.5800018,23,80.6500015)` and Fury to `(512.5100098,22,81.4100037)`; inspect geometry/progression to choose the intended direct boss-room arrival. Map67 SVMAP contains twelve Sacra Royal Guard 2468 entries, no Dios entries: verify scripted boss spawning before claiming a populated boss encounter or adding a permanent spawn.
8. **Boss models/textures — confirmed wrong models, exact replacement chain pending.** The seven aliases in §2 resolve Kimuraku/Seraphim/Dios to unrelated named mobs. Exact requested prefabs are absent. Reuse `MonsterArtBuilder.BuildForMobIds` (`:146`) after tracing approved SData→MON→every mesh/material part, animation slot and associated effect. Essentials MON is MO4 and GX is MO2; `ShaiyaMonsterTableReader.cs:188–194` already supports both. Correct individual boss filenames/effect dependencies have not been cross-proven against Prime; do not infer them from display names or alias targets.

### Evidence

All mobile paths are relative to `shaiya-mobile/`.

- `tools/data-extractor/export_maps.py:543–554,742–808` — source priority and heuristic aliases; `tools/data-extractor/export_world_env.py:29–34` and `Assets/Editor/World/DungeonMapBuilder.cs:32–38` select prohibited sources. These are source-code provenance findings; no Fawkes payloads were used as reference evidence.
- `../Shaiya Essentials/Tools and Guides/Map ID list.txt:66–68` — 65/66 first floor, 67 second floor/Exiel room. `Note on Caelum Sacra (Maps 65,66).txt:1–9` explains episode-dependent portal scripting; it is not a recommended new workaround.
- **Essentials archive:** read-only selected SAF payload reads using the standard index structure; 40,121 entries. Index SHA-256 `dcbc690af2d5e6ffe85de816d3a64811814f8cea0428f566679d8898e3fef2ad`. WLD11 SHA-256 `c865df125a9aa9dc2bc1ef941961259eed796302e3d606e987e54508fd5d74be`; WLD67 `2f10c49207eb35e80d73ce6ec85a7a7bf2b1523b6a0e6af019b2d39e764a1a5c`. Parsed with existing `export_world_env.parse_wld` through temporary files; no application assets written.
- **Core discovery after user steering:** original Core directory contains only empty Database, but `tools/asset-extractor/staging/manifest.json` records Core source paths, 31,142 entries and archive revision `dece85741b2c8143859a243975885779ce764895c74ef6da34433a863647108a`. Staged WLD11/58/65/66/67 are byte-identical to sampled Essentials counterparts. This independently checks current staged data; the manifest contains sizes/offsets, not per-file hashes, and the original Core archive is unavailable for cryptographic provenance verification.
- **Essentials/GX server data:** parsed all numeric SVMAPs with `export_maps.parse_svmap_full`, without invoking export. Shared map11 SHA-256 `b38050e06633ce84286fe12c2d0f9af5d0b562fa2776e2726c39ade03837fb1e`, map58 `157cbb2554c9a255ad50eba889141b48dbe75a88014a3c1511aed574d789938e`, map67 `6883b02bcf667e8a5f977b2894eae62a4dd7f666ee8f94ce924815d10092577d`. Maps65/66 differ in episode-specific portal gate fields; do not assume gate value 1001 is a normal faction.
- **GX bird alpha:** eagle.dds SHA-256 `c05c69904d02a7cfa6d0078bf595533273063859735a939be11deba3bbc6bef3`; seabird.dds `79d76f17f93e32824243de82c593bca479b699e655f64f57fadda3f0785e677e`. Existing DDS decoder confirms alpha range 0–255.
- **Prime tooling check requested by user:** `tools/asset-extractor/ShaiyaArchiveReader.cs:67–76` requires SAH; Python `tools/extract_item_icons.py:17` and `tools/data-extractor/enrich_skills_from_pc.py:258` also use standard layout. `prime_38_skins.json` maps cosmetics, not world/boss references. No wv2 reader found in tools. A read-only standard-layout probe failed before valid world entries; no guessed format change was applied. Prime verification remains incomplete.

### Cause Chain

Unbuilt/unverified source identities → heuristic creature substitution and lossy environment export → wrong creatures/synthetic effects in runtime. Incorrect floor metadata → valid server teleport to configured floor-one spawn. Correct dungeon light/ambient fields reach manifest → runtime replaces them with fixed darker palette → likely visibility loss requiring visual measurement.

### Confidence

High for incorrect boss aliases, wrong DE identity, ignored light/ambient data and synthetic wildlife implementation. Medium for their contribution to reported visuals. Low/unconfirmed for exact square renderer, chamber misplacement, individual all-grass assets, scripted boss encounter behavior and mobile performance. Prime cross-reference is not complete.

### Specification Check

Specification clarification required: current spec FR-03/SC-03 and §1 explicitly request Fawkes coverage, conflicting with the latest user requirement. The latest explicit instruction controls this run; do not use Fawkes or silently rewrite the spec. FR-04/FR-06/AC-14 cover correct destination/entity behavior. Broader aesthetic enhancements without a proven defect need measurable acceptance criteria through `/webkit-specify`; proven defects belong to `/webkit-fix`.

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `tools/data-extractor/export_maps.py` | 75–76,142–143,543–554,607–612,742–808 | TP identity, input selection, arrival choice, art substitutions |
| `tools/data-extractor/export_world_env.py` | 29–34,596–742,1088–1117 | Input selection and lossy environment conversion |
| `tools/DevServer/world.py` | 252–261,590–605,959–974 | Actual source resolution and per-region spawning |
| `Assets/Scripts/Entities/EntityMeshLoader.cs` | 57–68 | Alias to Addressables key |
| `Assets/Scripts/Data/GameDatabase.cs` | 1320,1481 | Consumes aliases |
| `Assets/Editor/AssetPipeline/MonsterArtBuilder.cs` | 146,215–219 | Existing targeted art generation |
| `Assets/Editor/AssetPipeline/ShaiyaMonsterTableReader.cs` | 188–209 | Existing MO2/MO4 model/animation reader |
| `Assets/Scripts/Combat/MapEnvManifest.cs` | 24–29 | Light/ambient fields |
| `Assets/Scripts/Combat/ShaiyaDayNightCycle.cs` | 189–193,281–325,544–566,994 | Lanterns and dungeon light override |
| `Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs` | 811–897,1200–1216 | Synthetic wildlife geometry/motion |
| `Assets/Editor/World/TerrainBuilder.cs` | 227,248–301,500–574 | One-hot painting vs separate field-mask pipeline |
| `Assets/Scripts/Combat/ShaiyaGrassRenderer.cs` | 246–284 | Missing foliage substitutions |
| `Assets/Editor/World/WorldPropBuilder.cs` | 51–65,857 | Static-only prop build path |
| `Assets/Editor/World/DungeonMapBuilder.cs` | 32–38 | Input provenance |
| `tools/asset-extractor/ShaiyaArchiveReader.cs` | 67–76 | Prime archive compatibility prerequisite |

### Affected Data

- **Tables / models:** bundled mob_defs, MobArtAliases, Maps, Portals; generated creature/environment/terrain assets and catalog.
- **Already-affected records:** 2,841 non-identity aliases, including seven confirmed wrong boss mappings; DE Maps65/66 TP classification/name/spawn and Maps67 name/TP omission. Non-identity count is not a count of proven wrong visual identities.
- **Read-only query to find them:** open with `sqlite3.connect('file:Assets/StreamingAssets/gamedefs.db?mode=ro', uri=True)`:

```sql
SELECT m.mob_id,m.mob_name,a.CanonicalMobId,n.mob_name
FROM mob_defs m JOIN MobArtAliases a ON a.MobId=m.mob_id
LEFT JOIN mob_defs n ON n.mob_id=a.CanonicalMobId
WHERE m.mob_id IN (835,1259,2469,2470,2471,2472,2473);
SELECT COUNT(*),SUM(MobId<>CanonicalMobId),COUNT(DISTINCT CanonicalMobId)
FROM MobArtAliases;
SELECT MapId,Name,AllowedFaction,SpawnLightX,SpawnLightY,SpawnLightZ,
       SpawnFuryX,SpawnFuryY,SpawnFuryZ,TpCategory,TpOrder
FROM Maps WHERE MapId IN (65,66,67);
SELECT * FROM Portals WHERE SourceMapId IN (65,66,67);
```

### Affected Endpoints and Views

- Boss TP list, MapTeleport/PortalTeleport responses, destination World renderers and creature Addressables presentation.

### Dependencies

- Preserve faction/level/Gold/alive restrictions, portal cooldown, multiplayer map switching, movement sequences and floor resolution.
- Regenerate DB and matching generated art/Addressables/player content together; alias edits alone cannot supply absent prefabs.
- Retain v7.1 motion-health validation. Healthy controller motions and correct creature identity are independent requirements.

---

## 5. Recommended Solution

### Approach

Resolve Prime access/format first; compare each affected identity against Essentials, staged Core and GX. Record genuine disagreements and use the user-selected Essentials baseline rather than silently merging variants. Restore exact source models/materials/animations/map identity through existing readers/builders; regenerate and visually/profile-test actual content. Do not replace current guesses with different guesses.

### Changes

| File | Change |
| --- | --- |
| `tools/asset-extractor/ShaiyaArchiveReader.cs` / reference inputs | Obtain validated Prime extraction; add support only after its actual layout is proven |
| `tools/data-extractor/export_maps.py` | Replace level/name-token aliases with proven model-equivalence mapping, exact missing-art builds and approved provenance; correct DE identity/faction arrivals |
| `Assets/Editor/AssetPipeline/MonsterArtBuilder.cs` | Reuse BuildForMobIds for missing exact boss/map creatures, all material/mesh parts, animation states and verified effects |
| `tools/data-extractor/export_world_env.py` | Preserve source sequence/asset/transform/frame data and report unsupported definitions rather than smoke replacements |
| `Assets/Scripts/Combat/ShaiyaDayNightCycle.cs` | Honor verified PC lighting with correct color-space behavior; chamber-verified flame/glow/flicker with bounded lights; retain magical lantern distinctions |
| `Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs`, `Assets/Editor/World/WorldPropBuilder.cs` | Original animated environment geometry/alpha/frame playback after consumer audit; shared assets, pooling and distance culling |
| `Assets/Editor/World/TerrainBuilder.cs`, `Assets/Scripts/Combat/ShaiyaGrassRenderer.cs` | Integrate approved smooth masks in normal builds and build exact foliage; remove guessed substitutions from fidelity path |
| `Assets/Editor/World/DungeonMapBuilder.cs`, catalog | Build verified map67 geometry from approved sources |
| `tools/DevServer/world.py` | Align source selection with export provenance and preserve per-map/scripted encounter semantics |

### Why This Approach

Existing SData/MON readers, targeted monster building, WLD transforms and map manifests already provide the relevant extension points. Fixing identity contracts addresses proven defects without changing gameplay to hide missing content. Performance claims require device measurements.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Global brightness/particle increases | Changes unrelated maps and cannot restore original data |
| Different name/size creature aliases | Repeats the confirmed defect |
| Rename DE only, or guess floor 81/82 | Contradicts verified map/layout/portal identity |
| Invent a boss-center coordinate/permanent spawn | Not supported by source encounter/geometry evidence |
| Fawkes generated assets, smoke or wing placeholders | Violates explicit source and asset requirements |
| Hide missing creatures/effects as final behavior | Changes gameplay/content and conceals the defect |

### Data Correction

After reference validation, export to a temporary reviewable DB, diff identities/spawns/portals against the bundle, generate exact missing assets and rebuild matching content/catalog. Retain the prior matching DB/content set. Do not run current exporters unchanged against the bundle: they recreate prohibited provenance and heuristic mappings. No corrections executed here.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | High | Separate issue fixes; test real model/material identity, animation states/pooling, faction arrival/collision and map switching |
| Data / migration | High | Review conflicting per-map configs and temporary DB diffs; preserve authoritative IDs/scripts |
| Deployment | High | Ship DB/generated art/catalog/content together; profile mobile targets |
| Rollback | Medium | Restore matching prior DB/content/code set without erasing pre-existing local changes |

---

## 7. Fix Plan

- [x] Obtain/decode validated Prime assets; compare all eight issues individually against Essentials/staged Core/GX and document disagreements — reference inputs / `ShaiyaArchiveReader.cs`. **Resolved in v8.1: wv2 folder file counts are XOR 0x6D; full 66,493-entry index and real extraction validated.**
- [ ] Audit per-map mob IDs/counts/bounds and source identity joins; replace heuristic aliases and generate missing exact art — `export_maps.py`, `MonsterArtBuilder.cs`.
- [ ] Build correct Kimu/Sera/Dios model/material/animation/effect dependencies and verify fresh Addressables resolution — generated Monsters and registration.
- [ ] Correct DE map/floor metadata and Boss TP selection; validate actual boss-room faction arrivals on map67 geometry and scripted encounter behavior — `export_maps.py`, map DB/catalog, DevServer.
- [ ] Restore data-driven dungeon lighting and validate color-space/readability — `ShaiyaDayNightCycle.cs`.
- [ ] Reproduce one offending lantern and measure chamber placement; implement verified flame animation/glow/flicker within mobile budgets — existing lantern/effect code/export.
- [ ] Identify square-object renderer; import original alpha/mesh/animation; extend original animated environment coverage — existing world builders/converters/effect runtime.
- [x] Inspect actual all-grass TerrainData and road masks; integrate approved PC splats/textures/foliage into normal builds — `TerrainBuilder.cs`, `ShaiyaGrassRenderer.cs`.
- [ ] Add/run focused regressions, regenerate related content once, compare PC/mobile captures and profile CPU/GPU/frame times/memory over repeated map transitions — existing tests and build/content pipeline.
- [ ] Carry forward v7.1 remaining live checks: mobs1603/1604/552 idle/walk/chase/return/attack/death, healthy Wolf/Ape pooling controls, then distributed content rebuild.

**Effort:** Large — reference compatibility, animated formats, generated art/data repair, per-map visual validation and mobile profiling; estimate depends on Prime format and animation coverage.

### Verification Checklist

- [x] Fetched/analyzed ticket branch; preserved pre-existing dirty application files.
- [x] Read-only SQLite proves incorrect boss identities and DE metadata.
- [x] Parsed 98 Essentials/75 GX maps and identified 19 shared region differences.
- [x] Checked Essentials/GX and staged Core dungeon layouts/light/ambient; verified floor67 identity/faction portal coordinates.
- [x] Checked GX bird alpha and traced synthetic runtime replacement.
- [x] Inspected tools/staging as requested; no compatible Prime reader found.
- [x] Complete Prime parity checks for the investigated identities/layouts, birds, lighting and effect sources; no Fawkes reference or replacement asset.
- [ ] Focused WorldMapDataTests, DungeonMapBuilderTests, TeleportWorldLoadingTests, MonsterArtTests, MonsterControllerRepairTests, WldReaderTests and affected DevServer tests; inspect heavy fixture setup first. None run in this investigation.
- [ ] Verify exact repaired creature/environment identity, motions, alpha and VFX dependencies in fresh player content.
- [ ] Live World: intended DE boss-room arrival, valid floor/faction/progression, encounter present, no portal loop.
- [ ] Live World: readable dungeon paths, chamber-centered smooth fire/flicker, correct animated bird silhouettes, original environmental motion and road visibility.
- [ ] Mobile profiling: frame-time distribution, draw calls, lights/particles/overdraw, memory across map switching; compare pre-change captures.
- [ ] Finish prior v7.1 live World/content follow-up; its historical tests are not current-run verification.

---

## 8. Other Findings

None outside the reported world-fidelity scope. Missing Dios entries in map67 SVMAP require checking scripted encounter spawning; they do not justify inventing permanent spawns. Prior world fixes were not comprehensively re-reviewed.

---

## 9. Resolution

**PARTIALLY COMPLETED — 2026-12-12, `/webkit-fix T00022 --investigation`, branch `T00022`.** No commit, push or release. Existing dirty work and authored Auction House outdoor geometry were preserved. Checked §7 steps are complete; other steps have the partial implementation and remaining conditions below.

### Reference decisions and applied corrections

| Issue / §7 step | Correction and source evidence | Remaining validation |
| --- | --- | --- |
| Prime / 1 | `ShaiyaArchiveReader.cs` supports the actual `wv2` index. All 66,493 file entries and SAF ranges validated; a real map67 extraction passed. Essentials was isolated in `staging/OriginalPC`; Core character/NPC staging retained. | Full per-map visual parity is a live check. |
| Creature distribution / 2 | `export_maps.py` preserves the selected Essentials server map regions; Compared 98 Essentials,47 staged Core,71 extracted Prime and75 GX spawn files. Shared-region differences:17/47 Core,27/64 Prime and19/75 GX; no union was invented. Art aliases now join the selected Essentials SData to identical MON indices only. Reviewed candidate DB has 98 maps, 348 portals, 579 gatekeeper destinations and 3,684 aliases to 648 exact model records. All alias joins validated; unrelated name/level/size substitutions removed. | IDs3777 (map109,134 spawns),5132 (map68,1 spawn) and29876 (map72,1 spawn) lack exported mob stats; no guessed stats/species were created. Encounter/scripted distribution and all-map live spawns remain open. |
| Boss art / 3 | Kimuraku 835 uses model56 HellTooth3, Seraphim1259 model350 erial, Dios2469/2471 model505 Cassiel1 and 2470/2472/2473 model506 Cassiel2. Core, Essentials, Prime and GX agree on these record identities, part filenames, scales and nine animation slots. Of55 requested binary dependencies,51 are identical across all four references; four Cassiel1 mesh parts differ in Core/GX while Essentials/Prime agree. The build uses the latter actual geometry. Essentials is the creature build baseline; e.g. Sacra Throne scale4.3582716 replaces Core4.7546854. Localized invalid Unity filenames use the original numeric model index. Textures and changed animation sources invalidate caches. Prefabs and Addressables registrations rebuilt. | Fresh distributed Addressables/player content, boss-specific live effects and combat/pooling validation remain open. |
| DE / 4 | Map65/66 are first floors; Boss TP now selects map67, layout `B5_Dun_Caelumchakra_2F_final.dg`. Source faction arrivals: Light(18.98,27,81.10), Fury(605.16,27,82.10). Both have walkable collision on rebuilt geometry. All four references agree on layout/light values despite GX WLD byte differences. 63 original interiors built and registered. | Essentials `Obelisk.ini:647` schedules mob2469 at(315.66,2.2,81) every54,000s; Lua118 spawns2470 on death. DevServer does not implement this encounter chain. No permanent boss or guessed boss-center destination added. Live progression/portal-loop checks remain open. |
| Dungeon lighting / 5 | `ShaiyaDayNightCycle.cs` uses manifest directional, ambient and fog RGB. Maps11/58/65/66/67 agree across four references: light255white, ambient128gray. Noon/midnight regressions preserve these values instead of the fixed dark brown palette. | Matched PC/mobile captures, color-space and readability acceptance remain open. |
| Lanterns / 6 | Original EFT sequences, mesh frames and WLD transforms replace approximate flame archetypes where native content was built; dynamic bounded lights use smooth decorrelated ±7% flicker. Fresh lamp manifests replace stale curated records; duplicate procedural flame/glow is suppressed for native content. Dungeon EFT files for11/58/67 are byte-identical across all four references. | An offending lantern chamber has not been measured/captured live; chamber alignment, visual realism and device light/overdraw budgets remain open. |
| Birds / environment / 7 | Original eagle/seabird VANI geometry matches all four references:21 vertices,22 triangles;64×66ms and43×100ms respectively. GX executable `scene.vaniAsset.frameAt` confirms millisecond cadence and33ms default. Decoder retains original flight/flap frames, UVs and placements; runtime uses interpolated pooled mesh playback and transparent Essentials DDS textures. GX bird textures differ; Essentials/Core/Prime textures agree. The current strict native build produced125 retained animation/effect map components and reported16 unsupported components; empty outputs were skipped. Map1 EFT differs between Core/GX and Essentials/Prime; Essentials has12 sunbeams. The VANI reader now derives only32 non-finite flag normals from valid original triangle surfaces and passes7/7 parser tests. EFT conversion retains raw indices and rejects unresolved original model/texture references instead of silently choosing slot zero. Stale source-invalid prefabs were removed, Map69 original VANI animation now builds, and57 orphan catalogs/materials/textures from failed components were pruned by the builder. | Map75 static-tail 3DE is unsupported by the current reader; MAni mesh animation placements remain unsupported. No guessed mapping, motion or FPS was added. All-map environment and bird visuals remain open. |
| Roads / foliage / 8 | `TerrainBuilder.cs` reads Essentials field masks through the existing DXT1/3/5 decoder; normal terrain builds apply masks. Repaint initially completed26/26 existing outdoor maps. A later source audit found the A6 road layer bound to an old brightened copy; its serialized binding was restored to the original Essentials PNG and the repaint path now preserves source texture bindings. Independent pixel comparisons show0 differing channels for A1_Road_00 (512²) and A6_Road (256²); both layer GUIDs resolve to their source PNGs. The all-grass regression regains original mask coverage. Export retained326,288 source foliage placements across27 maps;210 original foliage models were built; after reference cleanup, 129 runtime Resources prefabs remain for the 129 source stems loaded from current map manifests (the custom Auction House floor stem is handled separately). `ShaiyaGrassRenderer` no longer guesses a different grass model. | Matched field captures and device profiling remain open; maps98/99/110 have server files but no Essentials client WLD, so no invented client assets were supplied. |

The original Core folder still lacks client/server map assets. Its extracted staging has provenance in `staging/manifest.json`; Essentials archive SHA256 `dcbc690af2d5e6ffe85de816d3a64811814f8cea0428f566679d8898e3fef2ad` is the isolated baseline. Prime's `wv2` decoder and full-index checks resolved the prerequisite; differences were recorded, not silently merged. Source comparison scratch artifacts: `/private/tmp/T00022-reference-hashes.json`, `T00022-parsed-world-references.json`, `T00022-creature-identities.json`, `T00022-boss-asset-hashes.json`, `T00022-spawn-reference-comparison.json`, `T00022-terrain-reference-hashes.json`. All648 selected model records have every declared mesh, texture and non-LOAD animation file present in Essentials. MAni format documentation still leaves transform fields unidentified ([Parsec Mani](https://github.com/matigramirez/Parsec/blob/main/src/Parsec/Shaiya/Mani/Mani.cs)); its complete motion semantics were not guessed. VANI layout was independently implemented; corroborating public format documentation: https://github.com/matigramirez/Parsec/blob/main/src/Parsec/Shaiya/Vani/Vani.cs . No Fawkes payload was used in this fix pass; historical spec/source requirements naming it are superseded by the user's current instruction and were not rewritten here.

### Tests and generated content

- Archive reader:10/10 focused .NET tests passed, including Prime `wv2` count and bounds checks. VANI reader:7/7 passed after source-normal repair (`/private/tmp/T00022-vani-final.trx`). Focused Python map/art tests:10 passed; full DevServer suite82/84 passed with two pre-existing failures in gatekeeper gold and enchant-rate expectations. Unity CLI suite most recently29/33 passed before the final EFT guard and road-test correction; its four failures were a pre-existing missing `bgm_arena.ogg` for maps39/40, the then-missing strict EFT rejection guard, and two road test PNG-decoder errors. The EFT guard and road test were corrected in source, but those Unity tests have **not** run again; do not count them as green. The BGM asset was already absent in the prior DB/content and was not substituted.
- Generated local content:3,684/3,684 creature prefabs using648 exact Essentials models;63 original dungeon interiors;26 outdoor splatmap repaints;129 currently referenced runtime grass prefabs, from 210 built source models. Road pixels and actual layer GUIDs verified independently. The strict native animation/effect rebuild completed with125 retained components and16 unsupported components. The builder pruned57 orphan generated assets from failed components; a repeated dependency audit found zero orphan catalogs/materials/textures. No replacement was invented for unsupported source entries.
- Generated-asset cleanup: a GUID reachability audit from all retained native prefabs and a stem audit of every current `Map*_Grass.bin` found 51 empty native prefabs, 81 unused grass Resources prefabs, 84 orphan native catalogs, 30 orphan effect materials and 19 orphan effect textures. Removed those 265 assets and their 265 `.meta` files (530 files total); rollback archive: `/private/tmp/T00022-cleanup-backup.tar.gz`. A repeated audit found zero in those unused categories. The remaining 1,598 untracked files include source-referenced native materials/textures and grass prefabs plus other pre-existing user work; they were retained. The builders now skip empty native outputs and copy only grass stems present in runtime manifests.
- Duplicate and Git hygiene audit: among the then-1,598 untracked files, no two untracked non-metadata assets were byte-identical and no Unity GUID was duplicated. Cross-checking existing project assets found 105 WorldPC PNGs byte-identical to existing effect textures; 103 had equivalent importer settings (excluding non-overridden platform entries). Repointed 126 WorldPC material references and removed those 103 PNGs plus their `.meta` files (206 files); two variants with different wrap modes remain. A new importer check reuses an existing texture only after exact PNG-byte and compatible-importer checks. The generated WorldPC intermediate files now follow the existing ignored native-catalog rule in `.gitignore`; 114 new runtime grass prefabs remain visible to Git because the folder already contains tracked shipping prefabs. Other untracked Auction House assets, licensed Aurora dependency, source and tests were preserved. `git status` now shows 278 untracked files. Rollback archive: `/private/tmp/T00022-duplicate-backup.tar.gz`.
- Corrected oversized monsters. The prior interpretation of MON 1.7949646 as a multiplier was wrong. It matches the top of the Terrtier Tiarusas and Direyasas meshes. Across 3,630 of 3,711 mob prefabs the value matched the mesh top within 0.001. The shared monster and NPC importer and loader now preserve original 3DC dimensions at unit scale. Unity Play Mode measurements matched on fresh and pooled instances of 1603, 1604, 11, 835 and 2469. Updated 25 already spawned mobs in the active session. Device verification remains open. In DevServer `_step_mob`, a leashed mob was marked RETURNING then immediately reacquired a nearby player on the next tick; lost targets could retain COMBAT/ENGAGING state. Return movement now takes priority until the saved spawn position is reached, including when the target becomes hidden. All7 focused CreatureBehaviour tests pass, including EntityMove delivery during return. The broader86-test `test_world` run has three unrelated failures: pre-existing gatekeeper gold and enchant-rate expectations, plus an existing random attack-damage threshold test (0/109 observed against minimum115); combat code was not changed. A live mounted-player comparison and distributed client check remain pending.
- Unity GUI Editor is open on `Assets/Scenes/Login.unity` and owns `Temp/UnityLockfile`. An initial `Unity_RunCommand` refresh timed out, but a later Editor refresh and compilation succeeded. Direct EditMode assertions passed for original EFT index rejection, and A1/A6 road pixels and layer bindings. The strict native rebuild completed in the Editor log with125 built and16 unsupported; its relay response timed out after180s, but the final log summary and dependency audit confirm completion. The full Unity Test Runner suite, visual/device acceptance and distributed build remain open. The editor was not closed or interrupted.

### Remaining work and release state

§7 steps2–7 and9–10 retain the limitations above; step8's source import/road regression is complete, with visual/device acceptance included in step9. MAni, map75 static-tail and unresolved EFT components, the missing three client WLDs, unknown exported spawn stats and the DE scripted encounter prevent an all-map completion claim. Existing runtime legacy behavior on unsupported content is not certified as a final solution.

No live network World session, PC/mobile capture comparison, Android/iOS device profiling or distributed Addressables/APK/AAB build occurred. Carry forward v7.1's live checks for1603/1604/552 and healthy Wolf/Ape motion/pooling controls. Local generated art and DB must ship as one matching set; original backup DB is `/private/tmp/T00022-world-before-v8.db`. Version stays0.12.0 / Android13 (base0.11.1 /12; unreleased MINOR branch, no second bump or shipped-defect CHANGELOG line).

Next: finish unsupported source content/encounter integration and run the full Unity Test Runner suite within the approved investigation plan, run the remaining §7 verification checklist, then `/webkit-code-review T00022`. Re-run `/webkit-investigate` only for blockers needing additional source/format investigation; this partial fix pass is not a fresh review.

<!-- Run history -->

- v1 — 2026-12-10 — identified 3 secondary world VFX/lamp blowout & cross-map leak defects — ⚠ PROBABLE ROOT CAUSE
- v1.1 — 2026-12-10 — fix pass by /webkit-fix: applied sky/lamp/portal fixes (12/12 EditMode tests passed); user confirmed orb persisted on Map 43 `B3_Dolmen_05ss` — ⚠ PROBABLE ROOT CAUSE (after fix pass v1.1)
- v2 — 2026-12-10 — confirmed primary root cause: 136 `.SMOD` meshes (`B3_Dolmen_05ss.asset` + 16 Map 1 meshes) contain `NaN`/zero/`1e+34` vertex normals poisoning URP Metal HDR Bloom — ✅ ROOT CAUSE CONFIRMED
- v2.1 — 2026-12-10 — fix pass by /webkit-fix (commit `9f866f8`): sanitized all 136 corrupt `.SMOD` meshes (0/1,558 corrupt left), added `WorldPropBuilder.SanitizeMeshNormals` + `SmodAndWldPlacementTests` — ✅ ROOT CAUSE CONFIRMED (after fix pass v2.1)
- v3 — 2026-12-10 — full map-by-map PC vs mobile environmental effects audit across all 129 `gamedefs.db` maps + built Map 25 — ✅ ROOT CAUSE CONFIRMED
- v3.1 — 2026-12-10 — fix pass by /webkit-fix: Phases 1–5, Phase 7, and `VAni1` wildlife applied across built outdoor maps and 130 manifests (25/27 EditMode tests passed); Phase 6 `.VANI`/`.MANI` mesh players & Phase 8 unbuilt maps deferred — ✅ ROOT CAUSE CONFIRMED (after fix pass v3.1)
- v4 — 2026-12-10 — confirmed Auction House (Map 42) elevated `PosY` (`~145 m`) stranding & un-gated `DUN` stars/moon — ✅ ROOT CAUSE CONFIRMED
- v4.1 — 2026-12-10 — fix pass by /webkit-fix: applied Map 42 interior floor rescue & DUN starfield/moon guard (EditMode tests written, not run — Temp/UnityLockfile held by open Unity Editor) — ✅ ROOT CAUSE CONFIRMED (after fix pass v4.1)
- v5 — 2026-12-11 — confirmed faction-blind single-spawn extractor, incomplete Town Portal (Skill 192 / Detail 125) + Map 0 client sentinel, and missing/mislabeled TP List maps — ✅ ROOT CAUSE CONFIRMED
- v5.1 — 2026-12-11 — fix pass by /webkit-fix: applied faction-aware teleport spawns, GX/Essentials `.svmap` fallback, cross-map Town Portal, `Map 0` `RespawnResponse` fix, and curated AoL/UoF TP List (27/27 DevServer tests passed; Unity EditMode tests written, not run — Unity Editor open) — ✅ ROOT CAUSE CONFIRMED (after fix pass v5.1)
- v6 — 2026-12-11 — confirmed invisible Safe-Zone aurora barrier (`PcCombatEffect.shader` missing `_MainTex_ST`, low additive alpha, `MapRuntimeLoader` `sky` race), `URP/Particles/Unlit` particle issues, and 11 unbuilt `.dg` Dungeon/Boss maps — ✅ ROOT CAUSE CONFIRMED
- v6.1 — 2026-12-11 — previous fix pass applied shader UV scroll, daylight aurora barriers, map sky fallback, .dg parser/build menu and 155 Env/150 EffectsV2 exports; DungeonMapBuilderTests written, not run; dungeon prefab baking remained manual — ✅ ROOT CAUSE CONFIRMED (after fix pass v6.1)

- v7 — 2026-12-12 — confirmed null motions in Hydra/humf1, count-only repair bypass, and 82 affected mob definition mappings — ✅ ROOT CAUSE CONFIRMED
- v7.1 — 2026-12-12 — fix pass: controller validation/cache repair, two generated controllers restored, historical 11/11 focused tests and Editor runtime smoke checks passed; live World visuals/content rebuild pending — local repairs applied, not re-reviewed

- v8 — 2026-12-12 — source investigation of eight world-fidelity complaints; bad boss aliases, DE floor identity and lighting overrides confirmed; Prime prerequisite pending — ✅ ROOT CAUSE CONFIRMED
- v8.1 — 2026-12-12 — fix pass: Prime wv2, Essentials identity/content imports, DE67, lighting, native EFT/VANI and road/foliage corrections; focused checks recorded in §9; unsupported content/encounter/live-device release checks remain — PARTIALLY COMPLETED, not re-reviewed
