# Webkit Code Review Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (shaiya-mobile) |
| Branch | `T00004` (base `origin/main`, 0 commits; 42 files changed — 8 tracked modifications and 34 new untracked source files, +~4,900 lines) |
| Reviewer Role | Senior Developer Review |
| Review Date | 2026-10-31 |
| Review Run | v1.1 — fix pass 2026-10-31 by /webkit-fix: Finding #1 fixed; not re-reviewed |

---

## Summary

### Overall Code Quality

APPROVED WITH COMMENTS (after fix pass v1.1)

### Summary

Fix pass v1.1 (2026-10-31): Finding #1 was fixed by /webkit-fix and confirmed by its own scenario — 131/131 EditMode, 59/59 PlayMode and 20/20 .NET tests pass. Only MEDIUM and LOW findings remain open. Original v1 summary follows. The pipeline is well structured and the boundaries are right: one parser per format in a shared assembly, per-file error isolation, and path confinement checked twice. One defect should be fixed before merge — the 291 generated animation clips are written without `EnsureQuaternionContinuity()`, so any bone whose consecutive quaternion keys change sign will interpolate the long way round and visibly snap. Four medium findings cover an unguarded recursion over untrusted archive data, a hand-rolled rotation extraction, and a test suite that rebuilds the whole asset pipeline three times per run.

---

## Changed Areas

- **Frontend:** None — this change ships no player-facing UI. Unity Editor tooling only: `CharacterPrefabBuilder` (rewritten), `ShaiyaRaceSourceLoader` and `CharacterAnimationImporter` (new), `AddressablesGroupSetup`, `MeshImportPostprocessor`, `TextureImportPostprocessor`, `AssetPipeline.Editor.asmdef`.
- **Backend:** Two .NET 8 CLIs — `tools/asset-extractor/` (`ShaiyaArchiveReader`, `ManifestWriter`, `Program`) and `tools/asset-converter/` (`TextureConverter`, `BatchRunner`). The `.3DC` / `.ANI` readers moved to the shared Unity assembly `Assets/Scripts/Formats/` and are linked into the converter csproj. No HTTP route, no endpoint.
- **Database:** None — no table, migration, column or index.
- **Other:** `.gitignore`, `Packages/manifest.json` + `packages-lock.json` (Addressables 2.11.2), `ProjectSettings/*`, `CHANGELOG.md` and `bundleVersion 0.5.0`, both test asmdefs, 7 Unity test files, 6 .NET test files, one material asset.

---

## Findings

### CRITICAL

None.

### HIGH

#### Finding #1

- **Finding:** Animation import — converted rotation curves are never made quaternion-continuous
- **File:** [`Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs`](shaiya-mobile/Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs#L139)
- **Line:** 139–142 (curves written), 110–116 (clip finalised)
- **Issue:** `AppendTrackCurves` writes `localRotation.x/y/z/w` as four independent `AnimationCurve`s straight from the source keys, and `TryConvert` finishes the clip without calling `clip.EnsureQuaternionContinuity()`. A quaternion and its negation describe the same orientation, and exported rotation keys routinely flip sign between frames. Unity interpolates the four curves component-wise, so between a key `(0, 0, 0.71, 0.71)` and the next key `(0, 0, -0.71, -0.71)` — the *same* pose — the bone rotates 360° through the long arc instead of holding still.
- **Why It Matters:** It is silent: nothing throws, the clip loads, the Animator advances, and `CharacterPrefabLoadTests` passes because it only asserts that *some* bone moved. The symptom appears in play as limbs snapping or spinning on particular frames, across 291 clips, and would most likely be diagnosed as bad source data rather than a missing one-line call.
- **Recommended Fix:** In `CharacterAnimationImporter.TryConvert`, call `clip.EnsureQuaternionContinuity()` after the last `SetCurve` and before `AnimationUtility.SetAnimationClipSettings` (around line 110). Add an assertion to `CharacterRigAndClipTests` that samples a converted clip's `localRotation` curves at two adjacent keyframes and asserts `Quaternion.Angle` between them stays under 180°.
- **Resolution:** ✅ FIXED — 2026-10-31, /webkit-fix: `clip.EnsureQuaternionContinuity()` added after the last `SetCurve` and before the clip settings are written (`CharacterAnimationImporter.cs:110-113`). All 291 clips were regenerated. Test: `Assets/Tests/EditMode/Art/AnimationClipContinuityTests.cs` — failed before with `Quaternion.Dot` of `-1.00000012` between two keys holding the same orientation, passes now.

### MEDIUM

#### Finding #2

- **Finding:** Archive parsing — unbounded recursion over an untrusted folder tree
- **File:** [`tools/asset-extractor/ShaiyaArchiveReader.cs`](shaiya-mobile/tools/asset-extractor/ShaiyaArchiveReader.cs#L298)
- **Line:** 233 (declaration), 298 (recursive call)
- **Issue:** `ReadFolderTree` recurses once per sub-folder with no depth limit. Every other field read from the index is range-checked — name lengths against 4096, counts against negatives, offsets against the payload length — but nesting depth is not. A corrupt or crafted `data.sah` describing tens of thousands of nested folders overflows the stack.
- **Recommendation:** Add a `depth` parameter, pass `depth + 1` at line 298, and throw `InvalidDataException($"SAH index nested deeper than {MaxFolderDepth} levels")` past a limit of, say, 64. A `StackOverflowException` cannot be caught in .NET: the process dies with no message, which is the one failure mode `Program.cs`'s error handling cannot turn into a clean non-zero exit. Cover it with a synthetic deep-nesting fixture in `ShaiyaArchiveReaderTests`.
- **Resolution:** Open

#### Finding #3

- **Finding:** Rig construction — rotation extracted by `LookRotation` on matrix columns instead of the matrix's own rotation
- **File:** [`Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs`](shaiya-mobile/Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs#L636)
- **Line:** 636–642
- **Issue:** `BuildBoneHierarchy` derives each bone's local rotation with `Quaternion.LookRotation(local.GetColumn(2), local.GetColumn(1))`. That reconstructs an orientation from two basis vectors and silently discards everything else the matrix carries: a mirrored bind pose (negative determinant, normal in symmetric character rigs) produces the un-mirrored rotation, and non-uniform scale skews the result. The guard only rejects zero-length vectors, not collinear ones, so a degenerate bind pose makes Unity log "Look rotation viewing vector is zero" per bone.
- **Recommendation:** Use Unity's own decomposition: `bones[b].localRotation = local.rotation;` and, if scale matters later, `bones[b].localScale = local.lossyScale;`. `Matrix4x4.rotation` handles mirroring and normalisation. The rest pose is currently self-consistent because `PersistMesh` recomputes `mesh.bindposes` from these same transforms, which is why nothing fails today — but the animation curves were authored against the *source* rest pose, so an incorrectly reconstructed one deforms the mesh wrongly while every test still passes.
- **Resolution:** Open

#### Finding #4

- **Finding:** Editor performance — ~900 asset writes with no batching
- **File:** [`Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs`](shaiya-mobile/Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs#L198)
- **Line:** 198–201; also `CharacterPrefabBuilder.cs` (4 × `AssetDatabase.SaveAssets()` per run)
- **Issue:** `ConvertAndSave` calls `AssetDatabase.DeleteAsset` then `AssetDatabase.CreateAsset` once per clip — 291 clips plus 4 meshes, 4 controllers and 4 prefabs — and nothing wraps the run in `AssetDatabase.StartAssetEditing()` / `StopAssetEditing()`. Unity re-imports and refreshes after each individual operation.
- **Recommendation:** Wrap the per-race loop in `CharacterPrefabBuilder.BuildPrefabs` in `try { AssetDatabase.StartAssetEditing(); … } finally { AssetDatabase.StopAssetEditing(); AssetDatabase.SaveAssets(); }` and drop the intermediate `SaveAssets()` calls. Measured today: the EditMode suite takes 120s, dominated by this; the interactive "Shaiya → Build Character Prefabs" menu item pays the same cost with the Editor frozen.
- **Resolution:** Open

#### Finding #5

- **Finding:** Tests — the full asset pipeline is rebuilt three times per EditMode run, against the real generated tree
- **File:** [`Assets/Tests/EditMode/Art/CharacterRigAndClipTests.cs`](shaiya-mobile/Assets/Tests/EditMode/Art/CharacterRigAndClipTests.cs#L39)
- **Line:** 39; also `CharacterPrefabBudgetTests.cs:141` and `AddressablesGroupSettingsTests.cs:14`
- **Issue:** Three separate fixtures each call `CharacterPrefabBuilder.BuildAllFromMenu()`, so one `dotnet`-equivalent EditMode run converts all 291 clips three times and rewrites `Assets/Art/Generated/` three times. The tests also write into the real shipped asset path rather than a temp folder, so running the suite mutates the artifacts a reviewer may be inspecting — and leaves them there afterwards.
- **Recommendation:** Build once per run and share it: move the call into a `[SetUpFixture]` in `ShaiyaMobile.Tests.EditMode.Art` and have the three fixtures read the result. `PrefabAssemblyTests` already shows the pattern for isolation by building into `TempOutputFolder`; the budget and rig suites could do the same where they do not specifically need the shipped path.
- **Resolution:** Open

### LOW

#### Finding #6

- **Finding:** Dead configuration — the ETC2 fallback line and its doc comment no longer match the specification
- **File:** [`Assets/Editor/AssetPipeline/TextureImportPostprocessor.cs`](shaiya-mobile/Assets/Editor/AssetPipeline/TextureImportPostprocessor.cs#L41)
- **Line:** 7–8 (doc comment), 41
- **Suggestion:** Spec v1.2 D-12 settled that the Android override is ASTC 6×6 with no second format, because `androidETC2FallbackOverride` only applies when the chosen format *is* ETC2. The line is inert, the class doc still advertises an "ETC2 RGBA8 fallback … (FR-04, AC-11)" that AC-11 no longer asks for, and `TextureCompressionTests.cs:47` asserts it. Remove all three so the code states only what D-12 decided. Same item as `verify.md` Improvement #5.
- **Resolution:** Open

### INFO

- **Observation:** Pre-existing in this change but already reported, not re-listed here: `verify.md` Improvements #1 (`BatchRunner` dispatches only `.dds`), #2 (`Payload truncated: expected 1 bytes` for a missing `.saf`), #3 (no texture has been staged, so the prefabs are untextured), #4 (`declaredFileCount` read but never cross-checked), #6 (two mount clips need one bone more than the body rig) and #7 (test scaffolding still in the Editor assembly). Fix them from that report rather than this one.
- **Observation:** Not reviewed in depth: `Packages/packages-lock.json`, `ProjectSettings/ProjectSettings.asset` and `ProjectSettings/EditorBuildSettings.asset` — machine-generated, and their diffs are the Addressables package addition and the `0.5.0` version bump the versioning phase is expected to make.
- **Observation:** `Assets/Scripts/Formats/` is a new runtime assembly that no `context.md` row anticipated; it exists because Unity compiles only what lives under `Assets/`, so a reader shared with the CLI has to live there and be linked into the csproj. Spec v1.2 §8 and D-14 now record it.
- **Observation:** `Assets/Scripts/Formats/IsExternalInit.cs` is a compiler shim, not product code. It is correctly guarded by `#if !NET5_0_OR_GREATER` so the net8.0 CLI never sees a duplicate of the framework type.

---

## Positive Feedback

- Per-file error isolation is applied consistently where it matters: `BatchRunner.Run` and `ShaiyaRaceSourceLoader.Load` both catch per item, record the reason, and carry on, so one malformed file out of 2,347 cannot take down a run.
- Path confinement is checked twice — once against a virtual root while reading the index (`ShaiyaArchiveReader.cs:98-100`) and again before every write (`ExtractEntryToDirectory:203-207`) — and the `--filter` glob is normalised through the same routine rather than a second ad-hoc check.
- `ManifestWriter.Write` goes out of its way to be byte-reproducible: fixed key order, a stable `OrderBy(Path).ThenBy(Offset).ThenBy(Size)` sort, and LF normalisation. That is what makes the archive-revision guard meaningful instead of decorative.
- Moving the readers into one shared assembly and linking them into the csproj removed a real duplicate parser rather than papering over it, and `ToUnityUv` now documents the DirectX/Unity V-flip in the single place it happens.
- `MarkMeshNonReadable` edits the serialized flag through `SerializedObject` instead of calling `UploadMeshData(true)`, which would have dropped the CPU copy the asset is written from. The comment says why, which is the part that will stop someone "simplifying" it later.

---

## Final Recommendation

### READY TO MERGE

**Conditions:** No CRITICAL or HIGH findings. Finding #1 was fixed in fix pass v1.1; Findings #2–#6 are MEDIUM and LOW and block nothing.

<!-- Run history -->
- v1 — 2026-10-31 — 0 CRITICAL, 1 HIGH, 4 MEDIUM, 1 LOW, 4 INFO over 42 changed files — CHANGES REQUIRED
