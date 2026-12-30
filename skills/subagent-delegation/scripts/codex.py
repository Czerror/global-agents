"""Codex app-server over stdio, or local exec when skipping user configuration."""
import json
import os
import subprocess
from collections.abc import Callable
from queue import Empty, Queue
from uuid import UUID

from transport import QUIET, WINDOWS, Problem, Rpc, child_env, executable, stop_process


def _decline(method, params):
    if method in {"item/commandExecution/requestApproval", "item/fileChange/requestApproval"}:
        return {"decision": "decline"}
    if method == "item/permissions/requestApproval":
        return {"permissions": {}, "scope": "turn"}
    if method == "mcpServer/elicitation/request":
        return {"action": "decline"}
    raise Problem("Interactive requests are unavailable")


def _input(text):
    return [{"type": "text", "text": text}]


def _answer(text):
    if not text.strip():
        raise Problem("Codex completed without a final message")
    return text


class Client:
    def __init__(self, config: dict, progress: Callable):
        self.config = config
        self.progress = progress
        self.sandbox = "workspace-write" if config["edit"] else "read-only"
        self.session = self.turn = None
        self.rpc = self.process = None
        self.events = Queue()

    def open(self, session: str | None) -> str | None:
        cfg = self.config
        if session is not None:
            if cfg["ephemeral"]:
                raise Problem("Cannot resume an ephemeral Codex thread")
            try:
                session = str(UUID(session))
            except ValueError as exc:
                raise Problem("Codex requires a thread UUID") from exc
        if cfg["ignore_user_config"]:
            self.session = session
            return session

        self.rpc = Rpc(executable("codex") + ["app-server", "--stdio"], cfg["cwd"],
                       self._event, _decline)
        self.rpc.call("initialize", {"clientInfo": {"name": "delegation", "version": "1.0"}})
        self.rpc.notify("initialized", None)
        params = {"cwd": cfg["cwd"], "approvalPolicy": "never", "sandbox": self.sandbox}
        if cfg["model"]:
            params["model"] = cfg["model"]
        if cfg["effort"]:
            params["config"] = {"model_reasoning_effort": cfg["effort"]}
        if session:
            params.update(threadId=session, excludeTurns=True)
            result = self.rpc.call("thread/resume", params)
        else:
            params["ephemeral"] = cfg["ephemeral"]
            result = self.rpc.call("thread/start", params)
        thread = result["thread"]
        if session and thread["id"] != session:
            raise Problem("Codex resumed a different thread")
        if thread["ephemeral"] != cfg["ephemeral"] or not os.path.samefile(result["cwd"], cfg["cwd"]):
            raise Problem("Codex thread persistence or directory mismatch")
        expected = "workspaceWrite" if cfg["edit"] else "readOnly"
        if result["approvalPolicy"] != "never" or result["sandbox"]["type"] != expected:
            raise Problem("Codex did not apply the requested sandbox or approval policy")
        if cfg["model"] and result["model"] != cfg["model"]:
            raise Problem("Codex did not apply the requested model")
        if cfg["effort"] and result.get("reasoningEffort") != cfg["effort"]:
            raise Problem("Codex did not apply the requested reasoning effort")
        self.session = thread["id"]
        return self.session

    def _event(self, method, params):
        if params.get("threadId") != self.session:
            return
        if method == "turn/completed":
            turn = params["turn"]
            self.events.put((turn["id"], turn["status"], None))
        elif method == "item/completed":
            item = params["item"]
            if item["type"] == "agentMessage" and item.get("phase") in (None, "final_answer"):
                self.events.put((params["turnId"], None, item["text"]))

    def run(self, text: str) -> str:
        if self.config["ignore_user_config"]:
            return self._exec(text)
        result = self.rpc.call("turn/start", {"threadId": self.session, "input": _input(text)},
                               timeout=None)
        self.turn = result["turn"]["id"]
        answer = ""
        try:
            self.progress(self.turn)
            while True:
                try:
                    tid, status, message = self.events.get(timeout=0.5)
                except Empty:
                    if not self.rpc.alive():
                        raise Problem("Codex disconnected during turn")
                    continue
                if tid != self.turn:
                    continue
                if status is None:
                    answer = message
                elif status == "completed":
                    return _answer(answer)
                else:
                    raise Problem("Codex interrupted" if status == "interrupted" else "Codex failed")
        finally:
            self.turn = None

    def steer(self, text: str) -> None:
        if self.config["ignore_user_config"]:
            raise Problem("Codex exec cannot steer a running turn")
        tid = self.turn
        if not tid:
            raise Problem("No active Codex turn")
        result = self.rpc.call("turn/steer", {"threadId": self.session, "expectedTurnId": tid,
                                              "input": _input(text)})
        if result["turnId"] != tid:
            raise Problem("Codex steer returned a different turn")

    def interrupt(self) -> None:
        proc, tid = self.process, self.turn
        if proc:
            stop_process(proc)
        elif tid:
            self.rpc.call("turn/interrupt", {"threadId": self.session, "turnId": tid})
        else:
            raise Problem("No active Codex turn")

    def close(self) -> None:
        if self.rpc:
            self.rpc.close()
        elif self.process:
            self.interrupt()

    def _exec(self, text):
        cfg = self.config
        cmd = executable("codex") + [
            "exec", "--ignore-user-config", "--json", "--skip-git-repo-check",
            "--cd", cfg["cwd"], "--sandbox", self.sandbox, "-c", 'approval_policy="never"',
        ]
        if cfg["model"]:
            cmd.extend(["--model", cfg["model"]])
        if cfg["effort"]:
            cmd.extend(["--effort", cfg["effort"]])
        if cfg["ephemeral"]:
            if self.session:
                raise Problem("Ephemeral Codex exec cannot resume")
            cmd.append("--ephemeral")
        if self.session:
            cmd.extend(["resume", self.session])
        with subprocess.Popen(
            cmd + ["-"], cwd=cfg["cwd"], env=child_env(), creationflags=QUIET,
            start_new_session=not WINDOWS, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        ) as proc:
            self.process = proc
            try:
                proc.stdin.write(text.encode())
                proc.stdin.close()
                return self._read_exec(proc)
            finally:
                self.process = None
                if proc.poll() is None:
                    stop_process(proc)

    def _read_exec(self, proc):
        started = completed = False
        answer = ""
        for line in proc.stdout:
            event = json.loads(line)
            kind = event["type"]
            if kind == "thread.started":
                actual = event["thread_id"]
                if self.session and self.session != actual:
                    raise Problem("Codex exec resumed a different thread")
                self.session = actual
                self.progress(None, session_id=actual)
                started = True
            elif kind == "item.completed":
                item = event["item"]
                if item["type"] == "agent_message" and item.get("phase") in (None, "final_answer"):
                    answer = item["text"]
            elif kind == "turn.failed":
                raise Problem("Codex exec turn failed")
            elif kind == "turn.completed":
                completed = True
        if proc.wait() or not started or not completed:
            raise Problem("Codex exec exited without a successful turn")
        return _answer(answer)
