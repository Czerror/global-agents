"""ACP v1 transport for DSH and Antigravity CLI."""
from __future__ import annotations

import json
from collections.abc import Callable
from threading import Event

from transport import Problem, Rpc, child_env, dsh_command, executable


def _option(state: dict, key: str) -> dict:
    for option in state.get("configOptions", []):
        if option["id"] == key:
            return option
    raise Problem(f"ACP did not offer {key}")


def _choice(option: dict, requested: str, dsh_model: bool) -> str:
    matches = set()
    for group in option["options"]:
        for item in group.get("options", [group]):
            value = item["value"]
            if value == requested:
                return value
            if dsh_model:
                provider, model = json.loads(value)
                if requested in (model, f"{provider}/{model}"):
                    matches.add(value)
            if item.get("name", "").casefold() == requested.casefold():
                matches.add(value)
    if len(matches) != 1:
        raise Problem(f"Unknown or ambiguous ACP {option['id']}. Use an advertised option ID.")
    return matches.pop()


def _decline(method: str, params: dict) -> dict:
    if method != "session/request_permission":
        raise Problem("Unsupported ACP client request")
    for option in params["options"]:
        if option["kind"] == "reject_once":
            return {"outcome": {"outcome": "selected", "optionId": option["optionId"]}}
    return {"outcome": {"outcome": "cancelled"}}


class Client:
    def __init__(self, config: dict, progress: Callable[[str], None]):
        self.config = config
        self.dsh = config["to"] == "dsh"
        self.session = None
        self.running = Event()
        self.chunks: list[str] = []
        self.message_id = None
        if self.dsh:
            cmd, env = dsh_command("acp", "workspace-write" if config["edit"] else "read-only")
        else:
            cmd, env = [*executable("agy"), "acp", "--sandbox"], child_env()
        self.rpc = Rpc(cmd, config["cwd"], self._event, _decline, env)

    def open(self, session: str | None) -> str:
        info = self.rpc.call("initialize", {"protocolVersion": 1, "clientCapabilities": {}})
        if info.get("protocolVersion") != 1:
            raise Problem("Expected ACP v1")
        caps = info["agentCapabilities"].get("sessionCapabilities", {})
        self.can_close = "close" in caps
        params = {"cwd": self.config["cwd"], "mcpServers": []}
        if session is None:
            state = self.rpc.call("session/new", params)
        else:
            if "resume" not in caps:
                raise Problem("ACP server does not support session/resume")
            state = self.rpc.call("session/resume", {**params, "sessionId": session})
        actual = state.get("sessionId", session)
        if not isinstance(actual, str) or not actual.strip() or session is not None and actual != session:
            raise Problem("Missing or mismatched ACP session ID")
        self.session = actual
        settings = {
            "model": self.config.get("model"),
            "reasoning_effort" if self.dsh else "thought_level": self.config.get("effort"),
        }
        if not self.dsh:
            settings["mode"] = "accept-edits" if self.config["edit"] else "plan"
        for key, requested in settings.items():
            if requested is None:
                continue
            option = _option(state, key)
            value = _choice(option, requested, self.dsh and key == "model")
            if option["currentValue"] != value:
                state = self.rpc.call("session/set_config_option", {
                    "sessionId": actual, "configId": key, "value": value,
                })
                if _option(state, key)["currentValue"] != value:
                    raise Problem(f"ACP did not apply {key}")
        return actual

    def _event(self, method: str, params: dict) -> None:
        if method != "session/update" or params.get("sessionId") != self.session:
            return
        update = params["update"]
        kind = update["sessionUpdate"]
        if kind == "tool_call":
            self.chunks.clear()
        if kind == "agent_message_chunk" and update["content"]["type"] == "text":
            message_id = update.get("messageId")
            if self.message_id != message_id:
                self.chunks.clear()
                self.message_id = message_id
            self.chunks.append(update["content"]["text"])

    def run(self, text: str) -> str:
        self.chunks.clear()
        self.message_id = None
        try:
            result = self.rpc.call("session/prompt", {
                "sessionId": self.session, "prompt": [{"type": "text", "text": text}],
            }, timeout=None, on_sent=self.running.set)
        finally:
            self.running.clear()
        if result.get("stopReason") != "end_turn":
            raise Problem("ACP prompt cancelled" if result.get("stopReason") == "cancelled"
                          else "ACP prompt did not complete")
        reply = "".join(self.chunks)
        if not reply.strip():
            raise Problem("ACP returned no final text")
        return reply

    def interrupt(self) -> None:
        if not self.running.is_set():
            raise Problem("No active ACP prompt")
        self.rpc.notify("session/cancel", {"sessionId": self.session})

    def steer(self, text: str) -> None:
        raise Problem("This ACP adapter accepts send only when idle")

    def close(self) -> None:
        try:
            if self.session and self.can_close and self.rpc.alive():
                self.rpc.call("session/close", {"sessionId": self.session})
        finally:
            self.rpc.close()
