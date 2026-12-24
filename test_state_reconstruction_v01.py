#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest

from genesis_contracts_v01 import build_event
from state_reconstruction_v01 import build_trusted_checkpoint, reconstruct_state
from source_event_import_v01 import build_source_event_import_payload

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

    def test_release_requires_evidence_only_for_declared_intent_outputs(self):
        # CD-01 regression (AUDIT.md 6.1): a multi-artifact run registers
        # supporting artifacts that never receive evidence; the documented
        # RELEASE path must stay reachable when every declared intent output
        # is covered by current PASS evidence.
        events = chain([
            ("RUN_STARTED", {"required_outputs": ["film"]}),
            ("DECREE_STATUS_CHANGED", {"status": "PASS"}),
            ("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}),
            ("ARTIFACT_REGISTERED", {"artifact_id": "film-1", "sha256": ARTIFACT_SHA,
             "name": "film"}),
            ("ARTIFACT_REGISTERED", {"artifact_id": "log-1", "sha256": "b" * 64,
             "name": "render-log"}),
            ("EVIDENCE_REGISTERED", {"evidence_id": "e-1", "subject_sha256": ARTIFACT_SHA,
             "status": "PASS", "verifier_id": "witness", "producer_id": "worker"}),
            ("RUN_STATUS_CHANGED", {"status": "PASS"}),
            ("RELEASE_DECIDED", {"decision": "RELEASE"}),
        ])
        result = reconstruct_state(events)
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["state"]["release_decision"], "RELEASE")
        self.assertEqual(result["state"]["latest_by_name"]["film"], ARTIFACT_SHA)

    def test_release_requires_current_pass_evidence_for_every_declared_output(self):
        # A declared intent output whose latest artifact has no PASS evidence
        # still blocks RELEASE (fail-closed) even when other outputs are covered.
        events = chain([
            ("RUN_STARTED", {"required_outputs": ["film", "sound"]}),
            ("DECREE_STATUS_CHANGED", {"status": "PASS"}),
            ("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}),
            ("ARTIFACT_REGISTERED", {"artifact_id": "film-1", "sha256": ARTIFACT_SHA,
             "name": "film"}),
            ("ARTIFACT_REGISTERED", {"artifact_id": "sound-1", "sha256": "b" * 64,
             "name": "sound"}),
            ("EVIDENCE_REGISTERED", {"evidence_id": "e-1", "subject_sha256": ARTIFACT_SHA,
             "status": "PASS", "verifier_id": "witness", "producer_id": "worker"}),
            ("RUN_STATUS_CHANGED", {"status": "PASS"}),
            ("RELEASE_DECIDED", {"decision": "RELEASE"}),
        ])
        result = reconstruct_state(events)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("sound", result["reason"])

    def test_declared_output_without_registered_artifact_blocks_release(self):
        events = chain([
            ("RUN_STARTED", {"required_outputs": ["film", "sound"]}),
            ("DECREE_STATUS_CHANGED", {"status": "PASS"}),
            ("AUTHORITY_STATUS_CHANGED", {"status": "PASS"}),
            ("ARTIFACT_REGISTERED", {"artifact_id": "film-1", "sha256": ARTIFACT_SHA,
             "name": "film"}),
            ("EVIDENCE_REGISTERED", {"evidence_id": "e-1", "subject_sha256": ARTIFACT_SHA,
             "status": "PASS", "verifier_id": "witness", "producer_id": "worker"}),
            ("RUN_STATUS_CHANGED", {"status": "PASS"}),
            ("RELEASE_DECIDED", {"decision": "RELEASE"}),
        ])
        result = reconstruct_state(events)
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("sound", result["reason"])

    def test_invalid_declared_outputs_fail_closed(self):
        for bad in ([], ["film", "film"], ["film", ""], ["film", 7]):
            events = chain([("RUN_STARTED", {"required_outputs": bad})])
            result = reconstruct_state(events)
            self.assertEqual(result["status"], "FAIL", f"required_outputs={bad!r}")
            self.assertIn("required_outputs", result["reason"])

    def test_pass_evidence_cannot_be_self_verified(self):
        events = chain([
            ("RUN_STARTED", {}),
            ("EVIDENCE_REGISTERED", {"evidence_id": "e-1", "subject_sha256": ARTIFACT_SHA,
             "status": "PASS", "verifier_id": "worker", "producer_id": "worker"}),
        ])
        self.assertEqual(reconstruct_state(events)["status"], "FAIL")

    def test_source_event_is_preserved_with_exact_provenance_without_semantic_promotion(self):
        envelope = {"id": "evt-commons-1", "event_type": "TASK_CREATED",
                    "source": "commons", "payload": {"task_id": "t-1", "unknown_field": {"x": 1}}}
        imported = build_source_event_import_payload(
            envelope, source_repository="rtynbirf/commons",
            source_commit_sha="d3d5793de44cd19c13b1137465239102b4b814b8",
            source_path="blood/journal.py", source_blob_sha="37f7b11077cd88dd102c4760b21f6289222121e6",
        )
        events = chain([("RUN_STARTED", {}), ("SOURCE_EVENT_IMPORTED", imported)])
        result = reconstruct_state(events)
        self.assertEqual(result["status"], "PASS")
        self.assertIn("rtynbirf/commons:evt-commons-1", result["state"]["source_events"])
        self.assertEqual(result["state"]["artifacts"], {})
        self.assertEqual(result["state"]["release_decision"], "HOLD")

    def test_source_event_digest_mismatch_fails_closed(self):
        envelope = {"id": "evt-commons-2", "event_type": "TASK_UPDATED", "payload": {"x": 1}}
        imported = build_source_event_import_payload(
            envelope, source_repository="rtynbirf/commons",
            source_commit_sha="d3d5793de44cd19c13b1137465239102b4b814b8",
            source_path="blood/journal.py", source_blob_sha="37f7b11077cd88dd102c4760b21f6289222121e6",
        )
        imported["source_envelope_sha256"] = "0" * 64
        result = reconstruct_state(chain([("RUN_STARTED", {}), ("SOURCE_EVENT_IMPORTED", imported)]))
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("source envelope digest mismatch", result["reason"])

    def test_duplicate_source_event_identity_is_rejected(self):
        envelope = {"id": "evt-commons-3", "event_type": "TASK_CREATED", "payload": {}}
        imported = build_source_event_import_payload(
            envelope, source_repository="rtynbirf/commons",
            source_commit_sha="d3d5793de44cd19c13b1137465239102b4b814b8",
            source_path="blood/journal.py", source_blob_sha="37f7b11077cd88dd102c4760b21f6289222121e6",
        )
        result = reconstruct_state(chain([
            ("RUN_STARTED", {}), ("SOURCE_EVENT_IMPORTED", imported),
            ("SOURCE_EVENT_IMPORTED", imported),
        ]))
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("duplicate imported source event identity", result["reason"])

    def test_source_event_import_rejects_noncanonical_source_path(self):
        envelope = {"id": "evt-commons-4", "event_type": "TASK_CREATED"}
        with self.assertRaisesRegex(ValueError, "normalized relative"):
            build_source_event_import_payload(
                envelope, source_repository="rtynbirf/commons",
                source_commit_sha="d3d5793de44cd19c13b1137465239102b4b814b8",
                source_path="../outside.jsonl", source_blob_sha="37f7b11077cd88dd102c4760b21f6289222121e6",
            )


if __name__ == "__main__":
    unittest.main()
