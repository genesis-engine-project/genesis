#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed Docker execution boundary for untrusted GENESIS workers.

This module is deliberately small and stdlib-only. It never falls back to local
execution: a missing daemon, unpinned image, or failed isolation preflight
blocks the task. A PASS means only that the container command exited zero and
the container was removed; it is not artifact or semantic acceptance.
"""
from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any, Sequence
from uuid import uuid4


_DIGEST_IMAGE = re.compile(r"^[^\s@]+@sha256:[0-9a-f]{64}$")
_MEMORY = re.compile(r"^[1-9][0-9]*(?:[kKmMgG])$")
_CPU = re.compile(r"^(?:[1-9][0-9]*|[0-9]+\.[0-9]+)$")


def _blocked(reason: str, **extra: Any) -> dict:
    return {"status": "BLOCKED", "reason": reason, "execution_started": False, **extra}


def _safe_directory(value: str | Path, field: str) -> Path:
    path = Path(value).expanduser().resolve(strict=True)
    if not path.is_dir():
        raise ValueError(f"{field} must be an existing directory")
    return path


def _validate_request(
    command: Sequence[str], image: str, workspace: str | Path,
    output_dir: str | Path, *, uid: int, gid: int, memory: str,
    cpus: str, pids_limit: int, timeout_seconds: float,
    approved_images: Sequence[str] | None,
) -> tuple[Path, Path]:
    if not isinstance(command, (list, tuple)) or not command:
        raise ValueError("command must be a non-empty argument list")
    if any(not isinstance(part, str) or not part or "\x00" in part for part in command):
        raise ValueError("command arguments must be non-empty strings without NUL")
    if not isinstance(image, str) or not _DIGEST_IMAGE.fullmatch(image):
        raise ValueError("image must be pinned by an immutable sha256 digest")
    if not isinstance(approved_images, (list, tuple)) or not approved_images:
        raise ValueError("approved_images policy must be explicitly supplied")
    if any(not isinstance(item, str) or not _DIGEST_IMAGE.fullmatch(item) for item in approved_images):
        raise ValueError("every approved image must use an immutable sha256 digest")
    if image not in approved_images:
        raise ValueError("image is not in the approved digest allowlist")
    if not isinstance(uid, int) or isinstance(uid, bool) or uid <= 0:
        raise ValueError("container uid must be a non-root positive integer")
    if not isinstance(gid, int) or isinstance(gid, bool) or gid <= 0:
        raise ValueError("container gid must be a non-root positive integer")
    if not isinstance(memory, str) or not _MEMORY.fullmatch(memory):
        raise ValueError("memory must be an explicit positive k/m/g limit")
    if not isinstance(cpus, str) or not _CPU.fullmatch(cpus) or float(cpus) <= 0:
        raise ValueError("cpus must be a positive numeric limit")
    if not isinstance(pids_limit, int) or isinstance(pids_limit, bool) or pids_limit < 1:
        raise ValueError("pids_limit must be a positive integer")
    if (not isinstance(timeout_seconds, (int, float)) or isinstance(timeout_seconds, bool)
            or not math.isfinite(timeout_seconds) or timeout_seconds <= 0):
        raise ValueError("timeout_seconds must be finite and positive")

    source = _safe_directory(workspace, "workspace")
    target = _safe_directory(output_dir, "output_dir")
    if source == target or source in target.parents or target in source.parents:
        raise ValueError("workspace and output_dir must be disjoint directories")
    if "," in str(source) or "," in str(target):
        raise ValueError("workspace/output paths cannot contain commas in Docker --mount syntax")
    return source, target


def run_isolated_worker(
    command: Sequence[str],
    *,
    image: str,
    workspace: str | Path,
    output_dir: str | Path,
    docker_bin: str = "docker",
    uid: int = 65532,
    gid: int = 65532,
    memory: str = "512m",
    cpus: str = "1",
    pids_limit: int = 128,
    timeout_seconds: float = 300,
    stdout_limit: int = 8000,
    approved_images: Sequence[str] | None = None,
) -> dict:
    """Run a worker in a pinned, no-network, read-only-root Docker container.

    Inputs are mounted read-only at /workspace; only output_dir is writable.
    The container gets no host environment, credentials, devices or Docker
    socket. If Docker isolation cannot be established, the task is not run.
    """
    if not isinstance(stdout_limit, int) or isinstance(stdout_limit, bool) or stdout_limit < 1:
        return _blocked("request_rejected:stdout_limit must be a positive integer")
    try:
        source, target = _validate_request(
            command, image, workspace, output_dir, uid=uid, gid=gid,
            memory=memory, cpus=cpus, pids_limit=pids_limit,
            timeout_seconds=timeout_seconds, approved_images=approved_images,
        )
    except (OSError, TypeError, ValueError) as exc:
        return _blocked(f"request_rejected:{exc}")

    executable = shutil.which(docker_bin)
    if executable is None:
        return _blocked("docker_executable_unavailable")

    env = {"PATH": os.defpath, "LANG": "C.UTF-8"}
    try:
        daemon = subprocess.run(
            [executable, "info", "--format", "{{.ServerVersion}}"],
            capture_output=True, text=True, timeout=10, env=env, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return _blocked(f"docker_daemon_unavailable:{type(exc).__name__}")
    if daemon.returncode != 0 or not daemon.stdout.strip():
        return _blocked("docker_daemon_unavailable")

    try:
        inspected = subprocess.run(
            [executable, "image", "inspect", "--format", "{{json .RepoDigests}}", image],
            capture_output=True, text=True, timeout=15, env=env, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return _blocked(f"pinned_image_inspection_unavailable:{type(exc).__name__}")
    if inspected.returncode != 0:
        return _blocked("pinned_image_not_present_locally")
    try:
        repo_digests = json.loads(inspected.stdout)
    except (TypeError, json.JSONDecodeError):
        return _blocked("pinned_image_metadata_invalid")
    if not isinstance(repo_digests, list) or image not in repo_digests:
        return _blocked("pinned_image_digest_not_verified")

    name = f"genesis-worker-{uuid4().hex[:16]}"
    started = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="genesis-sandbox-") as temp:
        cidfile = str(Path(temp) / "container.cid")
        argv = [
            executable, "run",
            "--name", name,
            "--cidfile", cidfile,
            "--pull", "never",
            "--network", "none",
            "--read-only",
            "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges:true",
            "--user", f"{uid}:{gid}",
            "--pids-limit", str(pids_limit),
            "--memory", memory,
            "--memory-swap", memory,
            "--cpus", cpus,
            "--ulimit", "nofile=1024:1024",
            "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=64m",
            "--mount", f"type=bind,src={source},dst=/workspace,readonly",
            "--mount", f"type=bind,src={target},dst=/output",
            "--workdir", "/workspace",
            "--env", "HOME=/tmp",
            "--env", "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
            "--env", "LANG=C.UTF-8",
            "--init",
            "--log-driver", "none",
            "--entrypoint", command[0],
            image,
            *command[1:],
        ]
        execution_started = True
        timed_out = False
        try:
            completed = subprocess.run(
                argv, capture_output=True, text=True, timeout=timeout_seconds,
                env=env, check=False,
            )
            exit_code = completed.returncode
            stdout = completed.stdout[-stdout_limit:]
            stderr = completed.stderr[-stdout_limit:]
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            exit_code = None
            stdout = (exc.stdout or b"").decode("utf-8", "replace")[-stdout_limit:] if isinstance(exc.stdout, bytes) else str(exc.stdout or "")[-stdout_limit:]
            stderr = (exc.stderr or b"").decode("utf-8", "replace")[-stdout_limit:] if isinstance(exc.stderr, bytes) else str(exc.stderr or "")[-stdout_limit:]
            try:
                kill_result = subprocess.run(
                    [executable, "kill", name], capture_output=True, text=True,
                    timeout=10, env=env, check=False,
                )
                kill_status = "PASS" if kill_result.returncode == 0 else "FAIL"
            except (OSError, subprocess.TimeoutExpired):
                kill_status = "UNKNOWN"
        except OSError as exc:
            exit_code = None
            stdout = ""
            stderr = f"{type(exc).__name__}: {exc}"

        # Verify the container is stopped independently before cleanup.
        try:
            state_result = subprocess.run(
                [executable, "inspect", "--format", "{{.State.Running}}", name],
                capture_output=True, text=True, timeout=10, env=env, check=False,
            )
            container_running = state_result.stdout.strip().lower() == "true"
            termination_verified = (
                state_result.returncode == 0
                and state_result.stdout.strip().lower() == "false"
            )
            termination_status = "PASS" if termination_verified else (
                "FAIL" if state_result.returncode == 0 and container_running else "UNKNOWN"
            )
        except (OSError, subprocess.TimeoutExpired):
            container_running = None
            termination_verified = False
            termination_status = "UNKNOWN"

        try:
            cleanup = subprocess.run(
                [executable, "rm", "-f", name],
                capture_output=True, text=True, timeout=15, env=env, check=False,
            )
            cleanup_status = "PASS" if cleanup.returncode == 0 else "FAIL"
        except (OSError, subprocess.TimeoutExpired) as exc:
            cleanup = None
            cleanup_status = "UNKNOWN"
            cleanup_error = type(exc).__name__
        duration = round(time.monotonic() - started, 6)
        result = {
            "schema": "genesis.isolated-worker-result.v0.1",
            "status": "UNKNOWN" if timed_out or exit_code is None or not termination_verified else (
                "PASS" if exit_code == 0 and cleanup_status == "PASS" else "FAIL"
            ),
            "reason": (
                "container_termination_unverified" if not termination_verified else
                "worker_timeout_outcome_unknown" if timed_out else
                "worker_exit_zero" if exit_code == 0 and cleanup_status == "PASS" else
                "worker_or_cleanup_failed"
            ),
            "execution_started": execution_started,
            "container_name": name,
            "container_id": Path(cidfile).read_text(encoding="utf-8").strip() if Path(cidfile).is_file() else None,
            "exit_code": exit_code,
            "timed_out": timed_out,
            "duration_seconds": duration,
            "container_running_before_cleanup": container_running,
            "termination_status": termination_status,
            "termination_verified": termination_verified,
            "kill_status": kill_status if timed_out else "NOT_REQUIRED",
            "cleanup_status": cleanup_status,
            "stdout_tail": stdout,
            "stderr_tail": stderr,
            "isolation": {
                "image": image, "network": "none", "rootfs": "read-only",
                "capabilities": "drop-all", "no_new_privileges": True,
                "uid": uid, "gid": gid, "memory": memory, "cpus": cpus,
                "pids_limit": pids_limit, "workspace": "read-only",
                "output": "writable-only", "host_environment": "not-inherited",
            },
            "limitation": "container exit is not artifact, semantic, or release acceptance",
        }
        if cleanup_status != "PASS":
            result["cleanup_error"] = cleanup_error if "cleanup_error" in locals() else "docker_rm_failed"
        if timed_out or exit_code is None or not termination_verified or cleanup_status != "PASS":
            result["retry_authorized"] = False
        return result
