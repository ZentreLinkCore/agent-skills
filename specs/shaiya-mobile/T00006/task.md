# Task Tracker — Combat, World Scene & Entity Synchronization

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00006 (shaiya-mobile) |
| Feature | Combat, World Scene & Entity Synchronization |
| Branch | `T00006` |
| Spec | [spec.md](./spec.md) — version 1.0, status Draft |
| Plan | [plan.md](./plan.md) — revision 1, status Draft |
| Last Updated | 2026-10-25 by `/webkit-specify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-10-25 | Spec v1.0 Draft · plan rev 1, 27 tasks (2 blocked) |
| Implement | plan.md | — | 0/27 tasks |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 0/27 tasks · 0/0 required findings fixed

**Next step:** `/webkit-implement T00006`

---

## 2. Plan Tasks

### Preparation

- [ ] TASK-01 — Create the Combat and Entities assembly definitions
- [ ] TASK-02 — Create the World scene with the starter map — BLOCKED (Q-01, real terrain only)
- [ ] TASK-03 — Implement a generic ObjectPool
- [ ] TASK-04 — Extend FakeShaiyaServer with entity and combat scripts

### Backend

- [ ] TASK-05 — Implement EntityRegistry
- [ ] TASK-06 — Implement MobEntity
- [ ] TASK-07 — Implement PlayerEntity
- [ ] TASK-08 — Implement WorldHealthBar
- [ ] TASK-09 — Implement EntitySyncService
- [ ] TASK-10 — Implement PositionReconciler — BLOCKED (Q-02, sequence field only)
- [ ] TASK-11 — Implement PlayerLocomotion
- [ ] TASK-12 — Implement OrbitCamera
- [ ] TASK-13 — Implement TargetLockController
- [ ] TASK-14 — Implement SkillCaster
- [ ] TASK-15 — Implement DamageFloater
- [ ] TASK-16 — Implement DamageFloaterPool

### Frontend Integration

- [ ] TASK-17 — Build the MobEntity prefab
- [ ] TASK-18 — Build the WorldHealthBar prefab
- [ ] TASK-19 — Build the DamageFloater prefab
- [ ] TASK-20 — Assemble the World scene

### Validation

- [ ] TASK-21 — PlayMode entity sync tests
- [ ] TASK-22 — PlayMode locomotion and reconciliation tests
- [ ] TASK-23 — PlayMode combat flow tests
- [ ] TASK-24 — PlayMode camera gesture tests
- [ ] TASK-25 — PlayMode frame budget test
- [ ] TASK-26 — Device verification
- [ ] TASK-27 — Full suite run and CHANGELOG

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None

---

## 4. Waiting On

- **Upstream tickets — all five.** T00001 (definitions), T00002 (input, frame budget), T00003 (HUD), T00004 (character prefabs) and T00005 (packet feed, `WorldState`, `FakeShaiyaServer`). T00001 is 1/5; the rest are specified but unbuilt. This is the last ticket in the chain.
- **Q-01 — `.svmap` terrain ownership.** No ticket converts the 82 server maps and the format is undocumented. **Blocks real terrain in TASK-02**; a blockout stand-in unblocks every other task (D-01).
- **Q-02 — explicit entity state and position sequence number.** **Blocks the sequence field in TASK-10**; the reconciliation policy and its tests are written now. Also affects FR-05 (A-02).
- Q-03 — Server movement tick rate and update frequency — tunes the 2.0 m / 0.2 s thresholds (A-04); does not block
- Q-04 — Entity visibility and simultaneous bar/floater budget — sets the pool caps (A-06); does not block
- Q-05 — Are critical, miss, block and heal distinguished in the damage packet? — the kinds are specified, the wire encoding is not
- Q-06 — Are boss creatures (`Alcarian`, `Belizabeth`, `CrypticOne`) in scope? — out of scope here; a follow-up ticket
- Q-07 — Player death and respawn flow — out of scope here; a follow-up ticket
- Q-08 — Are `SkillDef.CastTime` and `CoolTime` milliseconds? — a wrong unit is off by 1000× and immediately visible (A-07)
- **Spec and plan are both Draft.** 25 of 27 tasks are executable against a blockout map and the fake server.
- Plan §9 Commands for the User: branch `T00006`, the Q-01/Q-02/Q-08 answers, building T00004's Addressables group, and a mid-range Android device for MT-01 to MT-05.

---

## 5. Activity Log

- 2026-10-25 · `/webkit-specify T00006` · Created spec v1.0 and plan rev 1 (27 tasks, 33 files) from context.md v1.0; scoped to a one-map vertical slice (D-01) with the server authoritative over all damage and spawning (D-02), 25 of 27 tasks executable against a blockout map · spec Draft, plan Draft
