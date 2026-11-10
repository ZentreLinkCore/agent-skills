# Task Tracker — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Feature | Combat, World Scene & Entity Synchronization |
| Branch | `T00006` |
| Spec | [spec.md](./spec.md) — version 1.1, status Draft |
| Plan | [plan.md](./plan.md) — revision 2, status In Progress |
| Last Updated | 2026-11-10 by `/webkit-implement` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-10 | Spec v1.1 Draft · plan rev 2, 33 tasks (1 blocked) |
| Implement | plan.md | 2026-11-10 | 31/33 tasks · EditMode 587/596, PlayMode 203/206 — every failure pre-existing (generated art absent from a fresh clone) |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 31/33 tasks · 0/0 required findings fixed

**Next step:** `/webkit-verify T00006`

---

## 2. Plan Tasks

### Preparation

- [x] TASK-01 — Create the Combat and Entities assembly definitions
- [x] TASK-02 — Create the World scene with the starter map — BLOCKED (Q-01, real terrain only)
- [x] TASK-03 — Implement a generic ObjectPool
- [x] TASK-04 — Extend FakeShaiyaServer with entity and combat scripts
- [x] TASK-28 — Add the in-world opcodes
- [x] TASK-29 — Add the in-world packet structs
- [x] TASK-30 — Extend WorldState with the presentation fields
- [x] TASK-31 — Dispatch the in-world packets in GameClient

### Backend

- [x] TASK-05 — Implement EntityRegistry
- [x] TASK-06 — Implement MobEntity
- [x] TASK-07 — Implement PlayerEntity
- [x] TASK-08 — Implement WorldHealthBar
- [x] TASK-09 — Implement EntitySyncService
- [x] TASK-10 — Implement PositionReconciler
- [x] TASK-11 — Implement PlayerLocomotion
- [x] TASK-12 — Implement OrbitCamera
- [x] TASK-13 — Implement TargetLockController
- [x] TASK-14 — Implement SkillCaster
- [x] TASK-15 — Implement DamageFloater
- [x] TASK-16 — Implement DamageFloaterPool
- [x] TASK-32 — Add the auto-attack loop to SkillCaster

### Frontend Integration

- [x] TASK-17 — Build the MobEntity prefab
- [x] TASK-18 — Build the WorldHealthBar prefab
- [x] TASK-19 — Build the DamageFloater prefab
- [x] TASK-20 — Assemble the World scene
- [x] TASK-33 — Load the World scene from Character Select

### Validation

- [x] TASK-21 — PlayMode entity sync tests
- [x] TASK-22 — PlayMode locomotion and reconciliation tests
- [x] TASK-23 — PlayMode combat flow tests
- [x] TASK-24 — PlayMode camera gesture tests
- [x] TASK-25 — PlayMode frame budget test
- [ ] TASK-26 — Device verification
- [ ] TASK-27 — Full suite run and CHANGELOG

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None

---

## 4. Waiting On

- **Upstream tickets — all five have landed.** T00001, T00002, T00003 and T00004 are Done; T00005 is 32/35 with verify ✅ PASS, and its one open task (TASK-34) does not touch the entity feed. This is no longer a blocker (spec A-01, confirmed 2026-11-10).
- **Q-01 — `.svmap` terrain ownership.** No ticket converts the 82 server maps and the format is undocumented. **Blocks real terrain in TASK-02 only**; a blockout stand-in unblocks every other task (D-01). This is the ticket's one remaining block.
- **Q-09 — the ROADMAP and the ticket folders disagree on this number.** `ROADMAP.md:32` calls this milestone **T00008** and gives T00006 to Character Creation, which `T00007/` already specifies and shipped in 0.10.0. The folder wins per `ticket-numbering.md`, but the branch, PR title and roadmap should be made to agree before the branch is cut.
- Q-02 — explicit entity state and position sequence — **no longer blocking.** Spec v1.1 defines both fields in FR-09 (TASK-29, TASK-30) and tests them against `FakeShaiyaServer`; a live capture may rename or re-type them
- Q-03 — Server movement tick rate and update frequency — tunes the 2.0 m / 0.2 s thresholds (A-04); does not block
- Q-04 — Entity visibility and simultaneous bar/floater budget — sets the pool caps (A-06); does not block
- Q-05 — Are critical, miss, block and heal distinguished in the damage packet? — v1.1 defines the `Kind` byte; the real encoding is still unconfirmed
- Q-06 — Are boss creatures (`Alcarian`, `Belizabeth`, `CrypticOne`) in scope? — out of scope here; a follow-up ticket
- Q-07 — Player death and respawn flow — out of scope here; a follow-up ticket
- Q-08 — What unit are `SkillDef.ReadyTime` (byte) and `ResetTime` (short)? — v1.0 asked this of `CastTime` and `CoolTime`, which do not exist. A wrong unit is immediately visible (A-08)
- Q-10 — Should `dev_server.py` learn the FR-09 packets, so the world can be hand-walked without `ps_game.exe`? — blocks only MT-01 to MT-05, not the automated suites
- **TASK-26 — device verification is not possible in this environment.** MT-01 to MT-05 need a mid-range Android device; none is attached. The frame-rate halves of SC-01 and AC-31 are unproven — `FrameBudgetTests` asserts the allocation and no-instantiation halves, which are measurable headless, and says so in its own docstring.
- **TASK-27 — CHANGELOG and version bump deliberately not applied.** Versioning is `auto`, and the level is **MINOR** (spec v1.1 adds FR-01 to FR-11): `0.9.0 -> 0.10.0`, build 9 -> 10, from base `origin/main`. Not written, because a version describes finished work and TASK-26 is outstanding. Note T00007's branch also bumps 0.9.0 -> 0.10.0, so whichever merges second must recompute.
- **8 EditMode + 3 PlayMode failures are pre-existing and environmental**, not caused by this ticket: `Assets/Art/Generated/` is gitignored, so `CharacterSelect.unity`'s dais prefab references and the Addressable race keys are missing in a fresh clone. CHANGELOG 0.8.0 documents this exact failure mode. Run `Shaiya > Build Character Prefabs` and `Build Weapon Art` to clear them.
- **Spec and plan are both Draft.** 31 of 33 tasks are built and green against a blockout map and `FakeShaiyaServer`.
- Plan §9 Commands for the User: branch `T00006`, the Q-09/Q-01/Q-08 decisions, building T00004's Addressables group, adding `World` to the build settings scene list, and a mid-range Android device for MT-01 to MT-05.

---

## 5. Activity Log

- 2026-11-10 · `/webkit-implement T00006` · Built 31 of 33 tasks on branch `T00006` (worktree, based on `origin/main` 2301c6c). Added the in-world packet surface (FR-09: 6 packets, opcodes, `WorldState` fields, `GameClient` dispatch and sends), pooling, entity projection, reconciliation, orbit camera, targeting, casting, auto-attack (FR-10), pooled floaters and bars, the generated World scene and 3 prefabs, and the Character Select -> World entry (FR-11). EditMode **587/596**, PlayMode **203/206**; all 11 failures pre-existing (generated art absent from a fresh clone). Four defects found and fixed by the new tests: a stale move sequence logged as an unknown entity; a `m_Name` serialized field colliding with `UnityEngine.Object`; a boxed dictionary enumerator allocating every frame; a camera raycast firing before physics synced. **TASK-26 (device) not possible here; TASK-27 (version/CHANGELOG) deliberately not applied** · spec Draft, plan In Progress
- 2026-11-10 · `/webkit-specify T00006` · Re-ran against `main` at 0.10.0. Spec v1.1 (**Major**): T00005 ships only `EntityUpdate` and `EntityRemove`, so the in-world packet surface v1.0 assumed does not exist — added FR-09 (the client builds it, provisional opcodes, D-08), FR-10 auto-attack and FR-11 world entry, with AC-33 to AC-42 and EC-06; corrected §8 Database to the real `skill_defs` columns (`ReadyTime`, `ResetTime`, `AttackRange`, `SP`, `MP` — v1.0's `CastTime`/`CoolTime`/`Range`/`Use*` do not exist) and entity ids to `uint`; narrowed §14's network ban to additive work. Plan rev 2: +6 tasks (27 → 33), TASK-10 unblocked, every Reuse Map row re-verified · spec Draft, plan Draft
- 2026-10-25 · `/webkit-specify T00006` · Created spec v1.0 and plan rev 1 (27 tasks, 33 files) from context.md v1.0; scoped to a one-map vertical slice (D-01) with the server authoritative over all damage and spawning (D-02), 25 of 27 tasks executable against a blockout map · spec Draft, plan Draft
