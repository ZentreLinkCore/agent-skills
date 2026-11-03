# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (shaiya-mobile) |
| Investigation Type | Bug |
| Severity | HIGH — the ticket's core deliverable is broken: every generated character prefab deforms into garbage the moment any clip plays, so T00006 cannot use them |
| Affected Area | shaiya-mobile · asset pipeline · Unity Editor tooling (rig construction) |
| Branch Analyzed | `T00004`, working tree at `cbaf953` (0 commits ahead of `origin/main`; all pipeline work uncommitted) |
| Investigation Date | 2026-10-31 |
| Investigation Run | v1 — initial |

---

## 1. Summary

### Root Cause Status

✅ ROOT CAUSE CONFIRMED

### Summary

The `.3DC` bind-pose matrices are stored row-major with the translation in the **last row** (DirectX convention), but `ShaiyaRaceSourceLoader.ToUnityMatrix` copies them row-for-row into a `UnityEngine.Matrix4x4`, which is column-major. `BuildBoneHierarchy` then reads each bone's position from `GetColumn(3)` — which for a row-major source is always `(0,0,0,1)` — so **every bone is created at its parent's origin** and the whole skeleton collapses onto the prefab root. The rest pose still renders correctly because `PersistMesh` recomputes `mesh.bindposes` from those same collapsed transforms, making skinning identity at rest; the defect only becomes visible once a clip rotates the stacked bones. The fix is to transpose the matrix on conversion and read position and rotation through Unity's own accessors.

---

## 2. Issue Description

- **Reported Symptom:** Playing `Human_humf_001_walk` on `Assets/Art/Generated/Prefabs/Human.prefab` explodes the mesh. The head and upper torso stay roughly intact; everything below splays into large flat sheets stretching outward and downward, far from the rig.
- **Expected Behavior:** spec §12 MT-02 — "Open each race prefab and scrub its idle clip in the Animation window → the mesh deforms correctly with no broken bone transforms". Also spec §6 FR-05: the `SkinnedMeshRenderer` is "bound to its rig".
- **Actual Behavior:** At rest the four races stand upright and coherent. As soon as any clip drives the bones, vertices are dragged into flat sheets radiating from a single point.
- **Steps to Reproduce:**
  1. Open `shaiya-mobile` in Unity 6000.6.7f1.
  2. Drag `Assets/Art/Generated/Prefabs/Human.prefab` into the Hierarchy.
  3. Select the instance root, open the Animation window (`Ctrl+6`), choose `Human_humf_001_walk`.
  4. Drag the playhead along the timeline.
- **Reproduced:** YES — by the reporter in the Unity Editor (screenshot), and confirmed statically from the shipped artifacts and the source matrices (§3 Evidence).
- **Frequency and Reach:** Always, every clip, all four races. Every bone of every generated prefab is affected.
- **First Seen:** With the rig introduced by the verify v1.1 fix pass on 2026-10-31. Before that the prefabs used a fabricated eight-bone ladder with hard-coded positions (`verify.md` Finding #1), which had no matrix conversion and so did not exhibit this. The defect is as old as `BuildBoneHierarchy`.

**Error / log excerpt:**

```text
None — no exception, no warning, no failing test. The pipeline reports success:
[CharacterPrefabBuilder] Built 4 character prefabs (...) and updated 'CharacterArt' Addressables group.
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | The `.3DC` bind-pose matrix is row-major (translation in the last row) but is read as column-major, so the extracted bone translation is always zero | Parsing all 40 bone matrices of `co_humf_upper003.3DC`: `GetColumn(3)` = `(0,0,0)` for **40 of 40** bones, while the last row `(M41,M42,M43)` is non-zero for **40 of 40** and spans x −1.765..1.352, y −1.406..1.406, z −1.195..1.598 — the same coordinate range as the part's own vertices (y 0.933..1.616) | **Confirmed** |
| H2 | If H1 holds, every bone transform in the built prefab must sit at the origin | `Human.prefab`: **42 of 42** `m_LocalPosition` entries are exactly `(0,0,0)`; 36 of 42 carry a non-identity `m_LocalRotation` | **Confirmed** |
| H3 | `.ANI` rotation keys are absolute (model-space) and are wrongly applied as `localRotation`, compounding down the hierarchy | Only a minority of bones carry position keys (12 of 36 tracks in `humf_000_normal`, 58 in `humf_001_walk`) — the signature of local, parent-relative animation, since absolute tracks would need a position key on every bone. H1+H2 already explain the full symptom | **Ruled out as the cause of this symptom.** Cannot be fully assessed until the rest pose is correct; re-check after the fix |
| H4 | Quaternion handedness: the conversion copies `(x,y,z,w)` straight across with no DirectX→Unity axis correction | `ShaiyaRaceSourceLoader.ToUnityQuaternion` does copy straight across, but with every bone at the origin the rotations cannot be judged | **Unverified** — re-assess after the fix; see §8 |
| H5 | The `.ANI` per-bone 64-byte base matrix is skipped by the reader, losing the pose the animation is relative to | `ShaiyaAniReader` reads and discards it (`_ = reader.ReadBytes(BaseMatrixBytes)`). Not needed to explain the collapse | **Unverified** — see §8 |
| H6 | `code-review.md` Finding #3 (rotation taken via `LookRotation` on matrix columns instead of `Matrix4x4.rotation`) is the cause | It is real and it is wrong, but it is the *rotation half* of H1: on a row-major matrix the columns are the transposed basis. Its recommended fix (`local.rotation`) alone would still read a transposed matrix and would not restore the zeroed translations | **Confirmed as the same root cause, and its proposed fix is insufficient on its own** |

### Root Cause

`ShaiyaRaceSourceLoader.ToUnityMatrix` converts a `System.Numerics.Matrix4x4` (row-major, translation in `M41..M43`) to a `UnityEngine.Matrix4x4` (column-major, translation in `m03,m13,m23`) by copying row *r* of the source to row *r* of the target. The layouts are transposes of one another, so the copy preserves the numbers but moves every element to the wrong slot. `CharacterPrefabBuilder.BuildBoneHierarchy` then reads the bone's local position from `local.GetColumn(3)`, which in the mis-converted matrix holds `(M14,M24,M34,M44)` = `(0,0,0,1)`, and derives the rotation from columns 2 and 1, which hold the transposed basis vectors.

### Evidence

- [`Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs:98-107`](shaiya-mobile/Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs#L98) — `ToUnityMatrix` does `result.SetRow(r, …)` from source row *r*, preserving a row-major layout inside a column-major type instead of transposing it.
- [`Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs:636`](shaiya-mobile/Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs#L636) — `bones[b].localPosition = local.GetColumn(3);` reads the translation from the column, which is `(0,0,0)` for every bone.
- [`Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs:637-641`](shaiya-mobile/Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs#L637) — `forward = local.GetColumn(2)`, `up = local.GetColumn(1)`, fed to `Quaternion.LookRotation`: the transposed basis, so the orientation is wrong too.
- [`Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs:560-566`](shaiya-mobile/Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs#L560) — `PersistMesh` sets `mesh.bindposes[b] = bones[b].worldToLocalMatrix * root.localToWorldMatrix`, deriving the bind poses from the already-wrong transforms. This is what makes the rest pose look correct and hides the defect.
- Source data, `tools/asset-extractor/staging/Character/Human/3DC/co_humf_upper003.3DC` — 40 bone matrices; `GetColumn(3)` zero on all 40, last row non-zero on all 40, values in the same range as the mesh vertices.
- Built artifact, `Assets/Art/Generated/Prefabs/Human.prefab` — all 42 `m_LocalPosition` entries exactly `(0,0,0)`.

### Cause Chain

`.3DC` bind-pose matrices are DirectX row-major → `ToUnityMatrix` copies them row-for-row into a column-major `UnityEngine.Matrix4x4` → `BuildBoneHierarchy` reads `GetColumn(3)` and gets `(0,0,0)` for every bone, plus a transposed rotation basis → all 40 bones are created at the prefab root with wrong orientations → `PersistMesh` recomputes `mesh.bindposes` from those transforms, so **at rest** skinning is identity and the model looks correct → a clip rotates the stacked bones, and because every bone shares the root's position, each vertex is rotated about the root instead of its own joint → the mesh splays into flat sheets.

### Confidence

High — proven by three independent artifacts: the source matrices (translation present in the last row, absent from column 3, on 40 of 40 bones), the built prefab (42 of 42 transforms at the origin), and the reporter's reproduction in the Editor. The chain also explains the otherwise puzzling part of the symptom, that the rest pose is correct while animation is not.

### Specification Check

Code deviates from spec §6 FR-05 ("a `SkinnedMeshRenderer` bound to its rig") and §15 D-13 ("the rig is the one the source files declare … parented as the `.ANI` tracks say"). The spec is correct as written; the implementation does not meet it. No specification change is required.

Worth recording for the ticket's reviews: spec §10 AC-25 asserts bone **count** and bone **names**, and AC-20 asserts only that the mesh deforms. Neither constrains bone **position**, which is why 134 EditMode and 59 PlayMode tests pass against a skeleton collapsed to a point. Closing that gap is part of the fix plan (§7), not a spec change.

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `shaiya-mobile/Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` | 98–107 | **Root cause** — `ToUnityMatrix` does not transpose |
| `shaiya-mobile/Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` | 636–641 | Root cause — reads position and rotation from the wrong slots of the mis-converted matrix |
| `shaiya-mobile/Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` | 560–566 | Masking surface — recomputes `mesh.bindposes` from the wrong transforms, hiding the defect at rest |
| `shaiya-mobile/Assets/Scripts/Formats/Shaiya3dcReader.cs` | 110–121 | Supplies the matrices; reads them correctly as raw floats, no change expected |
| `shaiya-mobile/Assets/Art/Generated/Prefabs/*.prefab` (4) | — | Symptom surface — all bone transforms at the origin |

### Affected Data

- **Tables / models:** None — this ticket creates no table.
- **Already-affected records:** None persisted. The wrong output is the generated art under `Assets/Art/Generated/` — 4 prefabs, 4 meshes, 4 controllers, 291 clips. All of it is gitignored (spec §15 D-01) and regenerated by re-running the builder, so there is nothing to migrate or repair by hand.
- **Read-only query to find them:**

```sql
-- N/A — no persisted data affected. The equivalent check is:
--   grep -c "m_LocalPosition: {x: 0, y: 0, z: 0}" Assets/Art/Generated/Prefabs/Human.prefab
-- which currently returns 42 of 42.
```

### Affected Endpoints and Views

- None — no endpoint, no runtime UI. The symptom surface is the four generated prefabs and anything that instantiates them.

### Dependencies

- `CharacterPrefabBuilder.BuildAllFromMenu` → `ShaiyaRaceSourceLoader.Load` → `BuildBoneHierarchy` → `PersistMesh`: the only call chain that builds the rig; no other caller.
- `CharacterAnimationImporter.BuildBonePaths` consumes `ShaiyaRig.ParentIndices` for curve paths. Parent indices are unaffected by this bug, so curve bindings stay valid after the fix.
- T00006 is the downstream consumer of these prefabs (spec §1); it cannot use them until this is fixed.
- `Assets/Tests/EditMode/Art/CharacterRigAndClipTests.cs` and `CharacterPrefabBudgetTests.cs` assert bone counts and budgets; both keep passing after the fix, and the budget test's bone ceiling (64) is unaffected by positions.

---

## 5. Recommended Solution

### Approach

Transpose on conversion, then read through Unity's own accessors instead of hand-picking matrix elements. Two small edits at the root cause; nothing downstream needs to change, because the bind poses are derived from the bone transforms and will become correct automatically once those are.

### Changes

| File | Change |
| --- | --- |
| `Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` (`ToUnityMatrix`, 98–107) | Transpose: write source row *r* into Unity **column** *r* — `result.SetColumn(0, new Vector4(m.M11, m.M12, m.M13, m.M14))` and so on for rows 2–4. The translation then lands in `m03,m13,m23` where Unity expects it. |
| `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` (`BuildBoneHierarchy`, 636–641) | Replace the hand-rolled extraction with `bones[b].localPosition = local.GetColumn(3);` (now correct) and `bones[b].localRotation = local.rotation;`, dropping the `LookRotation`/`forward`/`up` block. This also closes `code-review.md` Finding #3. |

**One thing the fix must settle before it is complete:** whether the `.3DC` matrix is the bind pose (world→bone) or its inverse (bone→world). `BuildBoneHierarchy` currently assumes the former and applies `.inverse`. After the transpose, check a known bone: the pelvis/root of `co_humf_upper003` should land near the bottom of that part's vertex range (y ≈ 0.93) rather than at y ≈ −0.97. If the positions come out negated or mirrored, drop the `.inverse` and use the matrix directly. This is a one-line flip either way, but it must be verified visually or by assertion, not assumed.

### Why This Approach

It removes the cause rather than compensating for it: once the matrix is converted correctly, every consumer — bone positions, rotations, the recomputed `mesh.bindposes`, and the clip curve paths — becomes correct without further change. Using `Matrix4x4.rotation` and `GetColumn(3)` replaces bespoke extraction with Unity's own decomposition, which handles mirrored and scaled bases that the `LookRotation` approach silently drops.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Apply `code-review.md` Finding #3's fix alone (`local.rotation` instead of `LookRotation`) | Reads the same mis-laid-out matrix; the rotation stays transposed and the translations stay zero. Fixes nothing on its own. |
| Transpose at the call site in `BuildBoneHierarchy` instead of in `ToUnityMatrix` | `ToUnityMatrix` is the documented conversion boundary and is also used for `ShaiyaRig.SourceBindPoses`; fixing it there keeps one correct conversion instead of two call sites that must agree. |
| Read the translation directly from `M41..M43` and skip the matrix conversion | Works for position but leaves the rotation basis transposed, and hard-codes the layout assumption in a second place. |
| Keep the collapsed rig and correct the animation instead | Treats the symptom. The rig is wrong at the source; every clip would need compensating. |

### Data Correction

Not needed. No persisted data is wrong. After the fix, re-run **Shaiya → Build Character Prefabs** (or the EditMode suite, which calls it) to regenerate the gitignored art under `Assets/Art/Generated/`.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Low | Two edits in one call chain with no other callers. The full EditMode (134) and PlayMode (59) suites plus the 20 .NET tests re-run afterwards; AC-25's bone-count and AC-16's budget assertions are independent of positions and must stay green. |
| Data / migration | Low | No schema, no migration, no persisted records. The regenerated art is gitignored and reproducible. |
| Deployment | Low | Editor-only tooling; nothing ships at runtime from these files. No config, queue or cache involved. |
| Rollback | Low | Revert the two edits and rebuild; the previous (broken) output is equally reproducible. |

---

## 7. Fix Plan

- [x] Transpose the matrix conversion: source row → Unity column — `Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` (`ToUnityMatrix`)
- [x] Read bone position and rotation via `GetColumn(3)` and `Matrix4x4.rotation`, removing the `LookRotation` block — `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` (`BuildBoneHierarchy`)
- [x] Settle bind vs inverse-bind: verify the pelvis lands inside the part's vertex range and drop `.inverse` if it does not — `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` (`BuildBoneHierarchy`)
- [x] Add the regression test that would have caught this: assert the built rig's bone positions are **not** all equal, and that their bounding box is within the mesh bounds — `Assets/Tests/EditMode/Art/CharacterRigAndClipTests.cs`
- [x] Add a deformation-sanity test: play a clip and assert every baked vertex stays within a tolerance of the rest-pose bounds, so an exploding mesh fails instead of passing as "it deformed" — `Assets/Tests/PlayMode/Art/CharacterPrefabLoadTests.cs`
- [x] Regenerate the art and re-run both Unity suites and the .NET suites

**Effort:** small — two one-to-three-line edits plus two tests; the verification (MT-02) is the longer part.

### Verification Checklist

- [x] `dotnet test tools/asset-extractor/tests` and `tools/asset-converter/tests` — 7/7 and 13/13
- [x] Unity EditMode and PlayMode suites green, including the two new tests, and `grep -c "m_LocalPosition: {x: 0, y: 0, z: 0}" Assets/Art/Generated/Prefabs/Human.prefab` well below 42
- [ ] §2's reproduction steps now show a correctly deforming character — MT-02 for all four races, which also discharges plan TASK-21's last open clause
- [x] Regression on the dependency: `CharacterAnimationImporter` curve paths still resolve (the 82 Human states still bind), and AC-25's bone counts stay 40/58/51/44

---

## 8. Other Findings

- **H4, quaternion handedness** — `ShaiyaRaceSourceLoader.ToUnityQuaternion` copies `(x,y,z,w)` straight from the DirectX source with no axis correction, and `ToUnityVector` does the same. Could not be judged while every bone sat at the origin. Re-assess immediately after the fix: if limbs bend on the wrong axis once positions are right, this is the next cause. Not a separate ticket yet — it is the same MT-02 check.
- **H5, the `.ANI` base matrix is discarded** — `Assets/Scripts/Formats/ShaiyaAniReader.cs`, `_ = reader.ReadBytes(BaseMatrixBytes)` per bone track. If the clip keys turn out to be relative to that matrix rather than to the `.3DC` bind pose, animation will still be wrong after this fix. Same re-assessment, same check. Separate ticket only if it proves to be a real second defect.
- **Tests assert deformation but never its plausibility** — AC-20 and `CharacterPrefabLoadTests` assert that vertices move, which an exploding mesh satisfies. Covered by the fix plan above rather than a separate ticket, since it is the test gap that let this reach MT-02.

---

## 9. Resolution

**Fixed 2026-10-31 by `/webkit-fix T00004 --investigation`, on branch `T00004` (uncommitted).**

**Changes:**

- `Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` — `ToUnityMatrix` now writes each source row into a Unity **column** (`SetColumn`), transposing row-major to column-major, with a comment recording why.
- `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` — `BuildBoneHierarchy` reads `local.GetColumn(3)` (now correct) and `local.rotation`; the `LookRotation`/`forward`/`up` block is gone. This also closes `code-review.md` Finding #3.
- `.inverse` was **kept**. Fix-plan step 3 is settled by measurement, not assumption: interpreting the matrix as world→bone puts bones 0–5 on an ascending centreline (y 0.974 → 1.032 → 1.121 → 1.313 → 1.441) inside the part's own vertex range (y 0.933–1.616), and 17 of 40 bones inside that range versus 1 of 40 the other way.

**New tests:**

- `Assets/Tests/EditMode/Art/RigPlacementTests.cs` (3 cases) — **failed before, pass now.** Against the pre-fix code: `BuiltRig_BonesAreNotAllStackedOnOnePoint` reported 40 of 40 bones at the origin, and `BuiltRig_SpineBonesRiseAlongY` measured a vertical span of 1.07e-13. The third case, `BoneWorldPositionsLieInsideTheMeshBounds`, passed even on the broken code — bones collapsed to a point trivially fit inside padded bounds — so it guards only the opposite failure, bones flung outside.
- `Assets/Tests/PlayMode/Art/CharacterDeformationSanityTests.cs` (1 case) — passes. **Not observed failing against broken output:** its first version false-failed on *correct* data because a per-axis 3× rule is too tight for depth (a walk strides, taking Human from 0.32 to 1.00 while the rest pose stands with legs together). It was recalibrated to bound every axis at 1.5× the rest height, which a torn mesh exceeds by far. The regression proof for this defect rests on the two EditMode cases above, which were observed failing.

**Artifact evidence after the fix:** bones at their parent's origin dropped from 42/42 to 2/42 on Human (the prefab root and the body child, which belong there), 3/60 Elf, 2/53 Vail, 2/46 Deatheye, with offsets that read as real joints (0.42 limb segments, 0.077 vertebra steps).

**Checks:** EditMode 137/137, PlayMode 60/60, `dotnet test` 7/7 and 13/13, 0 build warnings. Version unchanged at the unreleased `0.5.0` — the defect never shipped.

**Still open:** MT-02's visual re-check. The reproduction steps in §2 have not been re-run by a person since the fix, so plan TASK-21's last clause stays unticked and this fix is not yet confirmed the way it was found.

<!-- Run history -->
