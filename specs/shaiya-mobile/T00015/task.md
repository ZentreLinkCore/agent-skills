# Task Tracker — Toast Notifications for Login and Character Select

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00015 (shaiya-mobile) |
| Feature | Toast Notifications for Login and Character Select |
| Branch | `T00015` |
| Spec | [spec.md](./spec.md) — version 1.0, status Draft |
| Plan | [plan.md](./plan.md) — revision 1, status Draft |
| Last Updated | 2026-11-04 by `/webkit-specify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Specify | spec.md · plan.md | 2026-11-04 | Spec v1.0 Draft · plan rev 1, 7 tasks (Draft: Q-01 blocks TASK-06) |
| Implement | plan.md | — | 0/7 tasks |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Fix | — | — | — |

**Done:** 0/7 tasks · 0/0 required findings fixed

**Next step:** `/webkit-implement T00015` — after plan §9 step 1 (commit T00005's editor-first refactor). TASK-06 waits on Q-01.

---

## 2. Plan Tasks

### Preparation

- [ ] TASK-01 — Add the toast accent tokens to CardPalette

### Backend

None.

### Frontend Integration

- [ ] TASK-02 — ToastNotification component and its prefab
- [ ] TASK-03 — Nest the toast in both screens and wire it
- [ ] TASK-04 — Login failures and session notices as toasts
- [ ] TASK-05 — Character Select failures as toasts
- [ ] TASK-06 — Development success toasts — BLOCKED (Q-01)

### Validation

- [ ] TASK-07 — Full suites and manual checks

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None

---

## 4. Waiting On

- Q-01 — Approve the two new success messages, "Server set to {host}" and "Using the default server ({host})", or give the wording — blocks TASK-06 (FR-06, AC-14, AC-15)
- A-01 / plan §9 step 1 — T00005's editor-first refactor is uncommitted on branch `T00005`; commit it before TASK-01, so this ticket's branch starts from the prefabs it extends
- Plan §9 step 3 — close the Unity Editor before each implement run (batch-mode tests need the project lock)
- Plan §9 step 4 — run `/webkit-implement T00015` from `T00005` after step 1, or from `main` once T00005 is merged
- Spec Status Draft — approval by the ticket owner once Q-01 is answered

---

## 5. Activity Log

- 2026-11-04 · `/webkit-specify "Toast notifications for login and character select"` · Allocated **T00015**: the disk's highest ticket is T00007, but the ROADMAP reserves T00008 – T00014 (the 2026-11-01 T00008 correction). Created spec v1.0 and plan rev 1 (7 tasks, 15 files); no context map. Two owner decisions were taken by question: failures and session notices **move** into the toast (D-01); toasted are login failures, Character Select failures, session notices and two new development success messages (D-02). Q-01 (the success wording) keeps the plan Draft and blocks TASK-06 only. Depends on T00005's uncommitted editor-first refactor (A-01) · spec Draft, plan Draft
