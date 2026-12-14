# Game

Trace gameplay state, input, fixed simulation and render timing separately. Check animation transitions and event timing, VFX budgets, SFX mixing, pooling and cancellation on scene unload. Preserve import metadata, asset references and streaming budgets. For multiplayer verify authority, tick ordering, prediction, reconciliation and reconnect under latency.

- Unity — respect scene, prefab and assembly boundaries. Preserve .meta GUIDs. Use the matching editor Test Runner or Unity -batchmode -projectPath <dir> -runTests -testPlatform EditMode -testResults <xml>. Run PlayMode separately. Capture CPU, GPU and GC in Profiler.
- Unreal — trace Actors, Components, Blueprint overrides and replication ownership. Use the matching UnrealEditor <project.uproject> -ExecCmds="Automation RunTests <suite>" with the project's automation exit configuration. Review test reports and Unreal Insights.
- Godot — verify node ownership, signals and resources. Use godot --headless --path <dir> --quit for a startup smoke check and the installed runner for assertions. Inspect the debugger profiler.

Play through load, input, transitions and teardown on the target build. Record frame times, memory and observed audiovisual behavior separately from headless tests.
