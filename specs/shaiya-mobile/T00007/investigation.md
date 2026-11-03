# Webkit Investigation Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00007 (shaiya-mobile) |
| Investigation Type | Bug |
| Severity | HIGH — every converted clip holds some bones in a pose it was not authored against; on the worst clips, `humf_012_sit` among them, most of the body is wrong |
| Affected Area | shaiya-mobile · asset pipeline · Unity Editor tooling (rig rest pose) |
| Branch Analyzed | `T00004`, working tree at `cbaf953` (T00004's pipeline work, uncommitted) |
| Investigation Date | 2026-10-31 |
| Investigation Run | v1 — initial; fix attempted 2026-10-31, reverted, ticket parked (§9) |

> **Why a new ticket.** T00004 is `Done` and its `investigation.md` records a different, resolved defect (the row-major bind-pose collapse). That report's §8 Other Findings flagged this exact hypothesis — "H5, the `.ANI` base matrix is discarded … Separate ticket only if it proves to be a real second defect" — and the broken sit is that proof.

---

## 1. Summary

### Root Cause Status

⚠ PROBABLE ROOT CAUSE

> **Superseded by §9.** The fix this report recommends was applied in full and broke every animation; it was reverted. The approach below is disproved and the root cause is not established. Read §9 before acting on §1, §3 or §5.

### Summary

The rig's rest pose is built from the `.3DC` bind poses, but each `.ANI` clip carries its own per-bone base matrix describing the pose it was authored against, and the two disagree on **all 36 bones**. A clip only overwrites the bones it animates; every bone it leaves alone keeps the `.3DC` rest pose instead of the `.ANI` base pose. The more bones a clip leaves unanimated, the more of the body is visibly wrong — `humf_012_sit` animates only 12 of 36 bones, leaving 24 in the wrong pose, while `humf_002_run` leaves 3 and looks correct. The recommended fix is to build the rest pose from the `.ANI` base matrices instead, keeping the `.3DC` bind poses only for skinning.

---

## 2. Issue Description

- **Reported Symptom:** `Human_humf_012_sit` does not sit properly. Reported alongside a suspicion that other clips are affected too.
- **Expected Behavior:** T00004 spec §6 FR-03 — each clip plays "with one curve set per bone track named to match the mesh rig"; §12 MT-02 — "the mesh deforms correctly with no broken bone transforms".
- **Actual Behavior:** The clip plays and the animated bones move, but the bones the clip does not touch hold a pose from a different skeleton, so the overall posture is wrong.
- **Steps to Reproduce:**
  1. Open `shaiya-mobile` in Unity 6000.6.7f1.
  2. Drag `Assets/Art/Generated/Prefabs/Human.prefab` into the Hierarchy and select the root.
  3. Open the Animation window (`Ctrl+6`) and choose `Human_humf_012_sit`.
  4. Scrub the timeline; compare with `Human_humf_002_run`, which looks correct.
- **Reproduced:** Partially. The reporter reproduced the visual symptom in the Editor. This investigation reproduced the *mechanism* from the source data — the pose mismatch and the per-clip coverage — but did not rebuild the prefab against the `.ANI` base pose to confirm the fix resolves it.
- **Frequency and Reach:** Always, and to some degree on **every** clip of **every** race; severity scales with how many bones a clip leaves unanimated. Of the 83 Human clips, 9 leave 20 or more bones untouched.
- **First Seen:** Present since the clip importer was added by T00004's verify v1.1 fix pass on 2026-10-31. It was masked until then because the rig was collapsed onto a point (T00004's own investigation) — no pose was right, so a wrong rest pose was invisible.

**Error / log excerpt:**

```text
None — no exception, no warning, no failing test. Every clip imports and plays.
```

---

## 3. Root Cause Analysis

### Investigation Trail

| # | Hypothesis | Evidence | Result |
| --- | --- | --- | --- |
| H1 | Position keys are mishandled, so a sit cannot lower the body | `humf_012_sit.ANI` carries **0 position keys** across all 36 tracks (420 rotation keys, 0 position). The clip is pure rotation, so no position handling is involved | **Ruled out** |
| H2 | The parent hierarchy is wrong, because `BuildRig` takes it from whichever clip has the most tracks | The selected clip is `humf_020_veh_run.ANI` (72 tracks, the only one that wide). Comparing its first 36 parent indices with `humf_012_sit`'s: **0 disagreements**. The hierarchy is consistent | **Ruled out** |
| H3 | The `.ANI` base matrix describes the pose the clip is authored against, and it disagrees with the `.3DC` bind pose the rig is built from | Comparing per bone for `humf_012_sit`: bones whose `.ANI` base translation equals the `.3DC` bind position — **0 of 36**. Bone 0 is `.3DC (0.000, 0.974, 0.032)` against `.ANI (0.102, 0.088, 0.110)`; bone 4 `.3DC (0.043, 1.313, -0.241)` against `.ANI (0.197, 0.401, 0.168)`. Both matrices are orthonormal (row lengths 1.000), so both are rigid transforms, not scale or garbage | **Confirmed — the two disagree** |
| H4 | The damage scales with how many bones a clip leaves unanimated, which is why sit breaks and run does not | Animated bones per clip: `humf_002_run` 33 of 36 (3 untouched, looks correct); `humf_001_walk` 21 of 36 (15 untouched, reported correct); `humf_012_sit` **12 of 36 (24 untouched, reported broken)** — the 4th worst of 83 clips. Only 9 of 83 leave 20 or more | **Confirmed — matches the reported pattern exactly** |
| H5 | The rig is wider than any clip, so some bones can never be animated | The rig is 40 bones (widest `.3DC` part). Clip track counts across the 83 Human clips: 36 (×28), 38 (×54), 72 (×1). **No clip has 40 tracks**, so bones 38–39 are never animated by anything | **Confirmed — a contributing factor, not the main cause** |
| H6 | Quaternion handedness: the conversion copies `(x,y,z,w)` with no DirectX→Unity axis correction | `ShaiyaRaceSourceLoader.ToUnityQuaternion` does copy straight across. Walk and run were confirmed correct by the reporter, which a wrong handedness would not allow — limbs would bend the wrong way in every clip | **Ruled out for this symptom**; re-check if poses still look wrong after the fix |

### Root Cause

`ShaiyaRaceSourceLoader.BuildRig` builds `ShaiyaRig.SourceBindPoses` from the widest `.3DC` part's bind poses, and `CharacterPrefabBuilder.BuildBoneHierarchy` poses every bone from those matrices. The `.ANI` clips are authored against a different reference pose, carried in the 64-byte base matrix on each bone track, which `ShaiyaAniReader` reads and discards. Because a clip's curves only overwrite the bones it animates, every unanimated bone keeps the `.3DC` pose — a pose the clip was never authored against.

**Not yet decoded:** the exact space of the `.ANI` base matrix. Its translations grow down the bone chain (y 0.079 → 0.111 → 0.192 → 0.401 → 0.570 → 0.642), which reads as a model-space skeleton, and the `.3DC` positions sit roughly 0.9 higher on y with a non-constant difference on x and z. Establishing that mapping is the first step of the fix, not something this report claims to have settled.

### Evidence

- [`Assets/Scripts/Formats/ShaiyaAniReader.cs:135`](shaiya-mobile/Assets/Scripts/Formats/ShaiyaAniReader.cs#L135) — `_ = reader.ReadBytes(BaseMatrixBytes);` discards the per-bone base matrix.
- [`Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs:274-285`](shaiya-mobile/Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs#L274) — `BuildRig` takes `bindPoses[b]` from the widest `.3DC` part only; nothing consults the clips' base matrices.
- [`Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs:638-648`](shaiya-mobile/Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs#L638) — `BuildBoneHierarchy` poses every bone from `SourceBindPoses`, so that is the pose an unanimated bone keeps.
- [`Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs:120-165`](shaiya-mobile/Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs#L120) — `AppendTrackCurves` writes curves only for tracks that carry keys, so a bone with no keys gets no curve and holds its rest pose.
- Source data, `tools/asset-extractor/staging/Character/Human/ANI/humf_012_sit.ANI` — 36 tracks, 420 rotation keys, 0 position keys, 12 animated bones, 24 unanimated; 0 of 36 base translations match the `.3DC` bind positions.

### Cause Chain

`.ANI` clips are authored against the base pose stored per bone track → `ShaiyaAniReader` discards that matrix and `BuildRig` poses the rig from the `.3DC` bind poses instead → the rig's rest pose disagrees with every clip on all 36 bones → a clip overwrites only the bones it animates → the bones it leaves alone hold the wrong pose → the fewer bones a clip animates, the more of the body is visibly wrong, so `humf_012_sit` (12 of 36 animated) is broken while `humf_002_run` (33 of 36) is not.

### Confidence

Medium — the mismatch is measured (0 of 36 bones agree) and the coverage ranking predicts the reported pattern precisely across three clips the reporter has seen. Not reproduced end to end: the prefab has not been rebuilt with the rest pose taken from the `.ANI` base matrices. **What would confirm it:** decode the base matrix space, pose the rig from it, rebuild, and re-scrub `humf_012_sit`.

### Specification Check

Code deviates from T00004 spec §6 FR-03 and §15 D-13 ("the rig is the one the source files declare"). The spec is correct as written; it simply never said *which* source file declares the rest pose, and the implementation chose the `.3DC`. No specification change is required to fix the bug. Worth noting for whoever writes T00007's spec: no acceptance criterion in T00004 constrains the pose of an **unanimated** bone, which is why the whole suite passes.

---

## 4. Scope & Impact

### Affected Files

| File | Line(s) | Role in the issue |
| --- | --- | --- |
| `shaiya-mobile/Assets/Scripts/Formats/ShaiyaAniReader.cs` | 135 | **Root cause** — discards the base matrix the rest pose should come from |
| `shaiya-mobile/Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` | 274–299 | Root cause — `BuildRig` sources the rest pose from the `.3DC` alone |
| `shaiya-mobile/Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` | 638–648 | Symptom surface — poses the bones from the wrong matrices |
| `shaiya-mobile/Assets/Editor/AssetPipeline/CharacterAnimationImporter.cs` | 120–165 | Contributing — writes no curve for an unanimated bone, so the rest pose shows through |
| `shaiya-mobile/Assets/Art/Generated/Prefabs/*.prefab` (4) | — | Symptom surface |

### Affected Data

- **Tables / models:** None.
- **Already-affected records:** None persisted. The wrong output is the generated art under `Assets/Art/Generated/` — gitignored and regenerated by re-running the builder.
- **Read-only query to find them:**

```sql
-- N/A — no persisted data. The equivalent check is to count a clip's animated bones:
--   clips leaving >= 20 of 36 bones unanimated are the visibly broken ones (9 of 83 for Human).
```

### Affected Endpoints and Views

- None — no endpoint, no runtime UI. The surface is the generated prefabs and anything that instantiates them.

### Dependencies

- `BuildAllFromMenu` → `ShaiyaRaceSourceLoader.Load` → `BuildRig` → `BuildBoneHierarchy`: the only chain that builds the rig.
- `CharacterAnimationImporter.BuildBonePaths` consumes `ShaiyaRig.ParentIndices`, which H2 confirmed correct; curve paths stay valid after the fix.
- All four races share the pattern; Human was measured, and the other three have the same structure (36/38-track clips against 58, 51 and 44-bone rigs).
- T00004 is `Done` and its `verify.md` v5 is ✅ PASS. That verdict is unaffected: no T00004 acceptance criterion covers the pose of an unanimated bone.

---

## 5. Recommended Solution

### Approach

Take the rig's rest pose from the `.ANI` base matrices — the pose the clips are authored against — and keep the `.3DC` bind poses for what they are actually for, binding the mesh to the skeleton. The two are different jobs that the current code conflates.

### Changes

| File | Change |
| --- | --- |
| `Assets/Scripts/Formats/ShaiyaAniReader.cs` (135) | Parse the 64-byte base matrix into `System.Numerics.Matrix4x4` and expose it on `AniBoneTrack` as `BaseMatrix`, the way `Shaiya3dcReader` was changed to expose `BindPoses`. |
| `Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` (`BuildRig`, 269–305) | Add the clip base pose to `ShaiyaRig` alongside `SourceBindPoses`, taken from the same clip that already supplies `ParentIndices`. |
| `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs` (`BuildBoneHierarchy`, 630–650) | Pose the bones from the clip base pose; keep `mesh.bindposes` derived from the resulting transforms as it is now, so skinning stays self-consistent. |

**Settle first, before any of the above:** the base matrix's space and handedness. It is row-major and orthonormal like the `.3DC` matrices, but whether it is bone→parent, bone→model, or their inverse is not established. Decide it the way T00004's `.inverse` question was decided — by checking which interpretation puts the bones in a plausible skeleton against the mesh's own coordinate range — not by assumption.

### Why This Approach

It removes the mismatch at its source rather than compensating per clip. Every downstream consumer — bone transforms, the recomputed `mesh.bindposes`, the curve paths — becomes correct without further change, exactly as the T00004 matrix fix did.

### Alternatives Considered

| Option | Why not chosen |
| --- | --- |
| Write an explicit curve for every unanimated bone, holding it at the clip's base pose | Treats the symptom, multiplies curve count by three, and still needs the base matrix decoded. |
| Keep the `.3DC` rest pose and offset each clip's curves by the difference | Needs the same decoding plus a per-bone correction applied to every key of all 291 clips; more code and more ways to be wrong. |
| Use only clips whose track count matches the rig | Discards most of the library; no Human clip has 40 tracks, so this would discard all of them. |

### Data Correction

Not needed. Re-run **Shaiya → Build Character Prefabs** after the fix to regenerate the gitignored art.

---

## 6. Risk Assessment

| Risk | Level | Mitigation |
| --- | --- | --- |
| Regression | Medium | It changes the rest pose every clip plays against, so clips that currently look right (walk, run) could regress. MT-02 must cover walk, run **and** sit on all four races, not just the broken clip. The T00004 suites (EditMode 137, PlayMode 60) re-run as the floor. |
| Data / migration | Low | No schema, no persisted records; regenerated art is gitignored. |
| Deployment | Low | Editor-only tooling; nothing ships at runtime from these files. |
| Rollback | Low | Revert the edits and rebuild. |

---

## 7. Fix Plan

- [ ] Decode the `.ANI` base matrix's space and handedness, by measurement against the mesh's coordinate range — `tools/asset-extractor/staging/Character/*/ANI/*.ANI`
- [ ] Parse and expose the base matrix on `AniBoneTrack` — `Assets/Scripts/Formats/ShaiyaAniReader.cs`
- [ ] Carry a clip base pose on `ShaiyaRig`, from the clip that already supplies the parents — `Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs`
- [ ] Pose the bone hierarchy from the clip base pose — `Assets/Editor/AssetPipeline/CharacterPrefabBuilder.cs`
- [ ] Add a regression test asserting the rig's rest pose matches the clips' base pose within tolerance — `Assets/Tests/EditMode/Art/RigPlacementTests.cs`
- [ ] Decide what to do about rig bones no clip can animate (bones 38–39 on Human; no clip has 40 tracks) — this is a requirement question for T00007's spec, not a fix
- [ ] Regenerate the art and re-run both Unity suites and the .NET suites

**Effort:** small to medium — three small edits, but gated on decoding the matrix, which is the real work.

### Verification Checklist

- [ ] `dotnet test tools/asset-extractor/tests` and `tools/asset-converter/tests` stay at 7/7 and 13/13
- [ ] Unity EditMode and PlayMode suites green, at or above T00004's 137 and 60
- [ ] §2's reproduction now shows a correct sit — **and** walk and run are re-checked for regression, on all four races
- [ ] Bones the clip does not animate sit in the clip's base pose, asserted rather than eyeballed

---

## 8. Other Findings

- **No clip matches the rig width** — the rig is 40 bones (Human, from the widest `.3DC`), while clips carry 36, 38 or 72 tracks. Bones 38–39 can never be animated. Confirmed, and listed in the fix plan as a question for T00007's spec rather than part of this fix.
- **`BuildRig` picks the parent hierarchy from whichever clip has the most tracks**, which for Human is `humf_020_veh_run.ANI`, a 72-bone vehicle skeleton (`ShaiyaRaceSourceLoader.cs:289-290`). It happens to agree with the body clips on every bone in range (H2), so it is not a defect today — but the selection is incidental rather than intentional, and a vehicle clip with a divergent hierarchy would silently repose the whole rig. Worth hardening when T00007 is specified.
- **`humf_020_veh_run.ANI` and `humf_021_veh_br.ANI` are rejected at import** — they reference bones beyond their race's rig, recorded in T00004's `verify.md` as Improvement #6. Unchanged by this investigation.

---

## 9. Resolution

**Parked — the recommended fix was applied, regressed every animation, and was reverted. The reporter then re-checked the rebuilt art on `52672ef` and judged it acceptable, sit included, so the defect is no longer being chased.**

> This is not a fix. No code changed: the tree is at `52672ef`, exactly where it stood before the attempt. §3's measurement still holds — `humf_012_sit` animates 12 of 36 bones and leaves 24 in a pose it was not authored against — and the root cause is still unknown. Reopen this report if the sit, or any other sparsely-animated clip, looks wrong again.

### What was tried

`/webkit-fix T00007 --investigation` ran on 2026-10-31 on branch `T00007` (from `52672ef`) and implemented the whole of §5 as written: the 64-byte base matrix parsed onto `AniBoneTrack.BaseMatrix`, carried as `ClipBasePoses` on `ShaiyaRig`, and used by `CharacterPrefabBuilder.BuildBoneHierarchy` in place of the `.3DC` bind poses.

Step 1 settled the decode by measurement, as the plan required. Four interpretations, scored by bone-length plausibility against the mesh's own coordinate range:

| Skeleton | Bone lengths | Implausible (>0.8 on a 1.78-unit character) |
| --- | --- | --- |
| **`.ANI` base, last row (bone→model)** | 0.013 – 0.422, mean 0.149 | **0 of 35** |
| `.ANI` inverse (model→bone) | 0.038 – 1.188 | 7 of 35 |
| `.ANI` chained (bone→parent) | 0.175 – 0.926 | 1 of 35 |
| `.3DC` — what the rig uses | 0.051 – **2.897**, mean 0.802 | **14 of 35** |

All automated checks passed on the changed code: EditMode 138/138, PlayMode 60/60, `dotnet test` 7/7 and 13/13 — including `CharacterDeformationSanityTests`, which exists precisely to catch a mesh that explodes.

### Why it was reverted

The user scrubbed the rebuilt clips in the Editor and reported that **every** animation was broken — back to the exploded state of T00004's original row-major defect, not merely the sit. Reverted the same day; the working tree is clean at `52672ef` and `ClipBasePoses` no longer exists. The art was regenerated from the reverted code (EditMode 137/137).

The failed diff is kept for the next attempt to read rather than re-derive (192 lines, 5 files), at a session-temporary path — copy it somewhere durable before relying on it:

```text
C:\Users\johnl\AppData\Local\Temp\claude\c--ShaiyaServer\9a6a21f4-b966-4302-9eba-5bafe4f42400\scratchpad\T00007-failed-fix.patch
```

### What this disproves

**§5's approach is wrong as written, and §1's root cause is not established.** The `.ANI` base matrices do describe a plausible skeleton — the measurement above stands — but they are a *different space* from the one the mesh vertices were skinned in. The mesh vertices and the `.3DC` bind poses are an inseparable pair. Because `mesh.bindposes` is recomputed from whatever transforms the builder produces, the **rest** pose always looks correct no matter where the bones are put; the damage appears only once a clip rotates a bone, because the bone then pivots around a joint the vertices were never weighted to. That is the identical mechanism as the T00004 bug, which is why the symptom looked like a regression to it.

Replacing the rest pose is therefore not the fix. If the `.ANI` base pose is to be used at all, it must be mapped **into** `.3DC` space rather than substituted for it — or the mismatch is not where §3 says it is.

### What this run also exposed

**The test suite is blind to this class of defect.** 198 passing tests — including a deformation-sanity test written for exactly this failure — did not notice that every character was mangled. Both animation defects on this ticket and on T00004 were found only by a person looking at the Editor. Until a check exists that compares *posed* vertex positions against something external, MT-02 is the only real gate, and no fix here should be called done on a green suite.

### Next step

None pending. If the symptom returns, `/webkit-investigate T00007` for a v2 run: §1's Root Cause Status, §3's cause chain and §5's recommendation all need revising against the evidence above, and that is not this run's to rewrite.

<!-- Run history -->
- v1 — 2026-10-31 — rest pose built from `.3DC` instead of the `.ANI` base pose — ⚠ PROBABLE ROOT CAUSE
- v1 fix pass — 2026-10-31 — §5 applied in full, broke every animation, reverted; the approach is disproved and §1/§3/§5 need a v2 investigation
- parked — 2026-10-31 — reporter accepted the reverted art, sit included; root cause still unknown

