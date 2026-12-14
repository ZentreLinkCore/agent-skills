# Full Stack

Map owners, workspace manifests, lockfiles and producer/consumer edges. Distinguish independent apps from shared packages. Select the existing workspace runner and inspect its dependency graph, for example npm ls --workspaces or pnpm list -r --depth -1. Keep separate toolchains and working directories.

Follow contract dependency order. Check schema compatibility across old and new clients, run scoped suites such as npm test --workspace <name> when configured, then contract tests and one integrated flow. Record skipped components, version skew and rollout order.
