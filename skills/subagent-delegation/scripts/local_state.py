"""Workspace-scoped records and process-owned locks. See LICENSE-XN-agent-link.txt."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import time
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

from transport import Problem, WINDOWS


def identity(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:32]


@lru_cache(maxsize=1)
def account_home() -> Path:
    if not WINDOWS:
        return Path.home()
    # Portable clients can redirect USERPROFILE separately on the same Windows account.
    import ctypes
    buf = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 0x28, None, 0, buf) != 0:
        if os.environ.get("AGENT_LINK_HOME"):
            return Path.home()
        raise Problem("Cannot resolve the Windows profile. Set AGENT_LINK_HOME.")
    return Path(buf.value)


def base_dir() -> Path:
    path = Path(os.environ.get("AGENT_LINK_HOME") or account_home() / ".agent-link")
    if not path.is_absolute():
        raise Problem("AGENT_LINK_HOME must be an absolute path")
    return path / "delegation"


def private(path: Path):
    if path.is_symlink():
        raise Problem("Use a private task directory")
    path.mkdir(mode=0o700, parents=True, exist_ok=True)
    if not WINDOWS:
        s = path.stat()
        if s.st_uid != os.getuid() or stat.S_IMODE(s.st_mode) & 0o077:
            raise Problem("Task directory is not private")


def project(root: Path) -> Path:
    if not root.is_dir() or root in (Path(root.anchor), Path.home().resolve(), account_home()):
        raise Problem("Use a dedicated project directory")
    return base_dir() / identity(os.path.normcase(str(root)))


def workdir(root: Path, temp_dir: str | None, cwd: str | None) -> Path | None:
    if temp_dir is not None:
        path = Path(temp_dir)
        if not path.is_absolute() or not path.is_dir():
            raise Problem("--temp-dir must be an existing absolute directory")
        root = path.resolve(strict=True)
        if root in (Path(root.anchor), Path.home().resolve(), account_home()):
            raise Problem("Use a dedicated temporary directory")
    elif not cwd:
        return None
    target = (root / cwd).resolve(strict=True) if cwd else root
    if not target.is_dir() or not target.is_relative_to(root):
        raise Problem("--cwd must stay under the selected root")
    parts = target.parts if temp_dir is not None else target.relative_to(root).parts
    if any(os.path.normcase(p) in {".git", ".agents", ".agent-link"} for p in parts):
        raise Problem("Choose a working folder outside internal directories")
    return target


def task(directory: Path, key: str) -> Path:
    folder = directory / key
    if not re.fullmatch(r"[0-9a-f]{12}", key) or folder.is_symlink() or not folder.is_dir():
        raise Problem("Unknown task in this workspace")
    return folder


def load(file: Path) -> dict:
    return json.loads(file.read_bytes())


def save(file: Path, data: dict):
    tmp = file.with_suffix(".tmp")
    tmp.write_bytes(json.dumps(data, ensure_ascii=False).encode())
    for n in range(6):
        try:
            tmp.replace(file)
            return
        except PermissionError:
            if n == 5:
                raise
            time.sleep(0.03)


class Occupied(Problem):
    pass


@contextmanager
def lock(name: str):
    directory = base_dir() / "locks"
    private(directory)
    with (directory / identity(name)).open("a+b") as stream:
        if stream.tell() == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        try:
            if WINDOWS:
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Occupied("Task, session or edit directory is already in use") from None
        yield


def offline(value: dict):
    value.update(online=False)
    value.pop("endpoint", None)
    if value["status"] in ("running", "starting", "interrupting"):
        value.update(status="disconnected", error="Previous turn outcome unknown")


def state(folder: Path) -> dict:
    value = load(folder / "state.json")
    if value["online"]:
        try:
            with lock("owner:" + folder.name):
                value = load(folder / "state.json")
                offline(value)
        except Occupied:
            pass
    return value
