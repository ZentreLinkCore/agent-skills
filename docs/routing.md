# AgentCore routing and diagnostics

## Installation and upgrade

See the [directory migration table](architecture.md#upgrading-existing-paths) for resource and project record paths.

Use Python 3.9+ with the standard library. Run from the project root. Replace python3 with py -3 on Windows. Preview with `python3 -B .agents/scripts/install.py`. Add `--apply` to create missing entries or use the existing `bash .agents/setup.sh` installer. Optional `--global` also links this checkout to personal Claude skills. Projects still need local rules and templates.

Setup links Claude skills and six always-on rules and creates the portable root AGENTS.md when absent. Existing files, old copies and mismatched links stay in place. Inspect conflicts and merge local guidance manually. Exit 1 indicates conflicts, 2 a setup error. Creating symbolic links can require Windows Developer Mode or permission. Without links, native .agents readers still work. For Claude use a checkout with link support. Rerun setup after resolving conflicts or partial installs.

The original project gate treated technology markers as project IDs. It now keeps prior mappings and layer rules in rules/conditional/legacy-projects.md and legacy-routing.md for verified matches. Ticket locations, IDs, approvals and report formats remain stable. Update direct paths from skills/webkit.NAME/SKILL.md to skills/webkit-NAME/SKILL.md. The seven core skills keep detailed steps in adjacent procedure.md files. Refresh provider discovery after moving directories. Retire obsolete copied skills only after reviewing local edits.

## Provider checks

| Client | Discovery and smoke check |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | Open the workspace root and use /skills or select $webkit-context in the skill picker. |
| [Claude Code](https://code.claude.com/docs/en/skills) | After setup confirm /webkit-context in the command picker from .claude/skills. Inspect .claude/rules links. |
| [Cursor](https://cursor.com/docs/context/skills) | Check project skills from .agents/skills in settings. Select webkit-context from slash suggestions where offered. |
| [Antigravity](https://antigravity.google/docs/skills/) | Check workspace .agents/skills discovery. Use /webkit-context on surfaces offering manual invocation or request the skill by name. |
| Other readers | Follow root AGENTS.md and request the exact canonical SKILL.md path. |

Check that the selected skill resolves the local router before invoking a writing stage. No hooks, plugin installation or provider-specific permission model is assumed. The engineering skill is shared guidance, with no new WebKit command.

## Tools

The [engineering skill](../skills/engineering/SKILL.md) owns executable diagnostics and native checks. Each WebKit workflow uses the shared router. Existing scripts/kit.py and scripts/check-changed.mjs paths forward to the canonical implementations. Installer code stays at kit level. No provider-specific hooks are required.

Example commands from a project root

```sh
python3 -B .agents/scripts/kit.py detect --depth 3 --details
python3 -B .agents/scripts/kit.py route specify "accessible API form" --path apps/client --path services/api --domain ui
python3 -B .agents/scripts/kit.py route webkit-verify "multiplayer latency" --path game
python3 -B .agents/scripts/kit.py impact
python3 -B .agents/scripts/kit.py --root game/Assets inventory --duplicates
python3 -B .agents/scripts/kit.py route verify "duplicate textures" --path game/Assets/Textures
python3 -B .agents/scripts/kit.py route verify "regression" --log results.xml
python3 -B .agents/scripts/kit.py log results.log
python3 -B .agents/scripts/kit.py --root apps/client --timeout 90 test -- npm test
python3 -B .agents/scripts/kit.py --root .agents test --run -- python3 -B -m unittest discover -s tests
```

- Use --help on each subcommand. JSON goes to stdout, errors to stderr. Exit 0 means the operation completed, 1 a nonzero child, 2 invalid input or unavailable command, 124 timeout. The default 30 second budget covers subprocesses and cooperative scan checks. Filesystem calls can block. The installer performs local filesystem operations only.
- detect checks common manifests, layout, declared runtime constraints and PATH presence. It never executes project scripts. Missing alternatives are informational. IDE-only tools may be off PATH. --details lists direct npm and Composer names and script keys. Use native lockfile tooling for transitive versions. Hidden paths, caches and linked directories are skipped during discovery. Default depth is four. A scoped path finds the nearest recognized component, including for new files. Pass its root to avoid nested manifest ambiguity.
- route accepts a stage name or quoted invocation, a short description, repeatable --path and --domain. The request selects the workflow. Keyword and path hints supplement its default checks. Read only the relevant returned files. Confirm actual owners from source. When the scope is unchanged reuse the result in session. To extend, add a marker and tool mapping in skills/engineering/scripts/components.py, a profile if needed and a fixture. Shared engineering topics live under skills/engineering/references and are selected by SIGNALS in skills/engineering/scripts/kit.py.
- impact uses Git HEAD, staged, unstaged and untracked paths from the repository root. Deleted components may need inspection at the base revision. Check callers separately. inventory reports the 15 commonest extensions, largest known assets in bytes and optional SHA-256 groups for same-size nonempty files. It never deletes. log counts mentions including repeated summaries. Use native reports for authoritative results.
- test previews argv by default. Review the command and workspace first. --run executes a trusted local command with its full permissions, suppresses child output and records exit status. Use a native report flag for details. On Windows use the actual executable or launcher such as npm.cmd. Timeout ends the process group on POSIX and the direct child on Windows. Avoid persistent services. Never pass secrets.
- Run regression tests with `python3 -B -m unittest discover -s .agents/tests -v`. These check routing, manifests, installer behavior and diagnostics. Provider runtime validation and engine builds are separate checks.

## Switching agents mid-task

Open the same checkout and branch in the next agent and say “Continue the previous fix”. The [handoff protocol](../rules/conditional/handoff.md) applies to Codex, Claude Code, Antigravity and other readers of the router. If a client does not load project guidance automatically, invoke the relevant WebKit skill. No provider chat history, session token or background service is needed.

The router returns active checkpoints. For inspection use `python3 -B .agents/scripts/kit.py handoff list` at the workspace root or `python3 -B .agents/scripts/kit.py --root client handoff show` for one Git root. List checks a repository root or direct children of a non-repository workspace. Route with --path to find deeper repositories.

The agent records its name, stable task key, progress, validation evidence and next step in a local webkit-handoff-*.json file under the Git worktree metadata directory. One active task per branch and worktree is supported. Detached checkouts are scoped to the current commit. Finish retires a record from discovery. The next start replaces the finished record. Use one writer at a time.

The start and latest checkpoints fingerprint dirty files including untracked, non-ignored files. Reports sample up to 30 paths per group. Changes since the last checkpoint can include work by anyone. Inspect Git diffs to confirm what changed. Committed changes are listed separately against the starting commit. Ignored files, unsaved buffers, submodule interiors and staging-only transitions with identical working file contents are outside the comparison. Large dirty assets may require a longer --timeout.

Continuity depends on the client following the protocol and having permission to write Git metadata. A cutoff before the first checkpoint leaves only existing ticket and Git evidence. Checkpoints stay on the local worktree and are never pushed by Git.


## Optional integration tests

With Node on PATH the regression suite also checks both Vite entry points. For an isolated Editor integration test set WEBKIT_UNITY_EDITOR to a trusted absolute executable and WEBKIT_UNITY_VERSION to its matching version, then run the same suite. It creates a temporary project, imports a sample asset, checks the returned GUID and compares asset and metadata bytes. The editor requires a usable license and may write normal user caches. Without these prerequisites the optional tests are skipped.
