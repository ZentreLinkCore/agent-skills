---
name: webkit-test-cases
description: |
  Turns a ticket's spec (or, with no spec, the behavior that shipped) into a manual test script a person runs by hand: numbered steps, literal test data, one observable expected result per case, the environment needed to start, a coverage map over every AC / FR / edge case, and an explicit list of what a person cannot check. Writes `.agents/specs/<project>/T#####/test-cases.md`; `--record` fills in the results of a run and hands the failures off. Never writes code, automated tests, findings, or a grade.
  Trigger: "/webkit-test-cases", "test cases", "manual test", "test script", "QA checklist", "test steps", "how do I test this", "I want to check it manually"
  Use when: a feature should be checked by hand and the steps, data, and expected results need to be written down first — or a run has been done and its results should be recorded.
---

# Webkit Test Cases

Writes the script a person follows to check a feature by hand, and records what they saw. The spec says what the product must do; this skill turns that into steps someone can run without opening the repository, and keeps the result beside the spec so the next session knows what was actually exercised.

> [!IMPORTANT]
> **Never modify application code, automated tests, the spec, the plan, or any report.** The outputs are **`.agents/specs/<project>/T#####/test-cases.md`** — the ticket's own folder, beside `spec.md` — and this skill's own rows in `task.md`. A recorded ❌ FAIL is an **observation, not a finding**: it is never written into `verify.md`, `code-review.md`, or `task.md` §3.

Shared steps (gates, ticket resolution, templates, report persistence, `task.md`) follow [skill-protocol.md](../../rules/conditional/skill-protocol.md). **Authority:** the manual test script and the results a tester reports. Grading the implementation against the spec → `/webkit-verify`; automated tests → `/webkit-implement` and `/webkit-fix` ([testing.md](../../rules/conditional/testing.md)); the cause of a failed case → `/webkit-investigate`; fixing it → `/webkit-fix`; a requirement that is missing or wrong → `/webkit-specify`.

## Inputs

| Form | Meaning |
| --- | --- |
| `/webkit-test-cases T#####` | Write (or update) the manual cases for that ticket's spec, at `.agents/specs/<project>/T#####/test-cases.md`. |
| `/webkit-test-cases` | The ticket named by the current branch (protocol §1). |
| `/webkit-test-cases T##### <ids>` | A **scoped run**: cases for those requirement ids only (`AC-03,AC-07`, `FR-08`, `AC-17..AC-20`); the rest of the file stays as the previous run wrote it. |
| `/webkit-test-cases T##### --record` | Record the results of a run the user did by hand, and compute the run status. |
| `/webkit-test-cases <feature or path>` | **No spec**: cases derived from the shipped behavior, written to `.agents/workspace/reports/<scope>-test-cases-<YYYYMMDD>.md`. Never allocate a ticket to have somewhere to write. |

## Where it sits next to `/webkit-verify`

They are not the same check, and neither replaces the other.

| | `/webkit-verify` | `/webkit-test-cases` |
| --- | --- | --- |
| Question | Does the code satisfy the spec? | Can a person confirm it on the running product? |
| Evidence | `file:line`, command output | What a tester sees on screen |
| Output | A grade and findings | A runnable script and what it produced |
| An AC it cannot settle | Lists it `UNVERIFIED` in `verify.md` §6 | Writes the case that closes it |

A recorded run **never edits `verify.md`**. When a run settles an AC that verify left `UNVERIFIED`, or contradicts one it graded `MET`, say so and hand off: `/webkit-verify T##### <ids>` re-grades it with this run's evidence.

## Context Loading Priority

1. **`task.md`** (and `summary.md` first when it exists): stage, open items, §4 pending manual checks. The previous `test-cases.md` on a re-run or a `--record` run — in full, since its case ids and steps are what this run fills.
2. **`spec.md`, only the sections that produce cases**: §4 Scope, §5 User Flow, §6 Functional Requirements, §10 Acceptance Criteria, §11 Edge Cases, §13 Security, and the §7 limits a person can observe. §15 for decided behavior; §8 Technical Design **only** for the entry points the tester needs (the route, screen, button, or command).
3. **`verify.md` §6** Manual Verification and its `UNVERIFIED` ACs (the cases most worth writing); open CRITICAL / HIGH in `code-review.md` / `design-review.md` only as **Known noise** for §2; `investigation.md` only when writing a regression case.
4. **Source: the least that names the real entry points** — the route, screen, prefab, command, and the literal messages the tester will see. Graphify first ([code-search.md](../../rules/conditional/code-search.md)).

> [!CAUTION]
> **Never take an expected result from the implementation when a spec exists.** The code tells you where to click; the spec tells you what must happen. A case written from the code passes whatever the code does, bug included.

Rules: the always-on set, plus [testing.md](../../rules/conditional/testing.md) for what automated tests cover instead, and the project's own rule for the environment ([mobile-game.md](../../rules/conditional/mobile-game.md) for a Unity client, [mobile.md](../../rules/conditional/mobile.md) for Expo, [frontend.md](../../rules/conditional/frontend.md) for web). Open [manual-test-cases.md](../../resources/templates/manual-test-cases.md) at Phase 7. **Avoid:** the whole spec, the implementation beyond its entry points, other tickets, the blueprint.

## Phase 1 — Resolve

Per protocol §1 (read-only: Steps 1–4, no checkout, no branch gate). Then:

- **Spec found** → `.agents/specs/<project>/T#####/test-cases.md`, beside that spec.
- **No spec, a feature or path given** → say so in one line, derive the behavior from the code and from what the user states, and write to `.agents/workspace/reports/`. The file's §1 Summary must record that the expected results came from the code, so a case can pass a bug.
- **A ticket argument with no spec and no description** → stop and ask what the feature is meant to do. Inventing the expected behavior is the failure this skill exists to prevent.

## Phase 2 — Environment

Answer, before any case: what does the tester open, what must be running, who do they log in as, and what data must already exist? Each answer goes in §2 with **how to get it**, not just its name. A precondition that is not written there is a case that cannot be run.

| Stack | State in §2 |
| --- | --- |
| Web app | The URL and screen, an account per role, the seed or record to create first |
| Expo / React Native | The build or Expo Go entry, the device or simulator, the account, any OS permission that must be granted |
| Unity client (`shaiya-mobile`) | The build or the Editor scene to play, the server processes that must be up, the account and its GM level, the device or resolution when the case is about layout or touch targets |
| Backend-only change | The client, screen, or tool through which the change is visible; when there is none, the rule belongs in §5, not in a case |

Never write a password, token, or key. Name the account and where its credentials are documented.

## Phase 3 — Derive the cases

| Source | Cases it produces |
| --- | --- |
| §5 User Flow | One happy-path case per complete flow, plus one per failure path the flow states |
| §6 Functional Requirements | At least one per `FR-xx`; an FR with several rules gets one case per rule |
| §10 Acceptance Criteria | One case per `AC-xx`, worded as the AC words it — never paraphrased looser |
| §11 Edge Cases | One per row |
| §13 Security / permissions | Per role, **both ways**: the allowed role can, and each other role is refused as specified |
| §7 Non-functional | Only the observable ones (a page size, a timeout message, a rejected file size) |
| §4 Not Included | **No cases.** Never test what the ticket did not build |
| A fixed finding (`verify.md`, `code-review.md`, `investigation.md`) | A **Regression** case: the original failure scenario as steps, expecting the fixed behavior |

Write them in this order, which is also the run order: **Happy path → Alternate → Edge → Negative → Permission → State / persistence → Regression.**

## Phase 4 — Write cases a person can actually run

1. **One case, one outcome.** An expected result that needs "and" is two cases.
2. **Steps are actions; expected results are observations.** If the tester cannot see it, name where it shows: the toast, the field error, the row in the list, the log line, the response in the network tab. An internal call is not a step.
3. **Literal data.** `quantity 0`, `a name of 256 characters`, `account gm_test`, `item id 1042` — never "an invalid value". Data that must exist first belongs in §2, with how to create it.
4. **Every case starts from a stated state.** Preconditions name who is logged in, which screen, and which record. "Continue from the previous case" is allowed only with **Depends on** filled.
5. **A negative case names the exact rejection**: the message, the status or code, and that nothing changed.
6. **Deterministic.** Not "wait a while" or "try it a few times": the actual wait, the actual count, the actual condition.
7. **Runnable by this tester.** A rule that needs access, data, or a device they do not have goes to §5, not into a case that will sit blocked.
8. **Stable ids.** `TC-01` is always that case. A changed requirement retires it (`~~TC-07~~ — retired <date>, <reason>`) and adds a new id. Never reuse or renumber.

## Phase 5 — Priority and order

| Priority | Meaning |
| --- | --- |
| **P1** | The feature's reason to exist, plus anything touching money, data integrity, or access. A P1 failure fails the run. |
| **P2** | An important path, validation, or permission rule that is not P1. |
| **P3** | Rare paths and cosmetic checks. |

Order the file so a tester can run it top to bottom: P1 first, a case never before the case it depends on, and cases sharing a setup grouped together.

## Phase 6 — Coverage check

Every requirement id in scope is either covered by a case (§4) or listed with its reason in **§5 Not Manually Checkable**, which also names what covers it instead (an automated test, a verify finding, or "Not covered"). A requirement that silently disappears is the defect this phase exists to catch. Count the result into §4's **Coverage** line.

## Phase 7 — Write `.agents/specs/<project>/T#####/test-cases.md`

Fill [manual-test-cases.md](../../resources/templates/manual-test-cases.md) per protocol §3. **The file always goes in the ticket's own folder, beside `spec.md`:**

```text
.agents/specs/<project>/T#####/test-cases.md
```

The name is fixed ([ticket-numbering.md §5](../../rules/conditional/ticket-numbering.md#5-the-file-contract)): no date, no ticket number, no feature name inside it — `test-cases-20261107.md`, `T00012-test-cases.md`, and `manual-tests.md` are all wrong, and history lives in the file's own run rows. The run row is **Test Run**, its date **Run Date**.

Only work with **no ticket folder to write into** falls back to `.agents/workspace/reports/<domain>-<feature>-test-cases-<YYYYMMDD>.md`: a legacy portal spec (whose folder is shared, so the fixed name would collide) or the no-spec form. State the reason in one line, and never allocate a ticket just to have somewhere to write (protocol §1).

A re-run updates the file in place: append the previous run under `<!-- Run history -->`, bump **Test Run**, keep every surviving case's id and its last recorded result, and mark new or changed cases `⏳ Not run`. A **scoped run** rewrites only the scoped cases, their §4 rows, and §1.

Then `task.md` (protocol §5): the §1 **Manual test** row (`v<N> — <status>`, file `test-cases.md`), §4 Waiting On for the cases still to run, **Next step**, **Last Updated**, and one §5 line. A `task.md` with no Manual test row gets one added to §1; a ticket with no `task.md` gets one from [the template](../../resources/templates/task-tracker.md). **Never** write a case into §3 Findings to Fix.

## Phase 8 — Record a run (`--record`)

Record only what the user reports. When the results are not in the message, ask in one line: which case ids passed, which failed, and what the failure looked like.

1. Per case: fill **Actual Result**, **Status** (`✅ PASS`, `❌ FAIL`, `⚠ PARTIAL`, `🚫 BLOCKED`, `⏭ SKIPPED`), and **Evidence**. A case the user did not mention stays `⏳ Not run` — silence is never a pass. Steps and Expected Result are never edited (Phase 4, rule 8).
2. Update §3's index table to match, and the Metadata **Test Run**, **Run Date**, and **Tester** rows.
3. Compute §1 Status, which is derived and not chosen: any **P1** `FAIL` → ❌ FAILED · else any `FAIL` or `PARTIAL` → ⚠ PASS WITH ISSUES · else every case `PASS` → ✅ ALL PASS · the environment never came up → 🚫 BLOCKED · nothing run → ⏳ NOT RUN. Fill the counts row.
4. Fill §6 from every `FAIL`, `PARTIAL`, and `BLOCKED`, each with its hand-off: `/webkit-investigate` for an unexplained failure, `/webkit-fix <ticket> --<report>` when it matches an open finding, `/webkit-verify <ticket> <ids>` when it changes an AC's grade.
5. `task.md` as in Phase 7, with **Next step** = §6's hand-off command when anything failed.

## Anti-Patterns

| Anti-pattern | Why it fails |
| --- | --- |
| "Check that the page works" as an expected result | Not observable; two testers reach two answers |
| Expected results read off the implementation | The case then passes whatever the code does, bug included |
| One case per screen instead of per requirement | Coverage looks complete while rules go unchecked |
| Steps that need the repository open | The tester is checking the product, not reading code |
| Marking a case passed because nobody said otherwise | An unreported case is `⏳ Not run` |
| Writing a failed case into `verify.md` or `task.md` §3 | Grading and findings belong to the review skills |
| Renumbering cases on a re-run | `TC-04` in last week's run must still be `TC-04` |
| A password or token in the file | It is committed and shared; name the account instead |
| Cases for something in §4 Not Included | Tests work the ticket never authorized |

## Follow-up Commands

Always state the saved path, the case count, and the coverage line. Then:

- After running them by hand: `/webkit-test-cases <ticket> --record`
- A failed case with no known cause: `/webkit-investigate "<TC-03 in .agents/specs/<project>/<ticket>/test-cases.md>"`
- A failed case that matches an open finding: `/webkit-fix <ticket> --<report>`
- ACs this run settled, or contradicted: `/webkit-verify <ticket> <ids>`
- Spec conformance beyond what a person can see: `/webkit-verify <ticket>`
- A case worth keeping green automatically: it ships with the code change that owns it — `/webkit-fix`, or a plan task via `/webkit-specify`, per [testing.md](../../rules/conditional/testing.md).
