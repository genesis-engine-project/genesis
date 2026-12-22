#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bind the fail-closed container runner into GENESIS WorkerRegistry v0.6."""
from __future__ import annotations

import hashlib
import json
import os
import re
import stat
import tempfile
from pathlib import Path
from typing import Callable, Mapping, Sequence

from runtime_v06 import NonRetryableWorkerError
from sandbox_execution_v01 import run_isolated_worker


def _output_manifest(root: Path) -> list[dict]:
    files = []
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise NonRetryableWorkerError(f"worker produced a symlink: {path.relative_to(root)}")
        if path.is_dir():
            continue
        if not path.is_file() or not stat.S_ISREG(path.stat().st_mode):
            raise NonRetryableWorkerError(f"worker produced a non-regular output: {path.relative_to(root)}")
        relative = path.relative_to(root).as_posix()
        if relative.startswith("../") or relative.startswith("/"):
            raise NonRetryableWorkerError("worker output path escaped output directory")
        digest = hashlib.sha256()
        size = 0
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
                size += len(chunk)
        files.append({"path": relative, "size_bytes": size, "sha256": digest.hexdigest()})
    return files


def register_isolated_worker(
    registry,
    capability: str,
    *,
    image: str,
    approved_images: Sequence[str],
    workspace_builder: Callable[[dict], str | Path],
    command_builder: Callable[[dict, Path, Path], Sequence[str]],
    output_root: str | Path,
    output_name: str,
    version: str = "1",
    docker_bin: str = "docker",
    limits: Mapping | None = None,
    require_outputs: bool = True,
    artifact_store=None,
) -> None:
    """Register a worker whose side effects can occur only inside the Docker boundary.

    The builders are trusted host-side adapters. The worker's declared output is
    a content-hashed manifest of files written into a fresh output directory.
    UNKNOWN/FAIL/BLOCKED execution raises NonRetryableWorkerError so runtime_v06
    stops retrying after one attempt.
    """
    if not callable(getattr(registry, "register_if_absent", None)) or not callable(getattr(registry, "get", None)):
        raise TypeError("registry must implement atomic WorkerRegistry.register_if_absent/get")
    if registry.get(capability) is not None:
        raise ValueError(f"refusing to overwrite existing worker capability: {capability}")
    if not callable(workspace_builder) or not callable(command_builder):
        raise ValueError("trusted workspace_builder and command_builder are required")
    if not isinstance(output_name, str) or not output_name.strip():
        raise ValueError("output_name is required")
    digest_pattern = re.compile(r"^[^\s@]+@sha256:[0-9a-f]{64}$")
    if not isinstance(approved_images, (list, tuple)) or not approved_images:
        raise ValueError("an explicit approved image digest allowlist is required")
    if not isinstance(image, str) or not digest_pattern.fullmatch(image):
        raise ValueError("selected image must use an immutable sha256 digest")
    if any(not isinstance(item, str) or not digest_pattern.fullmatch(item) for item in approved_images):
        raise ValueError("approved image allowlist contains a non-digest reference")
    if image not in approved_images:
        raise ValueError("selected image is not in the approved digest allowlist")
    if not isinstance(version, str) or not version.strip():
        raise ValueError("worker version is required")
    if not isinstance(require_outputs, bool):
        raise TypeError("require_outputs must be boolean")
    if not isinstance(limits or {}, Mapping):
        raise TypeError("limits must be a mapping")
    allowed_limits = {"uid", "gid", "memory", "cpus", "pids_limit", "timeout_seconds", "stdout_limit"}
    unknown = set(limits or {}) - allowed_limits
    if unknown:
        raise ValueError("unsupported sandbox limits: " + ", ".join(sorted(unknown)))

    root = Path(output_root).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    if artifact_store is not None and not callable(getattr(artifact_store, "put_file", None)):
        raise TypeError("artifact_store must implement put_file")
    store_root = str(Path(artifact_store.root).resolve()) if artifact_store is not None else None
    fixed_limits = dict(limits or {})
    # Bind the default container identity to the non-root host runner identity.
    # Otherwise tempfile.mkdtemp() creates owner-only output directories that
    # UID 65532 cannot write, and private workspaces may be unreadable. Callers
    # can still supply an explicit least-privilege uid/gid in limits.
    host_uid = os.getuid() if callable(getattr(os, "getuid", None)) else 0
    host_gid = os.getgid() if callable(getattr(os, "getgid", None)) else 0
    fixed_limits.setdefault("uid", host_uid if host_uid > 0 else 65532)
    fixed_limits.setdefault("gid", host_gid if host_gid > 0 else 65532)
    policy = {
        "caller_version": version, "image": image,
        "approved_images": sorted(set(approved_images)),
        "output_root": str(root), "artifact_store_root": store_root, "limits": fixed_limits,
        "require_outputs": require_outputs,
    }
    try:
        policy_bytes = json.dumps(policy, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError(f"sandbox policy must be JSON-serializable: {exc}") from exc
    policy_sha256 = hashlib.sha256(policy_bytes).hexdigest()
    effective_version = f"{version}+sha256:{policy_sha256}"

    def worker(inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("isolated worker inputs must be an object")
        workspace = Path(workspace_builder(dict(inputs))).expanduser().resolve(strict=True)
        if not workspace.is_dir():
            raise NonRetryableWorkerError("workspace_builder did not return a directory")
        output_dir = Path(tempfile.mkdtemp(prefix="genesis-worker-", dir=root)).resolve(strict=True)
        command = command_builder(dict(inputs), workspace, output_dir)
        result = run_isolated_worker(
            command, image=image, approved_images=approved_images,
            workspace=workspace, output_dir=output_dir, docker_bin=docker_bin,
            **fixed_limits,
        )
        if result.get("status") != "PASS":
            raise NonRetryableWorkerError(
                f"isolated execution {result.get('status')}: {result.get('reason')}; "
                f"retry_authorized={result.get('retry_authorized', False)}; output_dir={output_dir}"
            )
        try:
            files = _output_manifest(output_dir)
        except NonRetryableWorkerError:
            raise
        if require_outputs and not files:
            raise NonRetryableWorkerError(f"isolated worker produced no output files: {output_dir}")
        binary_artifacts = []
        if artifact_store is not None:
            for item in files:
                descriptor = artifact_store.put_file(
                    output_dir / item["path"], artifact_type="isolated-worker-output",
                    producer=f"isolated-worker:{capability}",
                    inputs={"sandbox_policy_sha256": policy_sha256},
                )
                if descriptor.get("sha256") != item["sha256"]:
                    raise NonRetryableWorkerError("binary artifact store digest differs from sandbox output manifest")
                binary_artifacts.append(descriptor)
        return {
            output_name: {
                "schema": "genesis.isolated-worker-output.v0.1",
                "status": "PASS", "sandbox_policy_sha256": policy_sha256,
                "worker_version": effective_version,
                "output_dir": str(output_dir),
                "execution": result,
                "files": files, "binary_artifacts": binary_artifacts,
            }
        }

    worker.cacheable = False  # output_dir is external file state; do not cache a stale path manifest
    if registry.register_if_absent(capability, worker, version=effective_version) is not True:
        raise ValueError(f"worker capability was claimed concurrently: {capability}")
    if registry.get(capability) is not worker:
        raise RuntimeError("registry did not retain the isolated worker callable")
