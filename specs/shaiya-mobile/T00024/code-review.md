# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00024 (shaiya-mobile) |
| Branch | `T00024` (local-only, base `HEAD` `f9574e1`; 85 tracked code/config/scene files changed + 28 untracked code/settings/test files; highest-risk ~25 T00024 runtime/editor/test C# files reviewed in depth; see INFO for skipped files) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-12-14 |
| Review Run | v1.2 — fix pass 2026-12-14 by /webkit-fix: Findings #5–#9 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED (after fix pass v1.2)

### Summary

Fix pass v1.2 (2026-12-14): Findings #5–#9 fixed by `/webkit-fix` and confirmed by their own regression tests (`23/23` targeted EditMode, `10/10` PlayMode).

Fix pass v1.1 (2026-12-14): Findings #1–#4 fixed by `/webkit-fix` and confirmed by their own regression tests (`83/83` EditMode, `9/9` PlayMode).

The T00024 performance optimization delivers major, verified gains across Unity Editor load/reload times, scene sizes, asset deduplication, and PlayMode memory unloading, with strong EditMode (`185/185` affected) and PlayMode (`6/6`) coverage. However, four HIGH findings must be resolved before merge: `AddressablesGroupSetup` still configures every group as `PackSeparately` without isolating shared dependencies (reproducing a `6.02 GB` / `13,916` duplicate-asset build on any clean Addressables setup), `MapRuntimeLoader` leaks failed/overwritten `AsyncOperationHandle`s and releases `_propsHandle` before deferred `Destroy` completes, `LocalArt` keys its scene cache only by `path` (silently returning `null` on multi-type loads), and `WorldVaniEffectManager.Diameter()` lacks null guards that can crash `Start()` on non-mesh emitters.

---

## Changed Areas

- **Frontend:** Unity mobile runtime client (`Assets/Scripts/Combat/{WorldVaniEffectManager,WorldMapInstance,MapRuntimeCatalog,MapRuntimeLoader,LoopingCosmeticAura,ShaiyaDayNightCycle,ShaiyaGrassRenderer,ShaiyaSkyAndEffects,WorldBootstrap}.cs`, `Assets/Scripts/Data/{LocalArt,CosmeticCatalog}.cs`, `Assets/Scripts/Entities/EntityMeshLoader.cs`, `Assets/Scripts/UI/Screens/GlassBackdrop.cs`, `Assets/Scenes/{Bootstrap,World}.unity`) — replaced 254,376 per-node world VANI MonoBehaviours with pooled spatial culling, moved maps/characters/mounts/cosmetics from `Resources/` to Addressables, fixed per-frame hot loops and GPU/material leaks, and stripped embedded raw scene textures.
- **Backend:** None — Unity client and Editor pipeline only (carried-over `tools/DevServer/` edits belong to `T00022`).
- **Database:** None — static `gamedefs.db` schema unchanged.
- **Other:** Unity Editor pipeline (`Assets/Editor/EditorTools.asmdef`, `HudAssetMigration.cs`, `AssetPipeline/{AddressablesGroupSetup,GeneratedAssetSharing,MobileAssetImport,MobileContentBake,SharedAnimatorBuilders,TextureImportPostprocessor,NpcArtBuilder,MountArtBuilder,CapeBuilder,CostumeAndWingBuilder,CustomWeaponSkinBuilder}.cs`, `World/TerrainBuilder.cs`), mobile URP/Quality/Editor settings (`QualitySettings.asset`, `EditorSettings.asset`, `URP-Mobile-Low.asset`, `URP-Mobile-Medium.asset`, `WorldSkillGlow.asset`, `MobileHud.spriteatlasv2`, `Packages/manifest.json`), and regression tests (`BuilderActivationTests`, `MobilePerformanceTests`, `MapPerformanceTests`).

---

## Findings

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Build / Addressables Performance — `AddressablesGroupSetup` configures all groups as `PackSeparately` without isolating shared dependencies, reproducing 13,916 duplicate assets (`6.02 GB` build)
- **File:** [`shaiya-mobile/Assets/Editor/AssetPipeline/AddressablesGroupSetup.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Editor/AssetPipeline/AddressablesGroupSetup.cs#L171-L174)
- **Line:** 171–174 (and callers `RegisterLocalArt` `:97-128`, `ConfigureWorldMaps` `:139`)
- **Issue:** `ConfigureLocalGroup` hardcodes `bundledSchema.BundleMode = BundledAssetGroupSchema.BundlePackingMode.PackSeparately` for all five groups (`CharacterArt`, `LocalCharacters`, `LocalCosmetics`, `LocalMounts`, `WorldMaps`) and never creates a shared dependency group or runs Unity's `CheckDuplicateBundleDependency` rule. Because `Assets/AddressableAssetsData/` is `.gitignore`d (`.gitignore:45`), any fresh clone, CI run, or re-invocation of `RegisterLocalArt()` / `ConfigureWorldMaps()` rebuilds **7,783 bundles totaling 6.02 GB** with `URP SimpleLit.shader` duplicated **7,573 times** (`buildlayout.json` 2026-12-14 proved 13,916 duplicated assets; isolating them reduced the build to `971.5 MB`).
- **Why It Matters:** Rebuilding Addressables from code on another machine or after regenerating art silently bloats Android/iOS builds by >5 GB, stalls builds for 15+ minutes, and breaks mobile package budgets.
- **Recommended Fix:** Add an automatic shared-dependency isolation step in `AddressablesGroupSetup.cs` (invoking `UnityEditor.AddressableAssets.Build.AnalyzeRules.CheckDuplicateBundleDependency` `FixIssues(settings)` or creating explicit `PackTogether` LZ4 shared groups for shared shaders/world props/monster/character art) called at the end of `RegisterLocalArt()` and `ConfigureWorldMaps()`, and add an EditMode regression check ensuring zero duplicate bundle dependencies.
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: added `IsolateSharedDependencies()` using `CheckBundleDupeDependencies.FixIssues(settings)` with `PackTogether` + `LZ4` and wired it into `RegisterLocalArt()` and `ConfigureWorldMaps()` (`Assets/Editor/AssetPipeline/AddressablesGroupSetup.cs:132-177`). Test: `Assets/Tests/EditMode/Art/MobilePerformanceTests.cs::AddressablesIsolatesSharedDependencies` (passed; 83/83 EditMode green).

#### Finding #2

- **Finding:** Resource Management — `MapRuntimeLoader.LoadLocal` leaks failed/overwritten `AsyncOperationHandle`s and `UnloadActiveMap` releases `_propsHandle` before deferred `Destroy` executes
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/MapRuntimeLoader.cs#L28-L37)
- **Line:** 28–37, 106–128
- **Issue:**
  1. `LoadLocal<T>(string key, ref AsyncOperationHandle<T> handle)` (`:28-37`) overwrites `handle` without releasing a previously valid handle and never releases `handle` when `handle.Status != AsyncOperationStatus.Succeeded` or `WaitForCompletion()` returns `null` (unlike `WorldMapInstance.cs:28-31` and `LocalArt.cs:67-68`).
  2. In `UnloadActiveMap()` (`:106-128`), `Destroy(_activePropsRoot)` is deferred until the end of the current frame in Play Mode, yet `ReleaseMapAssets()` (`:126`) synchronously calls `Addressables.Release(_propsHandle)` immediately — one frame *before* `UnloadAfterDestroy()` (`:135-139`) yields. Releasing the bundle refcount while `_activePropsRoot` is still rendering for the remainder of the frame can cause a 1-frame missing-mesh/material flash or prematurely unload active sub-assets.
- **Why It Matters:** Failed map loads leak Addressables handles permanently across transitions, and premature synchronous `Addressables.Release` during Play Mode map transitions creates visual corruption / asset-unload races on mobile.
- **Recommended Fix:** In `LoadLocal<T>`, release any previously valid `handle` before loading, check `handle.Status == AsyncOperationStatus.Succeeded && result != null`, and release+reset `handle = default` on failure. In `UnloadActiveMap()`, capture `_propsHandle` and `_terrainHandle` into local variables, reset the fields immediately, and pass them to `UnloadAfterDestroy(...)` so `Addressables.Release` runs *after* `yield return null;` (right before `yield return Resources.UnloadUnusedAssets();`), while keeping immediate release in `OnDestroy()` and EditMode.
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: guarded `LoadLocal<T>` against overwriting or leaking failed handles and deferred `Addressables.Release` until after `yield return null` in `UnloadAfterDestroy()` with `_pendingReleases` cleanup in `OnDestroy()` (`Assets/Scripts/Combat/MapRuntimeLoader.cs:25-65,134-175`). Test: `Assets/Tests/PlayMode/Combat/MapPerformanceTests.cs::TransitionDefersHandleReleaseUntilAfterDestroyAndClearsPending` (passed; 9/9 PlayMode green).

#### Finding #3

- **Finding:** Correctness (Silent Failure) — `LocalArt` keys its per-scene Addressables cache only by `path`, silently returning `null` when the same asset is loaded as two different Unity types
- **File:** [`shaiya-mobile/Assets/Scripts/Data/LocalArt.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Data/LocalArt.cs#L18-L69)
- **Line:** 18, 61–69
- **Issue:** `Scenes` stores `Dictionary<string, AsyncOperationHandle>` keyed solely by asset `path`. If caller A calls `LocalArt.Load<Texture2D>("Cosmetics/Auras/aura_arcane_shadow")` and caller B calls `LocalArt.Load<Sprite>("Cosmetics/Auras/aura_arcane_shadow")` (or any sub-asset type on the same path) within the same active scene, `cache.TryGetValue(path, out var cached)` hits the cached `Texture2D` handle and `cached.Result as T` (`Texture2D as Sprite`) **silently returns `null`** with no error or log.
- **Why It Matters:** Any UI/preview component requesting a `Sprite` after a 3D renderer requested a `Texture2D` (or vice versa) silently renders blank/missing icons or visuals.
- **Recommended Fix:** Change the inner cache key from `string` to `(string Path, Type AssetType)` (`Dictionary<(string, Type), AsyncOperationHandle>`) so distinct requested types maintain independent handles, and add a regression test verifying `LocalArt.Load<Texture2D>` followed by `LocalArt.Load<Sprite>` (or another type) on the same key does not return a falsely cached `null`.
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: keyed per-scene `LocalArt` cache by `(string Path, Type AssetType)` and checked `handle.Status == AsyncOperationStatus.Succeeded` before caching (`Assets/Scripts/Data/LocalArt.cs:18,61-70`). Test: `Assets/Tests/PlayMode/Combat/MapPerformanceTests.cs::LocalArtCachesByPathAndRequestedType` (passed; 9/9 PlayMode green).

#### Finding #4

- **Finding:** Bug Prevention (Crash) — `WorldVaniEffectManager.Diameter()` dereferences `catalog.Normal.Emitters`, `emitter.Frames`, and `frame.Positions` without null checks, crashing `Start()` on non-mesh emitters
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/WorldVaniEffectManager.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/WorldVaniEffectManager.cs#L34-L42)
- **Line:** 34–42, 51–65
- **Issue:** `Start()` calls `Diameter(catalog)` (`:59`) for every placement in `m_Placements`. `Diameter()` (`:34-42`) immediately iterates `catalog.Normal.Emitters`, `emitter.Frames`, and `frame.Positions` with no null guards. If any placement's catalog has a null `Normal`, null `Emitters`, or a billboard/particle emitter with `Frames == null` or `Positions == null`, `Start()` throws `NullReferenceException` mid-loop, leaving `_cells` partially unpopulated and disabling all subsequent world animations on that map.
- **Why It Matters:** One malformed or particle-only catalog entry breaks all remaining VANI animations for the entire map.
- **Recommended Fix:** Guard `catalog.Normal?.Emitters`, `emitter?.Frames`, and `frame?.Positions` inside `Diameter(PcCombatEffectCatalog catalog)` and return a safe non-zero fallback diameter (`1f`) when no vertex frames are present; add an EditMode/PlayMode unit test with a null/empty-frame catalog placement.
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: added `IsPlayable(catalog)` validation in `Start()` and null guards with `1f` fallback in `Diameter()` (`Assets/Scripts/Combat/WorldVaniEffectManager.cs:33-76`). Test: `Assets/Tests/PlayMode/Combat/MapPerformanceTests.cs::WorldVaniManagerHandlesNullFramesWithoutAbortingIndexing` (failed before guarding `IsPlayable`, passes now; 9/9 PlayMode green).

### MEDIUM

#### Finding #5

- **Finding:** Domain Reload Safety & Bug Prevention — `GlassBackdrop` static `Blurred`/`Users` caches lack `[RuntimeInitializeOnLoadMethod(SubsystemRegistration)]` reset and use unchecked dictionary indexers in `OnDestroy`
- **File:** [`shaiya-mobile/Assets/Scripts/UI/Screens/GlassBackdrop.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/UI/Screens/GlassBackdrop.cs#L16-L71)
- **Line:** 16–18, 62–71
- **Issue:** `ProjectSettings/EditorSettings.asset:29-30` disables Domain Reload (`m_EnterPlayModeOptions: 1`), and `.agents/rules/conditional/mobile-game.md` §2.F requires resetting static caches via `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]`. `GlassBackdrop.Blurred` and `GlassBackdrop.Users` have no `SubsystemRegistration` reset, and `OnDestroy()` (`:64-66`) indexes `Users[_source]` and `Blurred[_source]` directly without `TryGetValue`, risking stale refcounts or `KeyNotFoundException` across Play sessions.
- **Recommendation:** Add a `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]` reset method that releases and clears `Blurred` and `Users`, and replace direct indexers in `OnDestroy()` with `TryGetValue`.
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: added `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] ResetStaticBlurCache()` releasing/clearing `Blurred` and `Users`, and replaced direct dictionary indexers in `OnDestroy()` with `TryGetValue` (`Assets/Scripts/UI/Screens/GlassBackdrop.cs:23-35,76-90`). Test: `Assets/Tests/EditMode/Art/MobilePerformanceTests.cs::StaticRuntimeCachesResetOnSubsystemRegistration` and `GlassBackdropOnDestroySurvivesDesyncedStaticCache` (passed; 23/23 targeted EditMode green).

#### Finding #6

- **Finding:** Robustness — `HudAssetMigration.Persist` silently skips non-readable transient `Texture2D` instances (`!tex.isReadable`), permitting raw textures back into scene YAML
- **File:** [`shaiya-mobile/Assets/Editor/HudAssetMigration.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Editor/HudAssetMigration.cs#L32-L58)
- **Line:** 32, 46, 54
- **Issue:** `Persist(Scene)` guards with `if (... || !tex.isReadable) continue;`, yet `ShaiyaPcHudStyler.Load()` (`ShaiyaPcHudStyler.cs:162`) creates runtime `Texture2D` instances with `markNonReadable: true` (`isReadable == false`). If any scene/HUD builder attaches such a texture, `HudAssetMigration.Persist()` silently skips it and lets Unity serialize raw uncompressed RGBA pixels back into `Bootstrap.unity` / `World.unity`.
- **Recommendation:** In `HudAssetMigration.Import(Texture2D tex)`, when `!tex.isReadable`, copy pixels via `RenderTexture.GetTemporary` + `Graphics.Blit` + `ReadPixels` (or throw a clear error in `-nographics` batchmode) rather than silently skipping.
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: removed `!isReadable` skips in `Persist(Scene)` and added `EncodeTexture(Texture2D)` copying non-readable textures via `RenderTexture.GetTemporary` + `Graphics.Blit` + `ReadPixels` (throwing `InvalidOperationException` under `GraphicsDeviceType.Null`) (`Assets/Editor/HudAssetMigration.cs:34,47-48,56,82-110`). Test: `Assets/Tests/EditMode/Art/MobilePerformanceTests.cs::HudAssetMigrationDoesNotSilentlySkipNonReadableTransientTextures` (passed; 23/23 targeted EditMode green).

#### Finding #7

- **Finding:** Mobile Performance — `WorldVaniEffectManager` has no active player budget cap or quality-tier draw distance scaling and scans up to 121 grid cells every camera-movement frame
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/WorldVaniEffectManager.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/WorldVaniEffectManager.cs#L20-L138)
- **Line:** 20, 77–109, 118–138
- **Issue:** Unlike `ShaiyaGrassRenderer` (which scales draw distance by `QualitySettings.GetQualityLevel()` to `45 m / 60 m / 96 m`), `WorldVaniEffectManager` uses a fixed `Distance = 160f` (`11 × 11 = 121` cells scanned on every sub-pixel camera move/orbit) with no cap on simultaneously active `PcCombatEffectPlayer` instances. In dense regions of Map 2 (`27,161` placements), low-end mobile devices can still spawn and tick hundreds of dynamic-mesh VFX players at once.
- **Recommendation:** Scale `Distance` by quality tier (e.g., Low `60 m`, Medium `100 m`, High `160 m`), skip `RefreshVisible()` unless camera position/rotation moved past a small threshold, and cap active players (prioritizing nearest placements).
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: added quality-tiered `DrawDistanceForTier` (`60f`/`100f`/`160f`) and `ActiveCapForTier` (`24`/`48`/`96`), `0.25 m` / `1.5°` camera deadzone before `RefreshVisible()`, and nearest-first candidate sorting to enforce the active cap (`Assets/Scripts/Combat/WorldVaniEffectManager.cs:21-40,109-167`). Test: `Assets/Tests/PlayMode/Combat/MapPerformanceTests.cs::WorldVaniManagerRespectsActiveBudgetCapAndQualityDistance` (passed; 10/10 PlayMode green).

#### Finding #8

- **Finding:** Performance / Edge Case — `LocalArt.Load` guards index parsing with `Paths.Count == 0` instead of a dedicated `_indexed` flag
- **File:** [`shaiya-mobile/Assets/Scripts/Data/LocalArt.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Data/LocalArt.cs#L16-L55)
- **Line:** 16–17, 44–55
- **Issue:** `if (Paths.Count == 0)` re-reads and splits the 255 KB `LocalArtIndex.txt` on every `LocalArt.Load<T>` call if `LocalArtIndex.txt` is missing or contains only `.prefab` entries (which populate `Prefabs`, leaving `Paths.Count == 0`).
- **Recommendation:** Add `private static bool _indexed;` (reset to `false` in `Reset()`) and check `if (!_indexed)` before loading `LocalArtIndex`.
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: added `private static bool _indexed;` (reset in `Reset()`) to guard `LocalArtIndex` loading instead of `Paths.Count == 0` (`Assets/Scripts/Data/LocalArt.cs:19,31,46-48`). Test: `Assets/Tests/EditMode/Art/MobilePerformanceTests.cs::LocalArtUsesDedicatedIndexedFlagInsteadOfPathsCount` (passed; 23/23 targeted EditMode green).

### LOW

#### Finding #9

- **Finding:** Domain Reload Discipline — `WorldBootstrap._mainCamera` static field lacks explicit `SubsystemRegistration` reset
- **File:** [`shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs`](file:///Users/johnlloyd/Desktop/project/Shaiya%20Server/shaiya-mobile/Assets/Scripts/Combat/WorldBootstrap.cs#L91-L99)
- **Line:** 91–99
- **Issue:** `.agents/rules/conditional/mobile-game.md` §2.F requires resetting static fields via `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]` when Domain Reload is disabled. While Unity's fake-null `== null` check handles destroyed cameras, explicitly clearing `_mainCamera = null` avoids holding a stale managed wrapper across Play sessions.
- **Suggestion:** Add `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] private static void ResetStaticCameraCache() => _mainCamera = null;`.
- **Resolution:** ✅ FIXED — 2026-12-14, /webkit-fix: added `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)] private static void ResetStaticCameraCache() => _mainCamera = null;` (`Assets/Scripts/Combat/WorldBootstrap.cs:93-94`). Test: `Assets/Tests/EditMode/Art/MobilePerformanceTests.cs::StaticRuntimeCachesResetOnSubsystemRegistration` (passed; 23/23 targeted EditMode green).

### INFO

- **Observation:** Pre-existing: `Assets/Art/Generated/Local/Cosmetics/Models/AbyssalDragonSword.prefab` and `AbyssalDragonDualBlade.prefab` contain 2 dangling asset GUID references predating T00024.
- **Observation:** Pre-existing: `CosmeticAuraTests` (1 test) and `CosmeticLibraryBuilderTests` (2 tests) fail because commit `3a4dbc4` removed `galeria` and `core:effect:AbsortionAura` from `Assets/StreamingAssets/Data/cosmetics.json` on 2026-12-07 (prior to T00024).
- **Observation:** Not reviewed: ~676 `.meta` import-setting diffs, binary/serialized Unity assets (`*.unity`, `*.prefab`, `*.asset`, `*.png`, `*.spriteatlasv2`), and carried-over `T00022` feature files outside the T00024 performance fix scope (`DungeonMapBuilder.cs`, `AuctionHouseTextureImporter.cs`, `ModernPbrMaterialUpgrader.cs`, `AuctionShorelineTerrain.cs`, `AuctionTreeClimbMotor.cs`, `ShaiyaAuctionHubEnhancer.cs`, `WorldPropRotation.cs`, `ShaiyaVaniReader.cs`, `GameDatabase.cs`, `PlayerLocomotion.cs`, `ShaiyaPcHudStyler.cs`, `GameClient.cs`, `PacketSerializer.cs`, `WorldState.cs`, `tools/DevServer/*.py`, `tools/asset-extractor/*`).

---

## Positive Feedback

- `EntityMeshLoader.cs:449-453` disables `updateWhenOffscreen` on every valid `SkinnedMeshRenderer` while preserving a safe finite/non-zero bounds fallback for malformed rigs — prevents off-screen culling pops without sacrificing the CPU skinning win.
- `MobileContentBake.cs:54` explicitly preserves `isReadable = true` on `Capes/` and `A8_flyingtree.asset` (the exact meshes read on CPU by `PcCapeClothSimulator` and `AuctionTreeClimbMotor`) while compressing all 7,881 other generated meshes, backed by `MobilePerformanceTests.RuntimeMeshReadersRetainCpuVertices`.
- `GeneratedAssetSharing.cs:187-196` double-checks rewritten YAML and `AssetDatabase.GetDependencies` before deleting any deduplicated `.anim`/`.png`/`.mat` file — verified 0 new dangling GUIDs across 9,643 YAML files after removing 5,926 duplicate assets.
- `ShaiyaGrassRenderer.cs:93-96,174` and `ShaiyaDayNightCycle.cs:179-180,513-516` tie draw distance, shadow receiving, and dynamic point-light caps cleanly to `QualitySettings.GetQualityLevel()` (`Low`/`Medium`/`High`), directly serving mobile GPU budgets.
- `BuilderActivationTests`, `MobilePerformanceTests`, and `MapPerformanceTests` encode the core performance invariants (menu-only builders, external HUD textures, single VANI manager pooling, map-transition unloading, streaming audio, no raw `.dds` in Addressables) as executable EditMode and PlayMode regression tests.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** None — all CRITICAL, HIGH, MEDIUM, and LOW findings are closed (after fix pass v1.2).

<!-- Run history -->
- v1 — 2026-12-14 — initial — CHANGES REQUIRED
- v1.1 — 2026-12-14 — fix pass: Findings #1–#4 fixed — APPROVED WITH COMMENTS (after fix pass v1.1)
