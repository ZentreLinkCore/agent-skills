# AgentCore — Framework index

What lives where in `.agents/`, and when to load it. This file states no rules; each rule has one home, linked below. In a project, the entry point is the root `AGENTS.md` (installed from [adapters/portable/AGENTS.md](adapters/portable/AGENTS.md)); humans start at [README.md](./README.md).

## 1. What to load, when

| When | Load | Notes |
| :--- | :--- | :--- |
| **Every session** | [rules/core/](./rules/core/) ([project-gate](./rules/core/project-gate.md), [authority-boundary](./rules/core/authority-boundary.md), [git-workflow](./rules/core/git-workflow.md), [security-baseline](./rules/core/security-baseline.md)), [context-budget.md](./rules/context-budget.md), [rule-router.md](./rules/rule-router.md) | The always-on set. Claude Code loads it from `.claude/rules/` (installed by [setup.sh](./setup.sh)); other agents read it first. |
| **A task touches a layer** | the rows [rule-router.md](./rules/rule-router.md) picks from [rules/conditional/](./rules/conditional/) | Never preload the folder. Inside a file, read only your project's sections. |
| **A `/webkit-*` command runs** | its `skills/<skill>/SKILL.md`, plus [skill-protocol.md](./rules/conditional/skill-protocol.md) | Other agents: read the `SKILL.md` and follow it; the content is tool-neutral. |
| **A skill writes a document** | that document's template in [resources/templates/](resources/templates/) | Opened at write time, not at the start. |
| **Resuming a ticket** | `specs/<project>/T#####/summary.md` (if any) → `task.md` → `context.md` → only the spec / plan sections needed | [context-budget.md §1](./rules/context-budget.md#1-read-in-this-order-and-stop-when-you-can-act) |
| **Finding code** | Graphify (`graphify-out/` at the project root), then targeted search | [code-search.md](./rules/conditional/code-search.md) |

`rules/` holds only `core/`, `conditional/`, the router, and the context budget. Every rule has exactly one file.

## 2. Skills

| Skill | Stage | Reads first | Writes |
| :--- | :--- | :--- | :--- |
| [webkit-context](./skills/webkit-context/SKILL.md) | Map the affected, reusable, and do-not-touch files before the spec | the request, the graph | `context.md`, `dependency-map.md`, `touched-files.md` |
| [webkit-specify](./skills/webkit-specify/SKILL.md) | Spec and plan before any code | `context.md` | `spec.md`, `plan.md`, `task.md` |
| [webkit-implement](./skills/webkit-implement/SKILL.md) | Execute the approved plan in dependency order | `task.md`, `plan.md` | code + tests, version bump |
| [webkit-verify](./skills/webkit-verify/SKILL.md) | Adversarial spec conformance | `spec.md` (all of it) | `verify.md` |
| [webkit-code-review](./skills/webkit-code-review/SKILL.md) | Code quality of the diff | the diff | `code-review.md` |
| [webkit-design-review](./skills/webkit-design-review/SKILL.md) | Visual-layer fit | the diff, `ui-design.md` | `design-review.md` |
| [webkit-test-cases](./skills/webkit-test-cases/SKILL.md) | The manual test script, and what a run by hand produced | `spec.md` (the sections that produce cases) | `test-cases.md` |
| [webkit-fix](./skills/webkit-fix/SKILL.md) | Apply one report's approved fixes and close the loop | that report | code + tests, the report's fix pass |
| [webkit-investigate](./skills/webkit-investigate/SKILL.md) | Prove a bug's root cause | the symptom, the graph | `investigation.md` |
| [webkit-refactor](./skills/webkit-refactor/SKILL.md) | Behavior-preserving restructuring | the target | code + tests, `refactor.md` |
| [webkit-document](./skills/webkit-document/SKILL.md) | Feature guide from the shipped code | the code | `workspace/guides/<feature>.md` |
| [webkit-migrate](./skills/webkit-migrate/SKILL.md) | Move a feature into another project | the source chain | target code, `workspace/migrations/` |
| [webkit-summarize](./skills/webkit-summarize/SKILL.md) | Compress a ticket's history | `task.md`, report summaries | `summary.md` |

Who owns what, and the handoffs: [skill-protocol.md §9](./rules/conditional/skill-protocol.md#9-who-owns-what); the rule itself: [authority-boundary.md](./rules/core/authority-boundary.md).

## 3. The flow

```text
feature:  context ─▶ specify ─▶ implement ─▶ verify · code-review · design-review · test-cases ─▶ fix ─▶ (Done) ─▶ summarize ─▶ document
bug:      investigate ─▶ fix
cleanup:  refactor (standalone, or on a ticket's code-review findings)
```

`/webkit-context`, `/webkit-specify`, `/webkit-investigate`, and a standalone `/webkit-refactor` open tickets; every other skill continues one. Implementing skills (`implement`, `fix`, `refactor`, `migrate`) run the branch gate first. After a fix, the review is not re-run just to record it: `/webkit-fix` closes the findings in the report.

## 4. Where things live

| Path | Holds |
| :--- | :--- |
| [specs/](./specs/)`<project>/T#####/` | One ticket folder per piece of work; fixed filenames per [ticket-numbering.md §5](./rules/conditional/ticket-numbering.md#5-the-file-contract). Older specs sit in portal folders beside them and stay valid. |
| [resources/templates/](resources/templates/) | The format of every document a skill writes |
| [config/](./config/)`<project>.yml` | Per-project settings (versioning) |
| [workspace/blueprints/](workspace/blueprints/)`<project>/` | Product blueprints: the source of truth for behavior where one exists. Read one specification, never the folder. |
| [resources/profiles/](resources/profiles/) | Stack-specific guidance selected by the router |
| [workspace/guides/](workspace/guides/) | Feature guides written by webkit-document |
| [workspace/definitions/](workspace/definitions/) | Product reference material |
| [workspace/migrations/](workspace/migrations/) | Migration contracts |
| [docs/](docs/) | Framework [layout](docs/architecture.md) and [usage](docs/routing.md) |
| [workspace/reports/](workspace/reports/) | The pre-ticket archive, and reports for work with no ticket |
| [Engineering tools](./skills/engineering/SKILL.md) | Shared skill executables in skills/engineering/scripts/. Kit-level scripts/ retains installer and compatibility launchers. |
| [adapters/portable/](adapters/portable/) | The root `AGENTS.md` that `setup.sh` installs; no rules |
