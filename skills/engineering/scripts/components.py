"""Inspect local manifests without executing project code."""
import json
import os
import re
import shutil
import time
from pathlib import Path

SKIP = set("node_modules vendor storage dist build target Library Temp Logs obj bin graphify-out DerivedData Intermediate Binaries Saved Pods coverage __pycache__".split())
TOOLS = {
    "node": "node npm yarn pnpm bun", "laravel": "php composer", "php": "php composer",
    "flutter": "dart flutter", "unity": "Unity dotnet", "godot": "godot godot4",
    "unreal": "UnrealEditor UnrealBuildTool", "tauri": "cargo rustc", "python": "python3 python pytest",
    "react-native": "adb xcodebuild", "dotnet": "dotnet", "rust": "cargo", "go": "go",
}
JS = {"react": "web", "vue": "web", "@angular/core": "web", "next": "full-stack",
      "nuxt": "full-stack", "express": "backend", "fastify": "backend", "@nestjs/core": "backend",
      "react-native": "mobile", "expo": "mobile", "electron": "desktop", "@tauri-apps/api": "desktop"}


def walk(root, deadline, depth=None):
    def fail(error):
        raise error

    for folder, dirs, files in os.walk(root, onerror=fail):
        if time.monotonic() > deadline:
            raise TimeoutError("scan deadline exceeded")
        path = Path(folder)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP
                         and not (path / d).is_symlink())
        if depth is not None and len(path.relative_to(root).parts) >= depth:
            dirs.clear()
        yield path, set(f for f in files if not f.startswith(".") and not (path / f).is_symlink())


def read(path):
    if not path.is_file() or path.stat().st_size > 2_000_000:
        raise ValueError(f"expected regular file up to 2 MB: {path}")
    return path.read_text(encoding="utf-8-sig")


def mapping(value, path):
    if not isinstance(value, dict):
        raise ValueError(f"expected object in {path}")
    return value


def inspect_component(path, files, details=False):
    stacks, roles, evidence, deps, scripts = set(), set(), [], {}, []
    runtime = {}
    workspace = "pnpm-workspace.yaml" in files
    for name, stack, sections in [
        ("package.json", "node", ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")),
        ("composer.json", "php", ("require", "require-dev")),
    ]:
        if name not in files:
            continue
        manifest = path / name
        data = mapping(json.loads(read(manifest)), manifest)
        evidence.append(name)
        stacks.add(stack)
        packages = {key for section in sections for key in mapping(data.get(section, {}), manifest)}
        deps[name] = sorted(packages)
        if stack == "php":
            if isinstance(data.get("require", {}).get("php"), str):
                runtime["php"] = data["require"]["php"]
            if "laravel/framework" in packages:
                stacks.add("laravel")
                roles.add("backend")
            continue
        workspace = workspace or bool(data.get("workspaces"))
        engines = mapping(data.get("engines", {}), manifest)
        if isinstance(engines.get("node"), str):
            runtime["node"] = engines["node"]
        scripts = sorted(mapping(data.get("scripts", {}), manifest))
        for package in packages & JS.keys():
            if package == "react" and packages & {"react-native", "expo"} and "react-dom" not in packages:
                continue
            stacks.add(package)
            roles.add(JS[package])
        if "full-stack" in roles:
            roles.update(("web", "backend"))
        if not roles and not workspace and "start" in scripts:
            roles.add("backend")
        if "vite" in packages:
            stacks.add("vite")
    markers = {"project.godot": ("godot", "game"), "tauri.conf.json": ("tauri", "desktop"),
               "pyproject.toml": ("python", None), "go.mod": ("go", None), "Cargo.toml": ("rust", None)}
    for name in sorted(files):
        if name.endswith(".uproject"):
            markers[name] = ("unreal", "game")
        if name.endswith(".csproj") and not (path / "Assets").is_dir():
            markers[name] = ("dotnet", "desktop" if re.search(r"<Use(WPF|WindowsForms)>true", read(path / name), re.I) else None)
    if "pubspec.yaml" in files and re.search(r"(?m)^\s*flutter\s*:", read(path / "pubspec.yaml")):
        markers["pubspec.yaml"] = ("flutter", "mobile")
    if (path / "Assets").is_dir() and (path / "ProjectSettings").is_dir():
        stacks.add("unity")
        roles.add("game")
        evidence.append("Assets + ProjectSettings")
    for name in sorted(files & markers.keys()):
        stack, role = markers[name]
        stacks.add(stack)
        if role:
            roles.add(role)
        evidence.append(name)
    if not stacks:
        return None
    if "backend" in roles and roles & {"web", "desktop", "mobile"}:
        roles.add("full-stack")
    directories = {d.name for d in path.iterdir() if d.is_dir() and not d.is_symlink()}
    layout = [d for d in ("src", "app", "pages", "lib", "routes", "app/Http/Controllers",
                          "Assets/Scripts", "Source", "packages", "apps", "tests", "resources/views")
              if d.split("/")[0] in directories and (path / d).is_dir()]
    tools = sorted({t for stack in stacks for t in TOOLS.get(stack, "").split()})
    row = dict(stack=sorted(stacks), profiles=sorted(roles), evidence=evidence, layout=layout,
               available=[t for t in tools if shutil.which(t)], missing=[t for t in tools if not shutil.which(t)],
               scripts=scripts if details else sorted(set(scripts) & {"test", "build", "lint", "typecheck", "check"}))
    hints = []
    if "app/Http/Controllers" in layout:
        hints.append("MVC controllers")
    if workspace:
        hints.append("workspace")
    if "Assets/Scripts" in layout:
        hints.append("Unity scripts")
    if "pages" in layout and stacks & {"next", "nuxt"}:
        hints.append("file-based routing")
    row.update(runtime_constraints=runtime, architecture_hints=hints)
    if details:
        row["dependencies"] = deps
    return row


def discover(root, paths, deadline, depth, details):
    rows = {}
    visited = set()
    if paths:
        for raw in paths:
            path = (root / raw).resolve()
            path.relative_to(root)
            if not path.is_dir():
                path = path.parent
            while True:
                if time.monotonic() > deadline:
                    raise TimeoutError("component lookup timed out")
                if path in visited:
                    break
                visited.add(path)
                if path.is_dir():
                    row = inspect_component(path, {f.name for f in path.iterdir()
                                                   if not f.is_symlink() and f.is_file()}, details)
                    if row:
                        rows[path] = row
                        break
                if path == root:
                    break
                path = path.parent
    else:
        for path, files in walk(root, deadline, depth):
            row = inspect_component(path, files, details)
            if row:
                rows[path] = row
    return [dict(path=p.relative_to(root).as_posix(), **rows[p]) for p in sorted(rows)]
