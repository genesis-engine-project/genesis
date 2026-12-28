#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
import sys
from copy import deepcopy
from genesis_blinded_experiment_v01 import sha256
from external_commitment_v01 import TimestampAuthority, TrustPolicy

ROOT_KEY = "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
ROOT_PIN = "21fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9"
ROOT_SIG = "71738680261617a0e47650f1cacc02f48e77ba28d4c66c5c5d4bd5509542373b1ab74d9cb5008c66313243dc15db6970fbf93370e25d1a1efc38c437ba637c03"
TSA_CERT = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
from genesis_blinded_experiment_v01 import (
    Executor, Reviewer, ExperimentError, run_blinded_experiment, verify_experiment,
    subprocess_executor
)

H = "a" * 64
def reseal(package):
    previous = "0" * 64
    for event in package["events"]:
        event["previous_sha256"] = previous
        event.pop("event_sha256", None)
        event["event_sha256"] = sha256(event)
        previous = event["event_sha256"]
    package.pop("package_sha256", None)
    package["package_sha256"] = sha256(package)
    return package


class BlindedExperimentTests(unittest.TestCase):
    def setUp(self):
        self.seen_a, self.seen_b, self.seen_reviewer = [], [], []
        self.timestamp_submissions = []
        def submit(digest):
            self.timestamp_submissions.append(digest)
            return {"token": "unit-test-receipt", "message_imprint": digest,
                    "tsa_certificate_sha256": TSA_CERT}
        def verify(digest, receipt):
            return receipt.get("token") == "unit-test-receipt" and receipt.get("message_imprint") == digest
        self.tsa = TimestampAuthority(
            submit, verify, TrustPolicy("test-tsa", "1", (TSA_CERT,)),
            ROOT_KEY, ROOT_PIN, ROOT_SIG,
        )
        self.a = Executor("executor-A", lambda x: (self.seen_a.append(x) or {"claim": "left"}))
        self.b = Executor("executor-B", lambda x: (self.seen_b.append(x) or {"claim": "right"}))
        def assess(x):
            self.seen_reviewer.append(x)
            return {"phase": x["phase"], "decision": "INCONCLUSIVE"}
        self.r = Reviewer("reviewer-C", assess)

    def run_case(self):
        return run_blinded_experiment(experiment_id="exp-001", task={"question": "Q"},
                                      protocol_sha256=H, case_sha256="b" * 64,
                                      executor_a=self.a, executor_b=self.b, reviewer=self.r, timestamp_authority=self.tsa)

    def test_blind_inputs_are_identical_and_do_not_leak_peer_outputs(self):
        p = self.run_case()
        self.assertEqual(self.seen_a[0], self.seen_b[0])
        self.assertNotIn("outputs", self.seen_a[0])
        self.assertNotIn("outputs", self.seen_b[0])
        blind_input = self.seen_reviewer[0]
        self.assertEqual(blind_input["phase"], "BLIND_PRECOMMIT")
        # The blind reviewer must not receive executor identity, result,
        # output commitment, or any result-derived marker before precommit.
        for forbidden in ("outputs", "executor_commitments", "executors",
                          "executor-A", "executor-B", "left", "right"):
            self.assertNotIn(forbidden, blind_input)
        self.assertNotIn("commitment", blind_input)
        self.assertIn("outputs", self.seen_reviewer[1])
        self.assertIn("executor_commitments", self.seen_reviewer[1])
        self.assertTrue(verify_experiment(p, self.tsa))


    def test_reveal_is_blocked_without_timestamp_authority(self):
        with self.assertRaisesRegex(ExperimentError, "timestamp authority is required"):
            run_blinded_experiment(experiment_id="no-tsa", task={"q": "Q"},
                protocol_sha256=H, case_sha256="b" * 64, executor_a=self.a,
                executor_b=self.b, reviewer=self.r)

    def test_invalid_timestamp_receipt_blocks_reveal(self):
        bad_tsa = TimestampAuthority(
            lambda digest: {"forged": True, "tsa_certificate_sha256": TSA_CERT},
            lambda digest, receipt: False, self.tsa.trust_policy,
            ROOT_KEY, ROOT_PIN, ROOT_SIG,
        )
        with self.assertRaisesRegex(ExperimentError, "reveal blocked"):
            run_blinded_experiment(experiment_id="bad-tsa", task={"q": "Q"},
                protocol_sha256=H, case_sha256="b" * 64, executor_a=self.a,
                executor_b=self.b, reviewer=self.r, timestamp_authority=bad_tsa)
        self.assertEqual(len(self.seen_reviewer), 1)
        self.assertEqual(self.seen_reviewer[0]["phase"], "BLIND_PRECOMMIT")

    def test_external_anchor_event_precedes_reveal(self):
        package = self.run_case()
        kinds = [event["kind"] for event in package["events"]]
        self.assertLess(kinds.index("EXTERNAL_TIMESTAMP_ANCHORED"),
                        kinds.index("OUTPUTS_REVEALED"))
        self.assertEqual(len(self.timestamp_submissions), 1)
        self.assertTrue(verify_experiment(package, self.tsa))

    def test_executor_output_is_detached_from_adapter_owned_mutable_object(self):
        shared = {"nested": {"claim": "original"}}
        a = Executor("executor-A", lambda x: shared)
        p = run_blinded_experiment(experiment_id="detach", task={"q": "Q"},
            protocol_sha256=H, case_sha256="b" * 64, executor_a=a,
            executor_b=self.b, reviewer=self.r, timestamp_authority=self.tsa)
        shared["nested"]["claim"] = "mutated after return"
        self.assertEqual(p["executors"]["A"]["result"]["nested"]["claim"], "original")
        self.assertTrue(verify_experiment(p, self.tsa))

    def test_subprocess_adapter_runs_worker_in_separate_process(self):
        worker = subprocess_executor(
            executor_id="worker-process",
            command=[sys.executable, "-c",
                     "import json,sys; x=json.load(sys.stdin); "
                     "print(json.dumps({'pid': __import__('os').getpid(), "
                     "'task_sha256': x['task_sha256']}))"],
        )
        output = worker.execute({"task_sha256": "c" * 64})
        self.assertGreater(output["pid"], 0)
        self.assertEqual(output["task_sha256"], "c" * 64)
        self.assertEqual(worker.execution_boundary, "subprocess")
        self.assertGreater(worker.execution_metadata["process_pid"], 0)
        self.assertNotEqual(worker.execution_metadata["process_pid"], __import__("os").getpid())

    def test_two_subprocess_executors_run_in_distinct_processes(self):
        command = [sys.executable, "-c",
                   "import json,os,sys; x=json.load(sys.stdin); "
                   "print(json.dumps({'pid': 7, 'task_sha256': x['task_sha256']}))"]
        a = subprocess_executor(executor_id="process-A", command=command)
        b = subprocess_executor(executor_id="process-B", command=command)
        package = run_blinded_experiment(
            experiment_id="two-processes", task={"question": "Q"},
            protocol_sha256=H, case_sha256="b" * 64,
            executor_a=a, executor_b=b, reviewer=self.r, timestamp_authority=self.tsa)
        # Worker-reported PIDs are deliberately spoofed; trust only the
        # parent-observed PIDs captured from the Popen process handle.
        self.assertEqual(package["executors"]["A"]["result"]["pid"], 7)
        self.assertEqual(package["executors"]["B"]["result"]["pid"], 7)
        pid_a = package["executors"]["A"]["execution_metadata"]["process_pid"]
        pid_b = package["executors"]["B"]["execution_metadata"]["process_pid"]
        self.assertGreater(pid_a, 0)
        self.assertGreater(pid_b, 0)
        self.assertNotEqual(pid_a, pid_b)
        self.assertEqual(package["executors"]["A"]["execution_boundary"], "subprocess")
        self.assertEqual(package["executors"]["B"]["execution_boundary"], "subprocess")
        self.assertTrue(verify_experiment(package, self.tsa))
    def test_subprocess_adapter_rejects_nonzero_exit(self):
        worker = subprocess_executor(executor_id="bad-worker",
                                      command=[sys.executable, "-c", "raise SystemExit(7)"])
        with self.assertRaisesRegex(ExperimentError, "status 7"):
            worker.execute({"q": "x"})

    def test_non_json_executor_output_fails_closed(self):
        a = Executor("executor-A", lambda x: {"bad": object()})
        with self.assertRaisesRegex(ExperimentError, "JSON-serializable"):
            run_blinded_experiment(experiment_id="bad-output", task={"q": "Q"},
                protocol_sha256=H, case_sha256="b" * 64, executor_a=a,
                executor_b=self.b, reviewer=self.r)

    def test_duplicate_executor_identity_rejected(self):
        with self.assertRaisesRegex(ExperimentError, "IDs must differ"):
            run_blinded_experiment(experiment_id="x", task={"q": 1},
                protocol_sha256=H, case_sha256=H, executor_a=self.a,
                executor_b=Executor("executor-A", lambda x: {"x": 1}), reviewer=self.r)

    def test_reviewer_must_be_distinct(self):
        with self.assertRaisesRegex(ExperimentError, "reviewer must be distinct"):
            run_blinded_experiment(experiment_id="x", task={"q": 1},
                protocol_sha256=H, case_sha256=H, executor_a=self.a, executor_b=self.b,
                reviewer=Reviewer("executor-A", lambda x: {"ok": True}))

    def test_tampered_output_rejected(self):
        p = self.run_case()
        p["executors"]["A"]["result"]["claim"] = "tampered"
        with self.assertRaisesRegex(ExperimentError, "event hash|package hash|commitment"):
            verify_experiment(p, self.tsa)

    def test_task_edit_rejected_even_after_public_hash_chain_is_resealed(self):
        p = deepcopy(self.run_case())
        p["task"]["question"] = "silently replaced"
        reseal(p)
        with self.assertRaisesRegex(ExperimentError, "task content"):
            verify_experiment(p, self.tsa)

    def test_final_assessment_edit_rejected_even_after_resealing(self):
        p = deepcopy(self.run_case())
        p["reviewer"]["final_assessment"]["decision"] = "ACCEPTED"
        reseal(p)
        with self.assertRaisesRegex(ExperimentError, "final reviewer assessment"):
            verify_experiment(p, self.tsa)

    def test_reveal_event_must_bind_both_committed_outputs(self):
        p = deepcopy(self.run_case())
        p["events"][5]["payload"]["A"] = "0" * 64
        reseal(p)
        with self.assertRaisesRegex(ExperimentError, "reveal event"):
            verify_experiment(p, self.tsa)

    def test_tampered_event_rejected(self):
        p = self.run_case()
        p["events"][0]["payload"]["task_sha256"] = "0" * 64
        with self.assertRaisesRegex(ExperimentError, "event hash|package hash"):
            verify_experiment(p, self.tsa)

    def test_non_monotonic_event_timestamps_rejected_even_after_resealing(self):
        p = deepcopy(self.run_case())
        p["events"][4]["recorded_at"] = "2020-01-01T00:00:00Z"
        reseal(p)
        with self.assertRaisesRegex(ExperimentError, "timestamps must be monotonic"):
            verify_experiment(p, self.tsa)

    def test_naive_event_timestamp_rejected_even_after_resealing(self):
        p = deepcopy(self.run_case())
        p["events"][2]["recorded_at"] = "2026-12-27T12:00:00"
        reseal(p)
        with self.assertRaisesRegex(ExperimentError, "must include timezone"):
            verify_experiment(p, self.tsa)

if __name__ == "__main__":
    unittest.main()
