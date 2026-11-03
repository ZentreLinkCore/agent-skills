# Touched Files — 3D Asset Pipeline & Character Visuals

| Field | Value |
| --- | --- |
| Ticket | T00004 (shaiya-mobile) |
| Context Run | v1.0 — 2026-10-25 |

Paths assume the Unity project sits at the **repository root**, matching T00001–T00003. Unresolved — see `context.md` §6; if `/webkit-specify` places the project in `shaiya-mobile/`, every row gains that prefix.

## 1. Modify

None. No Unity project, art folder or conversion tool exists: `Assets/`, `Assets/Art/`, `tools/asset-converter/` all checked → `ABSENT`. The URP render pipeline asset this ticket's materials bind to is a T00002 Create candidate, so T00004 must be sequenced after it.

## 2. Create (candidate)

| Path | Why nothing existing fits | Search run |
| --- | --- | --- |
| `tools/asset-extractor/` | Unpacks `data.sah`/`data.saf` to a staging folder and writes a manifest; no extraction code exists | `find . -maxdepth 4 -iname '*.3dc'` → no match |
| `tools/asset-converter/Shaiya3dcReader.cs` | Parses the `.3DC` mesh binary into vertices, normals, UVs and bone weights | `find . -maxdepth 4 -iname '*.3dc'` → no match |
| `tools/asset-converter/ShaiyaAniReader.cs` | Parses `.ANI` keyframe animation into clip data | `find . -maxdepth 4 -iname '*.ani'` → no match |
| `tools/asset-converter/TextureConverter.cs` | Normalises client textures to ASTC-ready source formats | `find . -maxdepth 4 -iname '*.dds'` → no match |
| `tools/asset-converter/manifest.json` | Records archive revision and extracted entries so re-runs are reproducible | `Test-Path tools/asset-converter` → False |
| `Assets/Editor/AssetPipeline/MeshImportPostprocessor.cs` | Applies mobile mesh import settings (compression, read/write off, optimisation) on import | `Test-Path Assets/Editor` → False |
| `Assets/Editor/AssetPipeline/TextureImportPostprocessor.cs` | Forces ASTC on Android/iOS with ETC2 fallback per platform | `Test-Path Assets/Editor` → False |
| `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` | Assembles mesh + rig + clips + material into a race prefab repeatably | `Test-Path Assets/Editor` → False |
| `Assets/Editor/AssetPipeline/AssetPipeline.Editor.asmdef` | Editor-only assembly, excluded from player builds | `Test-Path Assets/Editor` → False |
| `Assets/Art/Models/Characters/` | Converted race meshes | `Test-Path Assets/Art` → False |
| `Assets/Art/Animations/Characters/` | Converted animation clips | `Test-Path Assets/Art` → False |
| `Assets/Art/Textures/Characters/` | Converted character textures | `Test-Path Assets/Art` → False |
| `Assets/Art/Materials/URP-MobileLit-Character.mat` | Shared URP Mobile Lit material with GPU instancing enabled | `Test-Path Assets/Art` → False |
| `Assets/Prefabs/Characters/Human.prefab` | Human race prefab (`HU` in server data) | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/Characters/Elf.prefab` | Elf race prefab (`EL`) | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/Characters/Vail.prefab` | Vail race prefab (`BA`) | `Test-Path Assets/Prefabs` → False |
| `Assets/Prefabs/Characters/Deatheye.prefab` | Deatheye race prefab (`DE`) | `Test-Path Assets/Prefabs` → False |

Every new asset also ships its generated `.meta` file; the `shaiya-mobile.yml` version step explicitly warns that `.meta` files must match added or moved assets ([.agents/config/shaiya-mobile.yml:26-28](file:///C:/ShaiyaServer/.agents/config/shaiya-mobile.yml#L26-L28)). `.meta` files are not listed row by row.

## 3. Reuse (read-only)

| Path | What it provides | Why it fits |
| --- | --- | --- |
| `Shaiya Core Client/data.sah` | 1,202,576-byte archive index, `SAH\0` magic at offset 0 | The entry table every extraction must read — `xxd` of first 64 bytes |
| `Shaiya Core Client/data.saf` | 3,373,395,178-byte packed payload: all meshes, animations, textures and icons | The only source of client artwork in the repository — `ls -la "Shaiya Core Client/data.saf"` |
| `Tools/SahEditor v2.22.exe` | Unpacks and repacks the `.sah`/`.saf` pair | Existing extraction tool — reuse before writing one — [Tools/](file:///C:/ShaiyaServer/Tools/) |
| `Tools/Shaiya File Converter V2.exe` | Converts Shaiya binary art formats (147 MB) | Existing converter — evaluate before reverse-engineering `.3DC`/`.ANI` — [Tools/](file:///C:/ShaiyaServer/Tools/) |
| `Tools/shStudio 8.exe` | Shaiya model/scene viewer | Visual ground truth for verifying a converted mesh — [Tools/](file:///C:/ShaiyaServer/Tools/) |
| `Server Files/PSM_Client/Bin/Data/Map.ini` | `HU`/`EL`/`BA`/`DE` start positions; `MapCount = 82` | Confirms the four race prefabs and the world's scale — [Server Files/PSM_Client/Bin/Data/Map.ini:29-33](file:///C:/ShaiyaServer/Server%20Files/PSM_Client/Bin/Data/Map.ini#L29-L33) |
| `.agents/specs/shaiya-mobile/T00001/spec.md` | `ItemDef.Model`, `MobDef.Model` fields | The id space converted meshes must be addressable by — [.agents/specs/shaiya-mobile/T00001/spec.md:43-44](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/spec.md#L43-L44) |

## 4. Do NOT Touch

| Path | Reason |
| --- | --- |
| `Shaiya Core Client/data.saf`, `data.sah`, `data.sah.bak` | Source archives are read-only: repacking or truncating them destroys the only copy of the artwork |
| `Shaiya Core Client/` (everything else) | Legacy desktop client binaries and configuration: reference only |
| `Tools/`, `tools/` | Vendored third-party executables: invoked, never modified or recompiled |
| `Assets/Scripts/Data/**`, `Assets/StreamingAssets/gamedefs.db` | T00001 owns the data bridge — [.agents/specs/shaiya-mobile/T00001/touched-files.md:15-22](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00001/touched-files.md#L15-L22) |
| `tools/data-extractor/` | T00001's MSSQL extraction CLI — a different tool from this ticket's asset extractor |
| `Assets/Scripts/Input/**`, `Assets/Scripts/Core/**`, `Assets/Settings/URP-*` | T00002 owns the scaffold and render pipeline assets — [.agents/specs/shaiya-mobile/T00002/touched-files.md:24-33](file:///C:/ShaiyaServer/.agents/specs/shaiya-mobile/T00002/touched-files.md#L24-L33) |
| `Assets/Scripts/UI/**`, `Assets/Prefabs/UI/**` | T00003 owns the card UI and its sprite atlases |
| `Server Files/PSM_Client/Bin/` and `Bin/Config/` | Server binaries and production configuration must not be modified |
| `Database/*.bak` | Immutable server reference backups |
| `graphify-out/` | Generated code graph; refreshed with `graphify update .`, never hand-edited |
| `.agents/specs/shaiya-mobile/ROADMAP.md` | Read-only to this skill; a scope change belongs to `/webkit-specify` |
| `Library/`, `Temp/`, `Obj/`, `Build/`, `Builds/`, `Logs/`, `.vs/` | Unity caches and build output: never tracked — [.agents/rules/conditional/mobile-game.md:69-70](file:///C:/ShaiyaServer/.agents/rules/conditional/mobile-game.md#L69-L70) |

## 5. Tests

| Path | Status | Covers |
| --- | --- | --- |
| `tools/asset-converter/tests/Shaiya3dcReaderTests.cs` | new | Header parse, vertex and index counts, bone-weight normalisation, and rejection of a truncated or malformed `.3DC` |
| `tools/asset-converter/tests/ShaiyaAniReaderTests.cs` | new | Keyframe count, clip duration, bone track names, and rejection of a malformed `.ANI` |
| `tools/asset-converter/tests/ManifestReproducibilityTests.cs` | new | The same archive revision extracts to an identical manifest; a changed archive is detected rather than silently merged |
| `Assets/Tests/EditMode/Art/CharacterPrefabBudgetTests.cs` | new | Each race prefab stays within the agreed triangle, bone, material and texture-resolution budget, and has GPU instancing enabled |
| `Assets/Tests/EditMode/Art/TextureCompressionTests.cs` | new | Android and iOS import settings resolve to ASTC with an ETC2 fallback |

Two caveats for `/webkit-specify`: `testing.md` records no Unity Test Framework convention (its tables are PHPUnit and web-frontend only — [.agents/rules/conditional/testing.md:11](file:///C:/ShaiyaServer/.agents/rules/conditional/testing.md#L11)), and the budget test above cannot be written until the mobile budgets in `context.md` §6 are decided.
