"""Opt-in Unity Editor inspection in a prepared, trusted project."""
import json
import tempfile
import time
from pathlib import Path

from diagnostics import run_test, scoped


def inspect_asset(root, editor, paths, deadline):
    if len(paths) != 1:
        raise ValueError("Unity requires one --path Assets/file and --root at the project")
    asset = scoped(root, paths[0])
    relative = asset.relative_to(root).as_posix()
    if not relative.startswith("Assets/") or not asset.is_file():
        raise ValueError("expected one asset under Assets/")
    probe = Path(__file__).with_name("WebKitAssetProbe.cs")
    installed = root / "Assets/Editor" / probe.name
    if not installed.is_file() or installed.read_bytes() != probe.read_bytes():
        raise ValueError("missing or different Assets/Editor/WebKitAssetProbe.cs in the prepared project")
    if not editor.is_absolute() or not editor.is_file():
        raise ValueError("supply the absolute matching Unity executable path")
    with tempfile.TemporaryDirectory() as temp:
        log = Path(temp) / "editor.log"
        argv = [str(editor), "-batchmode", "-nographics", "-quit", "-projectPath", str(root),
                "-executeMethod", "WebKitTools.WebKitAssetProbe.Inspect", "-webkitAsset", relative,
                "-logFile", str(log)]
        status = run_test(root, argv, max(0.01, deadline - time.monotonic()))
        if not status["passed"] or not log.is_file():
            raise ValueError(f"Unity inspection unavailable (exit {status['exit']})")
        with log.open(encoding="utf-8", errors="replace") as stream:
            for line in stream:
                if time.monotonic() > deadline:
                    raise TimeoutError("Unity report timed out")
                if line.startswith("WEBKIT_ASSET="):
                    data = json.loads(line.partition("=")[2])
                    if isinstance(data, dict) and data.get("asset") == relative and data.get("guid"):
                        return data
    raise ValueError("missing Unity probe evidence")
