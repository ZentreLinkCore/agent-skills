"""Local, per-worktree checkpoints. Store metadata only, never file bodies."""
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from diagnostics import changes, file_hash, git_output


def identity(root, deadline):
    def git(*args):
        return os.fsdecode(git_output(root, deadline, "rev-parse", *args).rstrip(b"\r\n"))

    if git("--show-prefix"):
        raise ValueError("use --root with the Git worktree root")
    head = git("--verify", "HEAD")
    branch = git("--abbrev-ref", "HEAD")
    key = branch if branch != "HEAD" else head
    token = hashlib.sha256(os.fsencode(key)).hexdigest()
    file = Path(git("--absolute-git-dir")) / ("webkit-handoff-" + token + ".json")
    return file, branch, head


def fingerprint(path, deadline):
    if path.is_symlink():
        return "link:" + hashlib.sha256(os.fsencode(os.readlink(path))).hexdigest()
    if not path.is_file():
        return "directory" if path.exists() else "deleted"
    return file_hash(path, deadline)


def snapshot(root, deadline):
    return {name: fingerprint(root / name, deadline) for name in changes(root, deadline)}


def load_state(file):
    if not file.exists():
        return None
    data = json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("format") != 1 or not all(
        isinstance(data.get(k), dict) for k in ("baseline", "last", "note")
    ):
        raise ValueError("invalid handoff record")
    return data


def delta(before, after):
    names = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
    return {"count": len(names), "paths": names[:30]}


def inspect(root, deadline, active_only=False):
    file, branch, head = identity(root, deadline)
    state = load_state(file)
    if not state or state["note"].get("status") == "done":
        if active_only:
            return None
        return dict(branch=branch, status="no_active_checkpoint", attribution="unknown",
                    working_tree=changes(root, deadline)[:30])
    current = snapshot(root, deadline)
    committed = []
    if state["origin"] != head:
        origin = state["origin"]
        if not isinstance(origin, str) or len(origin) not in (40, 64) or not all(c in "0123456789abcdef" for c in origin):
            raise ValueError("invalid origin commit")
        raw = git_output(root, deadline, "diff", "--name-only", "-z", origin, head, "--")
        committed = [os.fsdecode(p) for p in raw.split(b"\0") if p]
    return dict(branch=branch, checkpoint=state["note"], head=head,
                committed_since_start=dict(count=len(committed), paths=committed[:30]),
                head_changed=head != state["head"],
                preexisting=sorted(state["baseline"])[:30],
                since_start=delta(state["baseline"], current),
                since_checkpoint=delta(state["last"], current))


def active(root, paths, deadline):
    """Locate scoped nested repositories or direct workspace children."""
    candidates = {root}
    if paths:
        for raw in paths:
            path = (root / raw).resolve()
            path.relative_to(root)
            while path != root:
                candidates.add(path)
                path = path.parent
    elif not (root / ".git").exists():
        candidates.update(p for p in root.iterdir() if p.is_dir() and not p.is_symlink())
    records = []
    for repo in sorted(candidates):
        if not (repo / ".git").exists():
            continue
        try:
            record = inspect(repo, deadline, active_only=True)
        except (ValueError, OSError) as exc:
            record = {"warning": str(exc)}
        if record:
            records.append(dict(repository=repo.relative_to(root).as_posix(), **record))
    return records


def checkpoint(root, args, deadline):
    if args.action == "show":
        return inspect(root, deadline)
    if args.action == "list":
        return {"handoffs": active(root, [], deadline)}
    if not (args.agent and args.task and args.next) or any(
        len(value) > 500 or not value.strip() for value in (args.agent, args.task, args.next)
    ):
        raise ValueError("supply --agent, --task and --next (1–500 characters each)")
    file, branch, head = identity(root, deadline)
    state = load_state(file)
    running = state and state["note"].get("status") != "done"
    if args.action == "start":
        if running:
            raise ValueError("active checkpoint exists. Inspect before resuming")
    elif not running or state["note"].get("task") != args.task:
        raise ValueError("no matching active task on this branch")
    current = snapshot(root, deadline)
    if args.action == "start":
        state = dict(format=1, baseline=current, origin=head)
    agents = state.get("note", {}).get("agents", [])
    if args.agent not in agents:
        agents.append(args.agent)
    note = dict(agent=args.agent, agents=agents, task=args.task, next=args.next, progress=args.progress,
                checks=args.checks, status="done" if args.action == "finish" else "active",
                updated=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                started_at_commit=state["origin"], checkpoint_commit=head)
    state.update(last=current, head=head, note=note)
    if identity(root, deadline) != (file, branch, head):
        raise ValueError("branch or commit changed while recording")
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=file.parent, delete=False) as tmp:
        json.dump(state, tmp)
    try:
        os.replace(tmp.name, file)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    return dict(branch=branch, checkpoint=note)
