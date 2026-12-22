#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest

from genesis_contracts_v01 import build_event
from state_reconstruction_v01 import build_trusted_checkpoint, reconstruct_state

RUN = "run-1"
AT = "2026-12-22T12:00:00Z"
ARTIFACT_SHA = "a" * 64


def chain(specs):
    events = []
    previous = None
    for sequence, (kind, payload) in enumerate(specs):
        event = build_event(run_id=RUN, sequence=sequence, kind=kind, actor="test",
            occurred_at=AT, payload=payload, previous_event_hash=previous)
        events.append(event)
        previous = event["event_hash"]
    return events


class StateReconstructionTests(unittest.TestCase):
    def valid_events(self):
        return chain([
            ("RUN_STARTED", {}),
            ("DECREE_STATUS_CHANGED", {"status": "PASS"}),
            ("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}),
            ("ARTIFACT_REGISTERED", {"artifact_id": "film-1", "sha256": ARTIFACT_SHA}),
            ("EVIDENCE_REGISTERED", {"evidence_id": "e-1", "subject_sha256": ARTIFACT_SHA,
             "status": "PASS", "verifier_id": "witness", "producer_id": "worker"}),
            ("RUN_STATUS_CHANGED", {"status": "PASS"}),
            ("RELEASE_DECIDED", {"decision": "RELEASE"}),
        ])

    def test_deterministic_replay_and_snapshot(self):
        events = self.valid_events()
        first = reconstruct_state(events)
        second = reconstruct_state(events)
        self.assertEqual(first["status"], "PASS")
        self.assertEqual(first["state_sha256"], second["state_sha256"])
        self.assertEqual(first["state"]["release_decision"], "RELEASE")
        self.assertEqual(first["external_checkpoint"], "ABSENT")
        self.assertEqual(first["snapshot"]["event_head_sha256"], first["event_head_sha256"])

    def test_independent_checkpoint_anchors_exact_reconstruction(self):
        events = self.valid_events()
        first = reconstruct_state(events)
        checkpoint = build_trusted_checkpoint(first)
        anchored = reconstruct_state(events, trusted_checkpoint=checkpoint)
        self.assertEqual(anchored["external_checkpoint"], "PASS")
        bad = dict(checkpoint, state_sha256="b" * 64)
        self.assertEqual(reconstruct_state(events, trusted_checkpoint=bad)["status"], "FAIL")

    def test_broken_chain_and_unknown_event_are_not_ignored(self):
        events = self.valid_events()
        tampered = list(events)
        tampered[2] = dict(tampered[2], payload={"artifact_id": "film-1", "sha256": "c" * 64})
        self.assertEqual(reconstruct_state(tampered)["status"], "FAIL")
        unknown = chain([("RUN_STARTED", {}), ("NEW_UNREGISTERED_EVENT", {})])
        result = reconstruct_state(unknown)
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertEqual(result["reason"], "unsupported_event_kind")

    def test_release_requires_authority_run_pass_and_current_evidence(self):
        no_authority = chain([
            ("RUN_STARTED", {}),
            ("DECREE_STATUS_CHANGED", {"status": "PASS"}),
            ("ARTIFACT_REGISTERED", {"artifact_id": "film-1", "sha256": ARTIFACT_SHA}),
            ("EVIDENCE_REGISTERED", {"evidence_id": "e-1", "subject_sha256": ARTIFACT_SHA,
             "status": "PASS", "verifier_id": "witness", "producer_id": "worker"}),
            ("RUN_STATUS_CHANGED", {"status": "PASS"}),
            ("RELEASE_DECIDED", {"decision": "RELEASE"}),
        ])
        self.assertEqual(reconstruct_state(no_authority)["status"], "FAIL")
        missing_evidence = chain([
            ("RUN_STARTED", {}),
            ("DECREE_STATUS_CHANGED", {"status": "PASS"}),
            ("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}),
            ("ARTIFACT_REGISTERED", {"artifact_id": "film-1", "sha256": ARTIFACT_SHA}),
            ("RUN_STATUS_CHANGED", {"status": "PASS"}),
            ("RELEASE_DECIDED", {"decision": "RELEASE"}),
        ])
        self.assertEqual(reconstruct_state(missing_evidence)["status"], "FAIL")

    def test_pass_evidence_cannot_be_self_verified(self):
        events = chain([
            ("RUN_STARTED", {}),
            ("EVIDENCE_REGISTERED", {"evidence_id": "e-1", "subject_sha256": ARTIFACT_SHA,
             "status": "PASS", "verifier_id": "worker", "producer_id": "worker"}),
        ])
        self.assertEqual(reconstruct_state(events)["status"], "FAIL")


if __name__ == "__main__":
    unittest.main()
