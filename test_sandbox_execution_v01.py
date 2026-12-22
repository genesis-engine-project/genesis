#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed policy tests for the GENESIS OS/container sandbox boundary."""
import json
import os
import tempfile
import textwrap
import unittest
from pathlib import Path

from sandbox_execution_v01 import run_isolated_worker


IMAGE = "registry.example.invalid/genesis/worker@sha256:" + "a" * 64


class SandboxExecutionV01Tests(unittest.TestCase):
    def fixture(self, root: Path, *, run_exit=0, daemon_exit=0, inspect_digests=None, run_sleep=0,
                running_after_kill=False, rm_exit=0):
        workspace = root / "workspace"
        output = root / "output"
        workspace.mkdir()
        output.mkdir()
        log = root / "docker-args.jsonl"
        script = root / "docker"
        digests = inspect_digests if inspect_digests is not None else [IMAGE]
        script.write_text(textwrap.dedent(f"""\
            #!/usr/bin/env python3
            import json, os, sys, time
            args = sys.argv[1:]
            with open({str(log)!r}, "a", encoding="utf-8") as f:
                f.write(json.dumps(args) + "\\n")
            if args[:1] == ["info"]:
                print("fake-daemon" if {daemon_exit} == 0 else "")
                raise SystemExit({daemon_exit})
            if args[:2] == ["image", "inspect"]:
                print(json.dumps({digests!r}))
                raise SystemExit(0)
            if args[:1] == ["inspect"]:
                print("true" if {running_after_kill} else "false")
                raise SystemExit(0)
            if args[:1] == ["run"]:
                cidfile = args[args.index("--cidfile") + 1]
                with open(cidfile, "w", encoding="utf-8") as f:
                    f.write("f" * 64)
                time.sleep({run_sleep})
                print("worker-output")
                raise SystemExit({run_exit})
            if args[:1] == ["kill"]:
                raise SystemExit(0)
            if args[:1] == ["rm"]:
                raise SystemExit({rm_exit})
            raise SystemExit(2)
        """), encoding="utf-8")
        script.chmod(0o755)
        return workspace, output, script, log

    def test_runs_only_with_pinned_image_and_restrictive_container_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, log = self.fixture(root)
            result = run_isolated_worker(
                ["python", "-c", "print('ok')"], image=IMAGE,
                workspace=workspace, output_dir=output, docker_bin=str(docker), approved_images=[IMAGE],
            )
            calls = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["container_id"], "f" * 64)
        run = next(call for call in calls if call[:1] == ["run"])
        for flag in ["--network", "none", "--read-only", "--cap-drop", "ALL",
                     "--security-opt", "no-new-privileges:true", "--pull", "never",
                     "--pids-limit", "--memory", "--cpus", "--mount"]:
            self.assertIn(flag, run)
        self.assertIn("--entrypoint", run)
        self.assertIn("python", run[run.index("--entrypoint") + 1])
        self.assertIn("--init", run)
        self.assertIn("--user", run)
        self.assertIn("65532:65532", run)

    def test_missing_docker_blocks_without_local_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, _, _ = self.fixture(root)
            result = run_isolated_worker(
                ["true"], image=IMAGE, workspace=workspace, output_dir=output,
                docker_bin=str(root / "missing-docker"), approved_images=[IMAGE],
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["execution_started"])

    def test_unpinned_image_is_rejected_before_daemon_use(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, log = self.fixture(root)
            result = run_isolated_worker(
                ["true"], image="python:3.12", workspace=workspace,
                output_dir=output, docker_bin=str(docker), approved_images=[IMAGE],
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("digest", result["reason"])
        self.assertFalse(log.exists())

    def test_pinned_but_unapproved_image_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, _ = self.fixture(root)
            other = "registry.example.invalid/genesis/other@sha256:" + "b" * 64
            result = run_isolated_worker(
                ["true"], image=IMAGE, workspace=workspace, output_dir=output,
                docker_bin=str(docker), approved_images=[other],
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("allowlist", result["reason"])

    def test_wrong_local_digest_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, _ = self.fixture(root, inspect_digests=["registry.example.invalid/other@sha256:" + "b" * 64])
            result = run_isolated_worker(
                ["true"], image=IMAGE, workspace=workspace,
                output_dir=output, docker_bin=str(docker), approved_images=[IMAGE],
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["reason"], "pinned_image_digest_not_verified")

    def test_non_root_and_disjoint_workspace_are_mandatory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, _ = self.fixture(root)
            root_user = run_isolated_worker(
                ["true"], image=IMAGE, workspace=workspace, output_dir=output,
                docker_bin=str(docker), uid=0, approved_images=[IMAGE],
            )
            nested = run_isolated_worker(
                ["true"], image=IMAGE, workspace=workspace, output_dir=workspace / "out",
                docker_bin=str(docker), approved_images=[IMAGE],
            )
        self.assertEqual(root_user["status"], "BLOCKED")
        self.assertEqual(nested["status"], "BLOCKED")

    def test_timeout_is_unknown_and_never_authorizes_retry(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, log = self.fixture(root, run_sleep=0.2)
            result = run_isolated_worker(
                ["sleep", "10"], image=IMAGE, workspace=workspace,
                output_dir=output, docker_bin=str(docker), timeout_seconds=0.02, approved_images=[IMAGE],
            )
            calls = [json.loads(line) for line in log.read_text().splitlines()]
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertFalse(result["retry_authorized"])
        self.assertIn(["kill", result["container_name"]], calls)

    def test_timeout_requires_independent_confirmation_container_stopped(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, _ = self.fixture(
                root, run_sleep=0.2, running_after_kill=True
            )
            result = run_isolated_worker(
                ["sleep", "10"], image=IMAGE, workspace=workspace,
                output_dir=output, docker_bin=str(docker), timeout_seconds=0.02,
                approved_images=[IMAGE],
            )
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["termination_status"], "FAIL")
        self.assertFalse(result["termination_verified"])
        self.assertFalse(result["retry_authorized"])

    def test_nonzero_worker_exit_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, _ = self.fixture(root, run_exit=7)
            result = run_isolated_worker(
                ["false"], image=IMAGE, workspace=workspace,
                output_dir=output, docker_bin=str(docker), approved_images=[IMAGE],
            )
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["exit_code"], 7)


    def test_non_finite_timeout_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, log = self.fixture(root)
            result = run_isolated_worker(
                ["true"], image=IMAGE, workspace=workspace, output_dir=output,
                docker_bin=str(docker), approved_images=[IMAGE], timeout_seconds=float("nan"),
            )
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["execution_started"])
        self.assertFalse(log.exists())

    def test_cleanup_failure_never_reports_pass_or_retry_authorization(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace, output, docker, _ = self.fixture(root, rm_exit=17)
            result = run_isolated_worker(
                ["true"], image=IMAGE, workspace=workspace, output_dir=output,
                docker_bin=str(docker), approved_images=[IMAGE],
            )
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["cleanup_status"], "FAIL")
        self.assertFalse(result["retry_authorized"])


if __name__ == "__main__":
    unittest.main()
