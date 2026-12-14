"""Bounded local diagnostics. Never print log bodies or test stdout."""
import hashlib
import os
import re
import signal
import subprocess
import time
from collections import Counter, defaultdict
from pathlib import Path

from components import walk, read
from xml.etree import ElementTree


def scoped(root, raw):
    path = Path(os.path.abspath(root / raw))
    path.relative_to(root)
    if path.resolve() != path:
        raise ValueError("linked inputs are not supported")
    if not path.exists():
        raise ValueError(f"missing input: {raw}")
    return path


def selected_files(root, deadline, paths):
    selected = sorted({scoped(root, p) for p in paths} or {root})
    directories = set()
    for target in selected:
        if any(parent in directories for parent in target.parents):
            continue
        if target.is_file():
            yield target
        elif target.is_dir():
            directories.add(target)
            for folder, files in walk(target, deadline):
                for name in sorted(files):
                    path = folder / name
                    if path.is_file():
                        yield path


def file_hash(path, deadline):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(262144), b""):
            if time.monotonic() > deadline:
                raise TimeoutError("hash deadline exceeded")
            digest.update(block)
    return digest.hexdigest()


def inventory(root, deadline, duplicates, paths=()):
    counts, assets = Counter(), []
    sizes = defaultdict(list)
    for path in selected_files(root, deadline, paths):
        if time.monotonic() > deadline:
            raise TimeoutError("inventory deadline exceeded")
        size = path.stat().st_size
        ext = path.suffix.lower()
        counts[ext or "(none)"] += 1
        if ext in ".png .jpg .jpeg .webp .svg .wav .ogg .mp3 .mp4 .fbx .glb .gltf .uasset .prefab .tres .ttf .mat .unity .anim .asset .controller".split():
            assets.append((size, path.relative_to(root).as_posix()))
        if duplicates and size:
            sizes[size].append(path)
    result = dict(files=sum(counts.values()), extensions=counts.most_common(15),
                  asset_count=len(assets), largest_assets=sorted(assets, reverse=True)[:10])
    if duplicates:
        groups = defaultdict(list)
        for paths in sizes.values():
            if len(paths) < 2:
                continue
            for path in paths:
                groups[file_hash(path, deadline)].append(path.relative_to(root).as_posix())
        matches = [v for v in groups.values() if len(v) > 1]
        result.update(duplicate_groups=len(matches), examples=[v[:5] for v in matches[:10]])
    return result


def analyze(path, deadline):
    if not path.is_file():
        raise ValueError("expected log file")
    if path.suffix.lower() == ".xml":
        xml = read(path)
        if "<!DOCTYPE" in xml or "<!ENTITY" in xml or "\0" in xml:
            raise ValueError("expected UTF-8 test XML without DTD or entities")
        try:
            tree = ElementTree.fromstring(xml)
        except ElementTree.ParseError as error:
            raise ValueError(f"invalid test XML: {error}") from error
        counts = Counter()
        for case in tree.iter():
            if time.monotonic() > deadline:
                raise TimeoutError("report deadline exceeded")
            if case.tag == "test-case":
                status = case.get("result", "unknown").lower()
                counts[status if status in {"passed", "failed", "skipped", "inconclusive"} else "unknown"] += 1
            elif case.tag == "testcase":
                counts[next((tag for tag in ("error", "failure", "skipped")
                             if case.find(tag) is not None), "passed")] += 1
        if not counts:
            raise ValueError("no JUnit or NUnit test cases found")
        return dict(cases=sum(counts.values()), outcomes=counts)
    events, tests = Counter(), Counter()
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.readline(65536), b""):
            if time.monotonic() > deadline:
                raise TimeoutError("log deadline exceeded")
            line = raw.decode(errors="replace").lower()
            events.update(re.findall(r"\b(error|exception|fatal|warning|panic|traceback)\b", line))
            for count, status in re.findall(r"\b(\d{1,9}) (passed|failed|skipped|errors?)\b", line):
                tests[status] += int(count)
    return dict(event_mentions=events, test_mentions=tests)


def git_output(root, deadline, *args):
    result = subprocess.run(["git", *args], cwd=root, capture_output=True,
                            timeout=max(0.01, deadline - time.monotonic()))
    if result.returncode:
        raise ValueError("Git failed. Check repository and HEAD.")
    return result.stdout


def changes(root, deadline):
    def git(*args):
        raw = git_output(root, deadline, *args)
        return [os.fsdecode(p) for p in raw.split(b"\0") if p]

    if git("rev-parse", "--show-prefix")[0].strip():
        raise ValueError("run from the Git root")
    paths = git("diff", "--no-renames", "--name-only", "-z", "HEAD", "--")
    return sorted(set(paths + git("ls-files", "-z", "--others", "--exclude-standard")))


def run_test(root, argv, timeout):
    if not argv:
        raise ValueError("supply -- followed by a trusted test command")
    process = subprocess.Popen(argv, cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, start_new_session=os.name == "posix")
    try:
        code = process.wait(timeout=timeout)
    except (subprocess.TimeoutExpired, KeyboardInterrupt):
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
        process.wait()
        raise
    return {"exit": code, "passed": code == 0}
