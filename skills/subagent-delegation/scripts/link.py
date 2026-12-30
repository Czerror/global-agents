"""Local cross-client delegation. Commands return one JSON object; prompts go over stdin."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

sys.dont_write_bytecode = True

import local_state as store
import worker
from transport import Problem, QUIET, WINDOWS


def encode(data):
    return json.dumps(data, ensure_ascii=False).encode("utf-8") + b"\n"


def emit(data):
    sys.stdout.buffer.write(encode(data))
    sys.stdout.buffer.flush()


def brief():
    text = sys.stdin.buffer.read().decode("utf-8-sig").strip()
    if not text or "\0" in text:
        raise Problem("Supply the task on UTF-8 stdin")
    return text


def start(folder, text):
    proc = subprocess.Popen(
        [sys.executable, "-B", str(Path(__file__).resolve()), "_worker", str(folder)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        start_new_session=not WINDOWS,
        creationflags=QUIET | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    )
    with proc.stdin:
        proc.stdin.write(encode({"text": text}))
    with proc.stdout:
        line = proc.stdout.readline()
    if not line:
        raise Problem("Owner exited before acknowledging; inspect task status")
    return json.loads(line)


def spawn(args, workspace, directory):
    if args.edit and (not args.cwd or args.role == "review"):
        raise Problem("Editing requires --cwd and a non-review role")
    if args.to != "codex" and (args.ephemeral or args.ignore_user_config):
        raise Problem("--ephemeral and --ignore-user-config require Codex")
    if args.ignore_user_config and any(
        value is not None and (not value or value.startswith("-")) for value in (args.model, args.effort)
    ):
        raise Problem("Pass a model ID or effort name, not a CLI flag")
    if args.headless and args.to != "dsh":
        raise Problem("--headless requires DSH")
    if args.session is not None:
        if args.ephemeral or not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_-]{0,127}", args.session):
            raise Problem("Pass an exact persistent session ID")
        if not args.cwd and not args.temp_dir:
            raise Problem("Select the existing session's working directory")
    headless = args.headless or bool(args.to == "dsh" and args.session)
    if headless and (args.model or args.effort):
        raise Problem("DSH headless uses the configured model and effort")
    if args.idle < 1:
        raise Problem("--idle must be positive")
    cwd = store.workdir(workspace, args.temp_dir, args.cwd)
    text = brief()
    store.private(directory)
    folder = directory / uuid.uuid4().hex[:12]
    folder.mkdir(mode=0o700)
    if cwd is None:
        cwd = folder / "work"
        store.private(cwd)
    cfg = dict(to=args.to, cwd=str(cwd), role=args.role, edit=args.edit, headless=headless,
               model=args.model, effort=args.effort, ephemeral=args.ephemeral, idle=args.idle,
               ignore_user_config=args.ignore_user_config)
    store.save(folder / "config.json", cfg)
    store.save(folder / "state.json", dict(
        task_id=folder.name, to=args.to, role=args.role, status="starting", online=False,
        session_id=args.session, turn=0, turn_id=None, updated=time.time(),
    ))
    try:
        result = start(folder, text)
    except Exception as exc:
        result = {"error": worker.describe(exc), "rejected": True}
    if result.get("rejected"):
        result["task_id"] = folder.name
        st = store.load(folder / "state.json")
        if not st["online"] and st["status"] == "starting":
            st.update(status="failed", error=result["error"])
            store.save(folder / "state.json", st)
    return result


def run(args):
    if os.environ.get("AGENT_LINK_CHILD"):
        raise Problem("Recursive cross-client delegation is disabled")
    if args.action == "_worker":
        folder = Path(args.folder)
        if folder.parent.parent != store.base_dir() or store.task(folder.parent, folder.name) != folder:
            raise Problem("Invalid worker directory")
        worker.serve(folder, json.load(sys.stdin.buffer)["text"], emit)
        return None
    workspace = Path(args.workspace).resolve(strict=True)
    directory = store.project(workspace)
    if args.action == "spawn":
        return spawn(args, workspace, directory)
    if args.action == "list":
        files = sorted(directory.glob("*/state.json"), key=lambda f: f.stat().st_mtime, reverse=True)
        return {"tasks": [worker.summary(store.state(f.parent)) for f in files[:args.limit]]}
    folder = store.task(directory, args.task_id)
    st = store.state(folder)
    if args.action == "status":
        return worker.summary(st)
    if args.action == "resume":
        if st["online"]:
            st = worker.request(st, {"action": "resume", "turn": st["turn"]})
            if st.get("rejected") or st["online"]:
                return st
        cfg = store.load(folder / "config.json")
        if cfg["ephemeral"] or not st.get("session_id"):
            raise Problem("No persistent session to resume")
        if not Path(cfg["cwd"]).is_dir():
            raise Problem("Original work directory is unavailable")
        return start(folder, None)
    turn = args.turn if args.turn is not None else st["turn"]
    if turn != st["turn"]:
        raise Problem("Stale turn. Check task status.")
    if args.action == "wait":
        until = time.monotonic() + args.seconds
        while st["status"] in worker.BUSY and time.monotonic() < until:
            time.sleep(min(0.25, max(0, until - time.monotonic())))
            st = store.state(folder)
            if st["turn"] != turn:
                raise Problem("Task advanced to another turn")
        st.pop("endpoint", None)
        return st
    if args.action == "close" and not st["online"]:
        return worker.summary(st)
    op = {"action": args.action, "turn": turn}
    if args.action == "send":
        if args.steer and args.turn is None:
            raise Problem("Use --steer --turn N to direct input to an active turn")
        op.update(text=brief(), steer=args.steer)
    return worker.request(st, op)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", default=".", help="Project used for task records")
    sub = parser.add_subparsers(dest="action", required=True)
    create = sub.add_parser("spawn", help="Start a turn from UTF-8 stdin")
    create.add_argument("to", choices=["codex", "dsh", "agy"])
    create.add_argument("--role", choices=["ask", "review", "execute"], default="ask")
    create.add_argument("--model")
    create.add_argument("--effort")
    create.add_argument("--session", help="Exact existing session ID")
    create.add_argument("--temp-dir", help="Existing absolute work root for this task")
    create.add_argument("--cwd", help="Working directory within the selected root")
    create.add_argument("--edit", action="store_true")
    create.add_argument("--ephemeral", action="store_true", help="Codex, no saved thread")
    create.add_argument("--ignore-user-config", action="store_true", help="Codex exec only")
    create.add_argument("--headless", action="store_true", help="DSH headless instead of ACP")
    create.add_argument("--idle", type=int, default=300, help="Release an idle owner after N seconds")
    sub.add_parser("list").add_argument("--limit", type=int, default=15)
    for action in ("status", "wait", "send", "resume", "interrupt", "close"):
        command = sub.add_parser(action)
        command.add_argument("task_id")
        if action not in ("status", "resume"):
            command.add_argument("--turn", type=int, help="Match the task's local turn number")
        if action == "send":
            command.add_argument("--steer", action="store_true")
        if action == "wait":
            command.add_argument("--seconds", type=int, default=90)
    sub.add_parser("_worker").add_argument("folder")
    args = parser.parse_args()
    result = run(args)
    if result is not None:
        emit(result)
        if result.get("rejected") or (
            args.action == "wait" and result.get("status") in ("failed", "disconnected", "interrupted")
        ):
            return 1
    return 0


if __name__ == "__main__":
    if not WINDOWS:
        os.umask(0o077)
    try:
        sys.exit(main())
    except Exception as error:
        emit({"rejected": True, "error": worker.describe(error)})
        sys.exit(1)
