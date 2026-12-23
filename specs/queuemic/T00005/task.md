# Task Tracker — QueueMic Desktop Offline Host App (Electron)

## Metadata

| Field | Value |
| --- | --- |
| Ticket | T00005 (queuemic) |
| Feature | QueueMic Desktop Offline Host App (Electron) |
| Branch | `T00005-desktop-host` (to be created before implementation) |
| Spec | [spec.md](spec.md) — version 1.0, status Draft |
| Plan | [plan.md](plan.md) — revision 1, status Ready |
| Last Updated | 2026-12-21 by `/webkit-specify` |

---

## 1. Progress

| Stage | File | Last Run | Result |
| --- | --- | --- | --- |
| Context | context.md · dependency-map.md · touched-files.md | 2026-12-21 | Context v1 |
| Specify | spec.md · plan.md | 2026-12-21 | Spec v1.0 · plan rev 1, 9 tasks |
| Implement | plan.md | — | 0/9 tasks |
| Verify | verify.md | — | — |
| Code review | code-review.md | — | — |
| Design review | design-review.md | — | — |
| Manual test | test-cases.md | — | — |
| Fix | — | — | — |

**Done:** 0/9 tasks · 0/0 required findings fixed

**Next step:** `/webkit-implement T00005`

---

## 2. Plan Tasks

### Phase 1 — Scaffold & Core Main Process

- [ ] TASK-01 — Scaffold `desktop/` Electron + React + Vite + Tailwind project
- [ ] TASK-02 — Implement persisted media config & fast MIDI catalog indexer
- [ ] TASK-03 — Implement safe MP4 range streaming & serialized MIDI audio worker
- [ ] TASK-04 — Implement embedded HTTP/1.1 + WebSocket LAN server
- [ ] TASK-05 — Build self-contained Mobile Browser Songbook
- [ ] TASK-06 — Wire Electron Main lifecycle & secure Preload bridge

### Phase 2 — Desktop UI (Mobile Design + `web/` Layout Baseline)

- [ ] TASK-07 — Build Theme tokens, App shell, and `HomeView`
- [ ] TASK-08 — Build `HostStageView`, `KtvStage`, `SearchModal`, and `QrModal`

### Phase 3 — Validation

- [ ] TASK-09 — Run automated test suite, build verification, and LAN acceptance check

---

## 3. Findings to Fix

None yet.

**Optional, not scheduled:** None

---

## 4. Waiting On

- Approval to start `/webkit-implement T00005`

---

## 5. Activity Log

- 2026-12-21 · `/webkit-specify T00005` · Created spec v1.0, plan rev 1 (9 tasks), and task.md for Electron Desktop Offline Host App · Ready for implementation
- 2026-12-21 · `/webkit-context` · Created context v1 (`context.md`, `dependency-map.md`, `touched-files.md`) using `web/` layout + mobile design tokens
