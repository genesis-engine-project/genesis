#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runtime integration tests for the GENESIS isolated worker adapter."""
import hashlib
import json
import os
import tempfile
import textwrap
import unittest
from pathlib import Path

from planner_v06 import ProcessSpec
from runtime_v06 import ArtifactRegistry, ExecutionEngine, NonRetryableWorkerError, WorkerRegistry
from sandbox_worker_adapter_v01 import register_isolated_worker
from media_adapters_v07 import BinaryArtifactStore

IMAGE = "registry.example.invalid/genesis/worker@sha256:" + "a" * 64


def fake_docker(root: Path, *, run_exit=0):
    log = root / "docker.jsonl"
    script = root / "docker"
    script.write_text(textwrap.dedent(f"""\
        #!/usr/bin/env python3
        import json, sys
        from pathlib import Path
        args = sys.argv[1:]
        with open({str(log)!r}, "a", encoding="utf-8") as f:
            f.write(json.dumps(args) + "\\n")
        if args[:1] == ["info"]:
            print("fake-daemon"); raise SystemExit(0)
        if args[:2] == ["image", "inspect"]:
            print(json.dumps([{IMAGE!r}])); raise SystemExit(0)
        if args[:1] == ["inspect"]:
            print("false"); raise SystemExit(0)
        if args[:1] == ["run"]:
            cidfile = args[args.index("--cidfile") + 1]
            Path(cidfile).write_text("f" * 64, encoding="utf-8")
            mount = next(x for i, x in enumerate(args[:-1]) if x == "--mount" for x in [args[i + 1]] if "dst=/output" in x)
            output = mount.split("src=", 1)[1].split(",dst=/output", 1)[0]
            Path(output, "artifact.bin").write_bytes(b"approved")
            print("worker-output"); raise SystemExit({run_exit})
        if args[:1] in (["rm"], ["kill"]): raise SystemExit(0)
        raise SystemExit(2)
    """), encoding="utf-8")
    script.chmod(0o755)
    return script, log


class SandboxWorkerAdapterTests(unittest.TestCase):
    def test_worker_registry_runs_through_container_and_hashes_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"; workspace.mkdir()
            (workspace / "input.txt").write_text("input", encoding="utf-8")
            output_root = root / "outputs"; output_root.mkdir()
            artifact_store = BinaryArtifactStore(root / "binary-store")
            docker, _ = fake_docker(root)
            registry = WorkerRegistry()
            register_isolated_worker(
                registry, "isolated-cap", image=IMAGE, approved_images=[IMAGE],
                workspace_builder=lambda inputs: workspace,
                command_builder=lambda inputs, src, dst: ["python", "-c", "pass"],
                output_root=output_root, output_name="result",
                docker_bin=str(docker), version="sandbox-1", artifact_store=artifact_store,
            )
            result = registry.get("isolated-cap")({"request": "run"})
            payload = result["result"]
            self.assertEqual(payload["status"], "PASS")
            self.assertEqual(payload["files"][0]["path"], "artifact.bin")
            self.assertEqual(payload["files"][0]["sha256"], hashlib.sha256(b"approved").hexdigest())
            self.assertEqual(len(payload["binary_artifacts"]), 1)
            # Verify while the temporary store is still alive; its directory is
            # intentionally scoped to this test and is removed on context exit.
            self.assertTrue(artifact_store.verify(payload["binary_artifacts"][0]))
            self.assertEqual(artifact_store.resolve(payload["binary_artifacts"][0]).read_bytes(), b"approved")
            self.assertTrue(registry.version("isolated-cap").startswith("sandbox-1+sha256:"))
            self.assertFalse(registry.get("isolated-cap").cacheable)

    def test_nonretryable_unknown_stops_runtime_retries_after_one_attempt(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"; workspace.mkdir()
            output_root = root / "outputs"; output_root.mkdir()
            docker, _ = fake_docker(root, run_exit=7)
            registry = WorkerRegistry()
            register_isolated_worker(
                registry, "isolated-cap", image=IMAGE, approved_images=[IMAGE],
                workspace_builder=lambda inputs: workspace,
                command_builder=lambda inputs, src, dst: ["python", "-c", "pass"],
                output_root=output_root, output_name="result",
                docker_bin=str(docker),
            )
            process = ProcessSpec("p", (), ("result",), "isolated-cap")
            engine = ExecutionEngine(None, registry, ArtifactRegistry())
            outcome = engine._run_task(
                "task-1", process, registry.get("isolated-cap"), {}, {}, {},
                max_retries=4,
            )
        self.assertEqual(outcome["status"], "FAILED")
        self.assertEqual(outcome["attempts"], 1)
        self.assertIn("NonRetryableWorkerError", outcome["errors"][0])

    def test_external_output_worker_is_not_reused_from_artifact_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"; workspace.mkdir()
            output_root = root / "outputs"; output_root.mkdir()
            docker, _ = fake_docker(root)
            registry = WorkerRegistry()
            register_isolated_worker(
                registry, "isolated-cap", image=IMAGE, approved_images=[IMAGE],
                workspace_builder=lambda inputs: workspace,
                command_builder=lambda inputs, src, dst: ["python", "-c", "pass"],
                output_root=output_root, output_name="result",
                docker_bin=str(docker), version="v1",
            )
            process = ProcessSpec("p", (), ("result",), "isolated-cap")
            engine = ExecutionEngine(None, registry, ArtifactRegistry())
            first = engine._run_task("task-1", process, registry.get("isolated-cap"),
                                     {}, {}, {"result": {"type": "object"}}, max_retries=0)
            first_value = engine.artifacts.get("result")["value"]
            second = engine._run_task("task-1", process, registry.get("isolated-cap"),
                                      {}, {}, {"result": {"type": "object"}}, max_retries=0)
            second_value = engine.artifacts.get("result")["value"]
        self.assertEqual(first["status"], "ACCEPTED")
        self.assertEqual(second["status"], "ACCEPTED")
        self.assertFalse(first["cache_hit"])
        self.assertFalse(second["cache_hit"])
        self.assertNotEqual(first_value["output_dir"], second_value["output_dir"])

    def test_worker_version_fingerprint_changes_with_sandbox_policy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"; workspace.mkdir()
            output_root = root / "outputs"; output_root.mkdir()
            docker, _ = fake_docker(root)
            first = WorkerRegistry()
            second = WorkerRegistry()
            other_image = "registry.example.invalid/genesis/worker@sha256:" + "b" * 64
            common = dict(
                workspace_builder=lambda inputs: workspace,
                command_builder=lambda inputs, src, dst: ["python", "-c", "pass"],
                output_root=output_root, output_name="result", docker_bin=str(docker),
            )
            register_isolated_worker(first, "isolated-cap", image=IMAGE,
                                     approved_images=[IMAGE], version="v1", **common)
            register_isolated_worker(second, "isolated-cap", image=other_image,
                                     approved_images=[other_image], version="v1", **common)
        self.assertNotEqual(first.version("isolated-cap"), second.version("isolated-cap"))

    def test_existing_capability_cannot_be_silently_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"; workspace.mkdir()
            output_root = root / "outputs"; output_root.mkdir()
            docker, _ = fake_docker(root)
            registry = WorkerRegistry()
            registry.register("isolated-cap", lambda inputs: {"result": {}})
            with self.assertRaises(ValueError):
                register_isolated_worker(
                    registry, "isolated-cap", image=IMAGE, approved_images=[IMAGE],
                    workspace_builder=lambda inputs: workspace,
                    command_builder=lambda inputs, src, dst: ["python", "-c", "pass"],
                    output_root=output_root, output_name="result", docker_bin=str(docker),
                )


    def test_default_container_identity_matches_non_root_host_runner(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"; workspace.mkdir()
            output_root = root / "outputs"; output_root.mkdir()
            docker, log = fake_docker(root)
            registry = WorkerRegistry()
            register_isolated_worker(
                registry, "isolated-cap", image=IMAGE, approved_images=[IMAGE],
                workspace_builder=lambda inputs: workspace,
                command_builder=lambda inputs, src, dst: ["python", "-c", "pass"],
                output_root=output_root, output_name="result", docker_bin=str(docker),
            )
            registry.get("isolated-cap")({"request": "run"})
            calls = [json.loads(line) for line in log.read_text().splitlines()]
        run = next(call for call in calls if call[:1] == ["run"])
        uid = os.getuid() if os.getuid() > 0 else 65532
        gid = os.getgid() if os.getgid() > 0 else 65532
        self.assertEqual(run[run.index("--user") + 1], f"{uid}:{gid}")

    def test_explicit_sandbox_identity_overrides_host_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"; workspace.mkdir()
            output_root = root / "outputs"; output_root.mkdir()
            docker, log = fake_docker(root)
            registry = WorkerRegistry()
            register_isolated_worker(
                registry, "isolated-cap", image=IMAGE, approved_images=[IMAGE],
                workspace_builder=lambda inputs: workspace,
                command_builder=lambda inputs, src, dst: ["python", "-c", "pass"],
                output_root=output_root, output_name="result", docker_bin=str(docker),
                limits={"uid": 12345, "gid": 23456},
            )
            registry.get("isolated-cap")({"request": "run"})
            calls = [json.loads(line) for line in log.read_text().splitlines()]
        run = next(call for call in calls if call[:1] == ["run"])
        self.assertEqual(run[run.index("--user") + 1], "12345:23456")


if __name__ == "__main__":
    unittest.main()
