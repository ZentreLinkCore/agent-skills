# Ticket Summary — Performance Optimization and Resource Reusability

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00024 (shaiya-mobile) |
| Feature | Performance Optimization and Resource Reusability |
| Branch | `T00024` (base `f9574e1`, pushed at `cf65dbf`) |
| Spec | None — performance investigation ticket (allocated as `T00024` because `T00022` holds *Complete World Map, Teleportation & Portal System*) |
| Plan | None — tracked via `investigation.md` §7 Fix Plan (11/12 steps done) |
| Summary Run | v1 — 2026-12-14 — initial |
| Sources | `investigation.md` v1.1, `code-review.md` v1.2, `git diff f9574e1...cf65dbf` |

---

## 1. Feature Purpose

Eliminate severe Unity Editor stalls (`32.26 s` cold open, `18.05 s` initial refresh, `5.18–8.68 s` domain reload, `6,112` serialized-file reload storm) and in-game CPU/GPU/memory bottlenecks (`54,322` active VFX MonoBehaviours on Map 2, `482,227` peak loaded objects / `2.31 GB` map-unload stalls, `8.7 GB` / `111,443`-file `Assets/` bloat, single `High` mobile URP tier) across `shaiya-mobile` (`investigation.md` v1.1 §1, §3). Six proven architectural and pipeline root causes were fixed in dependency order and hardened across two code-review fix passes (`investigation.md` v1.1 §9; `code-review.md` v1.1, v1.2).

## 2. Status

- **Investigation:** ✅ ROOT CAUSE CONFIRMED (`PARTIALLY COMPLETED` after fix pass v1.1 — 11/12 Fix Plan steps applied and verified in EditMode `185/185` affected and PlayMode `6/6`; physical Android/iOS APK rebuild & on-device profiling pending) (`investigation.md` v1.1 §1, §7, §9).
- **Code Review:** ✅ APPROVED (after fix pass v1.2 — 0 CRITICAL, 0 HIGH, 0 MEDIUM, 0 LOW open; `READY TO MERGE`; verified by `23/23` targeted EditMode and `10/10` PlayMode tests in pass v1.2) (`code-review.md` v1.2 Summary, Final Recommendation).
- **Verify:** Not run — investigation ticket with no `spec.md` (`investigation.md` v1.1 Metadata).
- **Waiting on:** Manual Android/iOS Addressables + APK rebuild and on-device FPS/RAM/GPU Profiler capture (`investigation.md` v1.1 §7 Step 12, Verification Checklist #5).

## 3. Files Changed

Branch `T00024` (`f9574e1...cf65dbf`) contains **643 added** and **778 modified** tracked files (`0` deleted tracked files; bulk `.gitignore`d asset removals under `Assets/Art/Generated/` and `Assets/Resources/` reduced disk footprint by `3.68 GB` / `10,656` files, `investigation.md` v1.1 §9).

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `Assets/Editor/AssetPipeline/{NpcArtBuilder,MountArtBuilder,CapeBuilder,CostumeAndWingBuilder,CustomWeaponSkinBuilder}.cs`, `Assets/Editor/World/TerrainBuilder.cs` | M | editor | Remove automatic `[InitializeOnLoadMethod]` / `playModeStateChanged` rebuild hooks (`investigation.md` §7 Step 2) | planned + changed |
| `Assets/Editor/EditorTools.asmdef` | A | editor | Isolate loose root Editor scripts out of `Assembly-CSharp-Editor` (`investigation.md` §7 Step 3) | planned + changed |
| `Assets/Editor/HudAssetMigration.cs`, `Assets/Editor/{HudStyleBuilder,ScaffoldBuilder}.cs`, `Assets/Scenes/{Bootstrap,World}.unity`, `Assets/Art/UI/MobileHud.spriteatlasv2` | A / M | editor / scene | Strip embedded raw `Texture2D` YAML from scenes, encode non-readable transient textures via RT blit, pack HUD SpriteAtlasV2 (`investigation.md` §7 Step 4; `code-review.md` v1.2 #6) | planned + changed |
| `Assets/Scripts/Combat/WorldVaniEffectManager.cs`, `Assets/Editor/World/NativeWorldEffectsBuilder.cs`, `Assets/Scripts/Combat/{LoopingCosmeticAura,ShaiyaSkyAndEffects,PcCombatEffectPlayer}.cs` | A / M | runtime / editor | Replace up to 54,322 per-node world VANI MonoBehaviours with single spatially gridded pooled manager with null-safe playable check, quality-tiered distance/active cap, and camera deadzone (`investigation.md` §7 Step 5; `code-review.md` v1.1 #4, v1.2 #7) | planned + changed |
| `Assets/Scripts/Combat/{MapRuntimeCatalog,MapRuntimeLoader,WorldMapInstance}.cs`, `Assets/Resources/WorldMaps/MapRuntimeCatalog.asset`, `Assets/Scripts/Data/LocalArt.cs`, `Assets/Resources/LocalArtIndex.txt` | A / M | runtime / data | Switch map catalog from direct refs to Addressable keys, defer handle release until after `Destroy`, key `LocalArt` cache by `(path, Type)` with `_indexed` flag (`investigation.md` §7 Step 6; `code-review.md` v1.1 #2, #3, v1.2 #8) | planned + changed |
| `Assets/Editor/AssetPipeline/AddressablesGroupSetup.cs` | M | editor | Isolate shared Addressables dependencies (`CheckBundleDupeDependencies.FixIssues`, `PackTogether` + `LZ4`) preventing 13,916-asset / 6.02 GB bloat (`code-review.md` v1.1 #1) | changed, not planned (code-review #1) |
| `Assets/Editor/AssetPipeline/{GeneratedAssetSharing,MobileAssetImport,MobileContentBake,SharedAnimatorBuilders}.cs`, `Assets/Editor/AssetPipeline/{TextureImportPostprocessor,MonsterArtBuilder,ArmorSetBuilder,CharacterAnimationImporter,CosmeticLibraryBuilder}.cs`, `Assets/Scripts/Entities/EntityMeshLoader.cs` | A / M | editor / runtime | Deduplicate `.anim`/`.png`/`.mat`, share base `AnimatorController`s + overrides, compress non-readable meshes, convert raw `.dds` to `.png`, enable streaming mipmaps, disable `updateWhenOffscreen` on valid bounds (`investigation.md` §7 Steps 7–9) | planned + changed |
| `ProjectSettings/{QualitySettings,EditorSettings}.asset`, `Assets/Settings/{URP-Mobile-Low,URP-Mobile-Medium,WorldSkillGlow}.asset`, `Packages/{manifest,packages-lock}.json`, `.gitignore`, `CHANGELOG.md` | A / M | config | Add Low/Med/High mobile quality tiers & URP assets, enable SpriteAtlasV2, drop 4 unused UPM packages, bump `CHANGELOG.md` (`0.12.0`) (`investigation.md` §7 Steps 3, 8, 10) | planned + changed |
| `Assets/Scripts/UI/Screens/GlassBackdrop.cs`, `Assets/Scripts/Combat/{ShaiyaDayNightCycle,ShaiyaGrassRenderer,WorldBootstrap}.cs` | M | runtime | Fix per-frame canvas dirtying, RT/material leaks, atmosphere throttling, event-gated weapon glow, and `SubsystemRegistration` static cache resets (`investigation.md` §7 Step 11; `code-review.md` v1.2 #5, #9) | planned + changed |
| `Assets/Tests/EditMode/Art/{BuilderActivationTests,MobilePerformanceTests,MonsterControllerRepairTests}.cs`, `Assets/Tests/PlayMode/Combat/MapPerformanceTests.cs`, `Assets/Tests/EditMode/Tests.EditMode.asmdef` | A / M | tests | Regression tests for menu-only builders, asset/mesh/audio/Addressables invariants, static resets, HUD migration, map unloading, `LocalArt`, and VANI culling/caps (`investigation.md` §9; `code-review.md` v1.1, v1.2) | planned + changed |
| Carried-over `T00022` world/Auction House files (`AuctionHouseTextureImporter`, `ModernPbrMaterialUpgrader`, `DungeonMapBuilder`, `AuctionShorelineTerrain`, `AuctionTreeClimbMotor`, `ShaiyaAuctionHubEnhancer`, `WorldPropRotation`, `ShaiyaVaniReader`, `AuctionHouseVisualTests`, networking/UI/entity files) and ~676 `.meta` / generated art/scene asset diffs | A / M | mixed | Carried over from uncommitted `T00022` working tree on the same repo prior to `T00024` branch creation (`code-review.md` v1.2 INFO; `git diff f9574e1...cf65dbf`) | changed, not planned |

## 4. Architecture Decisions

- **Menu-only Editor builders:** All 6 asset/terrain builders are opt-in `[MenuItem]` actions rather than `[InitializeOnLoadMethod]` / `playModeStateChanged` hooks, eliminating the 6,112-file reload storm (`investigation.md` v1.1 §5 Phase A, §9).
- **Single spatially gridded VANI manager:** Replaced up to 54,322 per-node `PcCombatEffectPlayer` + `LoopingCosmeticAura` GameObjects with one `WorldVaniEffectManager` using a `32 m` grid, per-catalog pooling, quality-tiered draw distance (`60 / 100 / 160 m`), active player cap (`24 / 48 / 96`), and `0.25 m` / `1.5°` camera deadzone (`investigation.md` v1.1 §5 Phase B; `code-review.md` v1.1 #4, v1.2 #7).
- **Key-based single-map Addressables residency:** `MapRuntimeCatalog` stores Addressable string keys rather than direct `TerrainData`/`PropsPrefab` refs, `LocalArt` resolves legacy keys to local Addressables keyed per scene by `(Path, AssetType)`, and `MapRuntimeLoader` defers `Addressables.Release` until after `Destroy` + `yield return null` (`investigation.md` v1.1 §5 Phase C; `code-review.md` v1.1 #2, #3, v1.2 #8).
- **Automatic Addressables duplicate-dependency isolation:** `AddressablesGroupSetup.IsolateSharedDependencies()` runs `CheckBundleDupeDependencies.FixIssues(settings)` with `PackTogether` + `LZ4` at the end of `RegisterLocalArt()` and `ConfigureWorldMaps()`, keeping Android bundles at `971.5 MB` instead of `6.02 GB` (`code-review.md` v1.1 #1).
- **Offline asset deduplication and shared animators:** `GeneratedAssetSharing` deduplicates curve-identical `.anim` clips (`-2.23 GB`), byte-identical `.png`s, and identical `.mat` files; `SharedAnimatorBuilders` replaces per-entity controllers with shared base controllers + `AnimatorOverrideController`s (`investigation.md` v1.1 §5 Phase D, §9).
- **Tiered mobile URP & quality profiles:** Separated `Low` (`URP-Mobile-Low`), `Medium` (`URP-Mobile-Medium`), and `High` quality levels, disabling HDR/MSAA/bicubic bloom on Low/Med and tying grass, atmosphere lights, and VANI draw distances/caps to `QualitySettings.GetQualityLevel()` (`investigation.md` v1.1 §5 Phase E; `code-review.md` v1.2 #7).

## 5. Important Constraints

- **Domain Reload disabled (`m_EnterPlayModeOptions: 1`):** Every new static runtime cache or reference (`LocalArt`, `GlassBackdrop`, `WorldBootstrap`, etc.) must reset via `[RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]` (`code-review.md` v1.2 #5, #8, #9).
- **Addressables group setup:** Any change to `AddressablesGroupSetup` must preserve `IsolateSharedDependencies()` (zero duplicate bundle dependencies) and convert raw `.dds` textures to `.png` (`MobileContentBake.ConvertLocalDdsToPng`) before Addressables build (`code-review.md` v1.1 #1; `MobilePerformanceTests.AddressablesIsolatesSharedDependencies`, `LocalIndexPreservesEveryAddress`).
- **CPU-readable mesh whitelist:** Generated `.asset` meshes stay `isReadable = false` with `Medium` compression except `Capes/` and `A8_flyingtree.asset` (17 meshes read on CPU by `PcCapeClothSimulator` and `AuctionTreeClimbMotor`) (`investigation.md` v1.1 §9; `code-review.md` v1.2 Positive Feedback).
- **No scene-embedded raw textures:** `Bootstrap.unity` and `World.unity` must not serialize raw `Texture2D` YAML; `HudAssetMigration.Persist()` encodes both readable and non-readable transient textures into imported PNGs (`investigation.md` v1.1 §7 Step 4; `code-review.md` v1.2 #6).
- **LocalArt cache keying & indexing:** `LocalArt` must cache handles by `(Path, Type)` (never `path` alone) and guard index parsing with `_indexed` rather than `Paths.Count == 0` (`code-review.md` v1.1 #3, v1.2 #8).
- **Map transition handle lifecycle:** `MapRuntimeLoader` must release overwritten/failed handles in `LoadLocal<T>` and defer `Addressables.Release` in Play Mode until after `Destroy` settles (`yield return null`), flushing `_pendingReleases` in `OnDestroy()` (`code-review.md` v1.1 #2).
- **Pre-existing unrelated test failures & dangling refs:** `CosmeticAuraTests` (1) and `CosmeticLibraryBuilderTests` (2) fail due to pre-T00024 commit `3a4dbc4` (`cosmetics.json`), and `AbyssalDragonSword.prefab` / `AbyssalDragonDualBlade.prefab` carry 2 pre-existing dangling GUIDs (`investigation.md` v1.1 §9; `code-review.md` v1.2 INFO).

## 6. Open Items

- **Physical Android/iOS APK rebuild & on-device profiling:** Rebuild Android/iOS Addressables + APK manually and measure on-device FPS (60 FPS / 30 FPS battery saver), RAM, GPU draw calls, `GC.Alloc`, and final APK size vs `917 MB` baseline (`investigation.md` v1.1 §7 Step 12, Verification Checklist #5, §9).

**Optional, not scheduled:** None (all 9 code-review findings `#1`–`#9` are `✅ FIXED`).

## 7. Future Improvements

- **Split monolithic runtime classes & `Combat.asmdef` (`31,044 LOC`):** Modularize `WorldBootstrap.cs` (`5,873 LOC`), `ShaiyaPcInventoryModal.cs` (`3,488 LOC`), `ShaiyaSkyAndEffects.cs` (`2,708 LOC`), `ShaiyaPcHudStyler.cs` (`2,683 LOC`), and `ItemMallCard.cs` (`2,468 LOC`) via `/webkit-refactor` (`investigation.md` v1.1 §8).
- **Relocate `shaiya-mobile/tools/` (`8.6 GB`) and migrate `StreamingAssets/UI/ShaiyaPc/` (`106 MB`):** Move external extraction staging out of the Unity workspace and migrate raw runtime-decoded PC UI PNGs to compressed Sprite Atlases / Addressables (`investigation.md` v1.1 §8).
- **Resolve pre-existing `cosmetics.json` test drift & 2 dangling AbyssalDragon prefab GUIDs:** Reconcile `CosmeticAuraTests`/`CosmeticLibraryBuilderTests` with commit `3a4dbc4` and clean the 2 dangling GUIDs in `AbyssalDragonSword.prefab` / `AbyssalDragonDualBlade.prefab` (`code-review.md` v1.2 INFO).
- **Finish unrelated `T00022` world content items:** MAni playback, DE Obelisk/Lua encounter chain, and missing Essentials WLDs 98/99/110 remain tracked under `T00022` (`investigation.md` v1.1 §8).

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [investigation.md](./investigation.md) | v1.1 (2026-12-14) | ✅ ROOT CAUSE CONFIRMED (`PARTIALLY COMPLETED` — 11/12 steps done) | Full pre/post baseline metrics table (§9), 6 root causes + evidence (§3), and open device profiling checklist (§7) |
| [code-review.md](./code-review.md) | v1.2 (2026-12-14) | ✅ APPROVED (`READY TO MERGE`; 9/9 findings closed) | Exact file:line details and regression test references for Findings #1–#9 and pre-existing INFO observations |

<!-- Run history -->
