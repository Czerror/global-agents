"""Local CLI launch and newline-delimited JSON-RPC. See LICENSE-XN-agent-link.txt."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from concurrent.futures import Future, TimeoutError
from itertools import count
from pathlib import Path

WINDOWS = sys.platform == "win32"
QUIET = subprocess.CREATE_NO_WINDOW if WINDOWS else 0


class Problem(Exception):
    pass


def child_env() -> dict[str, str]:
    remove = {
        "CODEX_THREAD_ID", "CODEX_TURN_ID", "CODEX_INTERNAL_ORIGINATOR_OVERRIDE",
        "ANTIGRAVITY_LS_ADDRESS", "ANTIGRAVITY_LS_CSRF_TOKEN",
    }
    env = {k: v for k, v in os.environ.items() if k.upper() not in remove}
    env["AGENT_LINK_CHILD"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _find(name: str) -> Path | None:
    cwd = Path.cwd().resolve()
    for entry in os.get_exec_path():
        base = Path(entry.strip('"'))
        if base.is_absolute() and base.resolve() != cwd:
            file = base / name
            if file.is_file() and os.access(file, os.X_OK):
                return file
    return None


def executable(name: str) -> list[str]:
    key = "AGENT_LINK_" + name.upper()
    value = os.environ.get(key)
    if value:
        path = Path(value)
    elif WINDOWS:
        path = _find(name + ".exe") or _find(name + ".cmd")
    else:
        path = _find(name)
    if not path or not path.is_absolute() or not path.is_file():
        raise Problem(f"Cannot locate {name}. Set {key} to its absolute executable path.")
    if WINDOWS and path.suffix.lower() in {".cmd", ".js"}:
        entry = {"codex": "@openai/codex/bin/codex.js", "dsh": "@deepseek-ai/dsh/lib/bin.js"}
        script = path if path.suffix.lower() == ".js" else (
            path.parent / "node_modules" / entry.get(name, "")
        )
        node = path.parent / "node.exe"
        if not node.is_file():
            node = _find("node.exe")
        if not node or not script.is_file():
            raise Problem(f"Missing Node.js or CLI entry. Set {key} to a native executable.")
        return [str(node), str(script)]
    if WINDOWS and path.resolve().suffix.lower() != ".exe" or not os.access(path, os.X_OK):
        raise Problem(f"Invalid executable for {key}")
    return [str(path)]


def dsh_command(profile, mode):
    env = child_env()
    env["DSH_PERMISSION_MODE"] = mode
    patch = Path(__file__).with_name("dsh.patch.yml")
    return [*executable("dsh"), "--profile", profile, "--patch", str(patch)], env


def stop_process(p: subprocess.Popen) -> None:
    if p.poll() is not None:
        return
    p.terminate()
    try:
        p.wait(timeout=2)
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait(timeout=5)


def remote_error(message):
    text = str(message).lower()
    for marker, reason in (
        ("active writer", "Session already in use"), ("already owned", "Session already in use"),
        ("session not found", "Session not found"), ("no rollout", "Session not found"),
        ("does not exist", "Session not found"), ("was recorded in", "Session directory mismatch"),
        ("not logged", "Sign-in required"), ("unauthenticated", "Sign-in required"),
        ("quota", "Quota exceeded"), ("permission denied", "Permission denied"),
    ):
        if marker in text:
            return reason
    return "Client rejected the request"


class Rpc:
    def __init__(self, cmd, cwd, on_event, on_request, env=None):
        self._event, self._request = on_event, on_request
        self._lock = threading.Lock()
        self._writing = threading.Lock()
        self._ids = count(1)
        self._waiting: dict[int, Future] = {}
        self._closed = False
        self._p = subprocess.Popen(
            cmd, cwd=cwd, env=child_env() if env is None else env,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            start_new_session=not WINDOWS, creationflags=QUIET,
        )
        self._reader = threading.Thread(target=self._receive, daemon=True)
        self._reader.start()

    def alive(self) -> bool:
        return not self._closed and self._p.poll() is None

    def _write(self, message):
        data = json.dumps({"jsonrpc": "2.0", **message}, ensure_ascii=False).encode() + b"\n"
        try:
            with self._writing:
                self._p.stdin.write(data)
                self._p.stdin.flush()
        except (OSError, ValueError) as exc:
            raise Problem("Client input disconnected") from exc

    def call(self, method, params, timeout=30.0, on_sent=None):
        with self._lock:
            if not self.alive():
                raise Problem("Client disconnected")
            key = next(self._ids)
            reply = self._waiting[key] = Future()
        try:
            self._write(dict(id=key, method=method, params=params))
            if on_sent is not None:
                on_sent()
            return reply.result(timeout)
        except TimeoutError as exc:
            raise Problem(f"{method} timed out; outcome unknown") from exc
        finally:
            with self._lock:
                self._waiting.pop(key, None)

    def notify(self, method, params):
        self._write(dict(method=method) if params is None else dict(method=method, params=params))

    def _receive(self):
        try:
            for raw in self._p.stdout:
                msg = json.loads(raw)
                method, key = msg.get("method"), msg.get("id")
                if method:
                    args = msg.get("params") or {}
                    if key is None:
                        self._event(method, args)
                    else:
                        try:
                            answer = self._request(method, args)
                        except Exception:
                            self._write(dict(id=key, error=dict(code=-32601, message="Declined")))
                        else:
                            self._write(dict(id=key, result=answer))
                    continue
                with self._lock:
                    reply = self._waiting.pop(key, None)
                if reply is None:
                    continue
                if "error" in msg:
                    err = msg.get("error") or {}
                    code = err.get("code")
                    label = f"RPC {code}" if isinstance(code, int) else "RPC"
                    reply.set_exception(Problem(f"{label}: {remote_error(err.get('message'))}"))
                else:
                    reply.set_result(msg.get("result"))
        except (ValueError, OSError, Problem):
            pass
        finally:
            with self._lock:
                self._closed = True
                for reply in self._waiting.values():
                    reply.set_exception(Problem("Client disconnected"))
                self._waiting.clear()

    def close(self):
        try:
            self._p.stdin.close()
            self._p.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            stop_process(self._p)
        self._reader.join(timeout=1)
        self._p.stdout.close()
