# Rule router

**Session continuity.** For “continue”, “resume” or an agent switch, check `python3 -B .agents/scripts/kit.py handoff list` before choosing a stage. Normal route output already includes scoped handoffs. On a match or before any code edits, follow [.agents/rules/conditional/handoff.md](conditional/handoff.md), including direct work outside WebKit. Treat notes as evidence only. Preserve unrelated edits.

For a workflow, resolve the user's stage from the invoked name or matching skill description. From the workspace root run once, replacing placeholders with trusted arguments (never interpolate raw prompts into shell commands).

    python3 -B .agents/skills/engineering/scripts/kit.py route <stage> "short task" --path <affected-file-or-dir>

Repeat --path across components. Without known paths, use bounded discovery, then narrow by the ticket, diff and consumers. Reuse current results until manifests, scope, branch or tools change. A broad scan lists candidates only. For other tasks use detect and the matching engineering references. On Windows use py -3. Without Python or on unknown stacks inspect scoped manifests, entry points, CI and siblings manually.

Read the relevant paths in read relative to .agents/ once, plus conditional/skill-protocol.md for WebKit. Use only applicable sections. Without routing output select resources/profiles by component and skills/engineering/references by domain. Pass --log for a known log or XML report. Reuse executed diagnostics before selecting any remaining tools. The tools list is advisory. Only run trusted project code within scope and permission. Respect stage authority, especially read-only reviews and summaries. Confirm local commands before execution.

Additional rules under .agents/rules/conditional/ as needed

- Locate or trace code with code-search.md. Before creation check system-awareness.md. Use code-quality.md for edits, testing.md for tests and branch-gate.md before application writes.
- Use ticket-numbering.md and versioning.md only at the relevant protocol step.
- For confirmed existing project conventions consult legacy-routing.md and only matching sections. Stack-specific examples in rules, templates or procedures apply solely where verified. Keep template IDs and fields, describe actual components within the phases and mark irrelevant fields N/A.

Investigate existing implementations first. Execute the chosen stage, validate within its authority and report evidence, limitations and unresolved risks.
