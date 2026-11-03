# Webkit Verification Report

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00004 (shaiya-mobile) |
| Branch | `T00004` (base `origin/main`, 0 commits; 8 tracked modifications + 67 new untracked files) |
| Specification File | [spec.md](./spec.md) — version 1.3, status **Approved** |
| Verification Date | 2026-10-31 |
| Verification Run | v5 — full run against spec v1.3; the first run after the collapsed-rig defect was found and fixed, and the first with MT-02 actually performed |

**Implementation Scope**

- **Frontend:** N/A — no player-facing UI. Unity Editor tooling under `Assets/Editor/AssetPipeline/`: `CharacterPrefabBuilder`, `ShaiyaRaceSourceLoader`, `CharacterAnimationImporter`, `AddressablesGroupSetup`, `MeshImportPostprocessor`, `TextureImportPostprocessor`, `AssetPipeline.Editor.asmdef`. Generated under `Assets/Art/Generated/` (gitignored): 4 prefabs, 4 meshes, 4 controllers, 291 clips, 16 textures.
- **Backend:** `tools/asset-extractor/` (`ShaiyaArchiveReader`, `ManifestWriter`, `Program`), `tools/asset-converter/` (`BatchRunner`), and the shared assembly `Assets/Scripts/Formats/` (`Shaiya3dcReader`, `ShaiyaAniReader`, `TextureConverter`, `Formats.asmdef`, `IsExternalInit`) linked into the converter csproj. No HTTP route.
- **Database:** None.
- **Other:** `.gitignore`, `Packages/manifest.json` + `packages-lock.json`, `ProjectSettings/*`, `CHANGELOG.md` with `bundleVersion 0.5.0`, both test asmdefs, 11 Unity test files, 6 .NET test files, one material.

---

## 1. Verification Summary

### Overall Status

✅ PASS

### Summary

All 26 acceptance criteria are met and no finding is open. The defect that made v4's pass misleading — every bone collapsed onto the prefab root because the row-major bind-pose matrices were converted without transposing — is fixed and confirmed three ways: bones at the origin dropped from 42/42 to 1–2 per race, two EditMode tests that provably failed against the old code now pass, and the ticket owner re-ran MT-02 in the Editor and confirmed the characters animate correctly. That last point also discharges plan TASK-21's final clause, and with Q-07 resolved into D-16 the ticket meets every closing condition.

---

## 2. Specification Compliance

| Specification Area | Status | Notes |
| --- | --- | --- |
| Scope | PASS | Every §4 Included item exists and executes. Both new Not Included rows are respected in the reverse direction: no texture is assigned to the shared material (0 assigned slots) and nothing builds an end-user extraction path or ships artwork. |
| User Flow | PASS | Flow 1 verified end to end on the real archive (v3), all three failure paths included. Flow 2 steps 1–4 all hold, and step 3's result is now confirmed visually rather than only by assertion. |
| Functional Requirements | PASS | FR-01 to FR-07 implemented as stated. FR-05's "bound to its rig" is now true in substance, not just in bone count. |
| Non-functional Requirements | PASS | NFR-01 archive hashes unchanged, no network type anywhere. NFR-02 2,736–2,778 triangles, 40–58 bones against the 64 ceiling, 1 material, non-readable meshes, textures ≤ 512². NFR-03 79.6 MB peak against 512 MB. NFR-04 0 warnings, non-zero exits. NFR-05 per-file isolation in the batch runner, the clip importer and the texture converter. |
| Technical Design | PASS | Every §8 class and path matches, including v1.3's corrected `TextureConverter` location. The manifest schema and the three error strings match character for character. |
| Acceptance Criteria | PASS | 26/26 met. None UNVERIFIED; the one manual scenario, MT-02, was performed. |
| Edge Cases | PASS | EC-01 both halves, EC-02, EC-04, EC-05 implemented and tested; EC-01's archive half and EC-04's message confirmed on real input. EC-03 remains traced rather than executed. |
| Security Requirements | PASS | Path traversal rejected twice, `--filter` confined the same way, both archive files opened read-only, manifest records paths/sizes/offsets only. The rig fix introduced no new input surface. |

---

## 3. Findings

### BLOCKER

None.

### REQUIRED FIX

None. Findings #1–#8 from runs v1 and v3 are closed, as is the investigation's root cause, fixed on 2026-10-31.

### IMPROVEMENT

#### Improvement #12

- **Area:** Matrix conversion has no direct test — `Assets/Editor/AssetPipeline/ShaiyaRaceSourceLoader.cs` (`ToUnityMatrix`)
- **Current Situation:** The transpose is covered only end to end, through `RigPlacementTests` building all four races (about 3.5 minutes). `ToUnityMatrix` is a pure function with one caller; a direct unit test would pin the row/column mapping in milliseconds and name the failure precisely instead of reporting "bones are stacked".
- **Suggestion:** Assert that a matrix whose last row is a known translation yields that translation from `GetColumn(3)` after conversion.
- **Reason:** This is the function the whole defect turned on, and the cheapest possible guard on it does not exist. No requirement is affected.
- **Resolution:** Open

Improvements #1–#11 from runs v1–v4 remain open and unchanged, except #3, closed by Finding #8's fix.

### OUT OF SCOPE

#### Suggestion #1

- **Suggestion:** Equipment and costume variants, with their textures, are staged and parse cleanly.
- **Reason Not Included:** §4 Not Included defers equipment visuals, dyes and costumes; D-06 limits this ticket to the four base race bodies.
- **Future Consideration:** Alongside D-15's texture-application ticket.

---

## 4. Security Review

| Check | Status |
| --- | --- |
| Authentication | N/A — offline developer tooling; a grep for `HttpClient`, `System.Net`, `Socket`, `WebRequest` and `UnityWebRequest` across both tools, the Editor assembly and the shared assembly returns nothing. |
| Authorization | N/A — no privileged runtime action; file-system permissions surface as EC-03. |
| Input Validation | PASS |
| Data Exposure | PASS |
| API Security | PASS |

**Issues:** No security issues found. The rig fix changed only how an already-parsed matrix is laid out in memory; it reads no new input and its one caller is internal. Archive entry paths remain the single untrusted surface and are still rejected twice. Worth recording against D-16: the licensing position now makes §4's exclusion of the artwork from distribution a legal constraint and not only a repository-size one, which raises the cost of ever relaxing `.gitignore` here. `code-review.md` Finding #2 (unbounded recursion over the folder tree) is the one robustness item still open on untrusted input, MEDIUM.

---

## 5. Performance Review

| Check | Status |
| --- | --- |
| Database Queries | N/A — no table is created or read. |
| API Performance | N/A — no endpoint exists. |
| Frontend Performance | PASS |
| Resource Usage | PASS |

**Issues:** No performance requirement is unmet. Peak extractor memory 79.6 MB over a 96.9 s full extraction of 31,142 entries, against NFR-03's 512 MB. Per character: 2,736–2,778 triangles, 40–58 bones, one shared instanced material, a non-readable mesh. The EditMode suite now runs about 3.5 minutes, dominated by rebuilding the pipeline three times; `code-review.md` Findings #4 and #5 and Improvements #10 and #11 cover that, none blocking.

---

## 6. Testing Review

### Existing Tests

- **Status:** passing. `dotnet test tools/asset-extractor/tests` → 7/7 and `tools/asset-converter/tests` → 13/13, re-run this session with 0 build warnings. Unity EditMode → 137/137 and PlayMode → 60/60, run after the last code change; `find Assets -name '*.cs' -newer playmode-results.xml` is empty, so both still describe the code under review. This run did not re-execute the Unity suites because the EditMode suite rebuilds the generated art it would be grading.
- **Implemented:** YES — 11 Unity test files and 6 .NET test files, 177 tests.
- **Coverage:** Every FR and AC has at least one automated test, plus the real-archive measurements and MT-02. The gap that let the collapsed rig through is closed: `RigPlacementTests` asserts bone *placement*, which no criterion did before. Still uncovered: EC-03's locked-file path (traced only) and `ToUnityMatrix` directly (Improvement #12).

### Manual Verification

| Scenario | Expected | Result | Status |
| --- | --- | --- | --- |
| **MT-02** — scrub each race's clip in the Animation window | All four rigs deform correctly, no broken bone transforms | **Performed by the ticket owner after the rig fix and confirmed correct.** This is the check that found the defect in the first place, so its passing is the meaningful evidence | **PASS** |
| Rig placement after the fix | Bones carry the source skeleton's positions | Bones at their parent's origin: 2/42 Human, 2/60 Elf, 1/53 Vail, 2/46 Deatheye — down from all of them; offsets read as real joints (0.42 limb segments, 0.077 vertebra steps) | PASS |
| §4 reverse direction — artwork neither applied nor shipped | No texture on the material, no end-user extraction path, nothing generated tracked by git | 0 assigned texture slots; `AlbedoTexture` read by nothing; `git status --short -uall` lists 0 paths under `Assets/Art/Generated/` | PASS |
| AC-25 / AC-26 — rig and clips | Bone count matches the widest source part; one state per converted clip | 40/58/51/44 bones; 82/67/60/82 clips with states matching one to one | PASS |
| AC-01, AC-02, AC-03, AC-09, AC-18, AC-21, AC-22, AC-23 | As graded in v3 on the real archive | Unchanged — no extractor or archive code touched since; `find -newer` confirms | PASS (carried from v3) |

---

## 7. Specification Impact Decision

### SPEC UPDATE REQUIRED

**Reason:** Case 1 — the specification contradicts itself. §4's "An asset CDN or hosting infrastructure" row still explains that remote hosting is "later a profile switch, not a regroup (Q-03, resolved, D-09)", which reads as a future option for this content. D-16, added in v1.3, forbids hosting the artwork anywhere this project controls. A reader following the §4 row would plan a CDN migration that D-16 rules out.

**Changed Sections:**

- §4 Scope, Not Included, the CDN row — note that the profile-switch route stays open only for assets this project owns, never for the converted artwork (D-16).

**Applied:** Yes — spec §16 Minor row 2026-10-31; plan unaffected (no task cites that row).

---

## 8. Final Recommendation

### READY FOR MERGE

**Conditions:**

- No blockers
- No required fixes

**The ticket is closed by this run.** Every condition in *Closing a ticket* now holds: verify is ✅ PASS from a full run, no CRITICAL or HIGH is open in `code-review.md`, all 23 plan tasks are ticked (TASK-21 by MT-02's completion), no Open Question remains (Q-07 → D-16), and the spec is Approved. Spec Status and Plan Status are set to `Done` in Phase 7.

**Carried forward, none blocking:** `code-review.md` Findings #2, #4, #5, #6 (MEDIUM and LOW); Improvements #1–#12. Four pieces of deferred work have no ticket between them — D-15 texture application, D-16's end-user extraction path, Q-04 icons and Q-05 `.svmap`.

<!-- Run history -->
- v1 — 2026-10-31 — 2 BLOCKER, 5 REQUIRED FIX, 4 improvements; 14/24 AC met — ❌ FAILED
- v1.1 — 2026-10-31 — fix pass by /webkit-fix: Findings #1–#4, #6, #7 fixed, #5 left open — ⚠ PASS WITH FIXES
- v2 — 2026-10-31 — scoped: AC-08–AC-15, AC-25, AC-26; Finding #5 closed by spec v1.2 — ✅ PASS (scoped)
- v3 — 2026-10-31 — full run against spec v1.2: 26/26 AC met, 1 REQUIRED FIX (#8); Case 1 fix to SC-03 — ⚠ PASS WITH FIXES
- v3.1 — 2026-10-31 — fix pass by /webkit-fix: Finding #8 fixed, albedo clause deferred to D-15 — ✅ PASS
- v4 — 2026-10-31 — full run against spec v1.2: 26/26 AC met, Case 1 fix to §8. **Superseded:** it passed a skeleton collapsed to a point, because no criterion constrained bone position — ✅ PASS (unsound)
