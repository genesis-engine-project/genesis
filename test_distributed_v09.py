#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.9 — distributed queue, lease, visual QA and release gate tests."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
from datetime import datetime, timezone
import unittest
from pathlib import Path

from distributed_v09 import (
    TERMINAL_EXIT_CODES,
    TERMINAL_EXIT_TIMEOUT,
    DistributedStore,
    DistributedWorker,
    terminal_exit_code,
)
from engine_v0_2 import digest
from operator_space_v06 import GoalSpec
from planner_v06 import DAGPlanner, ProcessCatalog, ProcessSpec
from runtime_v06 import WorkerRegistry

REPO = Path(__file__).resolve().parent
FFMPEG_AVAILABLE = shutil.which("ffmpeg") is not None
EVENT_LOG = None  # set by helpers


def plan_for(nodes: list[ProcessSpec], outputs: tuple[str, ...],
             goal_id: str, *, acceptance: dict | None = None) -> dict:
    catalog = ProcessCatalog()
    for node in nodes:
        catalog.upsert(node, "test fixture")
    goal = GoalSpec(goal_id, outputs)
    plan = DAGPlanner(catalog).plan(goal, {node.capability for node in nodes})
    plan["acceptance_criteria"] = dict(acceptance or {})
    return plan


def run_subprocess_workers(store_root: Path, count: int, *, timeout: float = 90.0,
                           media: bool = False) -> list[dict]:
    env = dict(os.environ)
    if media:
        env["GENESIS_FIXTURE_FFMPEG"] = "1"
    processes = []
    for index in range(count):
        processes.append(subprocess.Popen(
            [
                sys.executable, str(REPO / "distributed_v09.py"),
                "--store", str(store_root),
                "--owner", f"w{index}",
                "--module", "distributed_fixtures_v09",
                "--ttl", "10",
                "--timeout", str(int(timeout)),
            ],
            cwd=str(REPO), env=env,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        ))
    results = []
    for process in processes:
        stdout, stderr = process.communicate(timeout=timeout + 30)
        if process.returncode != 0:
            raise AssertionError(f"worker failed: {stderr[-1000:]}")
        results.append(json.loads(stdout))
    return results


def events_of(store: DistributedStore, name: str) -> list[dict]:
    return [e for e in store.journal() if e["event"] == name]


class EnqueuePlanContractTests(unittest.TestCase):
    """CD-11 / issue #65: never claim an ignored plan row was enqueued."""

    def test_identical_replay_is_idempotent_and_reports_zero_insertions(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            plan = plan_for(
                [ProcessSpec("same", (), ("x",), "fixture.a")], ("x",), "same-plan",
                acceptance={"x": {"type": "object"}},
            )
            self.assertEqual(store.enqueue_plan(plan)["enqueued"], 1)
            replay = store.enqueue_plan(plan)
            self.assertEqual(replay["enqueued"], 0)
            events = events_of(store, "TASK_ENQUEUED")
            self.assertEqual(len(events), 1)

    def test_changed_acceptance_contract_is_rejected_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            original = plan_for(
                [ProcessSpec("same", (), ("x",), "fixture.a")], ("x",), "original",
                acceptance={"x": {"type": "object"}},
            )
            changed = plan_for(
                [ProcessSpec("same", (), ("x",), "fixture.a")], ("x",), "changed",
                acceptance={"x": {"type": "string"}},
            )
            self.assertEqual(store.enqueue_plan(original)["enqueued"], 1)
            with self.assertRaisesRegex(ValueError, "different plan contract"):
                store.enqueue_plan(changed)
            with sqlite3.connect(str(Path(tmp) / "state.db")) as conn:
                row = conn.execute(
                    "SELECT acceptance FROM tasks WHERE process_id='same'"
                ).fetchone()
            self.assertEqual(json.loads(row[0]), {"x": {"type": "object"}})
            self.assertEqual(len(events_of(store, "TASK_ENQUEUED")), 1)

    def test_mixed_plan_rolls_back_new_rows_on_contract_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            original = plan_for(
                [ProcessSpec("existing", (), ("x",), "fixture.a")], ("x",), "first",
            )
            self.assertEqual(store.enqueue_plan(original)["enqueued"], 1)
            mixed = plan_for(
                [
                    ProcessSpec("new", (), ("y",), "fixture.a"),
                    ProcessSpec("existing", (), ("x",), "fixture.a"),
                ], ("x", "y"), "mixed",
                acceptance={"x": {"type": "string"}},
            )
            # The existing process receives a changed acceptance contract;
            # no newly staged row may survive this conflict.
            with self.assertRaisesRegex(ValueError, "different plan contract"):
                store.enqueue_plan(mixed)
            with sqlite3.connect(str(Path(tmp) / "state.db")) as conn:
                self.assertIsNone(conn.execute(
                    "SELECT process_id FROM tasks WHERE process_id='new'"
                ).fetchone())
                self.assertEqual(conn.execute(
                    "SELECT status FROM tasks WHERE process_id='existing'"
                ).fetchone()[0], "QUEUED")


class DistributedQueueLeaseTests(unittest.TestCase):
    def test_claim_contention_has_exactly_one_winner(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "solo",
            ))
            winners = []
            barrier = threading.Barrier(6)
            stores = [DistributedStore(tmp) for _ in range(6)]

            def contender(index: int) -> None:
                barrier.wait()
                task = stores[index].claim(f"c{index}", ttl_seconds=5)
                if task is not None:
                    winners.append((index, task["task_id"]))

            threads = [threading.Thread(target=contender, args=(i,))
                       for i in range(6)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join()
            self.assertEqual(len(winners), 1)
            self.assertEqual(winners[0][1], "solo")
            claimed = events_of(store, "TASK_CLAIMED")
            self.assertEqual(len(claimed), 1)


    def test_claim_capability_token_is_required_for_mutations(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "claim-token",
            ))
            task = store.claim("worker", ttl_seconds=30)
            self.assertIsNotNone(task)
            self.assertFalse(store.heartbeat("solo", "worker", 30))
            self.assertFalse(store.complete("solo", "worker", {"x1": {"kind": "forged"}}))
            self.assertFalse(store.fail("solo", "worker", "forged"))
            self.assertTrue(store.complete(
                "solo", "worker", {"x1": {"kind": "valid"}},
                claim_token=task["claim_token"],
            ))

    def test_claim_rejects_non_finite_lease_duration(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            for value in (float("nan"), float("inf"), True, 0, -1):
                with self.subTest(value=value):
                    with self.assertRaises(ValueError):
                        store.claim("worker", ttl_seconds=value)


    def test_multiprocess_workers_execute_every_task_exactly_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [
                    ProcessSpec("a1", (), ("x1",), "fixture.a"),
                    ProcessSpec("a2", (), ("x2",), "fixture.x2"),
                    ProcessSpec("mix", ("x1", "x2"), ("final",), "fixture.b"),
                ],
                ("final",), "multiprocess",
            ))
            run_subprocess_workers(Path(tmp), count=3)
            state = store.await_terminal(timeout=90)
            self.assertEqual(state["final"], "ACCEPTED", state)
            self.assertEqual(state["done"], 3)
            for task in ("a1", "a2", "mix"):
                completions = [
                    e for e in events_of(store, "TASK_COMPLETED")
                    if e["fields"]["task_id"] == task
                ]
                self.assertEqual(len(completions), 1, task)
            rejected = events_of(store, "TASK_COMPLETION_REJECTED")
            self.assertEqual(rejected, [])
            self.assertEqual(store.verify_integrity(), [])
            final = store.get_value("final")["value"]
            self.assertEqual(final["scenes"], 3)
            owners = {e["fields"]["owner"] for e in events_of(store, "TASK_CLAIMED")}
            self.assertTrue(len(owners) >= 1)

    def test_expired_lease_requires_independent_not_executed_proof(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "lease",
            ))
            first = store.claim("ghost", ttl_seconds=0.3)
            self.assertIsNotNone(first)
            import time as time_module
            time_module.sleep(0.6)

            blocked = store.run_state()
            self.assertEqual(blocked["final"], "BLOCKED", blocked)
            self.assertEqual(blocked["supervision_required"], ["solo"])
            self.assertIsNone(store.claim("w2", ttl_seconds=30))

            observed_at = datetime.now(timezone.utc)
            observation = {
                "execution_id": "solo:1", "worker_id": "ghost", "attempt": 1,
                "outcome": "NOT_EXECUTED", "observer_id": "independent-witness",
                "observed_at": observed_at.isoformat().replace("+00:00", "Z"),
                "evidence_sha256": "a" * 64,
            }
            authorized = store.authorize_failover(
                "solo", observation, policy={"allow_retry": True},
                evidence_verifier=lambda _: True, now=observed_at,
            )
            self.assertEqual(authorized["status"], "PASS", authorized)
            self.assertEqual(authorized["queue_status"], "QUEUED")
            second = store.claim("w2", ttl_seconds=30)
            self.assertIsNotNone(second)
            self.assertEqual(second["task_id"], "solo")
            self.assertEqual(second["attempt"], 2)
            self.assertFalse(second["takeover"])
            self.assertTrue(store.complete("solo", "w2", {"x1": {"kind": "layout"}}, claim_token=second["claim_token"]))
            self.assertFalse(store.complete("solo", "ghost", {"x1": {}}, claim_token=first["claim_token"]))
            self.assertEqual(
                [e for e in events_of(store, "TASK_COMPLETION_REJECTED")][0]
                ["fields"]["owner"], "ghost",
            )
            self.assertEqual(store.run_state()["final"], "ACCEPTED")
            self.assertEqual(len(events_of(store, "TASK_FAILOVER_AUTHORIZED")), 1)

    def test_expired_lease_without_or_with_unknown_outcome_never_requeues(self):
        for outcome in (None, "UNKNOWN", "EXECUTED"):
            with self.subTest(outcome=outcome), tempfile.TemporaryDirectory() as tmp:
                store = DistributedStore(tmp)
                store.enqueue_plan(plan_for(
                    [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "lease",
                ))
                first = store.claim("ghost", ttl_seconds=0.2)
                self.assertIsNotNone(first)
                import time as time_module
                time_module.sleep(0.3)
                observed_at = datetime.now(timezone.utc)
                observation = None if outcome is None else {
                    "execution_id": "solo:1", "worker_id": "ghost", "attempt": 1,
                    "outcome": outcome, "observer_id": "independent-witness",
                    "observed_at": observed_at.isoformat().replace("+00:00", "Z"),
                    "evidence_sha256": "b" * 64,
                }
                result = store.authorize_failover(
                    "solo", observation, policy={"allow_retry": True},
                    evidence_verifier=lambda _: True, now=observed_at,
                )
                self.assertNotEqual(result.get("decision"), "RETRY_ALLOWED", result)
                self.assertIsNone(store.claim("w2", ttl_seconds=30))
                self.assertEqual(store.run_state()["final"], "BLOCKED")

    def test_foreign_and_stale_completions_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "guard",
            ))
            task = store.claim("w1", ttl_seconds=60)
            self.assertIsNotNone(task)
            self.assertFalse(store.complete("solo", "w2", {"x1": {"kind": "x"}}, claim_token=task["claim_token"]))
            self.assertFalse(store.fail("solo", "w2", "intrusion", claim_token=task["claim_token"]))
            self.assertTrue(store.complete("solo", "w1", {"x1": {"kind": "x"}}, claim_token=task["claim_token"]))
            self.assertEqual(store.run_state()["final"], "ACCEPTED")


    def test_same_owner_stale_process_cannot_publish_after_reclaim(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "fencing",
            ))
            old_claim = store.claim("reused-worker-id", ttl_seconds=0.2)
            self.assertIsNotNone(old_claim)
            import time as time_module
            time_module.sleep(0.3)
            observed_at = datetime.now(timezone.utc)
            observation = {
                "execution_id": "solo:1", "worker_id": "reused-worker-id", "attempt": 1,
                "outcome": "NOT_EXECUTED", "observer_id": "independent-witness",
                "observed_at": observed_at.isoformat().replace("+00:00", "Z"),
                "evidence_sha256": "c" * 64,
            }
            decision = store.authorize_failover(
                "solo", observation, policy={"allow_retry": True},
                evidence_verifier=lambda _: True, now=observed_at,
            )
            self.assertEqual(decision["decision"], "RETRY_ALLOWED", decision)
            new_claim = store.claim("reused-worker-id", ttl_seconds=30)
            self.assertIsNotNone(new_claim)
            self.assertNotEqual(old_claim["claim_token"], new_claim["claim_token"])
            stale_publish = store.complete(
                "solo", "reused-worker-id", {"x1": {"kind": "stale"}},
                claim_token=old_claim["claim_token"],
            )
            self.assertFalse(stale_publish)
            self.assertTrue(store.complete(
                "solo", "reused-worker-id", {"x1": {"kind": "fresh"}},
                claim_token=new_claim["claim_token"],
            ))
            self.assertEqual(store.get_value("x1")["value"], {"kind": "fresh"})

    def test_bounded_failure_blocks_dependents_and_is_recorded(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [
                    ProcessSpec("f1", (), ("y",), "fixture.fail"),
                    ProcessSpec("f2", ("y",), ("out",), "fixture.b"),
                ],
                ("out",), "failure",
            ), max_attempts=2)
            from distributed_fixtures_v09 import fixture_worker_fail
            registry = WorkerRegistry()
            registry.register("fixture.fail", fixture_worker_fail, version="1")
            worker = DistributedWorker("local", store, registry)
            state = worker.run_until_terminal(timeout=60)
            self.assertEqual(state["final"], "BLOCKED", state)
            self.assertEqual(state["failed"], 0)
            self.assertEqual(state["queued"], 1)
            self.assertEqual(state["stale_running"], ["f1"])
            self.assertEqual(len(events_of(store, "TASK_FAILURE_REPORTED")), 1)
            self.assertEqual(len(events_of(store, "TASK_REQUEUED")), 0)
            self.assertEqual(len(events_of(store, "TASK_FAILED_FINAL")), 0)
            manifest = store.build_release_manifest("failure", ["out"])
            self.assertEqual(manifest["status"], "REJECTED")
            self.assertTrue(any(
                "not produced" in item for item in manifest["failures"]
            ))

    def test_release_gate_is_fail_closed_and_verifies_hashes(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"story": "one two three"})
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "gate",
            ))
            task = store.claim("w1", ttl_seconds=60)
            self.assertTrue(store.complete(
                task["task_id"], "w1", {"x1": {"kind": "layout"}},
                claim_token=task["claim_token"],
            ))
            manifest = store.build_release_manifest("gate", ["x1"])
            self.assertEqual(manifest["status"], "RELEASED", manifest)
            body = {k: v for k, v in manifest.items() if k != "manifest_sha256"}
            self.assertEqual(manifest["manifest_sha256"], digest(body))

            # A missing output must block the release.
            missing = store.build_release_manifest("gate", ["x1", "ghost"])
            self.assertEqual(missing["status"], "REJECTED")

            # Tampering must be detected by recomputed record hashes.
            db = sqlite3.connect(str(Path(tmp) / "state.db"))
            try:
                db.execute("UPDATE artifacts SET value='{\"kind\": \"evil\"}'"
                           " WHERE name='x1'")
                db.commit()
            finally:
                db.close()
            tampered = store.build_release_manifest("gate", ["x1"])
            self.assertEqual(tampered["status"], "REJECTED")
            self.assertTrue(any(
                "hash mismatch" in item for item in tampered["failures"]
            ))

    def test_heartbeat_extends_only_own_live_lease(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "beat",
            ))
            task = store.claim("w1", ttl_seconds=30)
            self.assertIsNotNone(task)
            self.assertTrue(store.heartbeat("solo", "w1", 30, claim_token=task["claim_token"]))
            self.assertFalse(store.heartbeat("solo", "intruder", 30, claim_token=task["claim_token"]))
            self.assertFalse(store.heartbeat("missing-task", "w1", 30))

    def test_expired_worker_cannot_revive_or_abandon_lease(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "expired",
            ))
            self.assertIsNotNone(store.claim("w1", ttl_seconds=0.15))
            import time as time_module
            time_module.sleep(0.25)
            self.assertFalse(store.heartbeat("solo", "w1", 30))
            self.assertFalse(store.abandon("solo", "w1", "late release"))
            self.assertIsNone(store.claim("w2", ttl_seconds=30))
            self.assertEqual(store.run_state()["final"], "BLOCKED")


    @unittest.skipUnless(FFMPEG_AVAILABLE, "ffmpeg is not installed")
    def test_release_requires_explicit_qa_for_named_critical_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"video": {"schema": "GENESIS-BINARY-ARTIFACT-1", "uri": "file:///video.mp4", "sha256": "b" * 64, "artifact_id": "b" * 64}})
            video = store.get_value("video")
            subject_id = video["value"]["artifact_id"]
            missing = store.build_release_manifest(
                "qa-missing", ["video", "video_qa"],
                required_qa_outputs=["video_qa"], qa_subjects={"video_qa": "video"},
            )
            self.assertEqual(missing["status"], "REJECTED")
            self.assertTrue(any("required output not produced: video_qa" in item
                                for item in missing["failures"]))

            store.seed_artifacts({"video_qa": {"status": "FAIL", "reason": "black frames",
                                               "artifact_id": subject_id,
                                               "artifact_sha256": "b" * 64}})
            failed = store.build_release_manifest(
                "qa-failed", ["video", "video_qa"],
                required_qa_outputs=["video_qa"], qa_subjects={"video_qa": "video"},
            )
            self.assertEqual(failed["status"], "REJECTED")

            store.seed_artifacts({"video_qa": {"status": "PASS", "checks": ["decode", "duration"],
                                               "artifact_id": subject_id,
                                               "artifact_sha256": "b" * 64}})
            passed = store.build_release_manifest(
                "qa-passed", ["video", "video_qa"],
                required_qa_outputs=["video_qa"], qa_subjects={"video_qa": "video"},
            )
            self.assertEqual(passed["status"], "RELEASED", passed)

    def test_release_qa_attestation_must_bind_exact_subject_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"video": {"schema": "GENESIS-BINARY-ARTIFACT-1", "sha256": "b" * 64, "artifact_id": "b" * 64}})
            video = store.get_value("video")
            store.seed_artifacts({"visual_qa": {
                "status": "PASS", "artifact_id": video["value"]["artifact_id"],
                "artifact_sha256": "a" * 64,
            }})
            rejected = store.build_release_manifest(
                "qa-wrong-digest", ["video", "visual_qa"],
                required_qa_outputs=["visual_qa"],
                qa_subjects={"visual_qa": "video"},
            )
            self.assertEqual(rejected["status"], "REJECTED")
            self.assertTrue(any("subject digest mismatch" in item for item in rejected["failures"]))

    def test_release_qa_missing_subject_is_rejected_without_exception(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"visual_qa": {
                "status": "PASS", "artifact_id": "missing-video",
                "artifact_sha256": "a" * 64,
            }})
            manifest = store.build_release_manifest(
                "qa-missing-subject", ["video", "visual_qa"],
                required_qa_outputs=["visual_qa"], qa_subjects={"visual_qa": "video"},
            )
        self.assertEqual(manifest["status"], "REJECTED")
        self.assertTrue(any("required qa subject unavailable" in item for item in manifest["failures"]))

    def test_required_qa_cannot_be_silently_disabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            with self.assertRaisesRegex(ValueError, "require_qa_pass=True"):
                store.build_release_manifest(
                    "qa-disabled", ["video"], require_qa_pass=False,
                    required_qa_outputs=["video"], qa_subjects={"video": "video"},
                )

    def test_release_qa_requires_explicit_subject_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.seed_artifacts({"video": {"schema": "GENESIS-BINARY-ARTIFACT-1", "sha256": "b" * 64, "artifact_id": "b" * 64}})
            video = store.get_value("video")
            store.seed_artifacts({"visual_qa": {"status": "PASS",
                                                "artifact_id": video["artifact_id"],
                                                "artifact_sha256": "b" * 64}})
            with self.assertRaisesRegex(ValueError, "qa_subjects"):
                store.build_release_manifest(
                    "qa-no-subject", ["video", "visual_qa"],
                    required_qa_outputs=["visual_qa"],
                )
    def test_release_qa_requirements_must_reference_required_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            with self.assertRaisesRegex(ValueError, "included in required_outputs"):
                store.build_release_manifest(
                    "bad-qa-contract", ["video"], required_qa_outputs=["audio"],
                )


class VisualQAAndMediaPipelineTests(unittest.TestCase):
    def _render(self, tmp: Path, source: str) -> Path:
        target = tmp / f"{source.replace('=', '_').replace(':', '_')}.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", source,
             "-t", "1", "-pix_fmt", "yuv420p", str(target)],
            check=True, capture_output=True,
        )
        return target

    def test_ppm_parser_reads_handmade_frame(self):
        from visual_qa_v09 import frame_metrics, parse_ppm
        width, height = 4, 2
        pixels = bytes([255, 0, 0] * 4 + [0, 255, 0] * 4)
        header = f"P6\n{width} {height}\n255\n".encode("ascii")
        with tempfile.TemporaryDirectory() as tmp:
            ppm = Path(tmp) / "f.ppm"
            ppm.write_bytes(header + pixels)
            parsed_width, parsed_height, parsed_pixels = parse_ppm(ppm)
        self.assertEqual((parsed_width, parsed_height), (width, height))
        self.assertEqual(parsed_pixels, pixels)
        metrics = frame_metrics(parsed_pixels)
        # 4 red pixels (luma 54.213) + 4 green pixels (luma 182.376)
        self.assertAlmostEqual(metrics["mean_luma"], 118.294, delta=0.01)

    @unittest.skipUnless(FFMPEG_AVAILABLE, "ffmpeg is not installed")
    def test_moving_picture_passes_black_and_flat_fail(self):
        from visual_qa_v09 import verify_visual
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            live = verify_visual(self._render(tmp, "testsrc2=size=64x48:rate=8"),
                                 sample_fps=8.0)
            self.assertEqual(live["status"], "PASS", live)
            self.assertGreater(live["metrics"]["motion_max_pixel_diff"], 1.0)

            black = verify_visual(self._render(tmp, "color=black:size=64x48"),
                                  sample_fps=8.0)
            self.assertEqual(black["status"], "FAIL", black)
            self.assertIn("all_black_frames", black["failures"])
            self.assertIn("no_motion_detected", black["failures"])

            flat = verify_visual(self._render(tmp, "color=gray:size=64x48"),
                                 sample_fps=8.0)
            self.assertEqual(flat["status"], "FAIL", flat)
            self.assertIn("all_flat_blank_frames", flat["failures"])

            broken = tmp / "broken.mp4"
            broken.write_bytes(b"this is not a video")
            invalid = verify_visual(broken)
            self.assertEqual(invalid["status"], "FAIL", invalid)
            self.assertTrue(any(
                item.startswith(("structural:", "frame_extraction_failed:"))
                for item in invalid["failures"]
            ))

    @unittest.skipUnless(FFMPEG_AVAILABLE, "ffmpeg is not installed")
    def test_end_to_end_distributed_pipeline_with_visual_qa_and_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            catalog = ProcessCatalog()
            catalog.upsert(ProcessSpec("render", ("filename",), ("video",),
                                       "media.video.render"), "e2e media")
            catalog.upsert(ProcessSpec("qa", ("video",), ("visual_qa",),
                                       "media.qa.visual"), "e2e media")
            goal = GoalSpec("visual-release", ("visual_qa",))
            plan = DAGPlanner(catalog).plan(
                goal, {"media.video.render", "media.qa.visual"},
                initial_artifacts=("filename",),
            )
            plan["acceptance_criteria"] = {
                "visual_qa": {"type": "object",
                              "required_keys": ["status", "artifact_sha256"]},
            }
            store = DistributedStore(tmp)
            store.seed_artifacts({"filename": "clip.mp4"})
            store.enqueue_plan(plan)
            run_subprocess_workers(tmp, count=2, media=True)
            state = store.await_terminal(timeout=120)
            self.assertEqual(state["final"], "ACCEPTED", state)

            video_envelope = store.get_value("video")
            video_record = video_envelope["value"]
            qa_record = store.get_value("visual_qa")["value"]
            self.assertEqual(qa_record["status"], "PASS", qa_record)
            self.assertEqual(qa_record["artifact_sha256"], video_record["sha256"])
            self.assertEqual(qa_record["artifact_id"], video_record["artifact_id"])
            self.assertEqual(len(events_of(store, "TASK_COMPLETED")), 2)

            manifest = store.build_release_manifest("visual-release", ["video", "visual_qa"], required_qa_outputs=["visual_qa"], qa_subjects={"visual_qa": "video"})
            self.assertEqual(manifest["status"], "RELEASED", manifest)
            self.assertEqual(manifest["qa"], {"visual_qa": "PASS"})
            self.assertEqual(manifest["qa_subjects"]["visual_qa"]["subject_output"], "video")
            self.assertEqual(manifest["qa_subjects"]["visual_qa"]["artifact_id"], video_record["artifact_id"])
            self.assertEqual(manifest["qa_subjects"]["visual_qa"]["record_id"], video_envelope["artifact_id"])
            self.assertEqual(manifest["qa_subjects"]["visual_qa"]["sha256"], video_record["sha256"])
            journal = store.journal()
            self.assertIn("RELEASE_DECISION", {e["event"] for e in journal})


class DistributedCLIExitCodeTests(unittest.TestCase):
    """CD-02 / issue #58: CLI exit code per terminal run state (fail-closed)."""

    def test_terminal_exit_code_mapping_covers_every_terminal_state(self):
        cases = (
            ("accepted", {"final": "ACCEPTED", "terminal": True}, 0),
            ("empty", {"final": "EMPTY", "terminal": True}, 0),
            ("failed", {"final": "FAILED", "terminal": True}, 1),
            ("blocked", {"final": "BLOCKED", "terminal": True}, 2),
            ("stuck", {"final": "STUCK", "terminal": True}, 3),
            ("timeout-still-running",
             {"final": "RUNNING", "terminal": False}, TERMINAL_EXIT_TIMEOUT),
            ("unknown-final-fails-closed",
             {"final": "SURPRISE", "terminal": True}, 1),
        )
        for name, state, expected in cases:
            with self.subTest(case=name):
                self.assertEqual(terminal_exit_code(state), expected)

    @staticmethod
    def _run_cli(store_root, *, timeout: float = 30.0):
        return subprocess.run(
            [sys.executable, str(REPO / "distributed_v09.py"),
             "--store", str(store_root),
             "--owner", "cliexit",
             "--module", "distributed_fixtures_v09",
             "--ttl", "10",
             "--timeout", str(timeout)],
            cwd=str(REPO), capture_output=True, text=True,
            timeout=timeout + 30,
        )

    def test_cli_exit_zero_on_accepted_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("solo", (), ("x1",), "fixture.a")], ("x1",), "cli-ok",
            ))
            proc = self._run_cli(Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stderr[-800:])
            self.assertEqual(json.loads(proc.stdout)["final"], "ACCEPTED")

    def test_cli_exit_blocked_code_on_worker_failure(self):
        # fixture.fail raises; fail() expires the lease, so the run is
        # BLOCKED until independent supervision evidence — exit code 2.
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("boom", (), ("x1",), "fixture.fail")],
                ("x1",), "cli-fail",
            ))
            proc = self._run_cli(Path(tmp))
            self.assertEqual(
                proc.returncode, TERMINAL_EXIT_CODES["BLOCKED"], proc.stderr[-800:])
            self.assertEqual(json.loads(proc.stdout)["final"], "BLOCKED")

    def test_cli_exit_zero_on_empty_store(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = self._run_cli(Path(tmp))
            self.assertEqual(proc.returncode, 0, proc.stderr[-800:])
            self.assertEqual(json.loads(proc.stdout)["final"], "EMPTY")

    def test_cli_exit_failed_code_when_task_cannot_execute(self):
        # capability absent locally: the claim -> abandon loop used to keep
        # the run RUNNING until the CLI timeout. Fail-closed budget
        # enforcement (CD-04/CD-05) now terminates it: the attempt budget is
        # exhausted, the task becomes FAILED — distinct non-zero exit code.
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("ghost", (), ("x1",), "absent.capability")],
                ("x1",), "cli-timeout",
            ))
            proc = self._run_cli(Path(tmp), timeout=1.0)
            self.assertEqual(
                proc.returncode, TERMINAL_EXIT_CODES["FAILED"], proc.stderr[-800:])
            state = json.loads(proc.stdout)
            self.assertEqual(state["final"], "FAILED")
            self.assertEqual(state["failed"], 1)
            self.assertEqual(state["queued"], 0)
            self.assertIn("ghost", state["errors"])
            self.assertIn("attempts exhausted", state["errors"]["ghost"])


class AttemptBudgetFailClosedTests(unittest.TestCase):
    """CD-04/CD-05 fail-closed: exhausted attempts reach the terminal FAILED state.

    Budget exhaustion is pure arithmetic about attempt counters, so no
    assumption about worker side effects is required. The supervised
    NOT_EXECUTED-evidence path is untouched.
    """

    def test_abandon_at_exhausted_budget_marks_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("e1", (), ("z",), "fixture.a")], ("z",), "budget1",
            ), max_attempts=1)
            first = store.claim("w1", ttl_seconds=30)
            self.assertIsNotNone(first)
            self.assertEqual(first["attempt"], 1)
            # Worker gives its unstarted claim back — but the budget is spent.
            self.assertTrue(store.abandon(
                "e1", "w1", "give back", claim_token=first["claim_token"]))
            state = store.run_state()
            self.assertEqual(state["final"], "FAILED", state)
            self.assertTrue(state["terminal"])
            self.assertEqual(state["failed"], 1)
            self.assertEqual(state["queued"], 0)
            self.assertIn("e1", state["errors"])
            self.assertIn("attempts exhausted: 1/1", state["errors"]["e1"])
            exhausted = events_of(store, "TASK_ATTEMPTS_EXHAUSTED")
            self.assertEqual(len(exhausted), 1)
            self.assertEqual(exhausted[0]["fields"]["reason"], "abandon_budget_exhausted")
            self.assertEqual(events_of(store, "TASK_ABANDONED"), [])

    def test_budget_holds_until_last_attempt_then_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("e2", (), ("z",), "fixture.a")], ("z",), "budget2",
            ), max_attempts=2)
            first = store.claim("w1", ttl_seconds=30)
            self.assertEqual(first["attempt"], 1)
            # Room left: requeue stays allowed.
            self.assertTrue(store.abandon(
                "e2", "w1", "requeue", claim_token=first["claim_token"]))
            second = store.claim("w2", ttl_seconds=30)
            self.assertIsNotNone(second)
            self.assertEqual(second["attempt"], 2)
            # Budget spent: this abandon must fail the task, not requeue it.
            self.assertTrue(store.abandon(
                "e2", "w2", "give back", claim_token=second["claim_token"]))
            state = store.run_state()
            self.assertEqual(state["final"], "FAILED", state)
            self.assertTrue(state["terminal"])
            self.assertEqual(len(events_of(store, "TASK_ABANDONED")), 1)
            self.assertEqual(len(events_of(store, "TASK_ATTEMPTS_EXHAUSTED")), 1)
            self.assertEqual(events_of(store, "TASK_ATTEMPTS_EXHAUSTED")[0]["fields"]["attempt"], 2)

    def test_claim_marks_legacy_exhausted_queued_task_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("e3", (), ("z",), "fixture.a")], ("z",), "budget3",
            ), max_attempts=2)
            first = store.claim("w1", ttl_seconds=30)
            self.assertTrue(store.abandon(
                "e3", "w1", "requeue", claim_token=first["claim_token"]))
            # Simulate a legacy row that reached the budget while QUEUED
            # (e.g. written before budget enforcement existed).
            import sqlite3
            with sqlite3.connect(str(Path(tmp) / "state.db")) as conn:
                conn.execute("UPDATE tasks SET attempt=2 WHERE process_id='e3'")
            self.assertIsNone(store.claim("w2", ttl_seconds=30))
            state = store.run_state()
            self.assertEqual(state["final"], "FAILED", state)
            self.assertTrue(state["terminal"])
            exhausted = events_of(store, "TASK_ATTEMPTS_EXHAUSTED")
            self.assertEqual(len(exhausted), 1)
            self.assertEqual(exhausted[0]["fields"]["reason"], "claim_budget_exhausted")

    def test_supervised_no_retry_path_is_unchanged(self):
        # The default-deny design stays: worker failures still expire the
        # lease and leave the run BLOCKED for the independent supervisor.
        with tempfile.TemporaryDirectory() as tmp:
            store = DistributedStore(tmp)
            store.enqueue_plan(plan_for(
                [ProcessSpec("e4", (), ("z",), "fixture.fail")], ("z",), "budget4",
            ), max_attempts=2)
            from distributed_fixtures_v09 import fixture_worker_fail
            registry = WorkerRegistry()
            registry.register("fixture.fail", fixture_worker_fail, version="1")
            worker = DistributedWorker("local", store, registry)
            state = worker.run_until_terminal(timeout=60)
            self.assertEqual(state["final"], "BLOCKED", state)
            self.assertEqual(state["failed"], 0)
            self.assertEqual(events_of(store, "TASK_ATTEMPTS_EXHAUSTED"), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
