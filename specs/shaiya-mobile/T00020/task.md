# Task Tracker — Cosmetic Asset Library and Item Mall Expansion

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00020 (shaiya-mobile) |
| Feature | Cosmetic Asset Library and Item Mall Expansion |
| Branch | `T00020` |
| Spec | [spec.md](./spec.md) — version 1.1, status Approved |
| Plan | [plan.md](./plan.md) — revision 1, implementation complete; validation pending |
| Last Updated | 2026-12-03 by `/webkit-implement` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-12-03 | Spec v1.1 Approved · plan rev 1, 14 tasks |
| Implement | plan.md | 2026-12-03 | 13/14 tasks; validation pending |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Manual test | test-cases.md | — | — |
| Fix | — | — | — |

**Done:** 13/14 tasks · 0/0 required findings fixed

**Next step:** TASK-14 — manual source/Android validation and outstanding baseline test issues; then `/webkit-verify T00020`.

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Index all eligible source cosmetics
- [x] TASK-02 — Read converted Galeria meshes, rigs, and animations
- [x] TASK-03 — Decode static and animated title artwork

### Backend

- [x] TASK-04 — Create shared registry and load verified product bindings
- [x] TASK-05 — Enforce registry availability in authoritative purchases
- [x] TASK-06 — Generate the runtime asset library

### Frontend Integration

- [x] TASK-07 — Apply exact cosmetic and skin mappings in the world
- [x] TASK-08 — Import and equip verified source aura effects
- [x] TASK-09 — Display exact static and animated equipped titles
- [x] TASK-10 — Resolve matching cosmetic icons
- [x] TASK-11 — Expose categories and setup-pending cosmetics in Item Mall
- [x] TASK-12 — Synchronize preview with registry and cosmetic slots
- [x] TASK-13 — Author updated mall presentation in prefabs

### Validation

- [ ] TASK-14 — Verify full coverage, commerce, appearance, and mobile browsing

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None.

---

## 4. Waiting On

- TASK-14: MT-01 source comparison, MT-02 purchase/equip/reconnect, Android MT-03, and production compatibility remain unverified. Android build support is not installed in this Unity installation.
- Full EditMode run exceeded the five-minute project limit: `Assets/Tests/EditMode/Art/ArtPipelineBuild.cs:39` rebuilds the existing character art in its setup. Stopped and documented; no complete full-suite result.
- Existing synthetic cape-cloth collision test fails (`CapeEquipmentTests.cs:286`); its fixture and simulator were not changed.
- Four PlayMode failures reproduce on original HEAD code/assets: inventory count label, modal pointer hit, utility-button spacing, and pre-existing Home tab touch size. Baseline 40/44 passed; final implementation 43/47 passed, including three added cosmetics cases. Same four failures and values.
- Version/CHANGELOG step deferred because the complete validation gate is not green. No commits, pushes, or production writes.

---

## 5. Activity Log

- 2026-12-03 · `/webkit-specify T00020` · Created spec v1.0, recorded owner's custom-skin clarification in spec v1.1, and created plan rev 1 with 14 tasks. Verified 105 existing products, 82 explicitly flagged Galeria weapon-skin entries, exact Core staging manifest and 12 title files from earlier source audit; existing prices only confirmed by owner · spec Draft, plan Ready, application code unchanged.

- 2026-12-03 · Implementation validation: 935 source records; 2,084 Galeria model prefabs; 844 model icons plus 12 original title assets and the actual aura icon. Existing 105 product prices/bundles preserved; unpriced entries remain preview-only. Native text-only titles retain their text presentation. The source has 54 modeled armor records sharing five groups, 42 sets without wearable model files, and one native costume without verified art. All 69,265 generated files/metadata retained identical SHA-256 hashes across a cached repeat import (native Python comparison, `/tmp/T00020-repeat-result.json`). Python 100/100 passed; initial Unity cosmetics 29/29 passed. Full EditMode run exceeded five minutes with repeated AssetDatabase refreshes and was stopped under project rules; affected and PlayMode validation pending. No commits or production writes.

- 2026-12-03 · Final validation: 31/31 new EditMode cosmetics tests and 3/3 new PlayMode cosmetics tests passed; all six Item Mall paging tests passed. Affected EditMode 64/65 passed (only unchanged synthetic cape cloth failed); final PlayMode regression 43/47 passed (same four failures as original HEAD 40/44). Python 100/100 passed. `git diff --check` clean; every new Unity script has metadata; bulk inputs/output ignored. See `implementation-notes.md` for reuse decisions, drift, counts, and evidence.
- 2026-12-03 · Fixed a regression caused by the legacy full-HUD builder: restored original HUDCanvas/Bootstrap/World byte-for-byte and upgraded only the existing mall sidebar in place. Final code has no HUD/scene diffs. Baseline comparisons used temporary snapshots; all implementation files were restored and byte-verified. Preserved the original hand-authored mall layout. Native mount lookup now reuses the existing authoritative resolver; preview cleanup supports Edit Mode.

- 2026-12-03 · Owner requested smaller Item Mall category buttons from a screenshot. Reduced all 13 existing sidebar rows from 126 to 64 reference-canvas units and gaps from 21 to 8; preserved labels, scroll behavior, bindings, HUD/scenes, and the rest of the authored mall. Both editor layout paths use shared compact sizing constants. Verified serialized rows/positions and clean diff; no Unity/test batch needed for this visual-only adjustment. This explicit owner preference supersedes the earlier oversized sidebar sizing.
