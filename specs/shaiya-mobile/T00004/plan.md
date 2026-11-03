# Implementation Plan — 3D Asset Pipeline & Character Visuals

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00004 |
| Feature Name | 3D Asset Pipeline & Character Visuals |
| Specification | `.agents/specs/shaiya-mobile/T00004/spec.md` |
| Based on Spec Version | 1.3 |
| Plan Revision | 5 |
| Created Date | 2026-10-25 |
| Plan Status | Done |

---

## 1. Technical Context

| Aspect | Value |
| --- | --- |
| Project | shaiya-mobile — Unity project root is `shaiya-mobile/` (git remote `ZentreLinkCore/shaiya-mobile`) |
| Backend | .NET 8/9 console tooling under `tools/asset-extractor/` and `tools/asset-converter/`, following the shape of T00001's `tools/data-extractor/` |
| Frontend | Unity 6 LTS, C#, URP; Editor-only tooling under `Assets/Editor/AssetPipeline/` |
| HTTP client | N/A — the pipeline makes no network call |
| State | `manifest.json` (archive revision, entry index) is the pipeline's only persistent state |
| Database conventions | N/A — no table is created. `item_defs.Model` / `mob_defs.Model` (T00001) are read-only references |
| Design system | N/A — this ticket produces 3D art, not UI. The shared material is `Assets/Art/Materials/URP-MobileLit-Character.mat` |
| Reference implementation | `tools/data-extractor/` (T00001 TASK-01) for the CLI shape; `Assets/Settings/URP-Mobile.asset` (T00002) for the render pipeline the materials target |
| Checks | `dotnet build tools/asset-extractor tools/asset-converter` with 0 warnings; Unity console 0 errors |
| Tests | `dotnet test tools/asset-converter/tests/` for the readers; Unity Test Runner EditMode and PlayMode (`Unity.exe -runTests -projectPath shaiya-mobile -testPlatform EditMode` / `-testPlatform PlayMode`) |

---

## 2. Reuse Map

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| Loose `.3DC` / `.ANI` / texture files | `find . -maxdepth 4 -iname '*.3dc' -o -iname '*.ani' -o -iname '*.dds' -o -iname '*.3dp'` | NONE | CREATE extraction — everything is packed in `data.saf` |
| Archive index format | `xxd` first 64 bytes of `Shaiya Core Client/data.sah` → `SAH\0` magic | Standard SAH header confirmed; record layout unverified | CREATE reader — no parser exists in the repository (A-01) |
| Existing extraction tools | `ls -la Tools/` | `SahEditor v2.22.exe`, `Shaiya File Converter V2.exe`, `shStudio 8.exe` — GUI binaries, no documented CLI | CREATE — a manual GUI step cannot be re-run reproducibly or asserted (D-02); TASK-00 probes for a CLI first (D-11) |
| Race identity | `Server Files/PSM_Client/Bin/Data/Map.ini:30-33` | `HU`, `EL`, `BA`, `DE` start positions | REUSE — confirms the four prefab families (A-02) |
| CLI tool shape | T00001 `plan.md` TASK-01 | `tools/data-extractor/` | REUSE pattern — same console-tool shape, separate tool |
| URP render pipeline | T00002 `plan.md` TASK-02 | `Assets/Settings/URP-Mobile.asset` | REUSE — materials target this pipeline |
| Model id reference | T00001 `spec.md:43-44` | `item_defs.Model`, `mob_defs.Model` | REUSE (read-only) — naming must let a later ticket resolve these |
| Addressables package | `Packages/manifest.json` (T00002 TASK-01) | Not in the URP template by default | CREATE — added in TASK-01 |
| Mobile budget figures | grep of `.agents/rules/` and `.agents/config/` for triangle/bone/texture limits | NONE | CREATE — fixed by D-07 as revised in spec v1.2 (8,000 triangles, 64 bones, 2 materials, 1024²), recorded in A-03 |

---

## 3. File Change Map

Paths under `tools/` are relative to the Unity project root `shaiya-mobile/`; so are all `Assets/` paths.

| # | Path | Action | Task | Covers |
| --- | --- | --- | --- | --- |
| 1 | `Packages/manifest.json` | Modify | TASK-01 | FR-07 |
| 2 | `.gitignore` | Modify | TASK-02 | FR-07 |
| 3 | `tools/asset-extractor/AssetExtractor.csproj` | Create | TASK-03 | FR-01 |
| 4 | `tools/asset-extractor/ShaiyaArchiveReader.cs` | Create | TASK-04 | FR-01 |
| 5 | `tools/asset-extractor/ManifestWriter.cs` | Create | TASK-05 | FR-01 |
| 6 | `tools/asset-extractor/Program.cs` | Create | TASK-06 | FR-01 |
| 7 | `tools/asset-converter/AssetConverter.csproj` | Create | TASK-07 | FR-02 |
| 8 | `Assets/Scripts/Formats/Shaiya3dcReader.cs` | Create | TASK-08 | FR-02 |
| 9 | `Assets/Scripts/Formats/ShaiyaAniReader.cs` | Create | TASK-09 | FR-03 |
| 10 | `Assets/Scripts/Formats/TextureConverter.cs` | Create | TASK-10 | FR-04 |
| 11 | `tools/asset-converter/BatchRunner.cs` | Create | TASK-11 | NFR-05 |
| 12 | `Assets/Editor/AssetPipeline/AssetPipeline.Editor.asmdef` | Create | TASK-12 | NFR-04 |
| 13 | `Assets/Editor/AssetPipeline/TextureImportPostprocessor.cs` | Create | TASK-13 | FR-04 |
| 14 | `Assets/Editor/AssetPipeline/MeshImportPostprocessor.cs` | Create | TASK-14 | FR-04 |
| 15 | `Assets/Art/Materials/URP-MobileLit-Character.mat` | Create | TASK-15 | FR-05 |
| 16 | `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` | Create | TASK-16 | FR-05 |
| 17 | `Assets/Editor/AssetPipeline/AddressablesGroupSetup.cs` | Create | TASK-17 | FR-07 |
| 18 | `tools/asset-converter/tests/Shaiya3dcReaderTests.cs` | Create | TASK-08 | AC-05, AC-06, AC-07 |
| 19 | `tools/asset-converter/tests/ShaiyaAniReaderTests.cs` | Create | TASK-09 | AC-08, AC-09, AC-10 |
| 20 | `tools/asset-extractor/tests/ShaiyaArchiveReaderTests.cs` | Create | TASK-04 | AC-01, AC-03 |
| 21 | `tools/asset-converter/tests/ManifestReproducibilityTests.cs` | Create | TASK-05 | AC-02, AC-04 |
| 22 | `tools/asset-converter/tests/BatchResilienceTests.cs` | Create | TASK-11 | AC-07, AC-10 |
| 23 | `Assets/Tests/EditMode/Art/TextureCompressionTests.cs` | Create | TASK-13 | AC-11 |
| 24 | `Assets/Tests/EditMode/Art/MeshImportTests.cs` | Create | TASK-14 | AC-12 |
| 25 | `Assets/Tests/EditMode/Art/CharacterPrefabBudgetTests.cs` | Create | TASK-18 | AC-16, AC-17 |
| 26 | `Assets/Tests/EditMode/Art/PrefabAssemblyTests.cs` | Create | TASK-19 | AC-13, AC-14, AC-15 |
| 27 | `Assets/Tests/PlayMode/Art/CharacterPrefabLoadTests.cs` | Create | TASK-20 | AC-19, AC-20 |
| 28 | `tools/asset-extractor/tests/ExtractorFilterTests.cs` | Create | TASK-06 | AC-23 |
| 29 | `Assets/Tests/EditMode/Art/AddressablesGroupSettingsTests.cs` | Create | TASK-17 | AC-24 |
| 30 | `Assets/Scripts/Formats/Formats.asmdef` | Create | TASK-08 | D-14 |
| 31 | `Assets/Scripts/Formats/IsExternalInit.cs` | Create | TASK-08 | D-14 |
| 32 | `Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` | Create | TASK-16 | FR-05, D-13 |
| 33 | `Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs` | Create | TASK-16 | FR-03, D-13 |
| 34 | `Assets/Tests/EditMode/Art/CharacterRigAndClipTests.cs` | Create | TASK-19 | AC-25, AC-26 |
| 35 | `CHANGELOG.md` | Modify | TASK-22 | NFR-04 |

---

## 4. Phase 1 — Preparation

- **Goal:** The format question is settled, Addressables is available, and the generated and staged trees are excluded from git before any bulk asset is produced.
- **Exit check:** TASK-00's finding is recorded; `com.unity.addressables` resolves; `git check-ignore Assets/Art/Generated/x.png` reports it ignored.

- [x] **TASK-00 — Spike: probe the `Tools/` executables for a CLI and look for a published `.3DC`/`.ANI` reference**
  - **Files:** None — investigation only; the finding is reported, not committed.
  - **Change:** Timebox to one hour. Run `SahEditor v2.22.exe` and `Shaiya File Converter V2.exe` with `/?`, `-h`, `--help` and a positional path, and inspect `SahEditor v2.22.exe` (17 MB) for argument-parsing strings. Search for an existing open-source `.sah`/`.3DC`/`.ANI` reader or a published header layout. Do not modify, repack or recompile anything under `Tools/` or `Shaiya Core Client/` (spec §14 Do not change).
  - **Test:** None — investigation only, no code change.
  - **Covers:** D-11, A-04
  - **Depends on:** None
  - **Done when:** The finding is reported in one line. If a usable CLI or a published format reference is found, stop with `Specification clarification required: §6 FR-02/FR-03 — a CLI or published format spec exists; the reader approach should be reconsidered` rather than proceeding to TASK-08. If neither is found, A-04 stands and TASK-08 proceeds as planned.

- [x] **TASK-01 — Add the Addressables package**
  - **Files:** `Packages/manifest.json` (Modify)
  - **Change:** Add `com.unity.addressables` to the dependency list. Do not change the URP, Input System or Test Framework entries added by T00002.
  - **Test:** None — a package entry has no behavior of its own; proven by TASK-17 and AC-19.
  - **Covers:** FR-07
  - **Depends on:** None (requires T00002 TASK-01 to have landed)
  - **Done when:** The package resolves and the Addressables menu appears in the Editor.

- [x] **TASK-02 — Exclude generated and staged art from git**
  - **Files:** `.gitignore` (Modify)
  - **Change:** Add `Assets/Art/Generated/`, `Assets/Art/Generated.meta`, `**/Assets/Art/Generated/**/*.meta` and the staging folder (`tools/asset-extractor/staging/`). Do not remove the Unity cache entries added by T00002.
  - **Test:** None — a gitignore change has no runtime behavior; asserted by AC-18 in TASK-21.
  - **Covers:** FR-07
  - **Depends on:** None
  - **Done when:** `git check-ignore -v Assets/Art/Generated/sample.png` and the staging path both report a matching rule.

---

## 5. Phase 2 — Backend

- **Goal:** The CLI tools extract the archive reproducibly and convert meshes, clips and textures, surviving malformed input.
- **Exit check:** `dotnet test tools/asset-converter/tests/` and `tools/asset-extractor/tests/` all green.

- [x] **TASK-03 — Scaffold the extractor project**
  - **Files:** `tools/asset-extractor/AssetExtractor.csproj` (Create)
  - **Change:** .NET 8 console project with a test project reference, nullable enabled and warnings-as-errors, matching the shape of `tools/data-extractor/`.
  - **Test:** None — a project file has no behavior; proven by the first reader test in TASK-04.
  - **Covers:** FR-01
  - **Depends on:** None
  - **Done when:** `dotnet build tools/asset-extractor` succeeds with 0 warnings.

- [x] **TASK-04 — Implement ShaiyaArchiveReader**
  - **Files:** `tools/asset-extractor/ShaiyaArchiveReader.cs` (Create), `tools/asset-extractor/tests/ShaiyaArchiveReaderTests.cs` (Create)
  - **Change:** `Open(string sahPath, string safPath)` validates the `SAH\0` magic at offset 0, computes the SHA-256 of `data.sah` as the revision hash, and exposes the entry index. Each entry is **streamed** from `data.saf` — never buffer the payload (NFR-03). Normalise every entry path and reject any that escapes the staging root (§13 Path traversal). Wrong magic throws with `Not a SAH archive: <path>`; `offset + size` beyond the payload length throws `Payload truncated: expected <n> bytes`.
  - **Test:** `tools/asset-extractor/tests/ShaiyaArchiveReaderTests.cs` — asserts a valid synthetic SAH reads its entries; wrong magic throws the exact message; a truncated payload throws the exact message; an entry path containing `../` is rejected.
  - **Covers:** FR-01, AC-01, AC-03
  - **Depends on:** TASK-03
  - **Done when:** `ShaiyaArchiveReaderTests` passes, including the path-traversal rejection.

- [x] **TASK-05 — Implement ManifestWriter**
  - **Files:** `tools/asset-extractor/ManifestWriter.cs` (Create), `tools/asset-converter/tests/ManifestReproducibilityTests.cs` (Create)
  - **Change:** Write `manifest.json` with `archiveRevision`, `sourceSah`, `sourceSaf`, `entryCount` and the entry array, using a stable key order and a stable entry sort so two runs serialise byte-identically. On an existing manifest whose `archiveRevision` differs, throw `Archive revision changed: <old> -> <new>` and write nothing.
  - **Test:** `tools/asset-converter/tests/ManifestReproducibilityTests.cs` — asserts two runs on identical input produce byte-identical files, and a changed revision throws the exact message without overwriting.
  - **Covers:** FR-01, AC-02, AC-04
  - **Depends on:** TASK-04
  - **Done when:** `ManifestReproducibilityTests` passes, including the byte-identity assertion.

- [x] **TASK-06 — Implement the extractor CLI entry point**
  - **Files:** `tools/asset-extractor/Program.cs` (Create)
  - **Change:** Parse `--sah`, `--saf`, `--out` and an optional `--filter <glob>` (D-08); run the reader and writer; report progress; exit `0` on success and non-zero with the message on stderr for every failure in §13 Validation. `--filter` restricts which entries are written to disk; the manifest still records the full index and adds a `filter` field holding the pattern (or `null`). Normalise the glob against the same path rules as an entry path (§13 Path traversal). Remove a partially written staging folder on failure (EC-04).
  - **Test:** `tools/asset-extractor/tests/ExtractorFilterTests.cs` (Create) — asserts `--filter "character/**"` writes only matching entries, that the manifest still lists every index entry and records the pattern, and that omitting `--filter` writes all entries. Argument parsing and exit-code mapping stay covered by `ShaiyaArchiveReaderTests` and `ManifestReproducibilityTests`.
  - **Covers:** FR-01, AC-03, AC-04, AC-23
  - **Depends on:** TASK-05
  - **Done when:** Running against a synthetic archive exits 0, a non-SAH file exits non-zero with the exact message, and `ExtractorFilterTests` passes.

- [x] **TASK-07 — Scaffold the converter project**
  - **Files:** `tools/asset-converter/AssetConverter.csproj` (Create)
  - **Change:** .NET 8 console project plus an xUnit test project under `tools/asset-converter/tests/`, nullable enabled, warnings-as-errors.
  - **Test:** None — a project file has no behavior; proven by TASK-08.
  - **Covers:** FR-02
  - **Depends on:** None
  - **Done when:** `dotnet build tools/asset-converter` succeeds with 0 warnings.

- [x] **TASK-08 — Implement Shaiya3dcReader**
  - **Files:** `tools/asset-converter/Shaiya3dcReader.cs` (Create), `tools/asset-converter/tests/Shaiya3dcReaderTests.cs` (Create)
  - **Change:** Parse the `.3DC` header, vertices, normals, UVs, triangle indices and bone weights into a mesh DTO. Normalise each vertex's bone weights to sum to `1.0` within `0.0001`. A truncated or malformed file throws a parse error naming the file and the byte offset. Record the discovered binary layout in XML docstrings, since no format reference exists in the repository.
  - **Test:** `tools/asset-converter/tests/Shaiya3dcReaderTests.cs` — asserts a synthetic file declaring 1,200 vertices and 2,000 triangles yields exactly those counts; unnormalised weights sum to 1.0 after parse; a file truncated mid-vertex-block throws with the file name and byte offset.
  - **Covers:** FR-02, AC-05, AC-06, AC-07
  - **Depends on:** TASK-07
  - **Done when:** `Shaiya3dcReaderTests` passes, including the located parse error.

- [x] **TASK-09 — Implement ShaiyaAniReader**
  - **Files:** `tools/asset-converter/ShaiyaAniReader.cs` (Create), `tools/asset-converter/tests/ShaiyaAniReaderTests.cs` (Create)
  - **Change:** Parse `.ANI` into a clip DTO with frame count, duration and one curve set per bone track. `Validate(clip, rigBoneNames)` rejects a clip referencing an unknown bone, returning that bone's name. A malformed file throws a located parse error.
  - **Test:** `tools/asset-converter/tests/ShaiyaAniReaderTests.cs` — asserts 60 frames at 30 fps yields duration `2.0`; a clip referencing `Bip01_Ghost` against a rig without it is rejected and names that bone; a malformed file throws with its offset.
  - **Covers:** FR-03, AC-08, AC-09, AC-10
  - **Depends on:** TASK-07
  - **Done when:** `ShaiyaAniReaderTests` passes.

- [x] **TASK-10 — Implement TextureConverter**
  - **Files:** `tools/asset-converter/TextureConverter.cs` (Create)
  - **Change:** Convert staged client textures to PNG for Unity import, preserving alpha, and downscale anything above 1024 on its long edge so the import budget in FR-04 is reachable.
  - **Test:** Covered by `Assets/Tests/EditMode/Art/TextureCompressionTests.cs` (TASK-13), which asserts the resulting import settings — the conversion's observable contract.
  - **Covers:** FR-04
  - **Depends on:** TASK-07
  - **Done when:** A staged texture converts to a PNG no larger than 1024 on its long edge with alpha intact.

- [x] **TASK-11 — Implement BatchRunner with per-file error isolation**
  - **Files:** `tools/asset-converter/BatchRunner.cs` (Create), `tools/asset-converter/tests/BatchResilienceTests.cs` (Create)
  - **Change:** Iterate the staging folder, invoking the readers per file, collecting each failure as a report entry rather than throwing. Write a skip report listing every failed file with its reason. Exit `0` when at least one file converted; exit non-zero only when every file failed.
  - **Test:** `tools/asset-converter/tests/BatchResilienceTests.cs` — asserts 10 `.3DC` with 1 truncated yields 9 conversions and 1 reported skip; 5 `.ANI` with 1 malformed yields 4 clips and 1 skip.
  - **Covers:** NFR-05, AC-07, AC-10
  - **Depends on:** TASK-08, TASK-09, TASK-10
  - **Done when:** `BatchResilienceTests` passes and the skip report names every failure.

---

## 6. Phase 3 — Frontend Integration

- **Goal:** Unity enforces mobile import settings automatically and assembles the four race prefabs into an Addressables group.
- **Exit check:** Four prefabs exist in the `CharacterArt` group, each within budget and rendering through URP Mobile Lit.

- [x] **TASK-12 — Create the editor assembly definition**
  - **Files:** `Assets/Editor/AssetPipeline/AssetPipeline.Editor.asmdef` (Create)
  - **Change:** Editor-only assembly (platform set to Editor), referencing `UnityEditor` and the Addressables editor assemblies. It must not be included in player builds.
  - **Test:** None — an assembly definition has no behavior; proven by the phase exit check.
  - **Covers:** NFR-04
  - **Depends on:** TASK-01
  - **Done when:** The assembly compiles and is excluded from player builds.

- [x] **TASK-13 — Implement TextureImportPostprocessor**
  - **Files:** `Assets/Editor/AssetPipeline/TextureImportPostprocessor.cs` (Create), `Assets/Tests/EditMode/Art/TextureCompressionTests.cs` (Create)
  - **Change:** `OnPreprocessTexture` for assets under `Assets/Art/Generated/`: set Android and iOS overrides to ASTC 6×6, max size 1024, mipmaps on, with ETC2 RGBA8 as the Android fallback format.
  - **Test:** `Assets/Tests/EditMode/Art/TextureCompressionTests.cs` — imports a fixture texture into the generated tree and asserts the Android and iOS override format, max size and mipmap flag.
  - **Covers:** FR-04, AC-11, SC-04
  - **Depends on:** TASK-12
  - **Done when:** `TextureCompressionTests` passes.

- [x] **TASK-14 — Implement MeshImportPostprocessor**
  - **Files:** `Assets/Editor/AssetPipeline/MeshImportPostprocessor.cs` (Create), `Assets/Tests/EditMode/Art/MeshImportTests.cs` (Create)
  - **Change:** `OnPreprocessModel` for assets under `Assets/Art/Generated/`: set `isReadable = false`, mesh compression Medium, optimise mesh on.
  - **Test:** `Assets/Tests/EditMode/Art/MeshImportTests.cs` — imports a fixture mesh and asserts the three settings.
  - **Covers:** FR-04, AC-12
  - **Depends on:** TASK-12
  - **Done when:** `MeshImportTests` passes.

- [x] **TASK-15 — Create the shared character material**
  - **Files:** `Assets/Art/Materials/URP-MobileLit-Character.mat` (Create)
  - **Change:** URP Lit material in the Mobile/Simple Lit configuration with `enableInstancing` true, targeting `Assets/Settings/URP-Mobile.asset` from T00002.
  - **Test:** Covered by `Assets/Tests/EditMode/Art/PrefabAssemblyTests.cs` (TASK-19), which asserts each prefab uses it with instancing on.
  - **Covers:** FR-05
  - **Depends on:** TASK-12
  - **Done when:** The material exists with GPU instancing enabled and renders under URP.

- [x] **TASK-16 — Implement CharacterPrefabBuilder**
  - **Files:** `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` (Create)
  - **Change:** Editor menu command building one prefab per race (`Human`/`HU`, `Elf`/`EL`, `Vail`/`BA`, `Deatheye`/`DE`) from the converted mesh, rig, clips and shared material, each with a `SkinnedMeshRenderer` and an `Animator`. A race with no source mesh is skipped and reported; the run still exits successfully.
  - **Test:** Covered by `Assets/Tests/EditMode/Art/PrefabAssemblyTests.cs` (TASK-19), which drives the builder over complete and incomplete fixture sets.
  - **Covers:** FR-05, AC-13, AC-15
  - **Depends on:** TASK-15, TASK-14, TASK-13
  - **Done when:** Running the command over a complete fixture set produces four prefabs.

- [x] **TASK-17 — Set up the Addressables group**
  - **Files:** `Assets/Editor/AssetPipeline/AddressablesGroupSetup.cs` (Create)
  - **Change:** Create or update the `CharacterArt` Addressables group and mark each built prefab Addressable with its race name as the key. Bind the group's build and load paths to the Addressables profile variables `LocalBuildPath`/`LocalLoadPath`, and add a `RemoteLoadPath` variable with a placeholder value, so moving to a CDN is a profile switch and not a regroup (D-09). Build the group locally; hosting infrastructure stays out of scope (§4).
  - **Test:** `Assets/Tests/EditMode/Art/AddressablesGroupSettingsTests.cs` (Create) — asserts the group's paths resolve through profile variables rather than literals and that a `RemoteLoadPath` variable exists. Runtime loading stays covered by `CharacterPrefabLoadTests` (TASK-20).
  - **Covers:** FR-07, AC-19, AC-24
  - **Depends on:** TASK-16
  - **Done when:** The group lists four entries, builds without error, and `AddressablesGroupSettingsTests` passes.

---

## 7. Phase 4 — Validation

- **Goal:** Every AC in spec §10 is exercised (§8) and the project's checks pass.
- **Exit check:** `dotnet test` and both Unity suites green; AC walk complete; MT-01 to MT-03 run.

- [x] **TASK-18 — Character prefab budget test**
  - **Files:** `Assets/Tests/EditMode/Art/CharacterPrefabBudgetTests.cs` (Create)
  - **Change:** For each race prefab assert ≤ 8,000 triangles, ≤ 48 bones, ≤ 2 materials and no texture above 1024 × 1024 (D-07). A failure message names the prefab, the metric, the measured value and the allowed value. Include a fixture at 7,500 triangles / 44 bones (pass) and one at 12,000 triangles (fail) to prove the assertion fires.
  - **Covers:** AC-16, AC-17, SC-03
  - **Depends on:** TASK-17
  - **Done when:** The passing fixture passes and the 12,000-triangle fixture fails with the exact message shape.

- [x] **TASK-19 — Prefab assembly test**
  - **Files:** `Assets/Tests/EditMode/Art/PrefabAssemblyTests.cs` (Create)
  - **Change:** Drive `CharacterPrefabBuilder` over a complete four-race fixture set and assert four prefabs each with a `SkinnedMeshRenderer`, an `Animator` and `URP-MobileLit-Character.mat` with `enableInstancing` true. Then drive it over a set missing Deatheye and assert three prefabs plus the report line `Deatheye: no source mesh`, with a successful exit.
  - **Covers:** AC-13, AC-14, AC-15
  - **Depends on:** TASK-17
  - **Done when:** All `PrefabAssemblyTests` pass in the EditMode suite.

- [x] **TASK-20 — PlayMode Addressables load test**
  - **Files:** `Assets/Tests/PlayMode/Art/CharacterPrefabLoadTests.cs` (Create)
  - **Change:** Load each of the four prefabs by Addressable key, assert each resolves and instantiates within 2 seconds, play its idle clip and assert the `Animator` advances and the mesh deforms.
  - **Covers:** AC-19, AC-20, SC-06
  - **Depends on:** TASK-17
  - **Done when:** All `CharacterPrefabLoadTests` pass in the PlayMode suite.

- [x] **TASK-21 — Real-archive run, memory and integrity check**
  - **Files:** None — manual, using the existing tools
  - **Change:** Run MT-01: extract the real `Shaiya Core Client/data.saf` end to end, watching peak process memory, and hash `data.sah` and `data.saf` before and after. Run MT-03: `git status --short` in `shaiya-mobile/` after a full pipeline run. Run MT-02: scrub each race's idle clip in the Animation window.
  - **Covers:** AC-18, AC-21, AC-22, SC-01, SC-05
  - **Depends on:** TASK-20
  - **Done when:** Peak memory is below 512 MB, both source hashes are unchanged, no generated or staged path is listed by git, and all four rigs deform correctly.

- [x] **TASK-22 — Full suite run and CHANGELOG**
  - **Files:** `CHANGELOG.md` (Modify)
  - **Change:** Run `dotnet test tools/asset-converter/tests/` and `tools/asset-extractor/tests/`, then both Unity suites. Add the asset pipeline entry to `CHANGELOG.md` and bump `bundleVersion` per `conditional/versioning.md`.
  - **Covers:** SC-02
  - **Depends on:** TASK-21
  - **Done when:** All suites report 100% pass and `CHANGELOG.md` carries the entry.

---

## 8. Acceptance Walk

| AC | Exercised By | Command / Steps | Task |
| --- | --- | --- | --- |
| AC-01 | Automated | `dotnet test` — `ShaiyaArchiveReaderTests` (valid archive) | TASK-04 |
| AC-02 | Automated | `dotnet test` — `ManifestReproducibilityTests` (byte-identical) | TASK-05 |
| AC-03 | Automated | `dotnet test` — `ShaiyaArchiveReaderTests` (wrong magic) | TASK-04 |
| AC-04 | Automated | `dotnet test` — `ManifestReproducibilityTests` (revision change) | TASK-05 |
| AC-05 | Automated | `dotnet test` — `Shaiya3dcReaderTests` (1,200 verts / 2,000 tris) | TASK-08 |
| AC-06 | Automated | `dotnet test` — `Shaiya3dcReaderTests` (weight normalisation) | TASK-08 |
| AC-07 | Automated | `dotnet test` — `BatchResilienceTests` (9 of 10 convert) | TASK-11 |
| AC-08 | Automated | `dotnet test` — `ShaiyaAniReaderTests` (60 frames → 2.0 s) | TASK-09 |
| AC-09 | Automated | `dotnet test` — `ShaiyaAniReaderTests` (unknown bone rejected) | TASK-09 |
| AC-10 | Automated | `dotnet test` — `BatchResilienceTests` (4 of 5 clips) | TASK-11 |
| AC-11 | Automated | EditMode — `TextureCompressionTests` | TASK-13 |
| AC-12 | Automated | EditMode — `MeshImportTests` | TASK-14 |
| AC-13 | Automated | EditMode — `PrefabAssemblyTests` (four races) | TASK-19 |
| AC-14 | Automated | EditMode — `PrefabAssemblyTests` (material and instancing) | TASK-19 |
| AC-15 | Automated | EditMode — `PrefabAssemblyTests` (missing Deatheye) | TASK-19 |
| AC-16 | Automated | EditMode — `CharacterPrefabBudgetTests` (7,500-tri fixture) | TASK-18 |
| AC-17 | Automated | EditMode — `CharacterPrefabBudgetTests` (12,000-tri fixture) | TASK-18 |
| AC-18 | Manual | MT-03 — `git status --short` after a full run | TASK-21 |
| AC-19 | Automated | PlayMode — `CharacterPrefabLoadTests` (load within 2 s) | TASK-20 |
| AC-20 | Automated | PlayMode — `CharacterPrefabLoadTests` (idle clip advances) | TASK-20 |
| AC-21 | Manual | MT-01 — peak memory during the real-archive extraction | TASK-21 |
| AC-22 | Manual | MT-01 — hash `data.sah` and `data.saf` before and after | TASK-21 |
| AC-23 | Automated | .NET — `ExtractorFilterTests` (filtered, unfiltered, manifest `filter` field) | TASK-06 |
| AC-24 | Automated | EditMode — `AddressablesGroupSettingsTests` (profile-variable paths, `RemoteLoadPath`) | TASK-17 |
| AC-25 | Automated | EditMode — `CharacterRigAndClipTests` (`IsSkinnedToTheSourceRigNotTheEightBoneFallback`, `ToUnityBoneWeight_*`) | TASK-16 |
| AC-26 | Automated | EditMode — `CharacterRigAndClipTests.PlaysClipsConvertedFromStagedAniFiles` | TASK-16 |

---

## 9. Commands for the User

| Order | Command / Action | When | Rollback |
| --- | --- | --- | --- |
| 1 | `git checkout -b T00004` in `shaiya-mobile/` | Before the first edit, per the Mandatory Branch Gate | `git checkout <base> && git branch -D T00004` |
| 2 | Install the .NET 8 or .NET 9 SDK if absent | Before TASK-03 | Uninstall the SDK |
| 3 | In the Editor: Window → Package Manager → install Addressables | After TASK-01 | Remove `com.unity.addressables` from `Packages/manifest.json` |
| 4 | Ensure ~10 GB of free disk for the staging folder | Before TASK-21 | Delete `tools/asset-extractor/staging/` |
| 5 | Run the real extraction: `dotnet run --project tools/asset-extractor -- --sah "../Shaiya Core Client/data.sah" --saf "../Shaiya Core Client/data.saf" --out tools/asset-extractor/staging` | TASK-21 | Delete the staging folder; the source archive is never modified (AC-22) |
| 6 | In the Editor: Shaiya → Build Character Prefabs, then Addressables → Build → New Build | TASK-21 | Delete `Assets/Art/Generated/` and the Addressables build folder |
| 7 | Run all suites: `dotnet test tools/asset-converter/tests/`, `dotnet test tools/asset-extractor/tests/`, then both Unity suites | TASK-22 | N/A — read-only |

---

## 10. Plan Change Log

| Plan Revision | Date | Spec Version | Change | Changed Tasks |
| --- | --- | --- | --- | --- |
| 1 | 2026-10-25 | 1.0 | Created plan | All |
| 5 | 2026-10-31 | 1.3 | §3 row 10 corrected to `Assets/Scripts/Formats/TextureConverter.cs`, matching the §8 Case 1 fix from verify v4. Map row only — no task added, changed or ticked; TASK-10 stays ticked and still names the old path, which a ticked task is never edited to change | None |
| 4 | 2026-10-31 | 1.3 | Rebased on spec v1.3. **No task added, changed or retired:** v1.3 only moves texture *application* into §4 Not Included (D-15); texture *conversion* was already delivered by the v3.1 fix pass and every other requirement is untouched | None |
| 3 | 2026-10-31 | 1.2 | Rebased on spec v1.2: budget figures 48 → 64 in §2; the shared readers moved to `Assets/Scripts/Formats/` in §3; the five files the v1.1 fix pass added recorded in §3; AC-25 and AC-26 added to §8. **No new task:** the work these cover was delivered by `/webkit-fix T00004 --verify` and is recorded in `verify.md` §3. TASK-18 stays ticked and still reads "48 bones"; the delivered threshold is 64 — a ticked task is never edited | §2, §3, §8 |
| 2 | 2026-10-31 | 1.1 | Added TASK-00 (format spike, D-11); `--filter` and its test in TASK-06 (AC-23); profile-variable paths and their test in TASK-17 (AC-24); bone budget 60 → 48 in TASK-18 (D-07) | TASK-00, TASK-06, TASK-17, TASK-18; §3, §4, §8 |
