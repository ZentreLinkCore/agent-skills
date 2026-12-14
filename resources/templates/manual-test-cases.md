# Webkit Manual Test Cases

<!--
TEMPLATE: manual-test-cases (used by /webkit-test-cases)

Generic fill rules: .agents/rules/conditional/skill-protocol.md §3. Template-specific:
1. A person who has not seen the code runs this file top to bottom. Every step is an action they can take, and
   every expected result is something they can see on screen, in a log line, or in a response. No file:line, no
   class names, no "check that it works".
2. Case ids are stable forever: TC-01 once written is always that case. A requirement change retires the case
   (~~TC-07~~ — retired YYYY-MM-DD, <reason>) and adds a new id. Ids are never reused and never renumbered.
3. §3's index table and the case blocks always agree: same ids, same order, same Status.
4. Before a run every Status is "Not run", every Actual Result is "—", and §1 is "NOT RUN".
5. A --record run fills Actual Result, Status, Evidence, §1, §6, the Test Run row and the Tester row. It never
   edits a case's Steps or Expected Result: a case that was itself wrong is retired (rule 2) and replaced.
6. Every requirement id in §4 has at least one case, or a §5 row saying why a person cannot check it.
7. Never write a credential here: name the account ("the dev GM account from AGENTS.md"), never its password.
-->

## Metadata

<!-- Specification File: spec.md, or specs.md on older tickets; a legacy portal spec is linked as
     ../../specs/<project>/<portal>/<feature>.md. With no spec at all: "None — cases derived from <source>". -->

| Field | Value |
| --- | --- |
| Ticket | {{T#####}} ({{project}}) |
| Branch | {{branch}} |
| Specification File | [spec.md](spec.md) — version {{x.y}}, status {{SPEC_STATUS}} |
| Build Under Test | {{what the tester runs: build number, commit, app version, or "working tree"}} |
| Test Run | v{{N}} — {{what changed since the previous run, or "initial"; a scoped run: "scoped: <ids>"}} |
| Run Date | {{YYYY-MM-DD, or "Not run yet"}} |
| Tester | {{who ran it, or "Not run yet"}} |

---

## 1. Run Summary

### Status

<!-- Derived, not chosen (full rule: /webkit-test-cases Phase 8): any P1 case FAIL → ❌ FAILED · else any FAIL or
     PARTIAL → ⚠ PASS WITH ISSUES · else every case PASS → ✅ ALL PASS · the environment never came up → 🚫 BLOCKED ·
     written but not yet run → ⏳ NOT RUN. -->

{{✅ ALL PASS | ⚠ PASS WITH ISSUES | ❌ FAILED | 🚫 BLOCKED | ⏳ NOT RUN}}

| Total | ✅ Pass | ❌ Fail | ⚠ Partial | 🚫 Blocked | ⏳ Not run |
| --- | --- | --- | --- | --- | --- |
| {{n}} | {{n}} | {{n}} | {{n}} | {{n}} | {{n}} |

**Summary:** {{One to three sentences: what was exercised, what broke, and what the tester should do next. Before the first run: "n cases ready to run; nothing executed yet."}}

---

## 2. Environment & Setup

<!-- Everything the tester needs before TC-01. A prerequisite that is not here is a case that cannot be run.
     Name accounts and roles; never write a password. -->

- **Where to run it:** {{the app, screen, URL, device, editor, or build the tester opens}}
- **Services that must be running:** {{servers, databases, queues, workers, emulator, or "None"}}
- **Accounts:** {{each account and the role it must have, or "None — no login needed"}}
- **Data that must exist first:** {{each record with how to create it, or "None"}}
- **Reset between runs:** {{what to undo or restore so the cases can be run again, or "Nothing — the cases clean up after themselves"}}
- **Known noise:** {{pre-existing problems the tester will see that are NOT this ticket's, or "None"}}

---

## 3. Test Cases

<!-- Run them in the order listed: P1 first, and a case never appears before the case it depends on. -->

| ID | Title | Priority | Type | Covers | Status |
| --- | --- | --- | --- | --- | --- |
| TC-01 | {{title}} | {{P1 / P2 / P3}} | {{Happy path / Alternate / Edge / Negative / Permission / State / Regression}} | {{AC-xx, FR-xx}} | {{⏳ Not run}} |

### TC-01 — {{title}}

- **Priority:** {{P1 / P2 / P3}} — {{why this priority}}
- **Type:** {{Happy path / Alternate / Edge / Negative / Permission / State / Regression}}
- **Covers:** {{AC-xx, FR-xx, EC-xx, or "Finding #n (regression)"}}
- **Depends on:** {{TC-xx must pass first, or "None — can be run on its own"}}
- **Preconditions:** {{the exact state before step 1: who is logged in, which screen, which record, which values}}
- **Test data:** {{the literal values to use, or "None"}}
- **Steps:**
  1. {{an action one person takes}}
  2. {{the next action}}
- **Expected Result:** {{exactly what the tester sees when it works: the message, the value, the screen, the state afterwards. One outcome.}}
- **Actual Result:** —
- **Status:** ⏳ Not run
- **Evidence:** {{screenshot name, log line, or response the tester kept; "—" before the run}}
- **Notes:** {{anything that makes the case easier to run, or "—"}}

---

## 4. Coverage Map

<!-- One row per requirement id in the spec's scope for this run (AC, FR, EC, and each security or
     non-functional rule a person can observe). Every row names a case or points at §5. -->

| Requirement | What it requires | Case(s) | Checked by |
| --- | --- | --- | --- |
| {{AC-01}} | {{one line}} | {{TC-01, TC-04}} | {{Manual}} |
| {{FR-07}} | {{one line}} | {{—}} | {{§5 — not manually checkable}} |

**Coverage:** {{n}}/{{total}} requirements have at least one manual case.

---

## 5. Not Manually Checkable

<!-- Requirements a person cannot confirm by using the product: internal state, timing, load, encryption at rest,
     a branch only reachable by breaking something. Each one says how it IS covered, so nothing is silently dropped.
     "None." when empty. -->

| Requirement | Why a person cannot check it | Covered instead by |
| --- | --- | --- |
| {{FR-07}} | {{reason}} | {{the automated test, the verify finding, or "Not covered — <who should pick it up>"}} |

---

## 6. Failures Observed

<!-- Filled by a --record run, from the cases with ❌ FAIL, ⚠ PARTIAL or 🚫 BLOCKED. An observation, never a
     finding: this file does not diagnose, grade, or fix. "None — every case passed." when empty. -->

| Case | What happened | What was expected | Hand-off |
| --- | --- | --- | --- |
| {{TC-03}} | {{what the tester saw}} | {{what the case expects}} | {{`/webkit-investigate …`, `/webkit-verify T##### AC-xx`, or `/webkit-fix T##### --<report>` with the finding it matches}} |

**Hand-off:** {{the one command to run next, or "None — nothing to hand off."}}

<!-- Run history -->
