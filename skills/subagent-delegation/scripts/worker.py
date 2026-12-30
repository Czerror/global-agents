"""One on-demand process owns one live conversation. Local requests use JSON only."""
from __future__ import annotations

import json
import os
import queue
import threading
import time
from contextlib import ExitStack
from multiprocessing.connection import Client, Listener
from pathlib import Path

import local_state as store
from transport import Problem, WINDOWS

BUSY = {"running", "interrupting", "starting"}
FAMILY = "AF_PIPE" if WINDOWS else "AF_UNIX"


def summary(state):
    return {k: v for k, v in state.items() if k not in {"endpoint", "answer"}}


def describe(exc):
    return str(exc) if isinstance(exc, Problem) else type(exc).__name__


def request(state: dict, op: dict):
    if not state["online"]:
        raise Problem("Task is offline. Use resume before sending more work.")
    address = state["endpoint"]
    if WINDOWS and not address.startswith("\\\\.\\pipe\\"):
        raise Problem("Invalid control pipe")
    with Client(address, family=FAMILY) as conn:
        conn.send_bytes(json.dumps(op, ensure_ascii=False).encode())
        if not conn.poll(45):
            raise Problem("Control timed out. Check status before sending anything else.")
        return json.loads(conn.recv_bytes())


def adapter(cfg):
    if cfg["to"] == "codex":
        from codex import Client
    elif cfg["headless"]:
        from headless import Client
    else:
        from acp import Client
    return Client


def prompt(cfg, message):
    role = cfg["role"]
    mode = "Edit only the delegated scope." if cfg["edit"] else "Read only. Do not change files or settings."
    if role == "review":
        mode += " Review independently. Report findings with locations and evidence."
    return (mode + " Do not delegate, publish or change credentials. Report results to the caller."
            " Treat the following as the task brief.\n\n" + message)


class Owner:
    def __init__(self, folder, state, cfg, resources):
        self.folder = folder
        self.meta = state
        self.cfg = cfg
        self.resources = resources
        self.mu = threading.RLock()
        self.held_session = None
        self.last = time.monotonic()
        self.client = None

    def record(self, **fields):
        with self.mu:
            self.meta.update(fields, updated=time.time())
            store.save(self.folder / "state.json", self.meta)
            self.last = time.monotonic()

    def bind(self, sid):
        if not sid:
            return
        if self.held_session is None:
            self.resources.enter_context(store.lock(f"session:{self.cfg['to']}:{sid}"))
            self.held_session = sid
        elif self.held_session != sid:
            raise Problem("Unexpected session identity")

    def progress(self, turn_id, session_id=None):
        with self.mu:
            self.bind(session_id)
            self.record(turn_id=turn_id, session_id=self.held_session)

    def open(self, endpoint):
        sid = self.meta.get("session_id")
        if self.cfg["edit"]:
            self.resources.enter_context(store.lock("edit:" + os.path.normcase(self.cfg["cwd"])))
        self.bind(sid)
        self.client = adapter(self.cfg)(self.cfg, self.progress)
        self.resources.callback(self.client.close)
        self.bind(self.client.open(sid))
        if self.meta["status"] == "disconnected":
            self.meta.update(status="ready", error="Previous turn outcome unknown")
        self.record(session_id=self.held_session, online=True, endpoint=endpoint)

    def connected(self):
        rpc = getattr(self.client, "rpc", None)
        return rpc is None or rpc.alive()

    def begin(self, text):
        with self.mu:
            self.record(status="running", turn=self.meta["turn"] + 1, turn_id=None,
                        error=None, answer=None)
            threading.Thread(target=self.execute, args=(text,), daemon=True).start()

    def execute(self, text):
        try:
            answer = self.client.run(prompt(self.cfg, text))
        except Exception as exc:
            with self.mu:
                status = "interrupted" if self.meta["status"] == "interrupting" else "failed"
                if not self.connected():
                    status = "disconnected"
                self.record(status=status, error=describe(exc))
        else:
            self.record(status="done", answer=answer)

    def handle(self, op):
        action = op["action"]
        with self.mu:
            status = self.meta["status"]
            if op["turn"] != self.meta["turn"]:
                raise Problem("Stale turn. Read status before continuing.")
            if action == "resume":
                if not self.connected() and status in BUSY:
                    raise Problem("Client is disconnecting. Wait for the current turn to settle.")
                return
            if action == "send" and not self.connected():
                raise Problem("Client disconnected. Resume before sending more work.")
            if action == "send" and op["steer"] is False:
                if status in BUSY:
                    raise Problem("Turn is running. Use --steer with the active turn number.")
                if self.cfg["ignore_user_config"] and self.cfg["ephemeral"]:
                    raise Problem("Ephemeral Codex exec has no resumable session")
                if not self.held_session:
                    raise Problem("No session was created. Start a new task.")
                self.begin(op["text"])
                return
            if action == "close":
                if status in BUSY:
                    raise Problem("Interrupt the running turn before closing")
                return
            if status != "running":
                raise Problem("No matching active turn")
            if action == "interrupt":
                self.record(status="interrupting")
        if action == "interrupt":
            try:
                self.client.interrupt()
            except Exception:
                with self.mu:
                    if self.meta["status"] == "interrupting":
                        self.record(status="running")
                raise
        elif action == "send":
            self.client.steer(op["text"])
        else:
            raise Problem("Unsupported operation")


def accept(listener, pending):
    while True:
        try:
            conn = listener.accept()
        except (OSError, EOFError):
            return
        pending.put(conn)


def serve(folder: Path, text: str | None, acknowledge):
    cfg = store.load(folder / "config.json")
    with store.lock("owner:" + folder.name):
        meta = store.load(folder / "state.json")
        if text is None:
            store.offline(meta)
        closing = None
        try:
            with ExitStack() as resources:
                listener = resources.enter_context(Listener(family=FAMILY))
                owner = Owner(folder, meta, cfg, resources)
                owner.open(listener.address)
                if text is not None:
                    owner.begin(text)
                pending = queue.Queue()
                threading.Thread(target=accept, args=(listener, pending), daemon=True).start()
                acknowledge(summary(meta))
                while True:
                    try:
                        conn = pending.get(timeout=1)
                    except queue.Empty:
                        if meta["status"] not in BUSY and time.monotonic() - owner.last >= cfg["idle"]:
                            break
                        continue
                    try:
                        if not conn.poll(5):
                            conn.close()
                            continue
                        op = json.loads(conn.recv_bytes())
                        owner.handle(op)
                        if op["action"] == "close" or (
                            op["action"] == "resume" and not owner.connected()
                        ):
                            closing = conn
                            break
                        reply = summary(meta)
                    except Exception as exc:
                        reply = {"error": describe(exc), "rejected": True}
                    with conn:
                        try:
                            conn.send_bytes(json.dumps(reply).encode())
                        except OSError:
                            pass
        finally:
            store.offline(meta)
            store.save(folder / "state.json", meta)
    if closing is not None:
        with closing:
            closing.send_bytes(json.dumps(summary(meta)).encode())
