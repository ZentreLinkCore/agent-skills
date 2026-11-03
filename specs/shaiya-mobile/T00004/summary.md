# Ticket Summary — 3D Asset Pipeline & Character Visuals

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (shaiya-mobile) |
| Feature | 3D Asset Pipeline & Character Visuals |
| Branch | `T00004` (base `origin/main`) — committed as `52672ef`, 1 commit ahead, **not pushed** |
| Spec | spec.md v1.3 — **Done** |
| Plan | plan.md rev 5 — **Done** (23/23 tasks) |
| Summary Run | v2 — 2026-10-31 — ticket closed since v1: MT-02 performed, Q-07 resolved into D-16, verify v5 ✅ PASS, work committed; `investigation.md` added as a source (v1 omitted it) |
| Sources | spec v1.3, plan rev 5, task.md, verify v5, code-review v1.1, investigation v1, context.md v1, touched-files.md v1, `git diff origin/main...52672ef` |

> **Three places where sources disagree.** (1) `verify.md` v5's Metadata calls the spec *Approved*; `spec.md` itself reads **Done** — the source wins, and the verify line was written before that same run's Phase 7 closed the ticket. (2) `task.md` §4 says the branch is uncommitted with 0 commits ahead; git shows `52672ef` — git wins. (3) `task.md` §4 and spec §15 D-15 both say "next free number is **T00007**"; T00007 was since allocated to a different defect (the sit-pose investigation, now parked), so the next free number is **T00008**.

---

## 1. Feature Purpose

Extracts Shaiya `.3DC` meshes, `.ANI` animations and textures from the packed 3.14 GB `data.saf` client archive, converts them to Unity formats, and assembles mobile-ready character prefabs for the four playable races, delivered through Addressables instead of committed to git (spec §1). Every asset was sealed in a proprietary binary archive Unity cannot import, and no converter existed in the repository (spec §1, §3). T00006 cannot render a player without these prefabs, and the repository cannot absorb gigabytes of art without a delivery strategy (spec §1).

## 2. Status

- Specify: spec v1.3 **Done**, plan rev 5 **Done** (spec Metadata, plan Metadata)
- Implement: **23/23 tasks** (plan §4–§7; TASK-21 closed by MT-02)
- Verify: ✅ **PASS — READY FOR MERGE**, 26/26 AC met, 0 findings open (verify v5)
- Code review: **APPROVED WITH COMMENTS**, 0 CRITICAL/HIGH open (code-review v1.1)
- Investigate: ✅ **ROOT CAUSE CONFIRMED**, fixed (investigation §1, §9)
- Fix: three passes — verify #1–#4, #6–#8; code-review #1; the investigation's root cause (verify v3.1, code-review v1.1, investigation §9)
- Design review: not run (no `design-review.md`)

**Done.** Every closing condition holds as of 2026-10-31 (verify v5 §8): full-run ✅ PASS, no CRITICAL or HIGH open, 23/23 tasks ticked, no Open Question (Q-07 → D-16), spec Approved at the time of closing. The one thing left outside the workflow is pushing `52672ef` and opening its merge request.

## 3. Files Changed

76 paths in `52672ef`; **46 excluding Unity `.meta` files**, which is the figure the table counts. All 35 rows of plan §3 were changed — none planned-but-not-changed. Generated art under `Assets/Art/Generated/` is gitignored by design (D-01) and absent by intent.

| Path | Change | Layer | Why | Match |
| --- | --- | --- | --- | --- |
| `tools/asset-extractor/` — `ShaiyaArchiveReader.cs`, `ManifestWriter.cs`, `Program.cs`, `.csproj` | A | backend CLI | Archive extraction with a reproducible manifest (plan TASK-03–06) | planned + changed |
| `tools/asset-converter/` — `BatchRunner.cs`, `.csproj` | A | backend CLI | Batch conversion with per-file error isolation (plan TASK-07, TASK-11) | planned + changed |
| `Assets/Scripts/Formats/` — `Shaiya3dcReader.cs`, `ShaiyaAniReader.cs`, `TextureConverter.cs`, `Formats.asmdef`, `IsExternalInit.cs` | A | shared | One parser per format, linked into the CLI (spec §8, D-14) | planned + changed |
| `Assets/Editor/AssetPipeline/` — `CharacterPrefabBuilder.cs`, `ShaiyaRaceSourceLoader.cs`, `CharacterAnimationImporter.cs`, `AddressablesGroupSetup.cs`, `MeshImportPostprocessor.cs`, `TextureImportPostprocessor.cs`, `AssetPipeline.Editor.asmdef` | A | Unity Editor | Rig and clip import, import settings, prefab assembly, Addressables group (plan TASK-12–17) | planned + changed |
| `Assets/Art/Materials/URP-MobileLit-Character.mat` | A | Unity asset | Shared instanced URP material (plan TASK-15) | planned + changed |
| 5 .NET test files, 7 EditMode test files, 1 PlayMode test file | A | tests | Per-task tests (plan §3 rows 18–29, 34) | planned + changed |
| `.gitignore` | M | config | Excludes the generated and staged trees (plan TASK-02, FR-07) | planned + changed |
| `Packages/manifest.json` | M | config | Addressables 2.11.2 (plan TASK-01) | planned + changed |
| `CHANGELOG.md` | M | docs | `0.5.0` entry (plan TASK-22) | planned + changed |
| `Assets/Tests/EditMode/Art/AnimationClipContinuityTests.cs` | A | tests | Regression for code-review v1 #1 | changed, not planned |
| `Assets/Tests/EditMode/Art/GeneratedTextureConversionTests.cs` | A | tests | Regression for verify v3 #8 | changed, not planned |
| `Assets/Tests/EditMode/Art/RigPlacementTests.cs` | A | tests | Regression for the investigation's root cause — asserts bone *placement* (investigation §9) | changed, not planned |
| `Assets/Tests/PlayMode/Art/CharacterDeformationSanityTests.cs` | A | tests | Regression for the investigation's root cause (investigation §9) | changed, not planned |
| `Assets/Tests/EditMode/Tests.EditMode.asmdef`, `Assets/Tests/PlayMode/Tests.PlayMode.asmdef` | M | tests | Assembly references the new tests need | changed, not planned |
| `tools/*/tests/*.Tests.csproj` (2) | A | tests | Test project files | changed, not planned |
| `Packages/packages-lock.json`, `ProjectSettings/ProjectSettings.asset`, `ProjectSettings/EditorBuildSettings.asset` | M | config | Machine-generated by the package install and the `0.5.0` bump | changed, not planned |

`Assets/Prefabs/UI/**` and `Assets/Scenes/Bootstrap.unity` are absent from the diff, which is the point of verify v1 #7.

## 4. Architecture Decisions

- Converted art ships through Addressables and is excluded from git — a 3.14 GB source archive would permanently bloat the repo (spec §15 D-01).
- The pipeline is .NET CLI tools plus Unity Editor post-processors, not a manual GUI workflow — a manual step cannot be re-run or asserted (spec §15 D-02).
- A SHA-256 hash of `data.sah` identifies the archive revision; a mismatch refuses the run rather than merging (spec §15 D-03).
- One malformed asset reports and skips; it never aborts the batch (spec §15 D-04, NFR-05).
- Import settings are enforced by asset post-processors, not a written checklist (spec §15 D-05).
- Scope is the four playable race bodies only (spec §15 D-06).
- Mobile budget: 8,000 triangles, **64 bones**, 2 materials, 1024² textures, against a ≤ 100 draw-call scene target. Raised from 48 after measurement showed the source rigs are 40–58 bones (spec §15 D-07, spec v1.2 change log).
- The extractor takes `--filter <glob>` so later tickets reuse it instead of writing a second unpacker (spec §15 D-08).
- The Addressables group builds locally but binds its paths to profile variables, including a placeholder `RemoteLoadPath` (spec §15 D-09) — which D-16 since closed to this content.
- "Parsec Asset Converter Bridge" is this ticket's own two CLI tools, not a third-party tool (spec §15 D-10).
- A timeboxed spike (TASK-00) probes the `Tools/` executables before any reader is written (spec §15 D-11).
- The Android texture override is ASTC 6×6 with no second format — Unity cannot express "ASTC with an ETC2 fallback" (spec §15 D-12, from verify v1 #5).
- A race prefab carries the rig its source files declare and one clip per staged `.ANI` of its body prefix (spec §15 D-13, from verify v1 #1 and #2).
- `.3DC` and `.ANI` are parsed by one implementation in `Assets/Scripts/Formats/`, linked into the CLI — Unity compiles only what lives under `Assets/` (spec §15 D-14, from verify v1 #3).
- Texture **application** is deferred to a follow-up ticket; T00004 converts textures and stops (spec §15 D-15, from verify v3 #8).
- **The converted artwork is never redistributed** — out of the repo, out of any published build, off any server this project runs; an end user generates it locally from their own legitimate installation. It remains Nexon/Sonov's intellectual property and is not licensed for public commercial redistribution (spec §15 D-16, resolving Q-07).
- `.3DC` bind poses are read as world→bone (`.inverse` kept) — settled by measuring which interpretation puts bones inside the part's own vertex range, 17 of 40 versus 1 of 40 (investigation §9).

## 5. Important Constraints

Anything changing this area must keep:

- A prefab is skinned to the rig its `.3DC` files declare (40–58 bones), never a fixed fallback, and source bone indices reach the mesh unchanged (spec §14, verify v1 #1).
- Every staged `.ANI` of a race's body prefix becomes an `AnimationClip` on that prefab; a synthesized clip is not a conversion (spec §14, verify v1 #2).
- A generated `AnimationClip` is quaternion-continuous — call `EnsureQuaternionContinuity()` before finalising, or sign-flipped keys make a bone interpolate the long way (spec §14, code-review v1 #1).
- **`.3DC` matrices are row-major (DirectX): transpose on conversion.** Reading a row-major translation from `GetColumn(3)` yields `(0,0,0,1)` and collapses the whole skeleton onto the prefab root (spec §14, investigation §1).
- **The rest pose proves nothing about skinning.** `PersistMesh` recomputes `mesh.bindposes` from whatever bone transforms the builder produces, so a wrongly-placed rig still renders correctly at rest; the damage only appears once a clip rotates a bone (investigation §1).
- `.3DC` has exactly one parser, shared by the Editor and the CLI, and every per-file parse is isolated so one bad file cannot abort a build (spec §14, verify v1 #3).
- A generated mesh asset ships with `m_IsReadable: 0`; the model post-processor cannot reach a native `.asset` mesh, so the builder clears the flag itself (spec §14, verify v1 #4).
- A race with no staged part is skipped and reported; the production path never fabricates geometry (spec §14, verify v1 #6).
- Texture conversion runs inside a documented flow, into `Assets/Art/Generated/Textures/<Race>/` where the post-processor governs it (spec §14, verify v3 #8).
- The branch diff must not carry re-serialised `Assets/Prefabs/UI/**` or `Assets/Scenes/Bootstrap.unity` (spec §14, verify v1 #7).
- Security: archive entry paths are untrusted — normalise and confine them before any write (spec §13 Path traversal). Both archive files are opened read-only; AC-22 asserts their hashes are unchanged (spec §13).
- Licensing: nothing derived from the client archive may enter the repository, a published build, or project-controlled hosting (spec §15 D-16, §4).
- Do not change: `Shaiya Core Client/*`, `Tools/`, `tools/data-extractor/` (T00001), `Assets/Scripts/Data/**` (T00001), `Assets/Scripts/Input|Core/**` and `Assets/Settings/URP-*` (T00002), `Assets/Scripts/UI/**` and `Assets/Prefabs/UI/**` (T00003), `Server Files/`, `Database/*.bak`, `graphify-out/`, the ROADMAP (spec §14).

## 6. Open Items

- **`52672ef` is unpushed**, 1 commit ahead of `origin/main`, with no merge request (git; verify v5 §8 recommends READY FOR MERGE).
- **Four deferrals share no ticket** — D-15 texture application (atlas, UV remap, per-race material), D-16's end-user extraction path, Q-04 UI item icons for T00003, Q-05 `.svmap` terrain for T00006 (verify v5 §8, task.md §4). Next free number is **T00008**.
- **H4 quaternion handedness was never re-assessed in writing.** The investigation deferred it to the post-fix MT-02 check; MT-02 passed, but no document records H4 as cleared (investigation §8).
- **H5 became T00007 and is parked.** The investigation flagged that the discarded `.ANI` base matrix could be a second defect; T00007 pursued it, the fix regressed every animation and was reverted, and the ticket is parked with the root cause unknown (investigation §8; T00007 investigation §9).

**Optional, not scheduled:** code-review 4 MEDIUM + 1 LOW (#2–#6); verify Improvements #1–#12, all open except #3 (closed by Finding #8's fix).

## 7. Future Improvements

- Applying converted textures: atlas packing, UV remapping, per-race material (spec §4 Not Included, D-15).
- An end-user-facing extraction step, so a published build can generate the art locally (spec §4 Not Included, D-16).
- Monster, NPC and item meshes (spec §4 Not Included).
- Terrain and map geometry `.svmap` — owned by T00006 via the extractor's `--filter` (spec §4 Not Included, Q-05).
- UI item icon artwork for T00003 — a follow-up ticket via `--filter`, unallocated (spec §4 Not Included, Q-04).
- Character customisation, equipment visuals, dyes and costumes (spec §4 Not Included).
- An asset CDN — open only for assets this project owns, never the converted artwork (spec §4 Not Included, D-09, D-16).
- Audio extraction (spec §4 Not Included).
- Bound the recursion in `ReadFolderTree` over the untrusted folder tree (code-review v1 #2).
- Batch the ~900 asset writes with `StartAssetEditing`/`StopAssetEditing` (code-review v1 #4, verify v4 #10).
- Build the pipeline once per EditMode run instead of three times, into a temp folder (code-review v1 #5).
- Remove the dead ETC2 fallback line and its stale doc comment (code-review v1 #6, verify v2 #5).
- Dispatch more than `.dds` in `BatchRunner`, and report unhandled extensions (verify v1 #1).
- Size the rig to cover clip bone indices so the two mount animations bind (verify v2 #6).
- Move test scaffolding out of the Editor assembly (verify v2 #7).
- Move the scene preview behind its own menu item (verify v3 #8).
- Make `BatchRunner` a library or document its invocation (verify v3 #9).
- Deferred-modulo Adler-32 (verify v4 #11).
- A direct unit test for `ToUnityMatrix`, the function the collapsed-rig defect turned on (verify v5 #12).

> **code-review v1 #3** (`LookRotation` instead of `Matrix4x4.rotation`) is recorded two ways. `code-review.md` still carries `**Resolution:** Open` — no fix pass ever closed it — while `investigation.md` §9 states the `LookRotation`/`forward`/`up` block was removed by the root-cause fix and that this "also closes `code-review.md` Finding #3". Neither document was reconciled with the other. Check the code before scheduling it.

## 8. Source Index

| Document | Run / Version | Status | Open it for |
| --- | --- | --- | --- |
| [spec.md](./spec.md) | v1.3 | Done | The 26 acceptance criteria with their literal values, the manifest schema and error strings (§8), security rules (§13), and the full D-01–D-16 rationale (§15) |
| [plan.md](./plan.md) | rev 5 | Done | The 35-file change map (§3) and the user commands for extraction and the Addressables build (§9) |
| [task.md](./task.md) | — | 23/23 tasks | The run-by-run timeline (§5). §4's "uncommitted" and "next free number is T00007" are both stale — see this summary's Metadata note |
| [verify.md](./verify.md) | v5 | ✅ PASS | Per-AC evidence including the real-archive measurements and MT-02, and Findings #1–#8 with their Resolution lines |
| [code-review.md](./code-review.md) | v1.1 | APPROVED WITH COMMENTS | Findings #2–#6 with file:line and concrete fixes |
| [investigation.md](./investigation.md) | v1 | ✅ ROOT CAUSE CONFIRMED, fixed | Why the rig collapsed, the measurement that settled `.inverse`, and §8's H4/H5 follow-ups |
| [context.md](./context.md) | v1 | — | The pre-spec scope map. §5 Risks is stale: it says T00002 is unlanded and that there is no git repository; both were corrected in task.md §4 on 2026-10-31 |
| [touched-files.md](./touched-files.md) | v1 | — | The Do NOT touch list, mirrored into spec §14 |
| [dependency-map.md](./dependency-map.md) | v1 | — | How the affected pieces connect |

<!-- Run history -->
- v1 — 2026-10-31 — initial; written while the ticket was still open (spec Approved, 22/23 tasks, verify v4, work uncommitted) and without `investigation.md` among its sources
