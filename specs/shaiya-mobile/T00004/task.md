# Task Tracker — 3D Asset Pipeline & Character Visuals

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (shaiya-mobile) |
| Feature | 3D Asset Pipeline & Character Visuals |
| Branch | `T00004` |
| Spec | [spec.md](./spec.md) — version 1.3, status **Done** |
| Plan | [plan.md](./plan.md) — revision 5, status **Done** |
| Last Updated | 2026-10-31 by `/webkit-verify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-10-31 | Spec v1.3 Approved · plan rev 5, 23 tasks |
| Implement | plan.md | 2026-10-31 | **23/23 tasks** |
| Verify | [verify.md](./verify.md) | 2026-10-31 | v5 full — ✅ PASS · 0 open · 26/26 AC met · MT-02 performed · READY FOR MERGE |
| Code review | [code-review.md](./code-review.md) | 2026-10-31 | v1.1 fix pass — APPROVED WITH COMMENTS · 0 CRITICAL/HIGH open |
| Design review | design-review.md | — | — |
| Fix | [investigation.md](./investigation.md) | 2026-10-31 | `--investigation` · row-major bind-pose fix · (earlier: verify #1–#4, #6–#8; code-review #1) |

**Done:** 23/23 tasks · verify 8/8 closed · code review 1/1 HIGH fixed · investigation root cause fixed · **ticket closed**

**Next step:** `/webkit-summarize T00004`, then commit the branch

---

## 2. Plan Tasks

### Preparation

- [x] TASK-00 — Spike: probe the `Tools/` executables for a CLI and look for a published `.3DC`/`.ANI` reference
- [x] TASK-01 — Add the Addressables package
- [x] TASK-02 — Exclude generated and staged art from git

### Backend

- [x] TASK-03 — Scaffold the extractor project
- [x] TASK-04 — Implement ShaiyaArchiveReader
- [x] TASK-05 — Implement ManifestWriter
- [x] TASK-06 — Implement the extractor CLI entry point
- [x] TASK-07 — Scaffold the converter project
- [x] TASK-08 — Implement Shaiya3dcReader
- [x] TASK-09 — Implement ShaiyaAniReader
- [x] TASK-10 — Implement TextureConverter
- [x] TASK-11 — Implement BatchRunner with per-file error isolation

### Frontend Integration

- [x] TASK-12 — Create the editor assembly definition
- [x] TASK-13 — Implement TextureImportPostprocessor
- [x] TASK-14 — Implement MeshImportPostprocessor
- [x] TASK-15 — Create the shared character material
- [x] TASK-16 — Implement CharacterPrefabBuilder
- [x] TASK-17 — Set up the Addressables group

### Validation

- [x] TASK-18 — Character prefab budget test
- [x] TASK-19 — Prefab assembly test
- [x] TASK-20 — PlayMode Addressables load test
- [x] TASK-21 — Real-archive run, memory and integrity check
- [x] TASK-22 — Full suite run and CHANGELOG

---

## 3. Findings to Fix

From `verify.md` v1 (2026-10-31); numbering is that report's.

- [x] Finding #1 (BLOCKER) — Prefabs are skinned to a fabricated 8-bone rig; the real 36–58 bone skeleton is discarded and bone indices remapped modulo 8 — `CharacterPrefabBuilder.cs:176`, `:518` — fixed 2026-10-31
- [x] Finding #2 (BLOCKER) — No `.ANI` becomes an `AnimationClip`; the prefabs ship a synthesized 2-second idle while 3,886 real clips sit unused in the index — `CharacterPrefabBuilder.cs:586`, `BatchRunner.cs:69` — fixed 2026-10-31
- [x] Finding #3 (REQUIRED FIX) — `.3DC` is parsed by two divergent implementations; the Editor copy has no bounds checks, no error isolation, and flips UV v — `CharacterPrefabBuilder.cs:473-545` — fixed 2026-10-31
- [x] Finding #4 (REQUIRED FIX) — Mesh import settings never reach the pipeline's own `.asset` meshes; all four ship with `m_IsReadable: 1` — `MeshImportPostprocessor.cs:46`, `Human_Mesh.asset:178` — fixed 2026-10-31
- [x] Finding #5 (REQUIRED FIX) — AC-11's ETC2 RGBA8 Android fallback is not configured (`Quality32Bit`) — closed 2026-10-31 by spec v1.2 (D-12 drops the clause); re-tested and confirmed in verify v2
- [x] Finding #6 (REQUIRED FIX) — AC-15/EC-02 unreachable from the menu: a race with no staged parts silently gets procedural placeholder geometry — `CharacterPrefabBuilder.cs:382-420` — fixed 2026-10-31
- [x] Finding #7 (REQUIRED FIX) — Nine files on spec §14's "Do not change" list are modified in the working tree (re-serialisation churn, 3,728 lines) — `Assets/Prefabs/UI/**`, `Assets/Scenes/Bootstrap.unity` — fixed 2026-10-31

From `investigation.md` (2026-10-31):

- [x] Root cause (HIGH) — `.3DC` bind-pose matrices are row-major but were converted row-for-row, so every bone collapsed onto the prefab root and any clip tore the mesh — fixed 2026-10-31; MT-02 visual re-check still pending

From `verify.md` v3 (2026-10-31):

- [x] Finding #8 (REQUIRED FIX) — Texture conversion is in no documented flow — fixed 2026-10-31: the Editor build now converts 16 part textures into `Assets/Art/Generated/Textures/<Race>/`. The albedo-assignment clause was not applied (collides with AC-14) and is carried below

From `code-review.md` v1 (2026-10-31):

- [x] Finding #1 (HIGH) — Converted rotation curves are never made quaternion-continuous; sign-flipped keys make bones spin the long way — `CharacterAnimationImporter.cs:139` — fixed 2026-10-31

**Optional, not scheduled:** code-review MEDIUM #2 (unbounded recursion over the untrusted folder tree) · #3 (`LookRotation` instead of `Matrix4x4.rotation`) · #4 (~900 unbatched asset writes) · #5 (pipeline rebuilt 3× per EditMode run) · LOW #6 (dead ETC2 line) · verify Improvement #1 (BatchRunner dispatches only `.dds`) · #2 (misleading missing-`.saf` message) · #3 (texture path never exercised end to end; prefabs are untextured) · #4 (`declaredFileCount` never cross-checked) · #5 (inert ETC2 fallback line and stale doc comment) · #6 (two mount clips need one bone more than the body rig) · #7 (test scaffolding still in the Editor assembly)

---

## 4. Waiting On

**Nothing. The ticket is `Done` as of 2026-10-31** — verify v5 is ✅ PASS from a full run, all 23 plan tasks are ticked, no Open Question remains, no CRITICAL or HIGH is open, and the spec is approved. Spec Status and Plan Status are both `Done`.

Remaining work, all outside this ticket:

- **Four deferrals share no ticket.** D-15 texture application (atlas, UV remap, per-race material), D-16's end-user extraction path, Q-04 UI item icons for T00003, and Q-05 `.svmap` terrain for T00006. Next free number is **T00007**.
- `code-review.md` Findings #2 (unbounded recursion over the untrusted folder tree), #4, #5, #6 — MEDIUM and LOW.
- verify Improvements #1–#12, including #12: `ToUnityMatrix` still has no direct unit test, and it is the function the collapsed-rig defect turned on.
- **The branch is uncommitted** — 8 tracked modifications and 67 new files, 0 commits ahead of `origin/main`.

---

## 5. Activity Log

- 2026-11-05 · fixed in T00017's work (parent-ticket rule) · **Animation base pose (T00007's parked finding, fixed):** every .ANI bone carries its model-space pose at frame 0 (the 64-byte base matrix `ShaiyaAniReader` skipped); keyed bones' first keys equal it relative to their parent (checked on humf_000_normal, bones 19 and 21), and the game holds unkeyed bones in it. The importer left unkeyed bones in the mesh bind pose, so the arms stood ~10 cm off and the hands were twisted. `AniBoneTrack.BaseMatrix` is now read and `CharacterAnimationImporter.AppendBasePoseCurves` writes it as constant curves for unkeyed bones; test `AnimationBasePoseTests`.
- 2026-11-05 · extension from T00017 · the art pipeline now builds weapons: `ShaiyaSeed` (SEED decryption ported from Parsec, MIT), `ShaiyaItemTableReader`, `ShaiyaItmReader`, `Shaiya3doReader`, `WeaponArtBuilder` → `Assets/Art/Generated/Weapons/WeaponModelTable.asset`; race prefabs carry a `WeaponMount` in the right hand
- 2026-11-05 · parent-ticket correction, from T00017 · `CharacterPrefabBuilder.StagingCharacterParts` used the `co_<body>_*003` parts, a costume set in the client's part lists; the race models now use entry 0 of each list (`<body>_torso001`, `_lower001`, `_hand001`, `_boots001`), the no-equipment look. Prefabs regenerated; test `NoEquipmentLookTests`
- 2026-11-05 · fix in the parent ticket, landed with T00017's dais work (shaiya-mobile branch T00005, uncommitted) · **Defect:** `TextureConverter.DecodeTexture` never decoded block-compressed DDS — for DXT payloads it filled the image with raw block bytes as grey, so every converted texture (FR-04, AC-11) was stripes; 2,795 of the 3,141 staged character textures are DXT3, 194 DXT5, 148 DXT1. Now decodes DXT1/DXT3/DXT5 and mask-based uncompressed DDS and rejects truncated or unknown payloads (`Assets/Scripts/Formats/TextureConverter.cs`, tests `DdsDecodeTests`). **D-15 delivered:** `ShaiyaRaceSourceLoader` resolves face/hair textures through the race's `.MLT` lists, packs each race's six part textures into a 1024² atlas and remaps the merged mesh's UVs per part; `CharacterPrefabBuilder` gives each race a two-sided, instanced `<Race>_Character` material on its atlas (one material, D-07 holds); tests `CharacterTextureAtlasTests`, `PrefabAssemblyTests.BuildPrefabs_WithAnAtlas_…`. Controllers gain a `_019_select` → `_000_` idle exit transition. Spec §4 / D-15 still read "prefabs ship untextured": a `/webkit-specify` note, not changed here · EditMode 352/352, PlayMode 111/111
- 2026-10-31 · `/webkit-summarize T00004` · summary.md **v2** (46 non-meta files in `52672ef`, 17 decisions, 4 open items) · spec Done. Supersedes v1, written while the ticket was still open and without `investigation.md` among its sources. Records three stale statements for later sessions: §4 here says the branch is uncommitted (it is `52672ef`), §4 and spec D-15 say the next free number is T00007 (now taken; next is T00008), and code-review #3 is `Open` in its own report but reported closed by investigation §9
- 2026-10-31 · `/webkit-verify T00004` · v5 full run against spec v1.3: ✅ PASS, READY FOR MERGE — 26/26 AC met, 0 findings open, MT-02 performed and confirmed by the ticket owner. Rig fix re-verified against the artifacts (bones at origin 42/42 → 1–2 per race). Applied Case 1 fix (§4's CDN row now excludes the artwork per D-16), ticked TASK-21, and **closed the ticket**: spec Status and Plan Status → Done · verify.md v5
- 2026-10-31 · `/webkit-specify T00004` · Q-07 resolved into D-16 (artwork never redistributed; end user extracts locally from their own installation). §4 gains the matching Not Included row, §14's deployment note corrected, D-01 and D-09 annotated with the licensing consequence. Classified **Minor** — no FR, AC, task or built behaviour changes — so v1.3 and its Approved status stand; plan unaffected. MT-02 also confirmed passing by the ticket owner, clearing TASK-21's last clause · spec v1.3 Approved, no open questions
- 2026-10-31 · `/webkit-fix T00004 --investigation` · Root cause fixed: `ToUnityMatrix` now transposes row-major to column-major, and `BuildBoneHierarchy` reads position and rotation through Unity's accessors (also closing code-review #3). `.inverse` kept, settled by measurement. Bones at origin: 42/42 → 2/42 on Human. New `RigPlacementTests` (3) failed before and pass now; new `CharacterDeformationSanityTests` (1) passes but was recalibrated after a false failure on correct data. EditMode 137/137, PlayMode 60/60, .NET 20/20; no version bump · investigation.md §9 filled, MT-02 re-check pending
- 2026-10-31 · `/webkit-summarize T00004` · summary.md v1 (44 files, 15 decisions, 4 open items) · spec Approved. Ticket owner approved spec v1.3 in the same session; Status Draft → Approved with a §16 Minor row
- 2026-10-31 · `/webkit-verify T00004` · v4 full run against spec v1.3: ✅ PASS, READY FOR MERGE — 26/26 AC met, 0 findings open, Finding #8's fix re-tested against the artifacts (16 PNGs, all CRCs and IDAT streams valid) and v1.3's new scope boundary confirmed respected (no texture applied). 2 new improvements. Applied Case 1 spec fix (§8 `TextureConverter` path → `Assets/Scripts/Formats/`), plan rev 5. Ticket not closed: spec still Draft, TASK-21's MT-02 open, Q-07 open · verify.md v4
- 2026-10-31 · `/webkit-specify T00004` · Spec v1.2 → v1.3 (Major): applying converted textures moved to §4 Not Included (D-15) after the user chose to defer rather than add atlas packing to this ticket; §14's open consequence closed. Plan rev 3 → 4 with no task change — nothing new to build · spec Draft, 22/23 tasks
- 2026-10-31 · `/webkit-fix T00004 --verify` · Finding #8 fixed via option (a): `TextureConverter` moved to the shared `Assets/Scripts/Formats/` assembly (with a hand-written zlib container replacing .NET-6-only `ZLibStream`) and the Editor build now converts each race's part textures into the generated tree — 16 PNGs, all chunk CRCs and IDAT streams validated. Albedo-assignment clause not applied: it collides with AC-14, recorded as an Additional issue for /webkit-specify. 134/134 EditMode, 59/59 PlayMode, 20/20 .NET; no version bump · verify.md → ✅ PASS (after fix pass v3.1)
- 2026-10-31 · `/webkit-verify T00004` · v3 full run against spec v1.2: ⚠ PASS WITH FIXES — 26/26 AC met (AC-21/22 measured at last, nothing UNVERIFIED), 1 new REQUIRED FIX (#8: texture conversion in no documented flow), 2 new improvements. Real-archive evidence: two full extractions byte-identical (3,444,805-byte manifest), peak 79.6 MB, source hashes unchanged, AC-03 and AC-09 confirmed on real input. Applied Case 1 spec fix (SC-03 bones 60 → 64) · verify.md v3
- 2026-10-31 · `/webkit-implement T00004` · TASK-21 instrumented run: full extraction 31,142/31,142 entries (3.14 GB, 96.9 s); AC-21 peak working set 79.6 MB < 512 MB, AC-22 both source hashes unchanged, AC-18/MT-03 clean git status; manifest `"filter": null` confirms the unfiltered path. TASK-21 left unticked — MT-02 (visual rig scrub) cannot be done headlessly. No code changed, no version bump · 22/23 tasks
- 2026-10-31 · `/webkit-fix T00004 --code-review` · Finding #1 fixed: `EnsureQuaternionContinuity()` added before each converted clip is finalised; all 291 clips regenerated. New `AnimationClipContinuityTests` failed before (dot = -1.0) and passes now. 131/131 EditMode, 59/59 PlayMode, 20/20 .NET; version unchanged (defect never shipped) · code-review.md → APPROVED WITH COMMENTS (after fix pass v1.1)
- 2026-10-31 · `/webkit-code-review T00004` · v1 over 42 changed files: CHANGES REQUIRED — 1 HIGH (missing `EnsureQuaternionContinuity()` on 291 converted clips), 4 MEDIUM (unbounded index recursion, `LookRotation` rotation extraction, unbatched asset writes, triple pipeline rebuild in tests), 1 LOW, 4 INFO · code-review.md v1
- 2026-10-31 · `/webkit-verify T00004 AC-11,AC-25,AC-26` · v2 scoped (expanded to AC-08–AC-15, AC-25, AC-26; FR-03/04/05): all 10 criteria MET against the artifacts — bone counts 40/58/51/44 match the source rigs, 291 clips wired one-to-one, meshes non-readable; Findings #1, #2, #4, #6 re-tested and confirmed closed, #5 closed by spec v1.2; 3 new improvements · verify.md → ✅ PASS (scoped), 0 findings open
- 2026-10-31 · `/webkit-specify T00004 amend per verify.md` · Spec v1.1 → v1.2 (Major): bone budget 48 → 64 (FR-06, NFR-02, AC-16, A-03, D-07), AC-11's ETC2 fallback clause dropped (FR-04, SC-04, D-12), rig and clip fidelity pinned as requirements (FR-03, FR-05, AC-25, AC-26, D-13), shared readers recorded at `Assets/Scripts/Formats/` (§8, D-14); plan rev 2 → 3, no new task — the fix pass already delivered the work · spec Draft, 22/23 tasks
- 2026-10-31 · `/webkit-fix T00004 --verify` · Findings #1–#4, #6, #7 fixed: real 40–58 bone rigs replace the 8-bone fallback, 291 `.ANI` clips converted, the duplicate `.3DC` parser removed into shared `Assets/Scripts/Formats/`, meshes marked non-readable, the placeholder-geometry fallback dropped, and the re-serialised UI files restored. #5 left open as a requirement correction. 129/129 EditMode, 59/59 PlayMode, 20/20 .NET, 0 warnings · verify.md → ⚠ PASS WITH FIXES (after fix pass v1.1)
- 2026-10-31 · `/webkit-verify T00004` · v1 against branch `T00004` (uncommitted work): ❌ FAILED — 2 BLOCKER (fabricated 8-bone rig; no `.ANI` → `AnimationClip`), 5 REQUIRED FIX, 4 improvements; 14/24 AC met, 7 pending a Unity run; 19/19 .NET tests pass with 0 build warnings; applied a Case 1 spec correction (NFR-02 bones 60 → 48) · verify.md v1, spec Draft, 22/23 tasks
- 2026-10-31 · `/webkit-implement T00004` · Implemented TASK-00..20 and TASK-22 on branch `T00004` (`tools/asset-extractor/`, `tools/asset-converter/`, `Assets/Editor/AssetPipeline/`, `URP-MobileLit-Character.mat`, EditMode/PlayMode test suites, version bump `0.4.0` → `0.5.0` and `CHANGELOG.md`); all .NET (19/19), EditMode (122/122) and PlayMode (59/59) tests pass; TASK-21 left for manual interactive Animation window scrub (MT-02) and full unfiltered extraction · 22/23 tasks
- 2026-10-31 · `/webkit-specify T00004` · Resolved Q-01 to Q-06 as D-07 to D-11 (budget 48 bones, extractor `--filter`, remote-capable Addressables profile, Parsec naming, format spike); spec v1.0 → v1.1 (Major), plan rev 1 → 2 with TASK-00 added and TASK-06/17/18 revised; raised Q-07 on source-artwork licensing · spec Draft, 0/23 tasks
- 2026-10-25 · `/webkit-specify T00004` · Created spec v1.0 and plan rev 1 (22 tasks, 28 files) from context.md v1.0; adopted Addressables-outside-git delivery for the 3.37 GB archive (D-01) and per-file error isolation for reverse-engineered formats (D-04) · spec Draft
