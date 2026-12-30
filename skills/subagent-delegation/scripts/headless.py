"""Serial DSH headless turns using a persisted session ID."""
import json
import subprocess
import threading

from transport import QUIET, WINDOWS, Problem, dsh_command, remote_error, stop_process


class Client:
    def __init__(self, config, progress):
        if config.get("model") or config.get("effort"):
            raise Problem("DSH headless does not support model or effort overrides")
        self.cwd = config["cwd"]
        self.mode = "workspace-write" if config.get("edit") is True else "read-only"
        self.progress = progress
        self.session = None
        self._lock = threading.Lock()
        self._p = None

    def open(self, session: str | None) -> str | None:
        if session == "":
            raise Problem("Empty DSH session ID")
        self.session = session
        return session

    def run(self, text: str) -> str:
        with self._lock:
            if self._p is not None:
                raise Problem("DSH headless turn already running")
            cmd, env = dsh_command("headless", self.mode)
            cmd.extend(["--json", "--permission-mode", self.mode, "--approval-policy", "never"])
            if self.session is not None:
                cmd.extend(["--session-id", self.session])
            self._p = p = subprocess.Popen(
                [*cmd, "-"], cwd=self.cwd, env=env, creationflags=QUIET,
                start_new_session=not WINDOWS, stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            )
        try:
            with p.stdin:
                p.stdin.write(text.encode("utf-8"))
            return self._read(p)
        except (OSError, ValueError) as exc:
            raise Problem("DSH headless I/O or JSON failure") from exc
        finally:
            with self._lock:
                stop_process(p)
                p.stdout.close()
                self._p = None

    def _read(self, p) -> str:
        opened = False
        final = None
        for line in p.stdout:
            event = json.loads(line)
            if not isinstance(event, dict) or final is not None:
                raise Problem("Invalid DSH headless event stream")
            kind = event.get("type")
            if kind == "error":
                raise Problem("DSH headless: " + remote_error(event.get("message")))
            if not opened:
                sid = event.get("sessionId")
                if kind != "session" or not isinstance(sid, str) or not sid or event.get("truncated"):
                    raise Problem("Missing or truncated DSH opening session")
                if self.session is not None and sid != self.session:
                    raise Problem("DSH opening session ID mismatch")
                self.session = sid
                self.progress(None, session_id=sid)
                opened = True
            elif kind == "session":
                raise Problem("Duplicate DSH session event")
            elif kind == "final":
                if event.get("sessionId") != self.session:
                    raise Problem("DSH final session ID mismatch")
                final = event
        code = p.wait()
        if code or final is None:
            raise Problem(f"DSH headless failed (exit {code}, final={final is not None})")
        reason = final.get("reason")
        if not isinstance(reason, dict) or reason.get("kind") != "completed":
            raise Problem("DSH headless turn did not complete")
        if not isinstance(final.get("text"), str):
            raise Problem("Missing DSH final text")
        return final["text"]

    def interrupt(self):
        with self._lock:
            if self._p is None:
                raise Problem("No active DSH turn")
            stop_process(self._p)

    def steer(self, text):
        raise Problem("DSH headless does not support steering")

    def close(self):
        with self._lock:
            if self._p is not None:
                stop_process(self._p)
