# Shaiya Mobile cleanup and optimization

## Metadata

| Field | Value |
| --- | --- |
| Ticket | Standalone cleanup |
| Branch | `refactor/mobile-project-cleanup` |
| Refactor Goal | Reduce local and player asset size while preserving client behavior and Shaiya Core data. |
| Source | Full-project cleanup request |
| Refactor Date | 2026-12-07 |
| Refactor Run | v1 |

## 1. Summary

### Refactor Status

⚠ Preserved with unverified areas. The compared Unity suites found no new failures. Device playthroughs and live Shaiya Core validation remain unverified.

The cleanup removes or reduces 51,259,780 bytes of entries present in the previous Android package. The fresh Android validation APK is 871,207,667 bytes, down 90,599,049 bytes from the last local APK. About 1.14 GB of files were removed from the live project, mostly regenerable build output. The four JSON exports still occupy space under `tools/` and are excluded from Unity's `StreamingAssets` packaging.

## 2. Scope

- Inventoried 33,447 Unity asset files, including 361 C# files, 9,066 PNGs, 71 WAVs, 3,367 animation clips, 580 controllers, 4,948 prefabs, 4 scenes, and 7,644 materials. The scan covered shaders, meshes, managed and native plugins, settings, offline tools, packages, and generated output.
- Cross-checked Unity GUIDs and package dependencies, build scenes, Addressables catalog entries and build layout, `Resources`, `StreamingAssets`, serialized object references, and runtime filename and ID lookups.
- The prior Android build report attributes 84.9% of uncompressed user assets to textures. Its APK contains a 266 MB CharacterArt bundle, and the separately generated Addressables layout and player report share 1,296 asset paths. This overlap includes character animations and materials used through both loading paths.

## 3. What Moved Where

| Before | After | Why |
| --- | --- | --- |
| `Assets/StreamingAssets/Data/{items,mobs,products,skills}.json` | `tools/data-extractor/exports/` | The offline tools use these exports. The client reads game definitions from `gamedefs.db`. All four files moved byte for byte and the exporter and consumers now use the new location. |
| `Assets/Scripts/Data/Models/ShopDef.cs` | `Assets/Scripts/Data/Models/ShopItemEntry.cs` | Removed the unreferenced `ShopDef` class. The merchant path still uses `ShopItemEntry`. Kept its asset GUID with the renamed source. |
| Offline .NET `bin/` and `obj/` directories under six tool or test projects | Regenerated on build | Each directory was Git-ignored and contained only generated files. |
| 229 stale files in Unity's generated Android Gradle staging directory | Regenerated from the current streaming assets | The old copies matched the previous APK and their sources had been removed from `StreamingAssets`. The open editor had no active Android build. |
| `Library/Bee/Android/Prj/IL2CPP/Gradle/launcher/build/outputs/apk/debug/launcher-debug.apk` | Root `shaiya-eternal-reign.apk` keeps the same build | Compared the full 961,806,716-byte APKs before deleting the cached copy. |

## 4. Duplication Removed

| Removed Copy | Replaced By | Coverage Check |
| --- | --- | --- |
| 225 per-item HD item PNGs, 27,430,627 bytes | Existing `icons_hd_cells` files | Computed the loader's exact atlas and cell for every candidate. Confirmed byte equality, equivalent importer metadata, baseline APK presence, and zero serialized references to the removed copies. Unique overrides retain precedence. |
| Repeated sprites and textures for the same atlas cell | One cached sprite per atlas type and cell | Unity regression verifies two item keys share the same sprite. HUD display textures and HD overrides release their CPU-side copies. Readable atlases still supply pixels for upscaling. |
| 203 larger PNG encodings, 1,918,242 bytes saved | Losslessly recompressed copies with the same paths | Compared the inflated scanlines and all non-image-data chunks for every changed file. |

## 5. Regression Evidence

| Check | Command | Before | After |
| --- | --- | --- | --- |
| Focused Unity EditMode suite | Unity 6000.6.8f1 `-runTests -testPlatform EditMode -testFilter 'PcHudLayoutTests\|ItemSlotTests\|GameDatabaseT00008Tests\|PcCombatEffectsTests\|ScreenPrefabTests\|WorldSceneTests\|CharacterDaisPreviewTests\|CreatureArtLoadingTests\|CosmeticEquipmentTests\|SkillSystemParityTests'` | 167 passed, 14 failed, 1 graphics skip | 168 passed, the same 14 failed, 1 graphics skip. The new sprite reuse test and updated HUD texture assertion passed. |
| Full Unity PlayMode suite | Unity 6000.6.8f1 `-batchmode -buildTarget Android -runTests -testPlatform PlayMode` with graphics and local sockets | 211 passed, 37 failed, 3 skipped | All 251 outcomes match the baseline by test name. Frame-budget, world VFX, world transitions, and network flow tests passed. The three live demo tests reported a port conflict. |
| DevServer | `python3 -m unittest discover -s tools/DevServer -p 'test_*.py'` with local sockets | 135 passed, 4 local socket permission errors under sandbox | 139 passed with local sockets enabled |
| Data extraction | `dotnet build tools/data-extractor/data-extractor.csproj --no-restore --nologo` | Existing extractor | Build succeeded with zero warnings and errors. The original and updated skin registration scripts wrote identical outputs in isolated data copies. |
| Static game definitions | Export byte comparisons and SQLite `PRAGMA quick_check` | 4 exports and bundled SQLite present | All exports match byte for byte. The bundled database and cosmetics catalog match the baseline. `quick_check` returned `ok`. |
| Static serialized references | Compare Unity asset GUIDs, package GUIDs, set of unresolved serialized references, and orphan `.meta` files | 8 unresolved GUIDs, zero duplicate GUIDs and orphan `.meta` files | Same unresolved GUIDs. Zero duplicate GUIDs and orphan `.meta` files. |
| Unity scene and prefab inspection | Unity 6000.6.8f1 `-executeMethod CleanupVerification.VerifyAndBuild` in the isolated copy | Baseline source links contain the same asset GUIDs | Loaded all 4 scenes and all 4,948 prefabs. Zero missing scripts. Four unresolved object references in `AbyssalDragonSword.prefab` and `AbyssalDragonDualBlade.prefab` point to mesh and material GUIDs already absent in the baseline. |
| Android build and package | Unity 6000.6.8f1 `BuildPipeline.BuildPlayer`, Gradle `--offline :launcher:assembleDebug`, and Android SDK `apksigner verify` | 961,806,716 bytes | 871,207,667 bytes. Archive integrity and v2 signature verified. All four offline exports and 225 duplicate icon paths are absent. All recompressed PNGs, exact icon fallbacks, SQLite, cosmetics, item map, and Addressables payload are present. |

- **API payloads** — No network contracts changed. The DevServer tests passed.
- **Baseline issues** — The 14 matching EditMode failures cover World HUD layout and wiring, character selection previews, mount rays, and a missing fallback icon assertion. PlayMode baseline failures include fixture setup errors for input and HUD tests, combat timing assertions, and mall data expectations. The standalone `DataBridge.Tests` project already fails to compile because its linked sources require Unity assemblies. Unity's database tests and the independent data comparison exercised the relevant paths.
- **Test scope** — The full EditMode baseline run was stopped after repeated test asset rebuilds exceeded the five-minute test budget. The same focused suite ran to completion before and after.
- **Unverified areas** — Physical Android and iOS playthroughs, on-device profiling, and a live Shaiya Core session. Network behavior was exercised by local DevServer and Unity PlayMode tests.

## 6. Files Changed

- **Modified** — `ShaiyaItemIconLoader.cs`, `ShaiyaPcHudStyler.cs`, `ItemSlotTests.cs`, `PcHudLayoutTests.cs`, `DataParityTests.cs`, the three data extraction and maintenance tools, and the README.
- **Moved** — Four JSON exports and the surviving merchant model with its `.meta`.
- **Removed** — The `ShopDef` class, four Unity `.meta` files for the relocated exports, 225 redundant generated PNGs with their paired `.meta` files, the ignored .NET outputs, the stale Gradle entries, and the duplicate cached APK listed above.
- **Local generated assets** — The 225 removals and 203 PNG changes under `Assets/StreamingAssets/UI/` are in this workspace. That directory is Git-ignored. The verified removal and compression manifests and copies of the original PNGs are in `/private/tmp/shaiya-cleanup.GoiHTC/`.

## 7. Deliberately Not Done

- The initial byte comparison found 787 duplicate groups with 251 MB of possible redundant source bytes. Many character, mount, weapon, and effects textures have different GUIDs and are used by generated materials or bundles. Rewiring those would require verifying the asset generators and both loading paths.
- All 71 audio clips already use Vorbis and account for about 832 KB in the prior build report. Eight groups have identical source audio under different runtime cue names. Those names are part of the cue table or generated event paths.
- The Unity package and native plugin audit found editor tooling and platform-specific dependencies, including SQLite and the iOS keychain bridge. Those support asset authoring, testing, or deployment. The 2D Tilemap package had no serialized or code consumers in the scan and can be evaluated separately for editor workflow impact.
- Seven missing `.meta` entries are hidden generated marker files. The eight pre-existing unresolved GUIDs include two Addressables group identifiers, three build or TMP configuration references, and three references in the Abyssal cosmetic prefab or weapon model data. The cleanup did not rely on those assets for removal decisions.
- The active Unity importer and editor caches were excluded from bulk deletion. The source staging trees feed the asset generators, and the exported APKs identify distinct builds. The cleanup targeted only confirmed duplicates in Android build staging.

<!-- Run history -->
