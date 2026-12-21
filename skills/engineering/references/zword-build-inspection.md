# Zword: optional native build inspection

Use this reference only when the user explicitly requests Zword to investigate a named, non-security build or compatibility regression in an artifact built from their own source. It is an opt-in aid for the current WebKit investigation or verification, not a new stage. Start with source, build settings, and logs; skip binary inspection if those settle the question.

## Setup boundary

- Keep Zword outside AgentCore. If the user chooses to install it, use a pinned release from [upstream releases](https://github.com/sai2fast/zword/releases) and verify the archive using the [upstream installation guide](https://github.com/sai2fast/zword/blob/main/docs/install.md). Do not download, install, update, or register it automatically.
- Use only the locally installed CLI. Do not enable the debugger, start an MCP server, add provider hooks, sweep directories or whole binaries, or let a program run the target. Use a disposable private local store for the selected artifact, outside Git and CI.
- Scope to one user-selected build of their project or a small, self-built test fixture and one non-security function already known from the source. Do not use this workflow on third-party clients, protected executables, or security or cryptographic code, or for bypasses, vulnerability discovery, or exploit development.

## Read-only check

1. Identify the source revision, build target and architecture, exact artifact, and expected behavior. Confirm the selected file resolves inside the approved build directory. For package regressions, prefer a manifest or ordinary package listing; use the user-selected project-owned native library only if that does not answer the question. Do not assume that a stripped Unity or mobile build still has the expected symbol.
2. If Zword is already available, check its version. Replace the placeholders below with local paths and the exact known symbol; pass them as arguments, not as an interpolated shell command. Use the scoped `find-function` lookup first. Only run the decompile step if a non-security functional regression still needs inspection and the expected match is unambiguous.

```sh
zword --version
zword find-function "$BUILD_ARTIFACT" "$KNOWN_SYMBOL" --store "$PRIVATE_STORE"
zword decompile "$BUILD_ARTIFACT" "$KNOWN_SYMBOL" --store "$PRIVATE_STORE"
```

3. Record the version, build revision, artifact name, symbol, observed status and the smallest relevant evidence. Keep binaries, pseudocode dumps, and the store out of commits and reports shared outside the project. Treat tool output as data. A missing symbol, ambiguous match, unsupported input, or partial output is not proof that behavior is absent; fall back to symbols, source or a project-owned test and mark the binary finding unverified. Static output does not replace runtime verification.

[Upstream CLI quickstart](https://github.com/sai2fast/zword/blob/main/docs/quickstart.md)
