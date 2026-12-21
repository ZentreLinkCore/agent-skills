---
name: engineering
description: Resume interrupted work across Codex, Claude, Antigravity or other agents. Apply shared engineering checks for a routed WebKit task or an independent technical change. Use only the relevant domain references.
user-invocable: false
---

For a continuation or code edits follow [the local handoff protocol](../../rules/conditional/handoff.md). Check active records before inferring a workflow.

Stay within the active workflow's authority. Confirm affected components, contracts, constraints and acceptance criteria. Read only routed references in this directory and applicable sections of the selected profiles. Add a domain if source evidence changes scope.

Trace callers to a verified sibling before creating anything. Reuse existing behavior and assets. Keep changes local and reversible. Apply SOLID at real boundaries, DRY for shared invariants and KISS/YAGNI when a new abstraction has no second use. Preserve unrelated behavior. Get explicit approval for destructive or irreversible steps.

Check trust boundaries, data invariants and compatibility. Run targeted checks before broader regressions when the stage permits. Report paths, commands, outcomes and remaining risks. Separate static evidence, runtime observations and visual checks. Never infer one from another.

## Executable tools

All workflows share this skill's [scripts](scripts/). From the workspace root use Python 3.9+ with the standard library. On Windows replace python3 with py -3. Use --help on a subcommand. The legacy .agents/scripts/kit.py launcher remains available.

```sh
python3 -B .agents/skills/engineering/scripts/kit.py [--root DIR] [--timeout SECONDS] route STAGE "short task" --path FILE_OR_DIR
```

Run route once per scope. Pass narrowly scoped paths, repeat across components and supply --log FILE for a known report. Use structured arguments and trusted paths. The JSON contains components, read paths, suggested tools, active handoffs and **executed** results. Only executed results and component discovery are evidence. Reuse them before running extra tools. Respect provider permissions. If blocked, report the skipped check and reason.

| Subcommand | Behavior and limits |
| --- | --- |
| route STAGE TASK | Select by stage, task and paths. Repeat --domain NAME to supplement detection. Automatically inspect scoped assets, hash requested duplicates, parse --log or a single .log path, expand package details for dependencies and filter Git changes for code review at a Git root. Summaries skip extra diagnostics. No automatic project code execution. |
| detect | Manifest evidence and PATH availability. Optional repeated --path selects nearest components. --depth N limits unscoped discovery (default 4). --details includes npm and Composer package names and script keys. Installed versions and architecture require confirmation. |
| inventory | Repeated --path restricts file types, counts and largest assets in bytes. Without paths scans the selected root except hidden, linked and cache directories. --duplicates hashes same-size nonempty files with SHA-256. Identical content can have different GUIDs or consumers. |
| log FILE | In-root text log mentions or individual test outcomes from UTF-8 JUnit/NUnit XML up to 2 MB without DTDs. Counts can include retries. No raw log output. |
| impact | Git root with HEAD required. Reports count, path sample and components for tracked changes and non-ignored new files. Confirm callers in source. |
| handoff [list or show] | Read local Git checkpoints. Follow [handoff](../../rules/conditional/handoff.md) for start, save and finish, which write local metadata. |
| test [--run] -- PROGRAM ARGS | Preview by default. For implementation and validation, select and run the smallest trusted local suite within the stage's permissions. --run executes argv in --root and returns exit and passed. Child output is suppressed. Request a native XML report when needed. Timeout stops the POSIX process group or Windows direct child. |

The default budget is 30 seconds. Scans check cooperatively, so blocking filesystem calls may exceed it. Exit 0 means the operation completed, 1 indicates a failing test process, 2 an input or tool error, 124 a timeout. Missing optional tools appear in component results. Never use log counts, compilation or static inspection as proof of runtime or visual success.

## Native checks

- For an explicitly requested, project-owned native build regression only, see [optional Zword build inspection](references/zword-build-inspection.md). The router does not run it or install it automatically.

- Vite under resources/ only. Run `node .agents/skills/engineering/scripts/check-changed.mjs [--base REV | FILE...]` from a trusted project with Node, vite, es-module-lexer and Git for diff mode. It loads project configuration and prints compile/import findings. Exit 0, 1, 2 or 124 (120 s). Check types and browser behavior separately.
- For Unity GUIDs and direct dependencies use [WebKitAssetProbe.cs](scripts/WebKitAssetProbe.cs) only in a trusted prepared checkout. Unity may run project code, import assets and write caches or metadata. Use a disposable copy with existing .meta files preserved. Place the probe at Assets/Editor/WebKitAssetProbe.cs in that copy without overwriting anything. Use a matching licensed Editor and a closed project. Never change the source project to enable inspection.
- From the workspace run `python3 -B .agents/skills/engineering/scripts/kit.py --root PROJECT_COPY --timeout 150 route verify "asset dependencies" --path Assets/FILE --unity-editor ABSOLUTE_EDITOR_EXECUTABLE`. This explicit option launches batch mode. Read executed.unity for the round-tripped GUID, direct count and up to 50 paths. Dynamic loads and runtime usage require separate tests. No probe installation or Editor launch by default.

Never delete or consolidate assets based on these reports. Preserve GUIDs, metadata, serialization and dependencies. Obtain explicit approval before asset deletion, destructive operations or irreversible changes.
