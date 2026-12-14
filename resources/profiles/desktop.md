# Desktop

Identify host, renderer and OS privilege boundaries. Validate IPC payloads, paths and permissions. Check keyboard navigation, scaling, multi-window state and shutdown on each target OS.

- Electron — preserve context isolation and a minimal preload bridge. Use declared test scripts and DevTools, then exercise packaged startup.
- Tauri — verify capabilities, command bindings and Rust errors. Run cargo test --manifest-path <manifest> plus frontend checks.
- For .NET desktops use dotnet test <test-project> and the matching OS runner. Verify packaging and update compatibility without publishing.
