#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS OS-process supervisor v0.1.

This is a bounded local-process lifecycle adapter, not a distributed scheduler,
container sandbox, or release authority. It never infers NOT_EXECUTED from a
missing PID: a process that vanished without a durable terminal receipt is
UNKNOWN because its external side effects may already have happened.
"""
from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Sequence


SCHEMA = "genesis.os-process-supervisor"
VERSION = "0.1.0"
TERMINAL = {"SUCCEEDED", "FAILED"}
_CHILDREN = {}


class SupervisorError(ValueError):
    pass


def _canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def _digest(value: object) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def _proc_start_token(pid: int) -> str | None:
    """Linux process start-time token, preventing PID-reuse confusion."""
    stat = Path(f"/proc/{pid}/stat")
    try:
        raw = stat.read_text(encoding="ascii")
        # comm is parenthesized and may contain spaces/parentheses; fields after
        # the final ')' begin at field 3. starttime is field 22 => index 19.
        tail = raw[raw.rfind(")") + 2:].split()
        # tail[0] is process state (field 3); zombies/exited processes
        # are not live work even while their /proc entry awaits reaping.
        if not tail or tail[0] in {"Z", "X"}:
            return None
        return tail[19]
    except (OSError, IndexError, ValueError):
        return None


def _atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(payload, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
        try:
            dir_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        except OSError:
            pass
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def _read_record(path: Path) -> dict:
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SupervisorError(f"cannot read durable process record: {exc}") from exc
    if not isinstance(record, dict):
        raise SupervisorError("process record must be an object")
    return record


def launch(command: Sequence[str], *, record_path: str | Path, execution_id: str,
           cwd: str | Path, env: dict[str, str] | None = None) -> dict:
    """Launch an explicit argv without a shell and durably record process identity."""
    if not isinstance(command, (list, tuple)) or not command or any(not isinstance(x, str) or not x for x in command):
        raise SupervisorError("command must be a non-empty argv sequence")
    if not execution_id or not isinstance(execution_id, str):
        raise SupervisorError("execution_id must be non-empty text")
    workdir = Path(cwd).resolve(strict=True)
    if not workdir.is_dir():
        raise SupervisorError("cwd must be an existing directory")
    path = Path(record_path)
    if path.exists():
        raise SupervisorError("record_path already exists; refusing to overwrite execution history")

    child = subprocess.Popen(
        list(command), cwd=str(workdir), env=env, stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=(os.name == "posix"), close_fds=True,
    )
    start_token = _proc_start_token(child.pid)
    invocation = {
        "schema": SCHEMA, "version": VERSION, "execution_id": execution_id,
        "argv": list(command), "cwd": str(workdir), "pid": child.pid,
        "process_start_token": start_token, "started_at_unix": time.time(),
        "status": "RUNNING",
    }
    try:
        _atomic_json(path, {**invocation, "record_sha256": _digest(invocation)})
    except Exception:
        # If durable intent cannot be recorded, stop the child; do not orphan it.
        try:
            if os.name == "posix":
                os.killpg(child.pid, signal.SIGKILL)
            else:
                child.kill()
        except OSError:
            pass
        child.wait()
        raise
    _CHILDREN[child.pid] = child
    return {"status": "RUNNING", "execution_id": execution_id, "pid": child.pid,
            "record_path": str(path), "process_start_token": start_token}


def wait_for_exit(*, record_path: str | Path, timeout: float | None = None) -> dict:
    """Wait for a launched process and persist a terminal receipt after wait()."""
    path = Path(record_path)
    record = _read_record(path)
    if record.get("schema") != SCHEMA or record.get("status") != "RUNNING":
        raise SupervisorError("record is not an active supervised invocation")
    pid = record.get("pid")
    token = record.get("process_start_token")
    if not isinstance(pid, int) or isinstance(pid, bool):
        raise SupervisorError("record PID is invalid")
    # A retained Popen handle is the strongest local identity: while the
    # child is unreaped, its PID cannot be reused. It remains valid even when
    # a fast child has already exited and disappeared from /proc.
    child = _CHILDREN.get(pid)
    if child is None:
        if token is not None and _proc_start_token(pid) != token:
            raise SupervisorError("PID no longer identifies the original process; outcome is UNKNOWN")
        try:
            os.kill(pid, 0)
        except OSError as exc:
            raise SupervisorError("process is not observable; outcome is UNKNOWN") from exc
        raise SupervisorError("process handle is not owned by this supervisor; outcome is UNKNOWN")
    try:
        exit_code = child.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"status": "RUNNING", "execution_id": record["execution_id"], "pid": pid}
    finally:
        if child.poll() is not None:
            _CHILDREN.pop(pid, None)
    receipt_body = {
        "schema": SCHEMA, "execution_id": record["execution_id"], "pid": pid,
        "process_start_token": token, "exit_code": exit_code,
        "status": "SUCCEEDED" if exit_code == 0 else "FAILED",
        "finished_at_unix": time.time(),
    }
    receipt = {**receipt_body, "receipt_sha256": _digest(receipt_body)}
    _atomic_json(path, {**record, "status": receipt_body["status"], "terminal_receipt": receipt})
    return receipt


def recover(*, record_path: str | Path) -> dict:
    """Classify a prior invocation without retrying or guessing about side effects."""
    path = Path(record_path)
    record = _read_record(path)
    if record.get("schema") != SCHEMA:
        raise SupervisorError("unsupported process record schema")
    invocation = {k: v for k, v in record.items()
                  if k not in {"record_sha256", "terminal_receipt"}}
    invocation["status"] = "RUNNING"
    if record.get("record_sha256") != _digest(invocation):
        return {"status": "FAIL", "decision": "HOLD", "reason": "invocation_record_digest_mismatch"}
    receipt = record.get("terminal_receipt")
    if isinstance(receipt, dict):
        body = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
        if receipt.get("receipt_sha256") != _digest(body):
            return {"status": "FAIL", "decision": "HOLD", "reason": "terminal_receipt_digest_mismatch"}
        if body.get("execution_id") != record.get("execution_id") or body.get("pid") != record.get("pid"):
            return {"status": "FAIL", "decision": "HOLD", "reason": "terminal_receipt_subject_mismatch"}
        if body.get("status") not in TERMINAL:
            return {"status": "FAIL", "decision": "HOLD", "reason": "terminal_receipt_status_invalid"}
        return {"status": body["status"], "decision": "NO_RETRY", "terminal_receipt": receipt}

    pid = record.get("pid")
    token = record.get("process_start_token")
    if not isinstance(pid, int) or isinstance(pid, bool):
        return {"status": "FAIL", "decision": "HOLD", "reason": "record_pid_invalid"}
    current_token = _proc_start_token(pid)
    if current_token is not None and token is not None and current_token == token:
        return {"status": "RUNNING", "decision": "WAIT", "pid": pid}
    # A missing process, inaccessible /proc, PID reuse, or missing token cannot
    # establish whether the child performed irreversible work before dying.
    return {"status": "UNKNOWN", "decision": "NO_RETRY", "reason": "process_absent_or_identity_unverifiable_without_terminal_receipt"}


if __name__ == "__main__":
    raise SystemExit("Import launch(), wait_for_exit() or recover(); production execution is not enabled.")
