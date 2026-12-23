#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Durable POSIX process supervision for GENESIS workers (v0.1).

This is a process lifecycle adapter, not a security sandbox. It never uses a
shell, records STARTED before waiting, fsyncs every journal event, terminates
the worker process group on timeout, and classifies interrupted observations as
UNKNOWN rather than authorizing a retry.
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
from typing import Callable, Mapping, Sequence

from runtime_v06 import NonRetryableWorkerError

SCHEMA = "genesis.process-supervisor.v0.1"
ZERO = "0" * 64


def _canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _proc_start_ticks(pid: int) -> str | None:
    """Linux process identity discriminator; unavailable means UNKNOWN."""
    try:
        raw = Path(f"/proc/{pid}/stat").read_text(encoding="ascii")
        # comm is parenthesized and may contain spaces; fields after its last ')'
        # begin at field 3. starttime is field 22, hence index 19 here.
        tail = raw[raw.rfind(")") + 2:].split()
        return tail[19]
    except (OSError, IndexError, ValueError):
        return None


def _append_event(path: Path, event: str, payload: Mapping) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    records = read_journal(path)
    previous = records[-1]["event_sha256"] if records else ZERO
    body = {"schema": SCHEMA, "sequence": len(records) + 1,
            "previous_sha256": previous, "event": event,
            "payload": dict(payload)}
    record = dict(body, event_sha256=_sha(_canonical(body)))
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | getattr(os, "O_NOFOLLOW", 0))
    try:
        with os.fdopen(fd, "ab", closefd=False) as stream:
            stream.write(_canonical(record) + b"\n")
            stream.flush()
            os.fsync(stream.fileno())
    finally:
        os.close(fd)
    return record


def read_journal(path: str | Path) -> list[dict]:
    target = Path(path)
    if target.is_symlink():
        raise ValueError("process journal must not be a symbolic link")
    if not target.exists():
        return []
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(target, flags)
    except OSError as exc:
        raise ValueError("process journal cannot be opened without following links") from exc
    try:
        with os.fdopen(fd, "rb") as stream:
            raw_lines = stream.read().splitlines()
    except Exception:
        os.close(fd)
        raise
    records, previous = [], ZERO
    for number, line in enumerate(raw_lines, 1):
        try:
            record = json.loads(line)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"invalid process journal JSON at line {number}") from exc
        body = {k: v for k, v in record.items() if k != "event_sha256"}
        if (record.get("schema") != SCHEMA or record.get("sequence") != number
                or record.get("previous_sha256") != previous
                or record.get("event_sha256") != _sha(_canonical(body))):
            raise ValueError(f"process journal integrity failure at line {number}")
        previous = record["event_sha256"]
        records.append(record)
    return records


def inspect_execution(path: str | Path) -> dict:
    """Reconcile the durable journal with the live PID; never infer NOT_EXECUTED."""
    records = read_journal(path)
    if not records:
        if Path(path).exists():
            return {"status": "UNKNOWN", "outcome": "UNKNOWN",
                    "reason": "journal_reserved_without_durable_started_record"}
        return {"status": "ABSENT", "outcome": "UNKNOWN", "reason": "no_execution_record"}
    last = records[-1]
    payload = last["payload"]
    if last["event"] == "FINISHED":
        return {"status": "PASS", "outcome": "EXECUTED",
                "returncode": payload["returncode"],
                "stdout_sha256": payload["stdout_sha256"],
                "stderr_sha256": payload["stderr_sha256"]}
    if last["event"] != "STARTED":
        return {"status": "UNKNOWN", "outcome": "UNKNOWN", "reason": "nonterminal_journal_state"}
    pid, expected = payload.get("pid"), payload.get("proc_start_ticks")
    if not isinstance(pid, int) or not expected:
        return {"status": "UNKNOWN", "outcome": "UNKNOWN", "reason": "process_identity_unavailable"}
    actual = _proc_start_ticks(pid)
    if actual is None:
        return {"status": "UNKNOWN", "outcome": "UNKNOWN", "reason": "process_absence_not_proof_of_nonexecution"}
    if actual != expected:
        return {"status": "UNKNOWN", "outcome": "UNKNOWN", "reason": "pid_reused_or_identity_changed"}
    return {"status": "PARTIAL", "outcome": "UNKNOWN", "reason": "process_still_running", "pid": pid}


def run_process(*, execution_id: str, argv: Sequence[str], cwd: str | Path,
                journal_path: str | Path, timeout_seconds: float = 300,
                terminate_grace_seconds: float = 3,
                env: Mapping[str, str] | None = None,
                output_limit_bytes: int = 4 * 1024 * 1024) -> dict:
    """Run argv in a new POSIX session and durably record lifecycle/evidence."""
    if os.name != "posix":
        return {"status": "UNAVAILABLE", "reason": "POSIX_process_groups_required"}
    if not isinstance(execution_id, str) or not execution_id.strip():
        raise ValueError("execution_id is required")
    if not isinstance(argv, (list, tuple)) or not argv or any(not isinstance(x, str) or not x for x in argv):
        raise ValueError("argv must be a non-empty sequence of non-empty strings")
    if not isinstance(timeout_seconds, (int, float)) or isinstance(timeout_seconds, bool) or timeout_seconds <= 0:
        raise ValueError("timeout_seconds must be positive")
    if not isinstance(terminate_grace_seconds, (int, float)) or terminate_grace_seconds < 0:
        raise ValueError("terminate_grace_seconds must be non-negative")
    if not isinstance(output_limit_bytes, int) or output_limit_bytes < 0:
        raise ValueError("output_limit_bytes must be a non-negative integer")
    workdir = Path(cwd).resolve(strict=True)
    if not workdir.is_dir():
        raise ValueError("cwd must be a directory")
    journal = Path(journal_path)
    journal.parent.mkdir(parents=True, exist_ok=True)
    if journal.is_symlink():
        raise ValueError("execution journal must not be a symbolic link")
    # Reserve the execution identity atomically before process creation. O_EXCL
    # fences concurrent callers; O_NOFOLLOW rejects symlink substitution.
    reserve_flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    try:
        reserve_fd = os.open(journal, reserve_flags, 0o600)
    except FileExistsError as exc:
        raise ValueError("execution journal already exists; execution IDs are single-use") from exc
    try:
        os.fsync(reserve_fd)
    finally:
        os.close(reserve_fd)
    try:
        dir_fd = os.open(journal.parent, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except OSError:
        # The file reservation is still exclusive; lack of directory fsync
        # means crash durability is not established, so fail before dispatch.
        raise
    command_sha = _sha(_canonical(list(argv)))
    safe_env = dict(env) if env is not None else None
    if safe_env is not None and any(not isinstance(k, str) or not isinstance(v, str) for k, v in safe_env.items()):
        raise ValueError("env must map strings to strings")

    with tempfile.TemporaryDirectory(prefix="genesis-process-") as tmp:
        stdout_path, stderr_path = Path(tmp) / "stdout", Path(tmp) / "stderr"
        with stdout_path.open("wb") as stdout, stderr_path.open("wb") as stderr:
            started = time.monotonic()
            process = subprocess.Popen(
                list(argv), cwd=str(workdir), env=safe_env,
                stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                shell=False, close_fds=True, start_new_session=True,
            )
            ticks = _proc_start_ticks(process.pid)
            _append_event(journal, "STARTED", {
                "execution_id": execution_id, "pid": process.pid,
                "proc_start_ticks": ticks, "command_sha256": command_sha,
                "cwd": str(workdir), "started_monotonic_ns": time.monotonic_ns(),
            })
            timed_out = False
            try:
                returncode = process.wait(timeout=float(timeout_seconds))
            except subprocess.TimeoutExpired:
                timed_out = True
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                deadline = time.monotonic() + float(terminate_grace_seconds)
                while time.monotonic() < deadline:
                    try:
                        os.killpg(process.pid, 0)
                    except ProcessLookupError:
                        break
                    time.sleep(min(0.02, max(0.0, deadline - time.monotonic())))
                # The leader may exit while a descendant ignores SIGTERM.
                # Kill the whole process group, not just the Popen leader.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                returncode = process.wait()
            stdout.flush()
            stderr.flush()
        out = stdout_path.read_bytes()
        err = stderr_path.read_bytes()
        result = {
            "execution_id": execution_id, "returncode": returncode,
            "timed_out": timed_out, "duration_seconds": round(time.monotonic() - started, 6),
            "stdout_sha256": _sha(out), "stderr_sha256": _sha(err),
            "stdout_bytes": len(out), "stderr_bytes": len(err),
            "stdout": out[:output_limit_bytes].decode("utf-8", errors="replace"),
            "stderr": err[:output_limit_bytes].decode("utf-8", errors="replace"),
            "output_truncated": len(out) > output_limit_bytes or len(err) > output_limit_bytes,
        }
        _append_event(journal, "FINISHED", {
            k: result[k] for k in ("execution_id", "returncode", "timed_out",
                "duration_seconds", "stdout_sha256", "stderr_sha256",
                "stdout_bytes", "stderr_bytes", "output_truncated")
        })
        result["status"] = "FAIL" if timed_out or returncode != 0 else "PASS"
        return result


def register_supervised_worker(
    registry, capability: str, *, command_builder: Callable[[dict], Sequence[str]],
    cwd_builder: Callable[[dict], str | Path], journal_dir: str | Path,
    output_name: str, version: str = "1", timeout_seconds: float = 300,
    env_builder: Callable[[dict], Mapping[str, str]] | None = None,
    output_limit_bytes: int = 4 * 1024 * 1024,
) -> None:
    """Register a trusted host-side process adapter in runtime_v06.WorkerRegistry.

    The worker command is supplied by trusted host code, never by task input
    directly. It must emit one JSON object on stdout. Failed, timed-out,
    truncated or invalid outputs raise NonRetryableWorkerError because the
    process may already have performed side effects. The durable journal is
    separate from Runtime's artifact registry and is not a security sandbox.
    """
    if not callable(getattr(registry, "register_if_absent", None)):
        raise TypeError("registry must implement WorkerRegistry.register_if_absent")
    if not isinstance(capability, str) or not capability.strip():
        raise ValueError("capability is required")
    if not isinstance(output_name, str) or not output_name.strip():
        raise ValueError("output_name is required")
    if not callable(command_builder) or not callable(cwd_builder):
        raise TypeError("trusted command_builder and cwd_builder are required")
    if env_builder is not None and not callable(env_builder):
        raise TypeError("env_builder must be callable")
    journal_root = Path(journal_dir).expanduser().resolve()
    journal_root.mkdir(parents=True, exist_ok=True)
    policy = {"capability": capability, "output_name": output_name,
              "version": version, "timeout_seconds": timeout_seconds,
              "output_limit_bytes": output_limit_bytes}
    effective_version = f"{version}+sha256:{_sha(_canonical(policy))}"

    def worker(inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("supervised process worker inputs must be an object")
        execution_id = inputs.get("execution_id")
        if not isinstance(execution_id, str) or not execution_id.strip():
            raise NonRetryableWorkerError("execution_id_required_for_supervised_process")
        # Do not allow caller-controlled path traversal in journal names.
        safe_id = hashlib.sha256(execution_id.encode("utf-8")).hexdigest()
        journal = journal_root / f"{safe_id}.jsonl"
        try:
            argv = command_builder(dict(inputs))
            cwd = cwd_builder(dict(inputs))
            env = env_builder(dict(inputs)) if env_builder else None
        except Exception as exc:
            raise NonRetryableWorkerError(f"trusted_process_adapter_error:{type(exc).__name__}") from exc
        try:
            receipt = run_process(execution_id=execution_id, argv=argv, cwd=cwd,
                journal_path=journal, timeout_seconds=timeout_seconds,
                env=env, output_limit_bytes=output_limit_bytes)
        except Exception as exc:
            raise NonRetryableWorkerError(
                f"supervised_process_execution_error:{type(exc).__name__}; "
                "execution outcome may be unknown"
            ) from exc
        if receipt.get("status") != "PASS":
            raise NonRetryableWorkerError(
                f"supervised_process_{receipt.get('status')}:{receipt.get('execution_id')}; "
                "side_effect_outcome_is_not_retryable"
            )
        if receipt.get("output_truncated"):
            raise NonRetryableWorkerError("supervised_process_output_truncated")
        try:
            decoded = json.loads(receipt.get("stdout", ""))
        except json.JSONDecodeError as exc:
            raise NonRetryableWorkerError("supervised_process_stdout_not_json") from exc
        if not isinstance(decoded, dict):
            raise NonRetryableWorkerError("supervised_process_output_must_be_json_object")
        return {output_name: decoded}

    if registry.register_if_absent(capability, worker, version=effective_version) is not True:
        raise ValueError(f"refusing to overwrite existing worker capability: {capability}")
