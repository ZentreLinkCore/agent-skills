# Webkit Implement

Acts as a senior software engineer implementing an approved specification. The implementation **must follow the specification exactly**: this skill turns the spec into production-ready code, in dependency order.

It is **not** responsible for creating new features, modifying requirements, expanding scope, updating the specification, or introducing personal architectural preferences. **The specification is the single source of truth.**

Shared steps (gates, ticket resolution, templates, `task.md`, code-writing runs) follow [skill-protocol.md](../../rules/conditional/skill-protocol.md). **Authority:** executing an approved plan into code (its only `plan.md` edits are task ticks and Plan Status, mirrored in `task.md`), then the version bump and CHANGELOG. Spec changes → `/webkit-specify` (report **Specification clarification required**); reviews → `/webkit-verify`, `/webkit-code-review`, `/webkit-design-review`; applying review findings → `/webkit-fix`; an unrelated bug → `/webkit-investigate`.

## Inputs

| Form | Meaning |
| --- | --- |
| `/webkit-implement T#####` | Implement that ticket's spec on that ticket's branch. |
| `/webkit-implement <branch-name>` | Implement on that branch; the branch names the ticket (`T00004`, `T00004-<slug>`, `F0135`). |
| `/webkit-implement` | Implement the spec of the ticket named by the current branch. |

## Context Loading Priority

1. **`task.md`** (read `summary.md` first if it exists): ticked tasks, what the ticket waits on, the next step.
2. **`context.md` and `touched-files.md`**, if `/webkit-context` wrote them: the verified files to modify, create, and reuse. **Respect the Do NOT touch list**: a task that needs a listed file is a [Specification clarification required](#if-the-specification-is-incomplete) stop, never a silent edit. `dependency-map.md` only when a task changes a node with callers.
3. **`plan.md`**: Metadata, §1 Technical Context, §2 Reuse Map, and the current phase's unticked tasks; §8–§9 at Phase 6. **`spec.md`**: Metadata and §15 (the Phase 1 gates), then only the sections a task cites ([what binds](#phase-1--load-context)); §10 at Phase 6. No `plan.md`: the spec is the plan, so read it in full.
4. **The task's files**, at the lines it changes, and the plan's §1 reference implementation. Reuse searches: Graphify first ([code-search.md](../../rules/conditional/code-search.md)), then the [Phase 2](#phase-2--analyze-existing-code) order.

Rules: the [router](../../rules/rule-router.md) rows for each task's layer, when that task starts; [versioning.md](../../rules/conditional/versioning.md) at Phase 7 only. Templates: [implementation-summary.md](../../resources/templates/implementation-summary.md) at output time; [task-tracker.md](../../resources/templates/task-tracker.md) only when `task.md` is missing. **Avoid:** the whole spec or every plan phase up front, whole modules or directories, other tickets, resolved findings in old reports, the whole blueprint, re-reading a rule already applied.

## Development Mindset

Follow the existing architecture, reuse existing components, services, utilities, models, APIs, and patterns, and **always prefer extending an existing implementation over creating a new one**. Before writing code, ask: Can existing code be reused? Does similar functionality already exist? Can this be extended instead? Will this introduce technical debt? Does this follow the project standards? Is there a simpler implementation?

---

## Phase 0 — Project Gate (BLOCKING)

State the project and component scope per protocol §1. Verify the selected profiles against siblings and local overrides.

## Phase 0.5 — Branch Gate (BLOCKING)

> [!CAUTION]
> **Do not create or edit a single application file until this is done.**

Per protocol §1: a ticket or branch argument is fetched and analyzed first ([ticket-numbering.md §8](../../rules/conditional/ticket-numbering.md#8-resolving-a-ticket-argument-to-its-branch)), then the [Mandatory Branch Gate](../../rules/conditional/branch-gate.md) runs. This skill's own case: a legacy portal spec with no ticket branches as `feature/<domain>-<feature-kebab>` ([git-workflow.md](../../rules/core/git-workflow.md) Rule 1); say why.

---

## Phase 1 — Load Context

1. **The specification**, resolved per protocol §1: `.agents/specs/<project>/T#####/spec.md` (`specs.md` on older tickets; a legacy portal spec at `.agents/specs/<project>/<portal>/<feature>.md` is also valid). Its Metadata and §15 first:
   - **No spec** → stop. This skill implements an approved specification; suggest `/webkit-specify`.
   - **Status is not `Approved`** → say so, and ask the user to confirm the spec is ready before writing code.
   - **Open Questions (§15) block something you must build** → stop with **Specification clarification required** (see [below](#if-the-specification-is-incomplete)).
2. **The implementation plan**, `plan.md` in the same folder (written by `/webkit-specify` from [the implementation-plan template](../../resources/templates/implementation-plan.md)): Metadata, §1, §2, and the current phase's tasks.
   - **Stale plan**: its **Based on Spec Version** differs from the spec's **Specification Version** → stop with **Specification clarification required**: `plan.md is based on spec v<x>, the spec is v<y>; update it with /webkit-specify <ticket> --plan`. A stale plan omits the work the new version added.
   - **No plan** (tickets specified before plans existed, legacy portal specs): continue, read the spec in full, and plan from its §9 (older specs: Build Order) and §8 as in [Phase 3](#phase-3--follow-the-plan). Say so in the first message and suggest `/webkit-specify <ticket> --plan` for next time.
   - **Some tasks already ticked `[x]`**: a previous session got that far. Resume at the first unticked task, after spot-checking that the files the ticked tasks name exist.
3. **The ticket's other documents**: `investigation.md`, `verify.md`, `code-review.md` if they exist (or `summary.md`, which replaces them), at their status and open findings: context, not new requirements.
4. **The existing project.** Start from the plan's §1 Technical Context and confirm it against the rules and the reference implementation it names: framework and file extensions, folders, modules, route files, Query / Handler / Action classes, design system, state, HTTP client, database design. Where §1 and the code disagree, the code wins; record it as plan drift.

What the spec binds:

| Spec section | Binds |
| --- | --- |
| §4 Scope | What to build, and what must **not** be built (Not Included). |
| §5, §6 User Flow, Functional Requirements | The behavior, step by step. |
| §8 Technical Design | Components, classes, routes, tables, columns, and the exact request / response / error contracts. |
| §7, §11, §13 Non-functional, Edge Cases, Security | Build obligations, not background: authorization and its rejection response, validation per field, double-submit and retry guards, error shapes, performance limits. |
| §10 Acceptance Criteria | The literal values, status codes, and messages `/webkit-verify` will check. Build to the rows, not a paraphrase. |
| §15 Technical Decisions | Binding choices. |

What the plan binds (it **derives** from the spec and adds no requirement; where the two disagree, the spec wins):

| Plan section | Binds |
| --- | --- |
| §2 Reuse Map | The starting rows of your Reuse Ledger (Phase 2). |
| §3 File Change Map | The files to create or modify. A file outside it needs a Reuse Ledger row and a plan-drift note. |
| §4–§7 Phases and tasks | Task order, each task's files and exact change, and its Done When. |
| §8 Acceptance Walk | How each AC is exercised in Phase 6. |
| §9 Commands for the User | What you list for the user and never run yourself (migrations, seeders, installs, env keys). |

Older specs use other section names (Business Rules, Permissions, Non-Functional & Failure-Mode Checklist, Build Order, Definition of Done); map them to the rows above. A spec whose §9 still holds a task list (written before plans existed) and has no `plan.md`: that §9 is the plan. Once a `plan.md` exists, it supersedes that list.

---

## Phase 2 — Analyze Existing Code

Search for reusable code before implementing: services, components, models, controllers, queries, actions, helpers, hooks, utilities, validation, middleware, and tables. For each need ask: *can this be reused? extended? can it replace duplicate logic?* Create only when nothing fits.

**Code graph.** When `graphify-out/graph.json` exists, start each search with `graphify explain "<ExactName>" --all` (a class, method, composable, or component) to see where it lives and who uses it, and `graphify affected` before changing a shared class. Record the command in the Reuse Ledger's *Searched* column. It locates; the file proves: read the hit before deciding `REUSE` or `EXTEND`. A `CREATE` still needs a grep, because a node missing from a stale graph is not proof that nothing exists, and its blind spots ([code-search.md](../../rules/conditional/code-search.md)) are grep-only. No graph → the targeted searches below.

Search actual component entry points, shared libraries, design systems and assets by generic names. Confirm interfaces in source before reuse.

**Budget** per [context-budget.md §3](../../rules/context-budget.md#3-read-limits). When it runs out, use the best match found. Exhaustion means *unknown*, not *nothing exists*: never quietly create.

### Reuse Ledger (MANDATORY)

A new file is a claim that nothing reusable exists, and that claim needs evidence. **Start from the plan's §2 Reuse Map** and re-confirm each row against the current code (the plan may be days old): a `Found` file that no longer exists, or a match the plan missed, overrides the plan and is recorded as plan drift. Before creating **any** controller, Query, Handler, Action, model, migration, request, component, page, composable / hook, util, type, or api file, record:

| Artifact | Searched | Found | Decision |
| --- | --- | --- | --- |
| `<what you are about to create>` | `<the actual path / grep, including generic-name variants; the path must exist>` | `<file, or NONE>` | `REUSE` / `EXTEND` / `CREATE — <why nothing fit>` |

- `CREATE` with no recorded search is a violation. If there is no row, the file should not exist.
- A migration is the highest-stakes `CREATE`: its row names the models and tables checked.
- The `CREATE` rows become the **New Files** list of the implementation summary.

---

## Phase 3 — Follow the Plan

Execute plan.md in its recorded dependency order. Use phases 4–6 for applicable tasks.

- **One task at a time.** Make the task's change in the files it names, check its **Done when**, then tick it in `plan.md` (`- [ ]` → `- [x]`) **and** in `task.md` §2. Set **Plan Status** to `In Progress` when you tick the first task and to `Done` when the last one is ticked. Ticking and Plan Status are the **only** edits you make to the plan: they are how the next session knows where to resume.
- **Never tick a task whose Done When you could not confirm.** Leave it unticked and name it, with the reason, in the summary's Notes.
- **Do not reorder** unless a dependency the plan missed forces it; record the reorder as plan drift.
- **Plan drift** is any place the plan cannot be followed as written: a path that does not exist, a Reuse Map row the code contradicts, a missing step a spec FR / AC needs, a wrong order. Follow the **spec** (it binds; the plan only derives from it), make the smallest deviation that satisfies it, and list every drift in the summary's Notes so `/webkit-specify` corrects the plan. Do not rewrite the plan yourself.
- **A task the spec does not justify** is not built: report it as **Specification clarification required**.
- **A task that needs a file on `touched-files.md`'s Do NOT touch list** is not built either: stop with **Specification clarification required**, naming the file and the reason the list gives.

For legacy tickets without a plan, derive dependency order privately from spec §8–§9. Only webkit-specify writes a plan.

---

## Phase 4 — Component implementation

Implement only approved behavior in the owning component. Follow the verified profile and reuse ledger. Add tests alongside each task. Preserve existing validation, authorization, lifecycle, resource ownership and failure handling.

## Phase 5 — Integration

Connect consumers once dependencies are ready. Check contracts, state changes, recovery, compatibility and teardown. Use the selected platform checks for any interface changes.

## Phase 6 — Integration Validation

Before finishing, verify:

- Run new tests and affected suites with the component runner. Check changed files, boundaries and consumers using the routed profiles. Report blocked checks.
- Walk the §10 Acceptance Criteria, using the plan's §8 Acceptance Walk for how each is exercised: check each row your code owns literally (status code, message, value), especially the rejection rows. Name any row you could not exercise and why.
- Every `plan.md` task is ticked, or named in the summary's Notes with the reason it is not.
- The code graph is current: when `graphify-out/graph.json` exists, run `graphify update .` so the next skill sees this run's code (AST only, no API cost; never commit `graphify-out/`).
- `task.md` is current (protocol §5): §2 matches the plan's ticks, the §1 Implement row reads `<done>/<total> tasks`, §4 lists the plan's §9 Commands for the User still to run, and **Next step** is `/webkit-verify <ticket>` (or the first unticked task's blocker).

---

## Phase 7 — Version Detection

Skip when the project has no version configuration.

Runs once Phase 6 passes, and only then: a version bump describes finished work. Follow [versioning.md](../../rules/conditional/versioning.md) exactly (read it now, not before): mode, targets, base, computation, `auto` / `recommend`, CHANGELOG.

This skill's decision: classify each target from the **spec's intent** and the diff's reach, citing the spec IDs and files that decided it. A MAJOR the spec does not declare, or an ambiguous result, is reported as `recommend` only. The version files and the CHANGELOG are the only files this phase touches; they are not plan tasks and are never plan drift.

---

## Implementation Principles

- **Simplicity**: the simplest implementation that satisfies the spec; no unnecessary abstraction, premature optimization, over-engineering, or speculative design.
- **Consistency** ([code-quality.md](../../rules/conditional/code-quality.md)): the project's naming, architecture, folders, style, and dependency pattern; never a different architecture unless the spec explicitly requires it.
- **Performance** ([performance.md](../../rules/conditional/performance.md)): no N+1 (eager load), duplicate requests, repeated calculations, needless renders, large payloads (needed columns, paginate, chunk), or blocking operations; optimize only where the value is measurable.
- **Security** ([security-baseline.md](../../rules/core/security-baseline.md)): validation, authorization, authentication, output sanitization, secure defaults; no mass assignment from unfiltered input; no secrets or PII in responses or logs.
- **Maintainability**: readable, small, modular, testable, predictable.
- **Incremental** ([code-quality.md §3](../../rules/conditional/code-quality.md#3-editing-existing-files)): in an existing file change only what the spec needs, preserving developer comments, business logic, formatting, imports, and methods; the smallest diff; never overwrite working files.

## Restrictions

Do **not** create new requirements, modify the specification, modify the plan beyond ticking tasks and setting Plan Status, expand scope or invent missing features, rewrite the architecture, duplicate existing code, replace project patterns with personal preference, or ignore reusable implementations.

## If the Specification Is Incomplete

If implementation cannot continue because the specification is incomplete, ambiguous, or contradictory, or a task needs a file on the Do NOT touch list:

1. **Stop.**
2. Report **Specification clarification required**, naming the spec section (or the listed file) and exactly what is missing.
3. Do not invent behavior and do not guess business logic. The spec owner resolves it with `/webkit-specify`.

A problem in the **plan** alone (the spec is clear) is not a stop: follow the spec and record it as plan drift ([Phase 3](#phase-3--follow-the-plan)). Only a stale plan stops the run.

Where the spec and a rule in [.agents/rules/](../../rules/) genuinely conflict, follow the rule and report the conflict in the summary's Notes.

---

## Completion Checklist

Before implementation is complete, confirm:

- ✓ Planned components and integrations verified
- ✓ Existing code reused where appropriate
- ✓ No unnecessary duplication
- ✓ Validation implemented
- ✓ Authorization implemented
- ✓ Error handling implemented
- ✓ Empty states implemented
- ✓ Project conventions followed
- ✓ Every `plan.md` task ticked, or listed in Notes with its reason
- ✓ Version detected per target: bumped (`auto`), recommended, `NONE`, or `off`
- ✓ Specification satisfied

---

## Output — Implementation Summary

End by printing the summary in chat, filled from [implementation-summary.md](../../resources/templates/implementation-summary.md) per protocol §3. It is not saved as a file. Each New File carries its Reuse Ledger CREATE reason; Notes list every plan drift.

Do not stage or commit (protocol §6). Suggest a Conventional Commit message whose type matches the Phase 7 level ([versioning.md §7](../../rules/conditional/versioning.md#7-report)), e.g. `feat(payroll): add payroll processing` for MINOR; `feat(<scope>)!:` with a `BREAKING CHANGE:` footer for MAJOR.

---

## Follow-up Commands

- Check the implementation against the spec: `/webkit-verify <ticket>`
- Review the code quality: `/webkit-code-review <ticket>`
- Review the visual layer: `/webkit-design-review <ticket>`
