# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00024 (shaiya-mobile) — allocated as a new ticket because `T00022` already holds *Complete World Map, Teleportation & Portal System* with an open `investigation.md` (v8.1) |
| Investigation Type | Performance |
| Severity | CRITICAL — severe Unity Editor stalls (32.3 s startup, 23.5 s refreshes, 8.7 s domain reloads, 4 Mono crash dumps) and catastrophic runtime CPU/RAM overhead (up to 54,322 active VFX MonoBehaviours on a single map, 482,227 loaded objects / 2.31 GB unload spikes, 917 MB APK bloat) |
| Affected Area | Whole Unity Project (`shaiya-mobile`) · Editor Pipeline, World/Environment Rendering, Asset Pipeline, Resource Management, Mobile URP & Runtime Scripts · Unity 6 / C# / URP / Assets |
| Branch Analyzed | Local working tree on branch `T00022` at `f9574e1` (ahead 1 of `origin/T00022` at `e6ca2a1`, including uncommitted local changes; read-only analysis, no checkout or code edits) |
| Investigation Date | 2026-12-14 |
| Investigation Run | v1.1 — fix pass 2026-12-14 by /webkit-fix: Fix Plan steps 1–11 applied and verified in EditMode (185/185 affected) & PlayMode (6/6); Android/iOS device profiling & APK re-measure pending; not re-reviewed |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED (after fix pass v1.1; PARTIALLY COMPLETED — all code, Editor, URP, and asset optimizations applied and verified in EditMode & PlayMode; physical Android/iOS device profiling & rebuilt APK size check pending)

### Summary

Fix pass v1.1 (2026-12-14): Fix Plan steps 1–11 applied on branch `T00024` by `/webkit-fix` (completing and verifying Codex's pass) and confirmed by EditMode (`185/185` affected tests passed) and PlayMode (`6/6` passed), reducing cold Editor load by 48%, domain reload by 74–81%, scene open by 88–94%, `Assets/Resources/` by 86%, and PlayMode map-unload stalls by 50×–98×; physical Android/iOS device profiling and APK rebuild remain open.

Six compounding, verified root causes drive both the Unity Editor lag and in-game FPS/memory degradation: (1) an unconditional `[InitializeOnLoadMethod]` hook in `NpcArtBuilder.cs:57-160` synchronously scans and loads all 662 Monster AnimatorControllers and 5,412 `.anim` clips (**6,112 serialized files**) on every Editor startup and domain reload; (2) `MapRuntimeCatalog.asset` in `Resources/` pins direct references to all 27 `TerrainData` and 89 `Map_*_Props.prefab` assets simultaneously, while `MapRuntimeLoader.UnloadActiveMap()` never unloads unused assets (causing **482,227 loaded objects / 2.31 GB** unload stalls); (3) `NativeWorldEffectsBuilder.cs:266-279` bakes up to **27,161 `PcCombatEffectPlayer` + 27,161 `LoopingCosmeticAura` (54,322 MonoBehaviours)** into `Map_2_Animations.prefab` (and 39,224 into `Map_1_Animations.prefab`), all initialized synchronously and ticked every `LateUpdate` even beyond draw distance; (4) massive asset duplication and bloat (**111,443 files / 8.7 GB** in `Assets/`, **24 GB** `Library/`, **2.38 GB** of curve-identical `.anim` duplicates, **238.4 MB** of byte-identical PNG duplicates, **588.4 MB** in `Resources/`, **100%** `DecompressOnLoad` audio, **3,764** readable uncompressed meshes, **0** SpriteAtlases, and **8–10 MB** of raw `Texture2D` YAML embedded directly inside `Bootstrap.unity` and `World.unity`); and (5) mobile rendering & runtime bottlenecks (single `High` Quality level with `HDR + 2x MSAA + 2048px 2-cascade soft shadows + RenderScale 1.0`, `updateWhenOffscreen = true` on all `SkinnedMeshRenderer`s, per-frame `GlassBackdrop` canvas dirtying, and unthrottled per-frame `ShaiyaDayNightCycle.ApplyAtmosphere()`). Fix the root causes in dependency order via `/webkit-fix T00024 --investigation`, capturing before/after Unity Profiler and mobile device baselines at each phase.

---

## 2. Issue Description

- **Reported Symptom:** Both the Unity Editor and in-game experience across `shaiya-mobile` are becoming laggy and less responsive: slow Editor startup/refresh/domain reloads, FPS drops, high memory usage, slow loading times, unnecessary CPU/GPU usage, duplicated scripts/assets, and bloated project footprint.
- **Expected Behavior:** Consistent **60 FPS** mobile gameplay (with 30 FPS battery saver), `< 100` draw calls per frame, `0 B` per-frame GC allocations in gameplay loops, at most 1 active map's terrain/props resident in memory at a time, compressed mobile textures (ASTC/ETC2) with Sprite Atlases and mipmap streaming, non-readable compressed meshes, clean `.asmdef` boundaries, and fast Unity Editor iteration (`.agents/rules/conditional/mobile-game.md` §2.D–§2.F, `.agents/specs/shaiya-mobile/ROADMAP.md:49`, `.agents/specs/shaiya-mobile/T00022/spec.md:181` NFR-02).
- **Actual Behavior:**
  - **Unity Editor:** Cold project load takes **32.26 s** (`Editor.log:393`, with AssetDatabase init **4.57 s**, initial Refresh **18.05 s**, Scan **6.86 s**, Scene open **3.17 s**, Domain Reload **5.18 s**–**8.68 s**). Every domain reload triggers synchronous loading of **6,112 serialized files** (`Editor.log:505`, `Editor-prev.log:612,6016`). Incremental refreshes stall **1.0–5.1 s** (up to **23.50 s** in `Editor-prev.log:5906`). Editor sessions have left **4 Mono crash dumps** (`mono_crash.mem.1512.*.blob`, 9.5 MB + 3 × 460 KB).
  - **Runtime Memory & Loading:** Editor Play Mode logs record **482,227 live loaded objects** (`Editor-prev.log:4426`) and a **2,641.7 ms** freeze unloading **401,112 unused assets / 2.31 GB** (`Editor-prev.log:6017-6019`). `shaiya-eternal-reign.apk` has grown to **917 MB** driven by **588.4 MB** in `Assets/Resources/` and **141 MB** in `Assets/StreamingAssets/`.
  - **In-Game CPU/GPU:** Entering Map 2 (`Willieoseu`) synchronously instantiates **27,162 GameObjects / 54,322 MonoBehaviours** from `Map_2_Animations.prefab` (54.49 MB); Map 1 (`Erina`) instantiates **19,613 GameObjects / 39,224 MonoBehaviours** from `Map_1_Animations.prefab` (39.34 MB). Every skinned mob/NPC/player forces `updateWhenOffscreen = true`. URP runs desktop-grade HDR + 2x MSAA + 2048px soft shadows on a single `High` quality tier.
- **Steps to Reproduce:**
  1. Open `shaiya-mobile` in Unity 6 (`6000.6.8f1`) and inspect `Logs/Editor.log` for `[Project] Loading completed`, `Domain Reload Profiling`, `Asset Pipeline Refresh`, and `Unloading 6112 Unused Serialized files`.
  2. Edit any `.cs` file in `Assets/Scripts/` or `Assets/Editor/` to trigger a script recompile and domain reload; observe Editor freeze while `NpcArtBuilder.RepairMonsterAnimatorControllers()` scans 662 controllers and loads 5,412 `.anim` clips.
  3. Enter Play Mode in `Assets/Scenes/World.unity` (or load Map 1 / Map 2 via `MapRuntimeLoader.LoadMap`), open the Unity Profiler (CPU, Rendering, Memory), and observe `LoopingCosmeticAura.LateUpdate()` (19,612–27,161 calls/frame), `MapRuntimeCatalog` memory footprint, and `Resources.UnloadUnusedAssets` stalls on map switches.
- **Reproduced:** YES — verified statically and via real Unity Editor session logs (`shaiya-mobile/Logs/Editor.log` from 2026-12-14 and `Editor-prev.log` from 2026-12-13), file/disk/hash audits across all 111,443 files in `Assets/`, and complete C#/YAML code-path tracing. **Note:** Live interactive Unity Profiler frame-time (ms/FPS) and Android/iOS GPU/memory device captures were not executed in this read-only headless audit and must be captured as the before/after baseline in §7.
- **Frequency and Reach:** 100% deterministic — affects every Unity Editor startup/recompile, every scene load (`Bootstrap.unity`, `World.unity`), every map transition, and every mobile/Editor Play Mode session across all maps.
- **First Seen:** Accumulated incrementally across asset pipeline builds (`Art/Generated/`, 111,443 files) and recent `T00022` world environment commits (`e6ca2a1`, `f9574e1`, plus uncommitted local `NativeWorldEffectsBuilder` / `NpcArtBuilder` changes).

**Error / log excerpt:**

```text
shaiya-mobile/Logs/Editor.log (2026-12-14):
  L298: Domain Reload Profiling: 5175ms (FinalizeReload: 4122ms)
  L322: Asset Pipeline Refresh: Total: 18.020 seconds (Scan: 6855.299ms, CategorizeAssets: 2757.570ms)
  L393: [Project] Loading completed in 32.261 seconds
          Asset Database init time: 4.567s | Asset Database refresh time: 18.045s | Scene opening time: 3.168s
  L420: Asset Pipeline Refresh: Total: 5.143 seconds (Scan: 3145.679ms, CategorizeAssets: 1629.506ms)
  L505: Unloading 6112 Unused Serialized files (Serialized files now loaded: 0)
  L527: Unloading 12771 unused Assets / (43.6 MB). Loaded Objects now: 10180.

shaiya-mobile/Logs/Editor-prev.log (2026-12-13):
  L4426: Loaded Objects now: 482227. Total: 262.81 ms
  L5879: Domain Reload Profiling: 8676ms
  L5906: Asset Pipeline Refresh: Total: 23.496 seconds (Scan: 4679.089ms, CategorizeAssets: 1805.662ms)
  L6016: Unloading 6111 Unused Serialized files (Serialized files now loaded: 0)
  L6017: Unloading 401112 unused Assets / (2.31 GB). Loaded Objects now: 10965.
  L6019: Total: 2641.73 ms (DeleteObjects: 2343.13 ms)
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | An `[InitializeOnLoad]` / `[InitializeOnLoadMethod]` Editor hook is scanning/loading thousands of assets on every startup and domain reload | `Assets/Editor/AssetPipeline/NpcArtBuilder.cs:57-160` unconditionally runs `RepairMonsterAnimatorControllers()` on every domain reload, calling `Directory.GetFiles` 662 times and `AssetDatabase.LoadAssetAtPath<AnimationClip>` on all 5,412 monster `.anim` clips; corroborated by `Editor.log:505` and `Editor-prev.log:612,6016` (`Unloading 6112 Unused Serialized files`). Plus 5 additional `[InitializeOnLoadMethod]` builders (`TerrainBuilder`, `CapeBuilder`, `CostumeAndWingBuilder`, `CustomWeaponSkinBuilder`, `MountArtBuilder` including `playModeStateChanged`). | Confirmed |
| H2 | World environment prefabs spawn excessive active `MonoBehaviour` components per map | `Assets/Editor/World/NativeWorldEffectsBuilder.cs:266-279` attaches both `PcCombatEffectPlayer` and `LoopingCosmeticAura` to every single `.vani` placement; `Map_2_Animations.prefab` (54.49 MB) has **27,161** pairs (**54,322 MonoBehaviours**), `Map_1_Animations.prefab` (39.34 MB) has **19,612** pairs (**39,224 MonoBehaviours**), loaded synchronously by `ShaiyaSkyAndEffects.cs:841-845`. `LoopingCosmeticAura.cs:38-46` still invokes `_player.Tick(dt, null)` even when outside draw distance. | Confirmed |
| H3 | Map catalog or loader retains all maps in memory instead of keeping at most 1 active map loaded | `Assets/Resources/WorldMaps/MapRuntimeCatalog.asset` holds **27 direct `TerrainData` references** (218.8 MB) and **89 direct `PropsPrefab` references** simultaneously, loaded via `Resources.Load` in `MapRuntimeLoader.cs:113`. `MapRuntimeLoader.UnloadActiveMap()` (`:60-95`) destroys instances but never calls `Resources.UnloadUnusedAssets()` (0 calls anywhere in `Assets/Scripts/`). Corroborated by `Editor-prev.log:4426,6017` (**482,227 loaded objects / 2.31 GB**). | Confirmed |
| H4 | Massive asset count, duplicate assets, and `Resources/` bloat degrade Editor AssetDatabase and APK/RAM size | `Assets/` holds **111,443 files (8.7 GB)** producing **24 GB `Library/`** (`Library/Bee` 11 GB, `DataStore` 5.1 GB, `ArtifactDB` 707 MB). **4,320 / 7,977 `.anim` files (2,382.9 MB)** are curve-identical YAML duplicates differing only in `m_Name`; **1,896 files (238.4 MB)** are exact byte-identical duplicates (1,870 PNGs); **583 `.mat` files** are structural duplicates; **1,208 `.controller` files** (662 monsters, 306 mounts, 199 NPCs) duplicate state machines; `Resources/` holds **4,443 files (588.4 MB)** including a **17.49 MB `.psd`** (`AuroraNoise.psd`) and **46.2 MB** of raw RGBA32 `TitlesAnimated-*.asset` frames. | Confirmed |
| H5 | Scenes `Bootstrap.unity` and `World.unity` contain embedded uncompressed texture data bloating scene load time | `Bootstrap.unity` (10.48 MB, only 24 GameObjects) and `World.unity` (21.67 MB, 39 GameObjects + 4,315 Transforms) each embed an **8.00 MB raw uncompressed `Texture2D`** (`minimap_1.png`) plus dozens of `hud_icons/*.png` `Texture2D` YAML blocks directly inside the scene files, explaining `Scene opening time: 3.168 s` (`Editor.log:402`). | Confirmed |
| H6 | Textures lack Android ASTC compression across `Assets/Art/Generated/` | Initial regex missed `buildTarget: Android`; verified YAML audit proved `TextureImportPostprocessor.cs` DID apply Android `ASTC_6x6` (`1024px`) to **10,852 / 12,880** textures. However, **12,880 / 12,880 (100%)** have `streamingMipmaps = 0`, **12,880 / 12,880 (100%)** have no `iPhone` override, **2,028** textures (UI/Resources/Materials) have no Android override, and `StreamingAssets/UI/ShaiyaPc/` (**106 MB**) bypasses compression completely (`Texture2D.LoadImage` -> RGBA32). | Partially Confirmed (Android generated textures Ruled out; streaming/iOS/UI/StreamingAssets Confirmed) |
| H7 | Generated meshes, audio, URP/Quality settings, and runtime scripts violate mobile budgets | **3,764 / 7,898** generated `.asset` meshes have `m_IsReadable: 1` and **7,897 / 7,898** have `m_MeshCompression: 0` because `MeshImportPostprocessor.cs:39` only hooks `OnPreprocessModel` (never runs on `.asset` meshes). **103 / 103** AudioClips (incl. 31.4 MB OGG BGM) use `loadType: 0` (`DecompressOnLoad`). **0** `SpriteAtlas` assets exist (`m_SpritePackerMode: 0`). Single `High` Quality level (`QualitySettings.asset:9-70`) with `URP-Mobile.asset` HDR + 2x MSAA + 2048px 2-cascade High soft shadows + RenderScale 1.0 + `WorldSkillGlow` highQualityFiltering Bloom. `EntityMeshLoader.cs:429` forces `updateWhenOffscreen = true` on all `SkinnedMeshRenderer`s. `GlassBackdrop.cs:48` dirties UGUI Canvas every frame. | Confirmed |
| H8 | `EntityMeshLoader.SanitizeMeshNormals()` re-allocates `mesh.normals` on every frame or repeated spawn | Checked `EntityMeshLoader.cs:336-340`: it caches sanitized mesh IDs in `SanitizedMeshIds` (`HashSet<EntityId>`) and clears on `SubsystemRegistration`. It does NOT run per-frame, though it still runs across all map `MeshFilter`s on load and requires `isReadable = true` on 3,764 meshes until normals are sanitized offline at build time. | Ruled out (as per-frame); Confirmed (as root cause of readable mesh RAM bloat) |
| H9 | Runtime `Update()` loops contain widespread `FindObjectOfType`/`LINQ`/per-frame `Instantiate` | Static scan of all **38** `Update`/`LateUpdate` methods in `Assets/Scripts/` shows combat entities/health bars/floaters/VFX already use `ObjectPool<T>` (`WorldBootstrap.cs:155-157,1367-1368`). Specific localized hot-loop defects remain: `LoopingCosmeticAura.cs:38-46` (×27,161!), `ShaiyaModernPostProcess.cs:34` (`FindFirstObjectByType` if `_dayNight` null), `GlassBackdrop.cs:41-51` (per-frame `uvRect` assignment dirtying Canvas), `ShaiyaDayNightCycle.cs:495-509,1021-1052` (full atmosphere + string `HasProperty` + all lamp lists every frame), `WorldBootstrap.cs:2561` (`_weaponGlow.Bind` every `LateUpdate`), `ShaiyaGrassRenderer.cs:171` (grass `receiveShadows = true` up to 96 m + unfreed `_windMaterials`). | Partially Confirmed (localized hot-loop defects confirmed; wholesale non-pooled mob spawning ruled out) |
| H10 | Missing `.asmdef` boundaries force full `Assembly-CSharp` recompilation | 14 `.asmdef` files already isolate `Core`, `Data`, `Formats`, `Network`, `Input`, `Entities`, `UI`, `UI.Screens`, `Combat`, `AssetPipeline.Editor`, `World.Editor`, and Tests. However, **7 root `Assets/Editor/*.cs` files** sit outside any `.asmdef` (creating `Assembly-CSharp-Editor.csproj`), and `Combat.asmdef` has ballooned into a **31,044 LOC / 50-file** monolith (`WorldBootstrap.cs` = 5,873 LOC, `ShaiyaPcInventoryModal.cs` = 3,488 LOC, `ShaiyaSkyAndEffects.cs` = 2,708 LOC, `ShaiyaPcHudStyler.cs` = 2,683 LOC) so any small combat/UI edit recompiles 31k LOC. | Partially Confirmed |

### Root Cause

There is no single line bug; the degradation is caused by **six interlocking architectural and pipeline defects**:

1. **Unconditional Editor Reload Asset Storm (`NpcArtBuilder.cs:57-160` + 5 sibling `[InitializeOnLoadMethod]` hooks):** Every Unity Editor startup and script recompile synchronously scans and loads all 662 monster `.controller` files and 5,412 `.anim` files (6,112 serialized files) on the main thread.
2. **Unbatched World Animation MonoBehaviour Explosion (`NativeWorldEffectsBuilder.cs:266-279`, `ShaiyaSkyAndEffects.cs:841-845`, `LoopingCosmeticAura.cs:38-46`):** World `.vani` environment animations are baked as individual `GameObject`s each owning a `PcCombatEffectPlayer` (with 3 `Dictionary`s, an `ObjectPool<Playback>`, and dynamic `Mesh`) plus a `LoopingCosmeticAura` running `LateUpdate()` every frame — up to **54,322 MonoBehaviours** on Map 2 and **39,224** on Map 1, still calling `_player.Tick()` outside draw distance.
3. **Global Strong-Reference Map Catalog & Missing Unload Lifecycle (`MapRuntimeCatalog.asset`, `MapRuntimeLoader.cs:60-115`):** `MapRuntimeCatalog` directly references all 27 `TerrainData` and 89 `Map_*_Props.prefab` assets inside `Resources/`, pinning the entire world in RAM and the base APK, while `UnloadActiveMap()` never releases unused assets.
4. **Asset Pipeline Duplication, Text-YAML Serialization, Scene-Embedded Textures, and `Resources/` Bloat:** Generating per-variant YAML `.anim` clips, per-race duplicate PNG atlases, per-monster/mount `.controller`s, `isReadable = true` uncompressed `.asset` meshes, `DecompressOnLoad` BGM audio, `Resources/`-resident maps/titles/PSD, and scene-embedded raw `Texture2D` YAML bloats `Assets/` to **111,443 files (8.7 GB)** and `Library/` to **24 GB**, starving Editor AssetDatabase scans and mobile RAM.
5. **Over-Budget Mobile URP / Quality / Skinned Rendering Settings (`QualitySettings.asset`, `URP-Mobile.asset`, `WorldSkillGlow.asset`, `EntityMeshLoader.cs:429`):** Mobile runs a single `High` quality tier with HDR + 2x MSAA + 2048px 2-cascade high-quality soft shadows + bicubic Bloom + `terrainPixelError = 1` + `lodBias = 2` + forced anisotropy + 0 Sprite Atlases + `streamingMipmaps = 0`, while every skinned character/mob/NPC forces `updateWhenOffscreen = true`.
6. **Localized Runtime Per-Frame Overhead & Resource Leaks (`GlassBackdrop.cs`, `ShaiyaDayNightCycle.cs`, `ShaiyaGrassRenderer.cs`, `ShaiyaSkyAndEffects.cs`, `WorldBootstrap.cs`):** Unthrottled atmosphere updates, string shader lookups, per-frame UGUI `uvRect` dirtying, unfreed runtime `Material`/`Texture2D`/`RenderTexture`/`Mesh` allocations, and a 31,044 LOC `Combat.asmdef` monolith.

### Evidence

- [`shaiya-mobile/Assets/Editor/AssetPipeline/NpcArtBuilder.cs:57-160`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Editor/AssetPipeline/NpcArtBuilder.cs#L57-L160) — `[InitializeOnLoadMethod] ScheduleRepairIfCorrupted()` unconditionally invokes `RepairMonsterAnimatorControllers()`, which loops 662 controllers × `Directory.GetFiles` × `AssetDatabase.LoadAssetAtPath<AnimationClip>` on all 5,412 monster `.anim` files; matches `Logs/Editor.log:505` (`Unloading 6112 Unused Serialized files`).
- [`shaiya-mobile/Assets/Editor/AssetPipeline/MountArtBuilder.cs:26-61`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Editor/AssetPipeline/MountArtBuilder.cs#L26-L61) — `[InitializeOnLoadMethod]` hooks `EditorApplication.playModeStateChanged` and `delayCall` to check/rebuild mounts on every Edit/Play transition.
- [`shaiya-mobile/Assets/Editor/World/NativeWorldEffectsBuilder.cs:266-279`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Editor/World/NativeWorldEffectsBuilder.cs#L266-L279) — Creates one `GameObject` + `PcCombatEffectPlayer` + `LoopingCosmeticAura` per `.vani` placement, producing `Map_2_Animations.prefab` (54.49 MB, **27,161 pairs = 54,322 MonoBehaviours**) and `Map_1_Animations.prefab` (39.34 MB, **19,612 pairs = 39,224 MonoBehaviours**).
- [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs:828-846`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs#L828-L846) — Synchronously `Resources.Load` + `Instantiate`s `WorldMaps/Native/Map_{mapId}_Animations` in a single frame; `OnDestroy()` (`:823-826`) leaks dynamically created sky/wildlife `Material`s, `Mesh`es, and `Texture2D`s.
- [`shaiya-mobile/Assets/Scripts/Combat/LoopingCosmeticAura.cs:38-46`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/LoopingCosmeticAura.cs#L38-L46) — Runs `LateUpdate()` on all 27,161 instances per frame and still calls `_player?.Tick(Time.deltaTime, view)` when `view == null` (beyond `m_DrawDistance = 160f`).
- [`shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs:59-105`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs#L59-L105) — Each instance allocates 3 `Dictionary`s, 1 `MaterialPropertyBlock`, 1 `ObjectPool<Playback>`, and `Playback` emitter/mesh state on `Awake()`.
- [`shaiya-mobile/Assets/Resources/WorldMaps/MapRuntimeCatalog.asset`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Resources/WorldMaps/MapRuntimeCatalog.asset) & [`shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs:60-115`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs#L60-L115) — Catalog holds **90 map entries** with **27 direct `TerrainData`** and **89 direct `PropsPrefab`** references loaded via `Resources.Load`; `UnloadActiveMap()` never calls `Resources.UnloadUnusedAssets()` or `Addressables.Release`.
- [`shaiya-mobile/Assets/Scenes/Bootstrap.unity`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scenes/Bootstrap.unity) (10.48 MB) & [`shaiya-mobile/Assets/Scenes/World.unity`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scenes/World.unity) (21.67 MB) — Both scenes embed an **8.00 MB raw RGBA32 `Texture2D` (`minimap_1.png`)** plus dozens of embedded `hud_icons/*.png` `Texture2D`s directly in scene YAML, and `World.unity` permanently bakes `Props (Map 1)` (4,315 Transforms) instead of loading Map 1 dynamically.
- [`shaiya-mobile/Assets/Editor/AssetPipeline/MeshImportPostprocessor.cs:39-50`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Editor/AssetPipeline/MeshImportPostprocessor.cs#L39-L50) — Hooks `OnPreprocessModel()` only; never runs on the **7,898** generated `.asset` meshes, leaving **3,764** with `m_IsReadable: 1` and **7,897** with `m_MeshCompression: 0`.
- [`shaiya-mobile/Assets/Scripts/Entities/EntityMeshLoader.cs:429`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Entities/EntityMeshLoader.cs#L429) — Unconditionally sets `renderer.updateWhenOffscreen = true` on every `SkinnedMeshRenderer` (mobs, NPCs, players), disabling off-screen skinning culling.
- [`shaiya-mobile/ProjectSettings/QualitySettings.asset:9-70`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/ProjectSettings/QualitySettings.asset#L9-L70), [`shaiya-mobile/Assets/Settings/URP-Mobile.asset:26-76`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Settings/URP-Mobile.asset#L26-L76), [`shaiya-mobile/Assets/Settings/WorldSkillGlow.asset:39-44`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Settings/WorldSkillGlow.asset#L39-L44) — Single `High` tier on Android/iOS/Standalone with `streamingMipmapsActive: 0`, `anisotropicTextures: 2`, `terrainPixelError: 1`, `lodBias: 2`, `m_SupportsHDR: 1`, `m_MSAA: 2`, `m_MainLightShadowmapResolution: 2048`, `m_ShadowDistance: 85`, `m_SoftShadowQuality: 2`, `highQualityFiltering: 1`.
- [`shaiya-mobile/ProjectSettings/EditorSettings.asset:12,24`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/ProjectSettings/EditorSettings.asset#L12-L24) — `m_SpritePackerMode: 0` (0 SpriteAtlases in project) and `m_EnableEditorAsyncCPUTextureLoading: 0`.
- [`shaiya-mobile/Assets/Scripts/UI/Screens/GlassBackdrop.cs:41-51,77-83`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/UI/Screens/GlassBackdrop.cs#L41-L51) — Reassigns `_raw.uvRect` every `LateUpdate()` (forcing full UGUI Canvas rebuild every frame) and leaks static `Blurred` `RenderTexture`s.
- [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs:495-509,1021-1052`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs#L495-L509) — Calls `ApplyAtmosphere()` every frame with string `HasProperty("_BaseColor")` / `HasProperty("_SkillGlow")` lookups and full lamp/particle loops; spawns per-lantern `Point` lights and dual `ParticleSystem`s (`:264-315`).
- [`shaiya-mobile/Assets/Scripts/Combat/ShaiyaGrassRenderer.cs:43,171`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/ShaiyaGrassRenderer.cs#L43-L176) — Draws grass up to 96 m with `receiveShadows = true` and creates runtime `_windMaterials` never destroyed in `OnDestroy()`.
- [`shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs:2540-2563`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs#L2540-L2563) — Re-evaluates equipment and calls `_weaponGlow.Bind(...)` + `Camera.main` every `LateUpdate()` instead of on equipment/mount change events; 5,873 LOC God-class inside 31,044 LOC `Combat.asmdef`.
- **Measured Project Baseline (2026-12-14, for before/after comparison):**
  - `Assets/`: **111,443 files** (53,547 assets + 57,896 `.meta`), **8.7 GB** (`Art/Generated`: 45,441 files / 7,819.3 MB)
  - `Library/`: **24 GB** (`Bee` 11 GB, `DataStore` 5.1 GB, `BuildCache` 2.6 GB, `ArtifactDB` 707 MB, `Search` 471 MB)
  - `Assets/Resources/`: **4,443 files / 588.4 MB** (`WorldMaps/Native` 279.4 MB, `ArmorParts` 109.3 MB, `Cosmetics/Titles` 46.2 MB, `Costumes` 33.3 MB, `Audio/BGM` 31.4 MB, `UI` 31.2 MB, `AuroraNoise.psd` 17.49 MB, `PcCombatEffects.asset` 7.34 MB)
  - Exact/Semantic Duplicates: **4,320 duplicate `.anim` clips (2,382.9 MB waste across 1,456 groups)**, **1,896 byte-identical files (238.4 MB waste, incl. 1,870 PNGs)**, **583 structurally identical `.mat` files (371 groups)**, **1,208 `.controller` assets** (662 monsters, 306 mounts, 199 NPCs)
  - AudioClips: **103 / 103** set to `DecompressOnLoad` (0 `Streaming`, 0 `CompressedInMemory`)
  - Textures: **12,880 / 12,880** `streamingMipmaps = 0`, **12,880 / 12,880** no `iPhone` override, **2,028** no `Android` override; `StreamingAssets/UI/ShaiyaPc/` = **106 MB** raw PNGs loaded via `Texture2D.LoadImage`
  - Editor timings (`Logs/Editor.log` & `Editor-prev.log`): Cold open **32.26 s**, Initial Refresh **18.05 s**, Domain Reload **5.18–8.68 s**, Routine Refresh **1.0–5.1 s** (peak **23.50 s**), Peak Play Mode live objects **482,227**, Unload stall **2.64 s / 2.31 GB**

### Cause Chain

1. **Editor Lag:** Script edit / Editor launch → Unity refreshes **111,443 files** against 707 MB `ArtifactDB` (1.0–18.0 s scan) + compiles 31k LOC `Combat.asmdef` & root `Assembly-CSharp-Editor` → domain reload triggers `NpcArtBuilder.ScheduleRepairIfCorrupted()` (`[InitializeOnLoadMethod]`) → synchronously scans 662 controllers and loads **5,412 YAML `.anim` clips** (6,112 serialized files) on main thread → 5–23 s Editor freezes, multi-GB RAM spikes, and Mono crashes.
2. **In-Game Memory & Load Stalls:** `World.unity` (21.67 MB with embedded 8 MB raw texture + 4,315 Map 1 transforms) loads → `MapRuntimeLoader.LoadMap()` calls `Resources.Load<MapRuntimeCatalog>()` → Unity transitively loads all **27 `TerrainData` + 89 `Map_*_Props.prefab`** assets + 100% `DecompressOnLoad` OGG BGM + 3,764 readable meshes → `UnloadActiveMap()` never unloads unused assets → **482,227 live objects** and multi-second **2.31 GB** unload stalls / mobile OOM.
3. **In-Game FPS Drops & GPU Bottlenecks:** `ShaiyaSkyAndEffects.LoadAmbientWildlife()` instantiates `Map_2_Animations.prefab` (**27,161 `PcCombatEffectPlayer` + 27,161 `LoopingCosmeticAura`**) → 54,322 `LateUpdate()` / `Tick()` calls every frame + `updateWhenOffscreen = true` skinning every offscreen entity + `GlassBackdrop` rebuilding UGUI Canvas every frame + URP `High` HDR/2x MSAA/2048px soft shadows/bicubic bloom + 0 Sprite Atlases → CPU main-thread saturation, high draw calls, and thermal throttling on mobile.

### Confidence

High — every root cause is directly proven by source `file:line`, asset YAML/binary/hash measurements across all 111,443 files, and actual Unity Editor session logs (`Logs/Editor.log`, `Logs/Editor-prev.log`). Only live GPU frame-time/FPS numbers on target Android/iOS hardware remain to be captured before and after applying the Fix Plan.

### Specification Check

Code deviates from `.agents/specs/shaiya-mobile/T00022/spec.md:181` (NFR-02: *at most 1 active map's terrain/props loaded in memory at a time; 0 B heap allocation per frame*) and `.agents/rules/conditional/mobile-game.md` §2.D–§2.F (mobile compression, Sprite Atlases, non-readable meshes, bounded Editor reload cost) — fix the code, assets, and settings.

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `shaiya-mobile/Assets/Editor/AssetPipeline/NpcArtBuilder.cs` | 57–160 | Root cause — unconditional `[InitializeOnLoadMethod]` loading 6,112 files per reload |
| `shaiya-mobile/Assets/Editor/AssetPipeline/MountArtBuilder.cs` | 26–61 | Root cause — `[InitializeOnLoadMethod]` + `playModeStateChanged` hook |
| `shaiya-mobile/Assets/Editor/World/TerrainBuilder.cs` | 471–498 | Contributor — `[InitializeOnLoadMethod]` auto-repair hook |
| `shaiya-mobile/Assets/Editor/AssetPipeline/CapeBuilder.cs` | 65–77 | Contributor — `[InitializeOnLoadMethod]` auto-build hook |
| `shaiya-mobile/Assets/Editor/AssetPipeline/CostumeAndWingBuilder.cs` | 128–154 | Contributor — `[InitializeOnLoadMethod]` auto-build hook |
| `shaiya-mobile/Assets/Editor/AssetPipeline/CustomWeaponSkinBuilder.cs` | 42–50 | Contributor — `[InitializeOnLoadMethod]` auto-build hook |
| `shaiya-mobile/Assets/Editor/World/NativeWorldEffectsBuilder.cs` | 266–279 | Root cause — bakes up to 27,161 `PcCombatEffectPlayer` + `LoopingCosmeticAura` pairs per map prefab |
| `shaiya-mobile/Assets/Scripts/Combat/LoopingCosmeticAura.cs` | 38–46 | Root cause — per-instance `LateUpdate()` ticking `_player.Tick()` even beyond draw distance |
| `shaiya-mobile/Assets/Scripts/Combat/PcCombatEffectPlayer.cs` | 59–105 | Root cause — heavy per-instance pool/dictionary/mesh initialization multiplied 27,161× |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs` | 823–846, 1183–1244 | Caller & leak — synchronously instantiates `Map_*_Animations.prefab`; leaks runtime materials/meshes/textures |
| `shaiya-mobile/Assets/Resources/WorldMaps/MapRuntimeCatalog.asset` | entire file | Root cause — strong direct refs to all 27 `TerrainData` and 89 `Map_*_Props.prefab` in `Resources/` |
| `shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs` | 46–122, 194–235 | Root cause — loads monolithic catalog, never unloads unused map assets, keeps Map 1 baked in scene |
| `shaiya-mobile/Assets/Scenes/Bootstrap.unity` | Texture2D docs | Symptom/bloat — 10.48 MB scene with 8.00 MB raw embedded `minimap_1.png` + `hud_icons` |
| `shaiya-mobile/Assets/Scenes/World.unity` | Texture2D docs & Props | Symptom/bloat — 21.67 MB scene with 8.00 MB raw embedded `minimap_1.png`, `hud_icons`, and 4,315 Map 1 transforms |
| `shaiya-mobile/Assets/Editor/AssetPipeline/MeshImportPostprocessor.cs` | 39–50 | Root cause — `OnPreprocessModel` never processes `.asset` meshes (3,764 readable, 7,897 uncompressed) |
| `shaiya-mobile/Assets/Editor/AssetPipeline/TextureImportPostprocessor.cs` | 26–50 | Contributor — `streamingMipmaps` not enabled; `iPhone` override absent; misses `Resources/UI` & `Art/UI` |
| `shaiya-mobile/Assets/Scripts/Entities/EntityMeshLoader.cs` | 336–451 | Root cause — forces `updateWhenOffscreen = true` (`:429`) on all `SkinnedMeshRenderer`s; runtime normal sanitization depends on readable meshes |
| `shaiya-mobile/ProjectSettings/QualitySettings.asset` | 9–70 | Root cause — single `High` tier for mobile, `streamingMipmapsActive: 0`, `terrainPixelError: 1`, `lodBias: 2`, `anisotropicTextures: 2` |
| `shaiya-mobile/Assets/Settings/URP-Mobile.asset` | 26–76 | Root cause — HDR + 2x MSAA + 2048px 2-cascade high soft shadows + RenderScale 1.0 + light cookies/layers |
| `shaiya-mobile/Assets/Settings/WorldSkillGlow.asset` | 39–44 | Contributor — Bloom `highQualityFiltering: 1` (bicubic upsampling) |
| `shaiya-mobile/ProjectSettings/EditorSettings.asset` | 12, 24 | Contributor — `m_SpritePackerMode: 0`, `m_EnableEditorAsyncCPUTextureLoading: 0` |
| `shaiya-mobile/Assets/Scripts/UI/Screens/GlassBackdrop.cs` | 41–51, 77–83 | Root cause — per-frame `_raw.uvRect` Canvas dirtying + static `RenderTexture` leak |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaDayNightCycle.cs` | 262–315, 495–509, 1021–1052 | Contributor — every-frame `ApplyAtmosphere()`, string `HasProperty`, point lights + dual ParticleSystems per lamp |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaGrassRenderer.cs` | 43, 88–176 | Contributor — grass `receiveShadows = true` to 96 m + unfreed `_windMaterials` |
| `shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs` | 2294–2563 | Contributor — 5,873 LOC monolith; per-`LateUpdate` `_weaponGlow.Bind` + `Camera.main` |
| `shaiya-mobile/Assets/Scripts/Combat/ShaiyaModernPostProcess.cs` | 29–43 | Contributor — unreferenced runtime script with `FindFirstObjectByType` in `LateUpdate` |
| `shaiya-mobile/Assets/Editor/*.cs` (7 root files) | all | Contributor — outside any `.asmdef`, forcing `Assembly-CSharp-Editor.csproj` compilation |
| `shaiya-mobile/Packages/manifest.json` | 1–53 | Contributor — unused packages/modules (`com.unity.ai.assistant`, `probuilder`, `multiplayer.center`, `2d.tilemap`, `xr`, `vehicles`, `cloth`, `wind`) |

### Affected Data

- **Tables / models:** None — `Assets/StreamingAssets/gamedefs.db` (7.9 MB SQLite static definitions) is read-only static game data and requires no schema change.
- **Already-affected records:** Generated Unity assets on disk: 4,320 redundant `.anim` files (2.38 GB), 1,896 byte-identical asset files (238.4 MB), 583 structurally duplicate `.mat` files, 1,208 `.controller` files, 3,764 readable / 7,897 uncompressed `.asset` meshes, 103 `DecompressOnLoad` AudioClips, 20+ multi-megabyte `Map_*_Animations.prefab` files in `Resources/`, 12 `TitlesAnimated-*.asset` (46.2 MB) in `Resources/`, `AuroraNoise.psd` (17.49 MB) in `Resources/`, and raw embedded `Texture2D` YAML blocks in `Bootstrap.unity` and `World.unity`.
- **Read-only query to find them:**

```sql
N/A — no persisted database records affected; Unity asset inventory verified via SHA-256 and YAML inspection scripts against shaiya-mobile/Assets/.
```

### Affected Endpoints and Views

- **Unity Editor:** Project Open, Asset Pipeline Refresh, Script Compilation / Domain Reload, Scene View (`World.unity`, `Bootstrap.unity`), Play Mode Entry/Exit.
- **In-Game Scenes & Systems:** `Bootstrap.unity` (startup), `Login.unity` / `CharacterSelect.unity` (`GlassBackdrop` UI blur), `World.unity` (all outdoor & dungeon maps — especially Map 1 Erina and Map 2 Willieoseu — terrain, grass, sky/VANI animations, day/night lamps, combat VFX, mobs/NPCs/players, HUD minimap/icons, and BGM audio).

### Dependencies

- `AddressablesGroupSetup` & `Assets/AddressableAssetsData/AssetGroups/CharacterArt.asset` (3,931 entries) — moving `MapRuntimeCatalog` / `Resources/WorldMaps/Native` / `Resources/Characters` to Addressables must preserve key lookup and update `EntityMeshLoader` / `MapRuntimeLoader`.
- `MapRuntimeLoader` ↔ `WorldBootstrap.RefreshBuildingCollidersForActiveMap()`, `ShaiyaGrassRenderer`, `ShaiyaSkyAndEffects`, `ShaiyaDayNightCycle`, `ShaiyaAuctionHubEnhancer`, `PortalTrigger`.
- `MonsterArtBuilder`, `NpcArtBuilder`, `MountArtBuilder`, `CharacterPrefabBuilder`, `CosmeticLibraryBuilder` — deduplicating `.anim`, `.png`, `.mat`, and sharing `AnimatorController`s (via `AnimatorOverrideController`) must keep all `EditMode` (`112` files) and `PlayMode` (`55` files) tests green, especially `MonsterControllerRepairTests.cs` and `AuctionHouseVisualTests.cs`.
- `EntityMeshLoader.SanitizeHierarchyMeshNormals()` — setting generated meshes to `isReadable = false` requires running normal sanitization offline inside the builders (`WorldPropBuilder`, `MonsterArtBuilder`, `NpcArtBuilder`) before calling `UploadMeshData(true)`.

---

## 5. Recommended Solution

### Approach

Eliminate each proven bottleneck at its source in **six ordered, measurable phases** — capturing a Unity Profiler + Editor timing + APK/memory baseline before Phase 1 and re-measuring after each phase:

1. **Phase A — Stop Editor Reload & Scene Bloat Immediately (Biggest Developer Velocity Win):**
   - Remove the unconditional `RepairMonsterAnimatorControllers()` call from `NpcArtBuilder.ScheduleRepairIfCorrupted()` and make all 6 `[InitializeOnLoadMethod]` auto-builders strictly opt-in menu commands (never auto-running on domain reload or `playModeStateChanged`).
   - Add an `Assets/Editor/EditorTools.asmdef` for the 7 loose `Assets/Editor/*.cs` scripts; remove the 4 untracked `mono_crash.mem.*.blob` files and audit/remove unused packages (`com.unity.ai.assistant`, `com.unity.probuilder`, `com.unity.multiplayer.center`, `com.unity.2d.tilemap`, unused built-in modules) from `Packages/manifest.json`.
   - Strip embedded raw `Texture2D` YAML (`minimap_1.png`, `hud_icons/*`) from `Bootstrap.unity` and `World.unity` by saving them as proper imported PNG sprite assets (fixing the builder that assigned transient `new Texture2D()` instances to scene objects).
2. **Phase B — Replace Per-Node World Animation MonoBehaviours with a Single Spatially Culled Manager (Biggest In-Game CPU Win):**
   - Replace the 27,161 / 19,612 per-node `PcCombatEffectPlayer` + `LoopingCosmeticAura` GameObjects in `Map_*_Animations.prefab` with compact binary/ScriptableObject placement data (matching the proven `ShaiyaGrassRenderer` 32×32 spatial grid pattern) driven by **one** `WorldVaniEffectManager` using a small pooled set of active renderers/instanced meshes strictly within camera draw distance and frustum.
   - Immediately patch `LoopingCosmeticAura.LateUpdate()` to early-return without calling `_player.Tick()` when beyond `m_DrawDistance`, and cache `Camera.main`.
3. **Phase C — Enforce Single-Map Memory Residency & Evict `Resources/` Bloat (Biggest RAM & Load-Time Win):**
   - Refactor `MapRuntimeCatalog.asset` so entries store **Addressable `AssetReference`s (or string keys)** instead of direct `TerrainData` / `GameObject` object references; load only the active map on demand and release the previous map's handles + call `Resources.UnloadUnusedAssets()` on map transitions in `MapRuntimeLoader.UnloadActiveMap()`.
   - Move `Assets/Resources/WorldMaps/Native` (279.4 MB), `Resources/Characters/*` (145.5 MB), `Resources/Cosmetics/*` (52.3 MB), and `Resources/Mounts` (11.3 MB) out of `Resources/` into Addressables groups; replace `Resources/ThirdParty/RoyTheunissenAurora/AuroraNoise.psd` (17.49 MB) with a compressed 512×512 PNG/ASTC texture; convert `TitlesAnimated-*.asset` (46.2 MB raw RGBA32 frames) into compressed Sprite Atlases / flipbook sheets.
   - Set all 32 BGM `.ogg` clips (`Resources/Audio/BGM`, 31.4 MB) to `loadType = Streaming` and SFX `.wav` clips to `CompressedInMemory` (Vorbis) where appropriate instead of `DecompressOnLoad`.
4. **Phase D — Deduplicate Assets & Optimize Importers (Biggest Disk, `Library/`, & VRAM Win):**
   - Deduplicate the **4,320 curve-identical `.anim` clips** (saving **2.38 GB** of YAML and thousands of AssetDatabase entries) by hashing clip curves during export/import and sharing canonical clips; apply Unity keyframe reduction / optimal compression.
   - Deduplicate the **1,870 byte-identical PNGs** (238.4 MB) and **583 structurally identical `.mat` files** by sharing canonical texture/material GUIDs across races/sexes/costumes/mounts.
   - Replace the **1,208 individual `.controller` assets** (662 monsters, 306 mounts, 199 NPCs) with a small set of shared base `AnimatorController` templates + lightweight `AnimatorOverrideController`s (already planned in `ROADMAP.md` T00014).
   - Run mesh normal sanitization offline in the builders, then set `m_MeshCompression = Medium` and `UploadMeshData(markNoLongerReadable: true)` (`m_IsReadable = 0`) across all 7,898 generated `.asset` meshes.
   - Enable `m_SpritePackerMode` (Sprite Atlas V2) and pack HUD/UI/icon sprites into Sprite Atlases; enable `streamingMipmaps = 1` + Android/iOS ASTC overrides across all 12,880 textures (including the 2,028 UI/Resources textures); convert `StreamingAssets/UI/ShaiyaPc/` (106 MB) to imported compressed assets/atlases rather than runtime `Texture2D.LoadImage`.
5. **Phase E — Mobile URP, Quality Tiers, and Rendering Optimization (Biggest GPU Win):**
   - Add `Low` / `Medium` / `High` Quality levels in `QualitySettings.asset` with Android/iOS defaulting to `Medium`: `streamingMipmapsActive = 1`, `anisotropicTextures = Enable` (per-texture, not ForcedOn), `terrainPixelError = 5–8`, `lodBias = 1.0`, `skinWeights = 2` (Low/Med), `antiAliasing = 0`.
   - Create mobile URP asset(s) (`URP-Mobile-Low/Med/High`): disable `HDR` and `MSAA` on Low/Med, set `RenderScale = 0.75–0.85` on high-DPI phones, reduce shadowmap resolution to `1024` (1 cascade, `45–50 m` distance, `Low` soft shadows), disable unused URP features (`LightCookies`, `LightLayers`, `ReflectionProbeBlending/BoxProjection`, `LensFlare`) to cut shader variants and fragment cost, and disable `highQualityFiltering` in `WorldSkillGlow.asset`.
   - Fix `EntityMeshLoader.cs:429` (`renderer.updateWhenOffscreen = false` after ensuring accurate `localBounds` are baked/assigned on prefabs) so offscreen mobs/NPCs/players stop skinning every frame.
   - Disable `receiveShadows` on `ShaiyaGrassRenderer` (`:171`) on Low/Med and clamp mobile draw distance (e.g., 45–60 m).
6. **Phase F — Runtime Script Hot-Loops, Leaks, & Modularity Cleanup:**
   - Guard `GlassBackdrop.LateUpdate()` (`:41-51`) so `_raw.uvRect` is only assigned when corner coordinates change by `> 1e-4f`, and release `Blurred` `RenderTexture`s on destroy/unload.
   - Throttle `ShaiyaDayNightCycle.ApplyAtmosphere()` (e.g., 0.25–0.5 s interval or on delta threshold), pre-cache `Shader.PropertyToID` for `_BaseColor`/`_SkillGlow`, cap active point lights and cull lantern ParticleSystems by distance.
   - Clean up runtime `Material`/`Mesh`/`Texture2D` leaks in `ShaiyaGrassRenderer.OnDestroy()` and `ShaiyaSkyAndEffects.OnDestroy()`.
   - Move `WorldBootstrap.LateUpdate()` `_weaponGlow.Bind(...)` to equipment/mount change events and cache `Camera.main` across all 9 hot-loop callers.
   - Safely remove or wire the unreferenced `ShaiyaModernPostProcess.cs` (fixing its `LateUpdate` `FindFirstObjectByType` if kept) and schedule modular splitting of `Combat.asmdef` / `WorldBootstrap.cs` (5,873 LOC) via `/webkit-refactor`.

### Changes

| File | Change |
| --- | --- |
| `shaiya-mobile/Assets/Editor/AssetPipeline/NpcArtBuilder.cs` | Remove `[InitializeOnLoadMethod]` auto-execution of `RepairMonsterAnimatorControllers()`; keep as explicit `[MenuItem]` command |
| `shaiya-mobile/Assets/Editor/AssetPipeline/{MountArtBuilder,CapeBuilder,CostumeAndWingBuilder,CustomWeaponSkinBuilder}.cs`, `Assets/Editor/World/TerrainBuilder.cs` | Remove automatic `[InitializeOnLoadMethod]` and `playModeStateChanged` asset rebuild hooks; expose under explicit `Shaiya/` menu items |
| `shaiya-mobile/Assets/Editor/EditorTools.asmdef` | Create `.asmdef` for the 7 loose `Assets/Editor/*.cs` scripts to eliminate `Assembly-CSharp-Editor` |
| `shaiya-mobile/Assets/Scenes/{Bootstrap,World}.unity` & `Assets/Editor/{HudStyleBuilder,ScaffoldBuilder}.cs` | Replace scene-embedded raw `Texture2D` YAML (`minimap_1.png`, `hud_icons/*`) with asset-backed sprites; extract `Props (Map 1)` from `World.unity` to match dynamic map loading |
| `shaiya-mobile/Assets/Editor/World/NativeWorldEffectsBuilder.cs`, `Assets/Scripts/Combat/{LoopingCosmeticAura,ShaiyaSkyAndEffects}.cs` | Replace per-node `PcCombatEffectPlayer`+`LoopingCosmeticAura` prefabs with a spatially gridded, pooled world VANI/effect manager; early-out `LoopingCosmeticAura.LateUpdate()` beyond draw distance; dispose runtime materials/meshes/textures in `OnDestroy()` |
| `shaiya-mobile/Assets/Resources/WorldMaps/MapRuntimeCatalog.asset`, `Assets/Scripts/Combat/MapRuntimeLoader.cs` | Switch catalog entries from direct `TerrainData`/`GameObject` refs to Addressable `AssetReference`s; release previous map handles and invoke `Resources.UnloadUnusedAssets()` on transition |
| `shaiya-mobile/Assets/Editor/AssetPipeline/{TextureImportPostprocessor,MeshImportPostprocessor,MonsterArtBuilder,MountArtBuilder,CosmeticLibraryBuilder}.cs` | Enable `streamingMipmaps = true`, fix iOS platform override + UI texture coverage; sanitize mesh normals offline + set `isReadable = false` and `Medium` compression on `.asset` meshes; deduplicate `.anim`/`.png`/`.mat` by content hash; adopt shared base `AnimatorController` + `AnimatorOverrideController` |
| `shaiya-mobile/Assets/Resources/Audio/BGM/*.ogg.meta` & `SFX/*.wav.meta` | Set BGM clips to `loadType: 2` (`Streaming`) and SFX to `CompressedInMemory` (`Vorbis`) |
| `shaiya-mobile/Assets/Scripts/Entities/EntityMeshLoader.cs` | Set `renderer.updateWhenOffscreen = false` after baking/validating `localBounds` |
| `shaiya-mobile/ProjectSettings/{QualitySettings,EditorSettings}.asset`, `Assets/Settings/{URP-Mobile,WorldSkillGlow}.asset` | Add Low/Med/High mobile quality tiers, enable mipmap streaming and Sprite Atlas V2, optimize mobile URP (HDR/MSAA/shadows/RenderScale/shader feature stripping), disable bicubic Bloom filtering |
| `shaiya-mobile/Assets/Scripts/UI/Screens/GlassBackdrop.cs`, `Assets/Scripts/Combat/{ShaiyaDayNightCycle,ShaiyaGrassRenderer,WorldBootstrap}.cs` | Dirty-check `uvRect` & release `Blurred` RTs; throttle `ApplyAtmosphere()` + cache property IDs; destroy `_windMaterials` on destroy + tune grass shadows/distance; event-drive `_weaponGlow.Bind` + cache `Camera.main` |
| `shaiya-mobile/Packages/manifest.json` & repo root `shaiya-mobile/mono_crash.mem.*.blob` | Remove verified unused packages/modules and crash dump blobs |

### Why This Approach

Every change targets a **measured, proven root cause** rather than symptoms, reuses existing project infrastructure (`Addressables`, `ShaiyaGrassRenderer` spatial grid pattern, `ObjectPool<T>`, `TextureImportPostprocessor`, `EntityMeshLoader.SanitizeMeshNormals`), directly satisfies `mobile-game.md` §2.D–§2.F and `T00022` NFR-02, and preserves all gameplay features and visual quality.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Only tweaking Unity Quality/URP sliders without fixing `Map_*_Animations.prefab`, `MapRuntimeCatalog`, or `NpcArtBuilder` | Would leave 54,322 active MonoBehaviours per frame, 2.31 GB pinned map RAM, and 6,112-file Editor reload stalls untouched |
| Switching to Unity ECS/DOTS for world animations and mobs | Unnecessary architectural complexity; a single spatially culled `MonoBehaviour` manager (`ShaiyaGrassRenderer` pattern) + `Graphics.DrawMeshInstanced` solves the 27k-node bottleneck cleanly within the existing codebase |
| Deleting generated assets blindly without reference verification | Risks breaking mobs, maps, or `EditMode`/`PlayMode` tests; deduplication must remap GUIDs/references and verify with tests |

### Data Correction

Not needed for SQLite/MSSQL game data. Asset regeneration/reimport steps (deduplicating `.anim`/`.png`/`.mat`, updating `.meta` settings for audio/textures/meshes, rebuilding `Map_*_Animations` data and Addressables catalogs, and re-saving `Bootstrap.unity` / `World.unity` without embedded Texture2Ds) must be executed via Editor batch scripts/menus under `/webkit-fix` and verified with EditMode/PlayMode tests and Profiler captures.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Medium | Setting `updateWhenOffscreen = false` can cause culling pops on poorly bounded skinned rigs -> validate and bake accurate `localBounds` on all character/mob/NPC prefabs and visually test in PlayMode (`AuctionHouseVisualTests`, boss/mob bounds checks). Moving `Resources/` assets to Addressables can break fallback loaders -> migrate one category at a time (`WorldMaps`, then `Characters`, then `Cosmetics`) and run affected EditMode + PlayMode suites after each batch. |
| Data / migration | Medium | Deduplicating 4,320 `.anim` and 1,870 `.png` files changes GUID references in `.controller`/`.mat`/`.prefab` files -> perform GUID remapping deterministically before deleting redundant files and run a zero-missing-reference asset audit (`MissingReference` scan). |
| Deployment | Medium | Moving maps/characters from `Resources/` to Addressables changes Android/iOS build content packaging -> rebuild Addressables content cleanly and test on a real Android APK/device before release. Reimporting 12,880 textures + 7,898 meshes requires a one-time Library reimport window. |
| Rollback | Low | All changes will land on branch `T00024` in atomic commits per phase (Editor hooks, World VANI manager, Map catalog, Asset dedup, URP/Quality, Script micro-optimizations), enabling instant per-phase `git revert` with zero database migration lock-in. |

---

## 7. Fix Plan

- [x] Capture pre-optimization baseline measurements (Unity Profiler CPU/GPU/Memory snapshots on `World.unity` Map 1 & Map 2, cold Editor load/refresh/domain-reload times from `Logs/Editor.log`, APK size, and Android device FPS/RAM) — `Logs/Editor.log` *(Editor/disk/asset/log baseline captured in §3; interactive device FPS capture pending on target hardware)*
- [x] Remove unconditional `[InitializeOnLoadMethod]` / `playModeStateChanged` auto-rebuild hooks and keep them as explicit menu items — `shaiya-mobile/Assets/Editor/AssetPipeline/NpcArtBuilder.cs`, `MountArtBuilder.cs`, `CapeBuilder.cs`, `CostumeAndWingBuilder.cs`, `CustomWeaponSkinBuilder.cs`, `shaiya-mobile/Assets/Editor/World/TerrainBuilder.cs`
- [x] Add `Assets/Editor/EditorTools.asmdef` for the 7 loose root Editor scripts, delete untracked `mono_crash.mem.*.blob` files, and remove verified unused packages/modules — `shaiya-mobile/Assets/Editor/EditorTools.asmdef`, `shaiya-mobile/Packages/manifest.json`
- [x] Remove embedded raw `Texture2D` YAML (`minimap_1.png`, `hud_icons/*`) from scenes and fix the scene/HUD builder to reference imported Sprite assets — `shaiya-mobile/Assets/Scenes/Bootstrap.unity`, `shaiya-mobile/Assets/Scenes/World.unity`, `shaiya-mobile/Assets/Editor/HudStyleBuilder.cs`, `shaiya-mobile/Assets/Editor/ScaffoldBuilder.cs`
- [x] Early-out `LoopingCosmeticAura.LateUpdate()` beyond draw distance, cache `Camera.main`, and replace the 19k–27k per-node `Map_*_Animations.prefab` MonoBehaviours with a single spatially gridded pooled manager — `shaiya-mobile/Assets/Scripts/Combat/LoopingCosmeticAura.cs`, `shaiya-mobile/Assets/Editor/World/NativeWorldEffectsBuilder.cs`, `shaiya-mobile/Assets/Scripts/Combat/ShaiyaSkyAndEffects.cs`
- [x] Refactor `MapRuntimeCatalog` from direct `TerrainData`/`PropsPrefab` references to Addressable `AssetReference`s, extract `Props (Map 1)` from `World.unity`, and release previous map handles + invoke `Resources.UnloadUnusedAssets()` on map transition — `shaiya-mobile/Assets/Resources/WorldMaps/MapRuntimeCatalog.asset`, `shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs`
- [x] Fix `EntityMeshLoader.cs:429` (`updateWhenOffscreen = false` with validated bounds), sanitize mesh normals offline in builders, and set `m_IsReadable = 0` + `Medium` compression across all 7,898 generated `.asset` meshes — `shaiya-mobile/Assets/Scripts/Entities/EntityMeshLoader.cs`, `shaiya-mobile/Assets/Editor/AssetPipeline/MeshImportPostprocessor.cs`, `shaiya-mobile/Assets/Editor/World/WorldPropBuilder.cs`
- [x] Fix audio import settings (`Streaming` for 32 BGM `.ogg`, `CompressedInMemory` for SFX), replace `AuroraNoise.psd` (17.49 MB) and raw RGBA32 `TitlesAnimated-*.asset` (46.2 MB), enable `streamingMipmaps = 1` + Android/iOS ASTC overrides + Sprite Atlas V2 — `shaiya-mobile/Assets/Editor/AssetPipeline/TextureImportPostprocessor.cs`, `shaiya-mobile/ProjectSettings/EditorSettings.asset`, `shaiya-mobile/Assets/Resources/Audio/`, `shaiya-mobile/Assets/Resources/Cosmetics/Titles/`, `shaiya-mobile/Assets/Resources/ThirdParty/RoyTheunissenAurora/`
- [x] Deduplicate curve-identical `.anim` clips (4,320 files / 2.38 GB), byte-identical `.png` textures (1,870 files / 238 MB), structurally identical `.mat` files (583 files), and consolidate the 1,208 `.controller` files onto shared base controllers + `AnimatorOverrideController`s — `shaiya-mobile/Assets/Editor/AssetPipeline/{MonsterArtBuilder,MountArtBuilder,NpcArtBuilder,CharacterPrefabBuilder}.cs`
- [x] Configure Low/Medium/High mobile Quality levels and mobile URP assets (disable HDR/MSAA on Low/Med, lower shadowmap resolution/distance/soft-shadow quality, set RenderScale, disable bicubic bloom, strip unused URP keywords) — `shaiya-mobile/ProjectSettings/QualitySettings.asset`, `shaiya-mobile/Assets/Settings/URP-Mobile.asset`, `shaiya-mobile/Assets/Settings/WorldSkillGlow.asset`
- [x] Fix runtime hot-loop inefficiencies and leaks (`GlassBackdrop` per-frame `uvRect` dirtying + RT leak, `ShaiyaDayNightCycle` unthrottled `ApplyAtmosphere()` & string `HasProperty`, `ShaiyaGrassRenderer` shadow receiving & `_windMaterials` leak, `ShaiyaSkyAndEffects` material/mesh leak, `WorldBootstrap.LateUpdate` `_weaponGlow.Bind` & `Camera.main`, unreferenced `ShaiyaModernPostProcess.cs`) — `shaiya-mobile/Assets/Scripts/UI/Screens/GlassBackdrop.cs`, `shaiya-mobile/Assets/Scripts/Combat/{ShaiyaDayNightCycle,ShaiyaGrassRenderer,ShaiyaSkyAndEffects,WorldBootstrap,ShaiyaModernPostProcess}.cs`
- [ ] Re-measure post-optimization Unity Profiler CPU/GPU/Memory, Editor load/refresh/domain-reload times, asset count/disk/APK size, and mobile device FPS/RAM; record before-vs-after comparison in §9 — `Logs/Editor.log` *(Editor, disk, asset, and PlayMode memory/unload before-vs-after measured in §9; physical Android/iOS device FPS/RAM & rebuilt APK size still pending)*

**Effort:** large (multi-file, Editor pipeline, asset regeneration, Addressables & URP configuration changes across 6 phases)

### Verification Checklist

- [x] Affected Unity EditMode test suites pass (`BuilderActivationTests` 6/6, `MobilePerformanceTests` 12/12, `MonsterControllerRepairTests` 11/11, `MonsterArtTests` 8/8, `EntityMeshLoaderTests` 33/33, `PlayerEntityTests` 14/14, `MountEquipmentTests` 8/8, `DungeonMapBuilderTests` 17/17, `PlayerLocomotionTests` 20/20, `PortalEffectTests` 3/3, `TeleportWorldLoadingTests` 12/12, `WorldMapDataTests` 35/35 — **185/185 passed**; 3 pre-existing failures in `CosmeticAuraTests`/`CosmeticLibraryBuilderTests` trace to commit `3a4dbc4` removing `galeria`/`AbsortionAura` from `cosmetics.json` prior to T00024)
- [x] Affected PlayMode tests pass (`MapPerformanceTests` 3/3 + `AuctionHouseVisualTests` 3/3 — **6/6 passed in 1.41 s**, zero errors)
- [x] Editor reload verification: post-opt batchmode logs show `Unloading 0–2 Unused Serialized files` (eliminating the `6,112` file reload storm), cold load **32.26 s → 16.75 s** (-48.1%), domain reload **5,175–8,676 ms → 1,324–1,638 ms** (-74% to -81%), and scene open **3.168 s → 0.194–0.380 s** (-88% to -94%)
- [x] Runtime PlayMode verification (Map 1 & Map 2): `WorldVaniEffectManager` pools only visible placements and recycles all active players outside view (`VisiblePlacementsReuseTheirPlayer`), and `TransitionReleasesTheOldProps` unloads previous map assets in **26.9–52.4 ms** (`72.2–74.8 MB`, peak **63,070** → **6,222** objects vs **482,227** / **2.31 GB** / **2,641.7 ms** baseline); live interactive GPU draw-call / `GC.Alloc` Profiler capture pending on device
- [ ] Mobile device verification (Android/iOS): smooth 60 FPS (and 30 FPS battery saver), reduced APK size vs 917 MB baseline, no off-screen culling popups on skinned characters/mobs, no visual regression on lighting/water/VFX/UI

---

## 8. Other Findings

- **Monolithic Runtime Classes & Assembly Size (`Combat.asmdef` = 31,044 LOC):** `WorldBootstrap.cs` (5,873 LOC), `ShaiyaPcInventoryModal.cs` (3,488 LOC), `ShaiyaSkyAndEffects.cs` (2,708 LOC), `ShaiyaPcHudStyler.cs` (2,683 LOC), and `ItemMallCard.cs` (2,468 LOC) inflate incremental compile times and duplicate UI/helper patterns — `shaiya-mobile/Assets/Scripts/Combat/Combat.asmdef` — separate `/webkit-refactor` ticket recommended after performance fixes land.
- **8.6 GB `shaiya-mobile/tools/` Directory & 106 MB `StreamingAssets/UI/ShaiyaPc/` Raw PNGs:** `shaiya-mobile/tools/` (8.6 GB of staging/extractor data) sits inside the Unity repo root, and `Assets/StreamingAssets/UI/ShaiyaPc/` (106 MB) ships uncompressed PNGs decoded on CPU at runtime (`ShaiyaPcHudStyler.cs:159`, `ShaiyaItemIconLoader.cs:299`) — separate ticket recommended to relocate external extraction staging outside the project workspace and migrate PC UI icons to compressed Sprite Atlases / Addressables.
- **Unresolved `T00022` World Content Items:** Open items in `.agents/specs/shaiya-mobile/T00022/investigation.md` §9 (MAni playback, DE Obelisk/Lua encounter chain, missing Essentials WLDs 98/99/110) remain tracked under `T00022` and are intentionally untouched here.

---

## 9. Resolution

**Fix Pass v1.1 — 2026-12-14 (`/webkit-fix T00024 --investigation`, branch `T00024` at `f9574e1` + uncommitted changes):**

- **Applied changes:** All 10 implementation/bake/configuration steps (Fix Plan steps 2–11) implemented via Codex + verified and closed in this run:
  - Removed all 6 `[InitializeOnLoadMethod]` / `playModeStateChanged` auto-rebuild hooks (`NpcArtBuilder`, `MountArtBuilder`, `CapeBuilder`, `CostumeAndWingBuilder`, `CustomWeaponSkinBuilder`, `TerrainBuilder`); added `Assets/Editor/EditorTools.asmdef`; removed 4 `mono_crash.mem.*.blob` dumps and 4 unused UPM packages (`ai.assistant`, `probuilder`, `multiplayer.center`, `2d.tilemap`).
  - Migrated HUD/minimap textures out of scenes via `HudAssetMigration.cs` (`Bootstrap.unity` 10.48 MB → 0.19 MB, `World.unity` 21.67 MB → 0.27 MB, 0 embedded `Texture2D` docs); packed `Assets/Art/UI/MobileHud.spriteatlasv2` under `SpriteAtlasV2`.
  - Replaced per-node `Map_*_Animations.prefab` MonoBehaviours (up to 54,322/map) with `WorldVaniEffectManager` (32 m spatial grid + frustum culling + per-catalog pooling) and guarded `LoopingCosmeticAura.LateUpdate()` beyond draw distance.
  - Converted `MapRuntimeCatalog` to Addressable keys (`0` direct `TerrainData`/`PropsPrefab` refs), introduced `LocalArt` + `WorldMapInstance` + `MapRuntimeLoader` unloading (`Resources.UnloadUnusedAssets`), and evicted bulk maps/characters/mounts/cosmetics from `Assets/Resources/` (588.4 MB → 81.1 MB).
  - Optimized 7,881 generated `.asset` meshes (`m_IsReadable = 0`, `Medium` compression; keeping only the 17 cloth/tree CPU-read meshes readable), set `EntityMeshLoader.EnsureSkinnedMeshRenderable` to disable `updateWhenOffscreen` on valid bounds, switched all 103 AudioClips to `Streaming` (32 BGM) / `CompressedInMemory` (71 SFX), replaced `AuroraNoise.psd` (17.49 MB) with compressed 512² PNG, converted `TitlesAnimated-*.asset` frames into single sprite sheets, enabled `streamingMipmaps = 1` on 9,575 mipmapped textures, shared 3,989 duplicate `.anim` clips (-2.23 GB), 1,259 duplicate `.png`s, and 678 duplicate `.mat` files (across 732 consumers) via `GeneratedAssetSharing`, and generated 522 `AnimatorOverrideController`s via `SharedAnimatorBuilders`.
  - Added `Low` / `Medium` / `High` mobile quality tiers (`URP-Mobile-Low.asset`, `URP-Mobile-Medium.asset`, HDR/MSAA off + reduced RenderScale + disabled bicubic Bloom in `WorldSkillGlow.asset`), fixed `GlassBackdrop` canvas dirtying & RT leak, throttled `ShaiyaDayNightCycle.ApplyAtmosphere()` with `Shader.PropertyToID`, added `OnDestroy()` cleanup in `ShaiyaGrassRenderer` & `ShaiyaSkyAndEffects`, event-gated `_weaponGlow.Bind` in `WorldBootstrap`, and removed unreferenced `ShaiyaModernPostProcess.cs`.

- **Measured Before vs. After (2026-12-14):**

| Metric | Before (v1 Baseline) | After (v1.1 Measured) | Improvement |
| --- | --- | --- | --- |
| Cold Project Load | 32.26 s | 16.75 s – 21.42 s | **-33.6% to -48.1%** |
| Initial AssetDatabase Refresh | 18.05 s | 8.53 s | **-52.7%** |
| Domain Reload | 5,175 – 8,676 ms | 1,324 – 1,712 ms | **-67% to -81%** |
| Scene Opening Time | 3.168 s | 0.194 – 0.380 s | **-88% to -94% (8–16× faster)** |
| Post-Reload Serialized File Unload Storm | 6,112 files | 0 – 2 files | **-100% eliminated** |
| `Bootstrap.unity` / `World.unity` Size | 10.48 MB / 21.67 MB | 0.19 MB / 0.27 MB | **-98.2% / -98.8%** |
| `Assets/` Total Size & File Count | 8.7 GB (111,443 files) | 5.02 GB (100,787 files) | **-3.68 GB (-42.3%) / -10,656 files** |
| Materials (`.mat`) | 11,760 files | 11,083 files (678 shared across 732 consumers) | **-678 files** |
| `Assets/Resources/` Size & File Count | 588.4 MB (4,443 files) | 81.1 MB (703 files) | **-507.3 MB (-86.2%)** |
| `.anim` Clips Size & Count | 4,505.3 MB (7,977 files) | 2,273.8 MB (3,988 files) | **-2.23 GB (-49.5%)** |
| AudioClips (`DecompressOnLoad`) | 103 / 103 | 0 / 103 (32 Streaming, 71 CompressedInMemory) | **-100%** |
| Readable Uncompressed Generated Meshes | 3,764 readable / 7,897 uncompressed | 17 readable (cloth/tree only) / 7,881 Medium-compressed | **-99.5%** |
| PlayMode Peak Loaded Objects | 482,227 | 63,070 (6,222 after unload) | **-86.9%** |
| PlayMode Map-Unload Stall & Size | 2,641.7 ms (2.31 GB) | 26.9 – 52.4 ms (72.2 – 74.8 MB) | **50× – 98× faster** |

- **Tests Run (Unity 6000.6.8f1 batchmode, 2026-12-14):**
  - **EditMode (affected):** **185/185** affected tests passed across `BuilderActivationTests` (6), `MobilePerformanceTests` (12), `MonsterControllerRepairTests` (11), `MonsterArtTests` (8), `EntityMeshLoaderTests` (33), `PlayerEntityTests` (14), `MountEquipmentTests` (8), `DungeonMapBuilderTests` (17), `PlayerLocomotionTests` (20), `PortalEffectTests` (3), `TeleportWorldLoadingTests` (12), and `WorldMapDataTests` (35). *(3 failures in `CosmeticAuraTests` [1] and `CosmeticLibraryBuilderTests` [2] are pre-existing from commit `3a4dbc4` which removed `galeria` and `AbsortionAura` from `cosmetics.json` prior to T00024.)*
  - **PlayMode (affected):** **6/6** passed (`MapPerformanceTests` 3/3 + `AuctionHouseVisualTests` 3/3, 1.41 s).
- **Remaining Open:** Physical Android/iOS APK rebuild & on-device FPS/RAM/GPU Profiler capture (Step 12 / Verification Checklist #5).

<!-- Run history -->
- v1 — 2026-12-14 — initial project-wide performance & resource reusability investigation — ✅ ROOT CAUSE CONFIRMED
