# Feature Specification — 3D Asset Pipeline & Character Visuals

## Metadata

| Field | Value |
| --- | --- |
| Project Name | shaiya-mobile |
| Ticket Number | T00004 |
| Feature Name | 3D Asset Pipeline & Character Visuals |
| Created Date | 2026-10-25 |
| Specification Version | 1.3 |
| Status | Done |

---

## 1. Overview

- **What is being built:** A reproducible pipeline that extracts Shaiya `.3DC` meshes, `.ANI` animations and textures from the packed client archive, converts them to Unity formats, and assembles mobile-ready character prefabs for the four playable races, delivered through Addressables rather than committed to git.
- **Problem it solves:** All client artwork is sealed inside a 3.37 GB `data.saf` archive in proprietary binary formats that Unity cannot import, and no converter exists in the repository.
- **Why this feature exists:** T00006 cannot render a player or a monster without character prefabs, and the repository cannot absorb gigabytes of art without a delivery strategy.

---

## 2. Objective

### Main Goals

1. Extract archive entries from `data.sah`/`data.saf` to a staging folder with a reproducible manifest.
2. Convert `.3DC` meshes, `.ANI` animations and textures into Unity assets.
3. Assemble four character prefabs (Human, Elf, Vail, Deatheye) with URP mobile materials and GPU instancing.
4. Deliver converted art through Addressables, keeping the git repository free of bulk binary assets.

### Expected Outcome

A developer runs the extractor and converter against `data.saf`, loads the resulting Addressables group in Unity, and sees four rigged, animated, mobile-budgeted character prefabs that render through URP Mobile Lit. Re-running the pipeline on the same archive revision produces an identical manifest.

### Success Criteria

| ID | Criterion | Target | Measured By |
| --- | --- | --- | --- |
| SC-01 | Archive entries are extracted with a reproducible manifest | Two runs on the same archive produce byte-identical manifests | `tools/asset-converter/tests/ManifestReproducibilityTests.cs` |
| SC-02 | Mesh conversion is lossless in topology | Converted vertex and triangle counts equal the source header values | `tools/asset-converter/tests/Shaiya3dcReaderTests.cs` |
| SC-03 | Each character prefab meets the mobile budget | ≤ 8,000 triangles, ≤ 64 bones, ≤ 2 materials, textures ≤ 1024 × 1024 | `Assets/Tests/EditMode/Art/CharacterPrefabBudgetTests.cs` |
| SC-04 | Textures compress to the mobile target per platform | ASTC 6×6 on Android and iOS | `Assets/Tests/EditMode/Art/TextureCompressionTests.cs` |
| SC-05 | Converted art stays out of the git repository | 0 files under `Assets/Art/Generated/` tracked by git | `git check-ignore` over the generated tree |
| SC-06 | Four race prefabs load and animate from Addressables | All 4 load and play an idle clip within 2 s | `Assets/Tests/PlayMode/Art/CharacterPrefabLoadTests.cs` |

---

## 3. Background and Motivation

- **Current limitation:** `Shaiya Core Client/data.saf` is 3,373,395,178 bytes with a 1,202,576-byte `data.sah` index (`SAH\0` magic at offset 0), and a search for `*.3dc`, `*.ani`, `*.dds` and `*.3dp` four levels deep returns nothing — every asset is packed.
- **Business or technical reason:** The ROADMAP assigns the asset pipeline to T00004 as the milestone that gives T00006 something to render.
- **Why this solution is needed:** Three GUI-only tools ship in `Tools/` but none can be driven from a build script, so a repeatable pipeline needs its own code path; and committing the converted output would permanently bloat a repository that currently tracks one file.

---

## 4. Scope

### Included

- `tools/asset-extractor/` CLI unpacking `data.sah`/`data.saf` to a staging folder with a manifest recording the archive revision.
- `.3DC` mesh reader producing Unity `Mesh` assets.
- `.ANI` animation reader producing Unity `AnimationClip` assets.
- Texture converter normalising client textures to a Unity-importable format.
- Editor asset post-processors enforcing mobile mesh and texture import settings.
- `CharacterPrefabBuilder` editor tool assembling a race prefab from mesh, rig, clips and material.
- Four character prefabs: Human (`HU`), Elf (`EL`), Vail (`BA`), Deatheye (`DE`).
- A shared URP Mobile Lit material with GPU instancing enabled.
- An Addressables group for the generated art, excluded from git.

### Not Included

- Monster, NPC and item meshes — the ROADMAP scopes this milestone to the four playable races; deferred to a follow-up ticket.
- Terrain and map geometry (`.svmap`) — owned by T00006 (Q-05, resolved). T00006 runs this ticket's extractor with `--filter` rather than writing a second unpacker.
- UI item icon artwork — needed by T00003; owned by a follow-up ticket, not yet allocated (Q-04, resolved). It runs this ticket's extractor with `--filter`; no second extractor is written.
- Audio extraction — no ROADMAP milestone covers it.
- Character customisation, equipment visuals on the body, dyes and costumes — deferred; this ticket ships base race bodies.
- **Shipping the converted artwork, and the end-user extraction path that replaces it** — the artwork may not be redistributed (D-16), so a released build cannot carry it and this ticket does not build the end-user-facing extraction step that would replace it. The pipeline here is a developer tool run against a local archive.
- **Applying the converted textures to the prefabs** — conversion is in scope (FR-04) and happens; putting the result on a character is not (D-15). Each race's body is six parts with six separate textures, each UV-mapped 0–1 in its own space, while the merged mesh carries one material (AC-14): applying them needs atlas packing and UV remapping, which is its own ticket. The prefabs ship untextured until it lands.
- An asset CDN or hosting infrastructure — the group is built locally, but its build and load paths are bound to Addressables profile variables so remote hosting is later a profile switch, not a regroup (Q-03, resolved, D-09). That route stays open only for assets this project owns: the converted artwork may never be hosted anywhere this project controls (D-16).
- Modifying, repacking or re-encrypting `data.saf` — it is read-only source.

---

## 5. User Flow

> This feature's actor is a **developer running the pipeline**, not a player. The player-facing result is that T00006 can render characters.

### Flow 1 — Extract the archive (Developer)

**Entry point:** `tools/asset-extractor/` CLI.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Runs the extractor pointing at `data.sah` and `data.saf` | The tool validates the `SAH\0` magic, reads the index, and streams entries to the staging folder | Entries written; progress reported |
| 2 | Waits for completion | The tool writes `manifest.json` recording the archive revision hash, entry count and each entry's path, size and offset | `manifest.json` exists and lists every extracted entry |
| 3 | Re-runs on the same archive | The tool detects the matching revision hash and produces an identical manifest | Byte-identical manifest; no silent divergence |

**Failure paths:**

- Step 1, when the magic is not `SAH\0`: the tool exits with a non-zero code and the message `Not a SAH archive: <path>` → nothing is written.
- Step 1, when `data.saf` is missing or shorter than the index requires: the tool exits non-zero with `Payload truncated: expected <n> bytes` → no partial staging folder is left.
- Step 3, when the archive revision differs from the recorded one: the tool refuses to merge and exits with `Archive revision changed: <old> → <new>` → the developer must extract to a new staging folder.

### Flow 2 — Convert and build prefabs (Developer)

**Entry point:** Unity Editor menu → Shaiya → Build Character Prefabs.

| Step | User Action | System Behavior | Expected Result |
| --- | --- | --- | --- |
| 1 | Runs the converter over the staging folder | `.3DC` files become `Mesh` assets, `.ANI` become `AnimationClip`, textures become importable textures | Assets appear under `Assets/Art/Generated/` |
| 2 | Lets the post-processors run | Mesh and texture importers apply mobile settings (compression on, read/write off, ASTC 6×6) | Import settings match the mobile targets |
| 3 | Runs `CharacterPrefabBuilder` | The tool assembles mesh + rig + clips + material into one prefab per race and marks them Addressable | Four prefabs exist in the Addressables group |
| 4 | Runs the budget test | The test reports each prefab's triangles, bones, materials and texture sizes | All four are within budget, or the test fails naming the offender |

**Failure paths:**

- Step 1, when a `.3DC` header is malformed or truncated: the reader throws a descriptive parse error naming the file and byte offset, and the run continues with the remaining files → a report lists every skipped file.
- Step 1, when a `.ANI` references a bone absent from its mesh: the clip is rejected with the bone name logged → the prefab is built without that clip rather than with a broken one.
- Step 3, when a race has no mesh in the staging folder: the builder skips that race and reports it → the other three prefabs still build.
- Step 4, when a prefab exceeds budget: the test fails naming the prefab and the metric → the prefab is not shipped.

---

## 6. Functional Requirements

### FR-01 — Archive extraction with a reproducible manifest

- **Requirement ID:** FR-01
- **Description:** The system must unpack `data.sah`/`data.saf` to a staging folder and record what it extracted.
- **Expected Behavior:** The extractor validates the `SAH\0` magic at offset 0, reads the index, and writes each entry to the staging folder. It writes `manifest.json` containing a SHA-256 revision hash of `data.sah`, the entry count, and per entry the path, size and offset. A second run on the same archive produces a byte-identical manifest. A changed archive revision is refused with a non-zero exit, not merged. An optional `--filter <glob>` restricts which entries are written to disk; the manifest always records the full index plus the `filter` value used, so the same tool serves later tickets (icons, `.svmap`) without a second extractor (D-08).
- **Verified by:** AC-01, AC-02, AC-03, AC-04, AC-23

### FR-02 — `.3DC` mesh conversion

- **Requirement ID:** FR-02
- **Description:** The system must convert `.3DC` mesh files into Unity `Mesh` assets.
- **Expected Behavior:** The reader parses the header, vertices, normals, UVs, triangle indices and bone weights, producing a `Mesh` whose vertex and triangle counts equal the source header values. Bone weights are normalised so each vertex's weights sum to `1.0`. A malformed or truncated file raises a parse error naming the file and byte offset, and does not abort the batch.
- **Verified by:** AC-05, AC-06, AC-07

### FR-03 — `.ANI` animation conversion

- **Requirement ID:** FR-03
- **Description:** The system must convert `.ANI` files into Unity `AnimationClip` assets.
- **Expected Behavior:** The reader produces a clip whose frame count and duration match the source header, with one curve set per bone track named to match the mesh rig. A clip referencing a bone absent from the target rig is rejected with that bone name logged, and the prefab is built without it. A malformed file raises a descriptive parse error without aborting the batch. Every staged `.ANI` whose name carries the race's body prefix becomes one clip on that race's prefab (D-13).
- **Verified by:** AC-08, AC-09, AC-10, AC-26

### FR-04 — Mobile import settings enforcement

- **Requirement ID:** FR-04
- **Description:** The system must apply mobile import settings automatically so a hand-imported asset cannot bypass them.
- **Expected Behavior:** A texture post-processor sets Android and iOS overrides to ASTC 6×6, max size 1024, mipmaps on. No second Android format is configured (D-12). A mesh post-processor sets `isReadable = false`, mesh compression Medium, and optimisation on. Both run on every asset imported under `Assets/Art/Generated/`.
- **Verified by:** AC-11, AC-12

### FR-05 — Character prefab assembly

- **Requirement ID:** FR-05
- **Description:** The system must assemble one prefab per playable race from converted parts.
- **Expected Behavior:** `CharacterPrefabBuilder` produces `Human.prefab`, `Elf.prefab`, `Vail.prefab` and `Deatheye.prefab`, each with a `SkinnedMeshRenderer` bound to its rig, an `Animator` with the converted clips, and the shared URP Mobile Lit material with GPU instancing enabled. The rig is the one the source files declare: one bone per bone the widest `.3DC` part of that race declares, named `Bone_00..Bone_NN`, parented as the `.ANI` tracks say, and each vertex keeps the bone indices the source gives it (D-13). A race with no source mesh is skipped and reported; the remaining races still build.
- **Verified by:** AC-13, AC-14, AC-15, AC-25

### FR-06 — Mobile budget enforcement

- **Requirement ID:** FR-06
- **Description:** The system must fail the build when a character prefab exceeds the mobile budget.
- **Expected Behavior:** Each prefab is asserted at ≤ 8,000 triangles, ≤ 64 bones, ≤ 2 materials, and no texture above 1024 × 1024 (D-07). A prefab over any limit fails the test, naming the prefab and the metric with its measured and allowed values.
- **Verified by:** AC-16, AC-17

### FR-07 — Addressables delivery outside git

- **Requirement ID:** FR-07
- **Description:** The system must deliver generated art through Addressables and keep it out of version control.
- **Expected Behavior:** Generated assets live under `Assets/Art/Generated/` in an Addressables group named `CharacterArt`. `.gitignore` excludes `Assets/Art/Generated/` and its `.meta` files, and the staging folder. `git check-ignore` reports every generated path as ignored. The four prefabs load by Addressable key at runtime within 2 seconds. The group's build and load paths reference Addressables profile variables rather than hard-coded local paths, and a `RemoteLoadPath` variable exists with a placeholder value (D-09).
- **Verified by:** AC-18, AC-19, AC-20, AC-24

---

## 7. Non Functional Requirements

| ID | Category | Requirement | Target / Limit |
| --- | --- | --- | --- |
| NFR-01 | Security | The pipeline reads the client archive read-only and introduces no credential or network call; details in §13 | 0 writes to `data.saf`/`data.sah`; 0 network calls |
| NFR-02 | Performance | Converted characters stay within the mobile draw and memory budget | ≤ 8,000 triangles, ≤ 64 bones, ≤ 2 materials, textures ≤ 1024²; GPU instancing enabled; generated mesh assets non-readable |
| NFR-03 | Scalability | The pipeline processes the full archive without loading it into memory | Peak extractor memory < 512 MB against a 3.37 GB archive (streamed, not buffered) |
| NFR-04 | Maintainability | Converter code follows the project's C# conventions and is runnable headless | `conditional/code-quality.md`; CLI exits non-zero on failure |
| NFR-05 | Reliability | One malformed asset never aborts a batch run | The run completes and reports every skipped file with its reason |

---

## 8. Technical Design

### Architecture

- **Where it fits:** Three layers — the format readers in the Unity assembly `Assets/Scripts/Formats/`, shared by both sides (D-14); a standalone .NET CLI under `tools/` (extraction and batch conversion) that compiles those readers by link; and Unity Editor tooling under `Assets/Editor/` (import settings, rig and clip import, prefab assembly).
- **Pattern followed:** The existing `tools/data-extractor/` CLI shape from T00001 (a .NET console tool reading a source and writing artefacts) — reference: `tools/data-extractor/` (T00001 TASK-01).
- **Naming:** `tools/asset-extractor/` and `tools/asset-converter/` together are the "Parsec Asset Converter Bridge" the ROADMAP names as this milestone's deliverable; it is this ticket's own component, not a third-party tool (D-10).

| Component | Status | Path |
| --- | --- | --- |
| `ShaiyaArchiveReader` | New | `tools/asset-extractor/ShaiyaArchiveReader.cs` |
| `ExtractorProgram` | New | `tools/asset-extractor/Program.cs` |
| `Shaiya3dcReader` | New | `Assets/Scripts/Formats/Shaiya3dcReader.cs` |
| `ShaiyaAniReader` | New | `Assets/Scripts/Formats/ShaiyaAniReader.cs` |
| `Formats.asmdef` | New | `Assets/Scripts/Formats/Formats.asmdef` |
| `TextureConverter` | New | `Assets/Scripts/Formats/TextureConverter.cs` |
| `MeshImportPostprocessor` | New | `Assets/Editor/AssetPipeline/MeshImportPostprocessor.cs` |
| `TextureImportPostprocessor` | New | `Assets/Editor/AssetPipeline/TextureImportPostprocessor.cs` |
| `CharacterPrefabBuilder` | New | `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` |
| `ShaiyaRaceSourceLoader` | New | `Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` |
| `CharacterAnimationImporter` | New | `Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs` |
| `AssetPipeline.Editor.asmdef` | New | `Assets/Editor/AssetPipeline/AssetPipeline.Editor.asmdef` |

### Frontend

**Pages and components**

| Name | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `Human` prefab | `Assets/Art/Generated/Prefabs/Human.prefab` | New | Human (`HU`) race body, rig and clips |
| `Elf` prefab | `Assets/Art/Generated/Prefabs/Elf.prefab` | New | Elf (`EL`) race body, rig and clips |
| `Vail` prefab | `Assets/Art/Generated/Prefabs/Vail.prefab` | New | Vail (`BA`) race body, rig and clips |
| `Deatheye` prefab | `Assets/Art/Generated/Prefabs/Deatheye.prefab` | New | Deatheye (`DE`) race body, rig and clips |
| `URP-MobileLit-Character` | `Assets/Art/Materials/URP-MobileLit-Character.mat` | New | Shared character material, GPU instancing on |

**State**

| State | Location | Shape | Updated When |
| --- | --- | --- | --- |
| Archive revision hash | `tools/asset-extractor/manifest.json` | `string` (SHA-256 of `data.sah`) | Each extraction run |
| Entry index | `tools/asset-extractor/manifest.json` | `[{ path, size, offset }]` | Each extraction run |
| Addressable keys | Addressables group `CharacterArt` | `string` per prefab | Prefab build |

**API interaction**

| Trigger | Endpoint | Loading State | On Success | On Error |
| --- | --- | --- | --- | --- |
| Runtime prefab load | N/A — Addressables local or hosted bundle load, not an HTTP API defined by this ticket | Caller awaits the handle | Prefab instance returned within 2 s | Handle fails; caller logs the key and renders nothing |

### Backend

**Endpoints**

| Method | Route | Route Name | Handler | Access |
| --- | --- | --- | --- | --- |
| N/A — no server-side endpoint; the pipeline is offline tooling | N/A | N/A | N/A | N/A |

**Classes**

| Class | Path | Status | Responsibility |
| --- | --- | --- | --- |
| `ShaiyaArchiveReader` | `tools/asset-extractor/ShaiyaArchiveReader.cs` | New | Validate `SAH\0`, read the index, stream entries |
| `Shaiya3dcReader` | `Assets/Scripts/Formats/Shaiya3dcReader.cs` | New | Parse `.3DC` into mesh data, bind poses included; linked into the CLI (D-14) |
| `ShaiyaAniReader` | `Assets/Scripts/Formats/ShaiyaAniReader.cs` | New | Parse `.ANI` into clip data; linked into the CLI (D-14) |
| `TextureConverter` | `Assets/Scripts/Formats/TextureConverter.cs` | New | Normalise client textures; linked into the CLI (D-14) |

**Request / response contract** — N/A — no endpoint is defined or called by this ticket.

```jsonc
// Request
// N/A — offline tooling; the manifest schema below is the only contract.
```

```jsonc
// manifest.json (written by FR-01)
{
  "archiveRevision": "<sha256 of data.sah>",
  "sourceSah": "Shaiya Core Client/data.sah",
  "sourceSaf": "Shaiya Core Client/data.saf",
  "entryCount": 0,
  "entries": [{ "path": "", "size": 0, "offset": 0 }]
}
```

```jsonc
// Error (non-zero exit)
// "Not a SAH archive: <path>" | "Payload truncated: expected <n> bytes" | "Archive revision changed: <old> -> <new>"
```

**Processing logic**

1. `ShaiyaArchiveReader.Open` validates the `SAH\0` magic and computes the SHA-256 revision hash of `data.sah`.
2. The extractor streams each index entry from `data.saf` to the staging folder, never buffering the whole payload.
3. `Shaiya3dcReader` and `ShaiyaAniReader` parse staged files, collecting per-file errors rather than aborting.
4. The Unity post-processors apply mobile import settings as the converted assets land under `Assets/Art/Generated/`.
5. `CharacterPrefabBuilder` assembles each race prefab and marks it Addressable in the `CharacterArt` group.

### Database

**Tables**

| Table | Status | Purpose |
| --- | --- | --- |
| N/A — this ticket creates no table; `ItemDef.Model` and `MobDef.Model` in `gamedefs.db` are read-only references owned by T00001 | N/A | N/A |

**Fields**

| Table.Column | Type | Nullable | Default | Index / Constraint | Notes |
| --- | --- | --- | --- | --- | --- |
| `item_defs.Model` | int | No | — | — | Reused (T00001 FR-01) — links a definition to a mesh id |
| `mob_defs.Model` | int | No | — | — | Reused (T00001 FR-02) — out of scope here; monsters are a later ticket |

**Relationships:** `item_defs.Model` and `mob_defs.Model` reference converted mesh ids. This ticket establishes the naming so a later ticket can resolve them; no runtime lookup is built here.

**Migrations**

| Migration | Up | Down (rollback) |
| --- | --- | --- |
| N/A — no database work in this ticket | N/A | N/A |

**Data backfill / seed:** N/A — no database work in this ticket.

### External Services

| Service | Purpose | Interface | Auth | Timeout / Retry | On Failure |
| --- | --- | --- | --- | --- | --- |
| N/A — no external service is contacted. Addressables builds locally in this ticket; remote hosting is a later profile switch (D-09) and carries Q-07's licensing constraint | N/A | N/A | N/A | N/A | N/A |

---

## 9. Implementation Plan

Defined in [`plan.md`](./plan.md) in this ticket folder: the file-by-file task list (Preparation → Backend → Frontend → Validation) that `/webkit-implement` executes. The plan cites this spec's IDs and adds no requirement; where the two disagree, this spec wins.

---

## 10. Acceptance Criteria

| ID | Covers | Given | When | Then |
| --- | --- | --- | --- | --- |
| AC-01 | FR-01 | `data.sah` with `SAH\0` at offset 0 and its `data.saf` | The extractor runs | Every index entry is written to the staging folder and `manifest.json` lists them with path, size and offset |
| AC-02 | FR-01 | A completed extraction | The extractor runs again on the same archive | The new `manifest.json` is byte-identical to the previous one |
| AC-03 | FR-01 | A file whose first 4 bytes are not `SAH\0` | The extractor runs against it | Exit code is non-zero, stderr reads `Not a SAH archive: <path>`, and the staging folder is not created |
| AC-04 | FR-01 | A `manifest.json` recording revision `A` and an archive now hashing to `B` | The extractor runs into the same staging folder | Exit code is non-zero and stderr reads `Archive revision changed: A -> B`; no file is overwritten |
| AC-05 | FR-02 | A valid `.3DC` whose header declares 1,200 vertices and 2,000 triangles | The reader parses it | The produced mesh reports exactly 1,200 vertices and 2,000 triangles |
| AC-06 | FR-02 | A `.3DC` with bone weights that do not sum to 1.0 | The reader parses it | Every vertex's weights sum to `1.0` within a tolerance of `0.0001` |
| AC-07 | FR-02 | A `.3DC` truncated mid-vertex-block | The reader parses it inside a batch of 10 files | A parse error naming the file and byte offset is reported, the other 9 files convert, and the run exits reporting 1 skipped file |
| AC-08 | FR-03 | A valid `.ANI` declaring 60 frames at 30 fps | The reader parses it | The clip reports 60 frames and a duration of `2.0` seconds |
| AC-09 | FR-03 | An `.ANI` referencing bone `Bip01_Ghost` absent from the target rig | The prefab is built | The clip is rejected, `Bip01_Ghost` is logged, and the prefab is produced without that clip |
| AC-10 | FR-03 | A malformed `.ANI` in a batch of 5 | The batch runs | The other 4 clips convert and the run reports 1 skipped file |
| AC-11 | FR-04 | A texture imported under `Assets/Art/Generated/` | The import completes | Android and iOS overrides are ASTC 6×6, max size 1024, mipmaps enabled |
| AC-12 | FR-04 | A mesh imported under `Assets/Art/Generated/` | The import completes | `isReadable` is `false`, mesh compression is Medium, and optimisation is enabled |
| AC-13 | FR-05 | Staged meshes, clips and textures for all four races | `CharacterPrefabBuilder` runs | `Human.prefab`, `Elf.prefab`, `Vail.prefab` and `Deatheye.prefab` exist, each with a `SkinnedMeshRenderer` and an `Animator` |
| AC-14 | FR-05 | The four prefabs | Their renderers are inspected | Each uses `URP-MobileLit-Character.mat` with `enableInstancing` true |
| AC-15 | FR-05 | Staging has meshes for Human, Elf and Vail but none for Deatheye | The builder runs | Three prefabs are produced and the run reports `Deatheye: no source mesh`; the run exits 0 |
| AC-16 | FR-06 | A prefab of 7,500 triangles, 60 bones, 2 materials, 1024² textures | The budget test runs | The test passes |
| AC-17 | FR-06 | A prefab of 12,000 triangles | The budget test runs | The test fails with a message naming the prefab, `triangles`, measured `12000` and allowed `8000` |
| AC-18 | FR-07 | A completed pipeline run | `git status --short` is run in `shaiya-mobile/` | No path under `Assets/Art/Generated/` or the staging folder is listed |
| AC-19 | FR-07 | The Addressables group `CharacterArt` is built | The four prefabs are requested by key at runtime | All four load and instantiate within 2 seconds |
| AC-20 | FR-07 | A loaded character prefab | Its idle clip is played | The `Animator` advances and the mesh deforms |
| AC-21 | NFR-03 | The 3.37 GB `data.saf` | The extractor runs to completion | Peak process memory stays below 512 MB |
| AC-22 | NFR-01 | A completed extraction run | `data.sah` and `data.saf` are hashed before and after | Both hashes are unchanged |
| AC-23 | FR-01 | An archive containing character, icon and map entries | The extractor runs with `--filter "character/**"` | Only matching entries are written to the staging folder, `manifest.json` still lists the full index and records `"filter": "character/**"`, and the same run without `--filter` writes every entry |
| AC-24 | FR-07 | The built `CharacterArt` group | Its Addressables profile settings are inspected | Build and load paths resolve through profile variables, a `RemoteLoadPath` variable exists with a placeholder value, and switching the active profile changes no group asset |
| AC-25 | FR-05 | Staged `.3DC` parts for a race whose widest part declares N bones | `CharacterPrefabBuilder` runs | The prefab carries exactly N bone transforms named `Bone_00..`, and a vertex weighted to source bone *i* is bound to bone *i* |
| AC-26 | FR-03 | A race with M staged `.ANI` files carrying its body prefix | `CharacterPrefabBuilder` runs | The race's `AnimatorController` holds one state per converted clip, each named after its source file, and no synthesized placeholder clip remains |

---

## 11. Edge Cases

| ID | Category | Scenario | Expected Handling | AC |
| --- | --- | --- | --- | --- |
| EC-01 | Invalid input | A file without the `SAH\0` magic, or a `.3DC`/`.ANI` with a malformed header | Non-zero exit for the archive; a named parse error for a single asset, batch continues | AC-03, AC-07, AC-10 |
| EC-02 | Empty data | A race has no source mesh in staging | That race is skipped and reported; the other prefabs still build; exit 0 | AC-15 |
| EC-03 | Permission | `data.saf` is locked by another process, or the staging folder is not writable | The tool exits non-zero naming the path and the OS error; nothing partial is left behind | AC-03 |
| EC-04 | Failure | `data.saf` is truncated relative to the index, or the disk fills mid-extraction | Non-zero exit with `Payload truncated: expected <n> bytes`; the partial staging folder is removed | AC-03 |
| EC-05 | Unexpected behavior | The archive is repacked between runs (as `data.sah.bak` shows has already happened once) | The revision hash mismatch is detected and refused rather than silently merged | AC-04 |

---

## 12. Testing Strategy

### Unit Testing

| Target | Cases | Covers |
| --- | --- | --- |
| `ShaiyaArchiveReader.Open` | Valid `SAH\0`; wrong magic; truncated payload; revision hash stability | AC-01, AC-03, AC-04 |
| `Shaiya3dcReader.Parse` | Declared vertex and triangle counts honoured; bone weights normalised; truncated file raises a located error | AC-05, AC-06, AC-07 |
| `ShaiyaAniReader.Parse` | Frame count and duration honoured; unknown bone rejected; malformed file raises a located error | AC-08, AC-09, AC-10 |
| `ManifestWriter` | Two runs on identical input produce byte-identical output; revision change detected | AC-02, AC-04 |
| Extractor CLI `--filter` | A glob writes only matching entries; the manifest still lists the full index and records the pattern; no `--filter` writes every entry | AC-23 |

### Integration Testing

| Flow / Endpoint | Setup | Assertion | Covers |
| --- | --- | --- | --- |
| Batch conversion resilience | 10 staged `.3DC`, 1 truncated | 9 convert, 1 reported, run exits reporting the skip | AC-07 |
| Import settings enforcement | Import a texture and a mesh under `Assets/Art/Generated/` | ASTC 6×6 / max 1024 / mipmaps on; `isReadable` false, compression Medium | AC-11, AC-12 |
| Rig and clip fidelity | Staged parts and clips for a race | Bone count equals the widest part's; source bone indices preserved; one animator state per converted clip | AC-25, AC-26 |
| Prefab assembly | Staged parts for 4 races, then for 3 races | 4 prefabs with renderer, animator and instanced material; then 3 prefabs plus a report | AC-13, AC-14, AC-15 |
| Budget enforcement | A 7,500-triangle prefab and a 12,000-triangle prefab | Pass, then a failure naming prefab, metric, measured and allowed | AC-16, AC-17 |
| Addressables group settings | The built `CharacterArt` group | Build and load paths resolve through profile variables and a placeholder `RemoteLoadPath` exists | AC-24 |
| Addressables load | Built `CharacterArt` group | 4 prefabs load within 2 s and play an idle clip | AC-19, AC-20 |

### Manual Testing Scenarios

| # | Precondition | Steps | Expected Result | Covers |
| --- | --- | --- | --- | --- |
| MT-01 | A clean checkout and the real `data.saf` | Run the extractor end to end, watching peak memory in Task Manager | Completes; peak memory below 512 MB; source archive hashes unchanged | AC-21, AC-22 |
| MT-02 | Converted prefabs in the Editor | Open each race prefab and scrub its idle clip in the Animation window | The mesh deforms correctly with no broken bone transforms | AC-20 |
| MT-03 | A full pipeline run | Run `git status --short` in `shaiya-mobile/` | No generated or staged path is listed as untracked | AC-18 |

**Test command:** `dotnet test tools/asset-converter/tests/` for the readers; Unity Test Runner EditMode and PlayMode for the Unity-side suites.

---

## 13. Security Considerations

### Authentication

- N/A — the pipeline is offline developer tooling. It opens no socket, contacts no service, and requires no credential.

### Authorization

| Role | Allowed | Denied Response |
| --- | --- | --- |
| Developer (local machine) | Read `data.sah`/`data.saf`, write the staging folder and `Assets/Art/Generated/` | N/A — no privileged runtime action exists; file-system permissions are enforced by the OS and surfaced as EC-03 |

### Validation

| Field | Rules | Error Response |
| --- | --- | --- |
| Archive magic | First 4 bytes equal `SAH\0` | Non-zero exit, `Not a SAH archive: <path>` |
| Entry offset and size | `offset + size` must not exceed the `data.saf` length | Non-zero exit, `Payload truncated: expected <n> bytes` |
| Entry path | Must resolve inside the staging folder after normalisation | Entry rejected and logged; a path escaping the staging root is never written |
| `.3DC` declared counts | Vertex and triangle counts must match the bytes available | Parse error naming the file and byte offset; batch continues |
| Archive revision | Must equal the recorded hash when extracting into an existing staging folder | Non-zero exit, `Archive revision changed: <old> -> <new>` |

### Data Protection

- **Sensitive fields:** N/A — the archive holds game artwork, not personal data. No credential, token or account identifier passes through this pipeline.
- **Exposure rules:** The manifest records paths, sizes and offsets only — no archive content is logged. Generated art is excluded from git by FR-07.
- **Write protection:** `data.sah` and `data.saf` are opened read-only; AC-22 asserts their hashes are unchanged after a run. The extractor never repacks or re-encrypts the source.

### API Security

- **Object access (IDOR):** N/A — no record ID crosses a trust boundary; the pipeline has no multi-user surface.
- **Mass assignment:** N/A — no request binding exists in this ticket.
- **Rate limits:** N/A — no network route exists in this ticket.
- **Path traversal:** An archive entry whose normalised path escapes the staging root is rejected and logged rather than written — the one real injection surface in this ticket, since entry paths come from an untrusted binary index.

---

## 14. Implementation Notes

- **Conventions to follow:** `conditional/mobile-game.md` §1, §2.D, §2.E; `conditional/code-quality.md`; the CLI shape of `tools/data-extractor/` from T00001.
- **Do not change:** `Shaiya Core Client/data.saf`, `data.sah` and `data.sah.bak` (read-only source — repacking destroys the only copy of the artwork); everything else in `Shaiya Core Client/`; `Tools/` and `tools/` executables (invoked, never recompiled); `tools/data-extractor/` (T00001's MSSQL tool, a different tool from this ticket's asset extractor); `Assets/Scripts/Data/**` (T00001); `Assets/Scripts/Input/**`, `Core/**`, `Assets/Settings/URP-*` (T00002); `Assets/Scripts/UI/**` and `Assets/Prefabs/UI/**` (T00003); `Server Files/`, `Database/*.bak`, `graphify-out/`, `.agents/specs/shaiya-mobile/ROADMAP.md`.
- **Known pitfalls:** The `.3DC` and `.ANI` binary layouts are **not documented anywhere in this repository** — the readers are reverse-engineering work, and a wrong vertex stride or bone-weight layout produces a mesh that imports cleanly and renders as garbage, so AC-05 and AC-06 assert against header-declared counts rather than eyeballing the result. `data.saf` is 3.37 GB: buffering it will exhaust memory, so stream every entry (NFR-03). Archive entry paths come from an untrusted binary index and must be normalised before use (§13 Path traversal). Generated assets and their `.meta` files must both be gitignored, or Unity will re-add GUID churn on every clone. `data.sah.bak` proves the archive has already been repacked once, so the revision hash is not theoretical. The reverse-engineering in TASK-08 and TASK-09 starts only after TASK-00's spike has ruled out a CLI on the `Tools/` executables and an existing published format reference (D-11).
- **Config / environment:** .NET 8 or .NET 9 SDK for the CLI tools (per `shaiya-mobile/README.md` Prerequisites). Unity Addressables package (`com.unity.addressables`). Roughly 10 GB of free disk for the staging folder.
- **Deployment / rollback:** The generated art is built into a local Addressables bundle, not into the APK/AAB source tree, and under D-16 it may not be shipped or hosted at all: a public build carries no artwork, and the end user generates it from their own installation. Rollback is unaffected by that. Rollback is `git revert` of the T00004 branch merge plus deleting `Assets/Art/Generated/` and the staging folder; because neither is tracked, reverting the branch alone leaves them on disk and they must be removed by hand.
- **Review findings:**
  - verify v1 #1 — a race prefab must be skinned to the rig its `.3DC` parts declare (40–58 bones), never a fixed fallback rig, and source bone indices must reach the mesh unchanged → fixed 2026-10-31.
  - verify v1 #2 — every staged `.ANI` for a race must become an `AnimationClip` on that race's prefab; a synthesized clip is not a conversion → fixed 2026-10-31.
  - verify v1 #3 — `.3DC` has exactly one parser (`Assets/Scripts/Formats/Shaiya3dcReader.cs`, shared by the Editor and the CLI), and every per-file parse is isolated so one bad file cannot abort a build → fixed 2026-10-31.
  - verify v1 #4 — a generated mesh asset ships with `m_IsReadable: 0`; the model post-processor cannot reach a native `.asset` mesh, so the builder clears the flag itself → fixed 2026-10-31.
  - verify v1 #5 — AC-11's ETC2 RGBA8 Android fallback is not expressible against an ASTC override → requirement corrected in spec v1.2 (D-12); the finding's premise is gone, so a scoped `/webkit-verify T00004 AC-11` closes it in the report.
  - verify v1 #6 — a race with no staged part is skipped and reported; the production path never fabricates geometry → fixed 2026-10-31.
  - verify v1 #7 — the branch diff must not carry re-serialised `Assets/Prefabs/UI/**` or `Assets/Scenes/Bootstrap.unity` → fixed 2026-10-31.
  - code-review v1 #1 — a generated `AnimationClip` must be quaternion-continuous: call `EnsureQuaternionContinuity()` before the clip is finalised, or sign-flipped keys make a bone interpolate the long way → fixed 2026-10-31.
  - investigation 2026-10-31 — the `.3DC` bind-pose matrices are row-major: transpose them before reading, and take the bone's position and rotation through `Matrix4x4.GetColumn(3)` and `Matrix4x4.rotation`. Reading them row-for-row collapsed every bone onto the prefab root, which the rest pose hid because the bind poses are recomputed from those same transforms → fixed 2026-10-31.
  - verify v3 #8 — texture conversion must run inside a documented flow: the Editor build converts each race's staged part textures into `Assets/Art/Generated/Textures/<Race>/` so the post-processor governs them → fixed 2026-10-31. **Resolved 2026-10-31:** applying them is out of scope for this ticket (D-15, §4 Not Included); a follow-up ticket owns the atlas and the material change.
  - verify v1 #1 follow-up — the 64-bone budget the rig fix needs is recorded in spec v1.2 (FR-06, NFR-02, AC-16, A-03, D-07); code and spec now agree.

---

## 15. Assumptions and Decisions

### Assumptions

| ID | Assumption | Impact if Wrong | Confirmed By |
| --- | --- | --- | --- |
| A-01 | `data.sah`/`data.saf` use the standard Shaiya SAH index format | The reader must be rewritten against the real layout; FR-01 and its ACs change | Partially confirmed — `SAH\0` magic verified at offset 0; the index record layout is not verified |
| A-02 | The four playable races map to the server's `HU`, `EL`, `BA`, `DE` codes as Human, Elf, Vail, Deatheye | Prefab names and the race mapping change; cosmetic unless the mesh-to-race mapping is also wrong | Confirmed — `Server Files/PSM_Client/Bin/Data/Map.ini:30-33` defines all four start positions |
| A-03 | A budget of 8,000 triangles, 64 bones, 2 materials and 1024² textures is right for the target devices | The budget test's thresholds change; one constant per metric | Confirmed — user decision, 2026-10-31 (D-07 as revised in v1.2); revisit after the first on-device profiling pass |
| A-04 | `Shaiya File Converter V2.exe` cannot be driven from a build script | If it has a CLI, much of FR-02 and FR-03 could be replaced by invoking it, saving the reverse-engineering effort | Unconfirmed — GUI binary, no documented CLI in the repository; TASK-00 proves or disproves it before TASK-08 (D-11) |
| A-05 | The project's proprietary licence permits using this artwork in the new mobile client | A licensing problem would block shipping any converted asset | Confirmed in part — `shaiya-mobile/README.md` states "Proprietary / Private project for Shaiya Server mobile development" |
| A-06 | Base race bodies without equipment visuals are sufficient for this milestone | Equipment-on-body rendering becomes a larger follow-up ticket | Unconfirmed — the ROADMAP names "Character Prefabs (Human, Elf, Vail, De' some)" only |

### Technical Decisions

| ID | Decision | Alternatives Rejected | Reason |
| --- | --- | --- | --- |
| D-01 | Converted art is delivered through Addressables and excluded from git | Committing `Assets/Art/` directly; Git LFS | User decision, 2026-10-25. The source archive is 3.37 GB; committing the converted output would permanently bloat a repository that currently tracks one file, and git history cannot be shrunk later without a rewrite |
| D-02 | The pipeline is written as .NET CLI tools plus Unity Editor post-processors, not as a manual GUI workflow | Driving `SahEditor v2.22.exe` and `Shaiya File Converter V2.exe` by hand | A manual step cannot be re-run reproducibly or asserted by a test; AC-02's byte-identical manifest is the guard against silent divergence |
| D-03 | A SHA-256 revision hash of `data.sah` identifies the archive version, and a mismatch refuses the run | Overwriting the staging folder; merging new entries | `data.sah.bak` shows the archive has already been repacked once; a silent merge would mix two archive revisions with no way to tell afterwards |
| D-04 | One malformed asset reports and skips rather than aborting the batch | Failing the whole run on the first bad file | With thousands of entries from a reverse-engineered format, an abort-on-first-error run would never complete; NFR-05 makes the skip list the deliverable |
| D-05 | Import settings are enforced by asset post-processors rather than documented as a manual step | A written checklist for importers | A post-processor cannot be forgotten; a checklist can, and a single un-compressed 2048² texture breaks the memory budget silently |
| D-06 | Scope is limited to the four playable race bodies | Including monsters, NPCs, items and terrain in the same ticket | The ROADMAP scopes this milestone to character visuals; the archive also holds mobs, items, effects and terrain for 82 maps, which would make the ticket unreviewable |
| D-07 | The mobile budget is fixed at 8,000 triangles, 64 bones (4 influences per vertex), 2 materials and 1024² textures per character, against a scene target of ≤ 100 draw calls | Decimating every rig to 48 bones; waiting for a profiled device-tier budget; a looser 12,000-triangle cap | User decision, 2026-10-31. Each threshold is one constant, so an unanswered question is not worth blocking on; 48 bones keeps GPU skinning on mid-tier Android, and ≤ 2 materials plus GPU instancing is what makes the 100-draw-call scene target reachable in T00006. 1024² holds because every asset in this ticket is a player character; non-player characters get 512² in their own ticket |
| D-08 | The extractor takes an optional `--filter <glob>` and is reused by later tickets | A second extractor in the icon and `.svmap` tickets; widening this ticket to extract them | User decision, 2026-10-31 (Q-04, Q-05). One argument keeps D-06's scope intact and still prevents a duplicate unpacker being written twice against the same reverse-engineered index |
| D-09 | The Addressables group is built locally, but its paths are bound to profile variables including a placeholder `RemoteLoadPath` | Hard-coding local paths now and regrouping when a CDN appears; standing up hosting in this ticket | User decision, 2026-10-31 (Q-03). D-01 keeps 3.37 GB of art out of git, so remote delivery is where this ends — just not here; a profile variable makes that a switch rather than a rework of every group |
| D-10 | "Parsec Asset Converter Bridge" is the collective name for this ticket's two CLI tools | Hunting for a third-party tool by that name; renaming the ROADMAP cell | User decision, 2026-10-31 (Q-06). The name appears once, in ROADMAP.md:28, beside "Unity Character Prefabs" — a list of what this milestone builds |
| D-12 | The Android texture override is ASTC 6×6 with no second format | An ETC2 RGBA8 fallback alongside ASTC; switching the Android format to ETC2_RGBA8 | User decision, 2026-10-31 (verify v1 Finding #5). Unity exposes one format per platform override, and `androidETC2FallbackOverride` applies only when the chosen format is ETC2, so "ASTC with an ETC2 fallback" is not expressible. ASTC is supported by effectively every Android device since ~2016 |
| D-13 | A race prefab carries the rig its source files declare, and one clip per staged `.ANI` of its body prefix | A fixed eight-bone rig with bone indices folded by modulo; a single synthesized idle clip | Verify v1 Findings #1 and #2. The measured source rigs are 40 (Human), 58 (Elf), 51 (Vail) and 44 (Deatheye) bones, which is what drove D-07 to 64; folding them onto a smaller rig binds vertices to the wrong bone and tears the mesh under any clip |
| D-16 | The converted artwork is never redistributed: it stays out of the repository, out of any build this project publishes, and off any server this project runs. An end user generates it locally from their own legitimate game installation | Shipping the converted art inside the build; hosting it on the project's own CDN | Ticket owner, 2026-10-31 (resolves Q-07). The artwork remains the intellectual property of Nexon/Sonov and is not licensed for public commercial redistribution. Two consequences: D-01's exclusion from git is now a licensing requirement and not only a repository-size one; and D-09's `RemoteLoadPath` placeholder may not serve character art, so the remote-hosting path it was left open for is closed for this content and remains available only for assets this project owns |
| D-15 | Texture **application** is deferred to a follow-up ticket; T00004 converts textures and stops there | Packing a per-race 1024² atlas and remapping the merged mesh's UVs inside this ticket; six submeshes with six per-part materials | User decision, 2026-10-31, after verify v3 Finding #8. The atlas route is the only one that holds D-07's ≤ 2 materials and the ≤ 100 draw-call target, but it is substantial new conversion work on a ticket that is otherwise complete; the submesh route would put six materials and six draw calls on every character, breaching D-07. Splitting keeps this branch mergeable and gives the atlas work a ticket of its own |
| D-14 | `.3DC` and `.ANI` are parsed by one implementation in `Assets/Scripts/Formats/`, linked into the CLI by `<Compile Include>` | A second parser in the Editor assembly; the Editor consuming an intermediate file the CLI writes | Verify v1 Finding #3. Unity compiles only what lives under `Assets/`, so the shared file lives there and the CLI links it; two parsers had already drifted on UV orientation and on bounds checking |
| D-11 | A timeboxed spike (TASK-00) probes the `Tools/` executables for a CLI and looks for a published `.3DC`/`.ANI` reference before any reader is written | Starting the readers immediately; blocking the ticket on an answer from the tool authors | User decision, 2026-10-31 (Q-01). A found CLI or a known-good header layout turns FR-02 and FR-03 from reverse-engineering into porting; an hour spent first is cheap against A-04 being wrong |

### Open Questions

| ID | Question | Owner | Blocks |
| --- | --- | --- | --- |
| ~~Q-01~~ | ~~Do the `Tools/` executables expose a command line, and are `.3DC`/`.ANI` format specifications available externally?~~ | — | Resolved 2026-10-31 — not waited on; TASK-00 answers it inside the ticket (D-11) |
| ~~Q-02~~ | ~~What are the per-character mobile budgets?~~ | — | Resolved 2026-10-31 — D-07 fixes the thresholds; A-03 records the revisit trigger |
| ~~Q-03~~ | ~~Are Addressables served from a remote CDN, or bundled locally?~~ | — | Resolved 2026-10-31 — D-09: local build, remote-capable profile |
| ~~Q-04~~ | ~~Who extracts UI item icon artwork for T00003?~~ | — | Resolved 2026-10-31 — a follow-up ticket, using this extractor's `--filter` (D-08) |
| ~~Q-05~~ | ~~Who converts the 82 `.svmap` maps into Unity scenes?~~ | — | Resolved 2026-10-31 — T00006, using this extractor's `--filter` (D-08) |
| ~~Q-06~~ | ~~Is the "Parsec Asset Converter Bridge" an existing tool or this ticket's component?~~ | — | Resolved 2026-10-31 — D-10: it is this ticket's two CLI tools |
| ~~Q-07~~ | ~~Does a licence permit redistributing Nexon/Sonov Shaiya client artwork in a new mobile client, and does the answer change where the converted assets may be hosted?~~ | — | Resolved 2026-10-31 — D-16: not permitted for public commercial redistribution; assets are excluded from public distribution and extracted locally by the end user. Closes the last open question on this ticket |

---

## 16. Change Log

| Version | Date | Type | Change | Reason / Impact | Changed Sections |
| --- | --- | --- | --- | --- | --- |
| 1.0 | 2026-10-25 | Initial | Created specification | — | All |
| 1.3 | 2026-10-31 | Minor | §4's CDN row now states that the profile-switch route excludes the converted artwork | Spec error found by verify run v5 (Case 1): the row read as a future option for this content, which D-16 forbids | §4 |
| 1.3 | 2026-10-31 | Minor | Q-07 resolved into D-16 (artwork is never redistributed; the end user extracts locally); §4 gains the matching Not Included row and §14's deployment note is corrected | Ticket owner's licensing answer of 2026-10-31. Classified Minor: no FR, AC, task or built behaviour changes — an implementer working from v1.3 before and after this row builds the same thing. D-01 and D-09 are annotated, not altered | §4, §14, §15 |
| 1.3 | 2026-10-31 | Minor | Review findings recorded — /webkit-fix T00004 --investigation: the row-major bind-pose rule | Bookkeeping only; no requirement changed | §14 |
| 1.3 | 2026-10-31 | Minor | Status Draft → Approved | Ticket owner approved v1.3 on 2026-10-31; no requirement changed | Metadata |
| 1.3 | 2026-10-31 | Minor | §8 `TextureConverter` path corrected to `Assets/Scripts/Formats/` in both tables | Spec error found by verify run v4 (Case 1): the file moved with the v3.1 fix so the Editor could call it, as D-14 prescribes, but §8 still named the old `tools/` path | §8 |
| 1.3 | 2026-10-31 | Major | Applying converted textures moved to §4 Not Included (D-15) | Stakeholder decision of 2026-10-31 following verify v3 Finding #8: the six per-part source textures cannot be applied under AC-14's single shared material without atlas packing and UV remapping. Conversion (FR-04, AC-11) is unchanged and already works; no requirement this ticket still builds is affected, so the plan gains no task | §4, §14, §15, §16 |
| 1.2 | 2026-10-31 | Minor | Review findings recorded — /webkit-fix T00004 --verify (run v3): #8 | Bookkeeping only; no requirement changed | §14 |
| 1.2 | 2026-10-31 | Minor | SC-03 bone limit 60 → 64 | Spec error found by verify run v3 (Case 1): the v1.2 amendment moved FR-06, NFR-02, AC-16 and D-07 to 64 but missed SC-03 | §2 |
| 1.2 | 2026-10-31 | Minor | Review findings recorded — /webkit-fix T00004 --code-review (run v1): #1 | Bookkeeping only; no requirement changed | §14 |
| 1.2 | 2026-10-31 | Major | Bone budget 48 → 64 (FR-06, NFR-02, AC-16, A-03, D-07); dropped AC-11's ETC2 RGBA8 fallback clause (FR-04, SC-04, D-12); pinned rig and clip fidelity as requirements (FR-03, FR-05, AC-25, AC-26, D-13); moved the shared readers to `Assets/Scripts/Formats/` in §8 (D-14) | Stakeholder decision of 2026-10-31 following verify v1: the source rigs are 40–58 bones, so 48 was unbuildable, and the ETC2 clause is not expressible in Unity. Brings the spec in line with the code the fix pass delivered; no new build work | Metadata, §2, §6 (FR-03, FR-04, FR-05, FR-06), §7, §8, §10, §12, §15, §16 |
| 1.1 | 2026-10-31 | Major | Resolved Q-01 to Q-06 into D-07 to D-11; added `--filter` to FR-01 (AC-23) and profile-variable paths to FR-07 (AC-24); set the bone budget to 48 (FR-06, AC-16); raised Q-07 on source-artwork licensing | Open questions no longer gate the spec. Two requirements gained behavior, so the plan gains TASK-00 and revises TASK-06, TASK-17 and TASK-18 | Metadata, §4, §6 (FR-01, FR-06, FR-07), §8, §10, §14, §15, §16 |
| 1.1 | 2026-10-31 | Minor | Review findings recorded — /webkit-fix T00004 --verify (run v1): #1–#4, #6, #7 fixed; #5 open | Bookkeeping only; no requirement changed. The 64-bone conflict and AC-11's ETC2 clause both still need /webkit-specify | §14 |
| 1.1 | 2026-10-31 | Minor | NFR-02 bone limit 60 → 48 | Spec error found by verify run v1 (Case 1): NFR-02 kept v1.0's figure while FR-06, AC-16 and D-07 moved to 48. No code change — the implementation and its tests already use 48 | §7 |
