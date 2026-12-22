#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest
from genesis_contracts_v01 import sha256_value
from semantic_core_v01 import validate_semantic_assessment

INTENT = {
    "schema": "genesis.intent", "schema_version": "0.1.0",
    "intent_id": "intent-sem-1", "objective": "Create a short film",
    "required_outputs": ["master"], "constraints": {"duration_max_s": 30},
    "acceptance_criteria": {"semantic_review_required": True}, "preferences": {},
}
ARTIFACTS = {"master": {
    "artifact_id": "artifact-master", "content_sha256": "a" * 64,
    "producer_id": "renderer",
}}
EVIDENCE = [{
    "schema": "genesis.evidence", "schema_version": "0.1.0",
    "evidence_id": "semantic-evidence-1", "claim_id": "claim-intent-1",
    "subject_ref": "artifact://artifact-master", "subject_sha256": "a" * 64,
    "producer_id": "renderer", "verifier_id": "independent-reviewer",
    "method": "independent semantic inspection", "observed_at": "2026-12-23T12:00:00Z",
    "status": "PASS", "raw_evidence_refs": ["review-record://semantic/1"],
}]
ASSESSMENT = {
    "schema": "genesis.semantic-assessment", "schema_version": "0.1.0",
    "assessment_id": "semantic-assessment-1", "intent_id": "intent-sem-1",
    "intent_sha256": sha256_value(INTENT), "reviewer_id": "independent-reviewer",
    "method": "intent-to-master semantic comparison v1",
    "reviewed_at": "2026-12-23T12:00:00Z", "status": "ACCEPTED",
    "interpretation": {
        "statement": "A concise film under 30 seconds preserving the requested theme.",
        "assumptions": ["The requested theme is interpreted literally."],
        "constraints_preserved": ["duration_max_s"], "unresolved_ambiguities": [],
    },
    "claims": [{
        "claim_id": "claim-intent-1", "kind": "INTENT_INTERPRETATION",
        "statement": "The master preserves the requested theme and duration limit.",
        "status": "SUPPORTED", "sequence": 1, "derived_from": ["intent:intent-sem-1"],
        "evidence_refs": ["semantic-evidence-1"],
    }],
    "artifact_reviews": [{
        "output_name": "master", "artifact_id": "artifact-master", "sha256": "a" * 64,
        "verdict": "ACCEPTED", "claim_ids": ["claim-intent-1"],
        "evidence_refs": ["semantic-evidence-1"],
    }],
    "transformations": [], "contradictions": [],
}

class SemanticCoreTests(unittest.TestCase):
    def test_exact_intent_to_artifact_trace_passes_only_with_independent_evidence(self):
        result=validate_semantic_assessment(INTENT,ASSESSMENT,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"PASS")
        self.assertEqual(result["meaning_hypothesis"],"NOT_SELF_CERTIFYING")

    def test_missing_assessment_blocks(self):
        result=validate_semantic_assessment(INTENT,None,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"BLOCKED")

    def test_changed_artifact_digest_invalidates_semantic_review(self):
        changed={"master":dict(ARTIFACTS["master"],content_sha256="b"*64)}
        result=validate_semantic_assessment(INTENT,ASSESSMENT,expected_artifacts=changed,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"FAIL")
        self.assertIn("artifact_digest_mismatch",result["reason"])

    def test_producer_cannot_be_its_own_semantic_reviewer(self):
        assessment=dict(ASSESSMENT,reviewer_id="renderer")
        result=validate_semantic_assessment(INTENT,assessment,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"FAIL")
        self.assertIn("semantic_reviewer_is_an_artifact_producer",result["reason"])

    def test_unknown_claim_or_unresolved_contradiction_never_passes(self):
        unknown_claim=dict(ASSESSMENT,claims=[dict(ASSESSMENT["claims"][0],status="UNKNOWN")])
        result=validate_semantic_assessment(INTENT,unknown_claim,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"INCONCLUSIVE")
        disputed=dict(ASSESSMENT,contradictions=[{
            "contradiction_id":"c-1","claim_ids":["claim-intent-1"],"status":"UNRESOLVED"
        }])
        result=validate_semantic_assessment(INTENT,disputed,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"UNKNOWN")

    def test_missing_constraint_or_unreviewed_required_output_fails(self):
        broken=dict(ASSESSMENT,interpretation=dict(ASSESSMENT["interpretation"],constraints_preserved=[]))
        result=validate_semantic_assessment(INTENT,broken,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"FAIL")
        broken=dict(ASSESSMENT,artifact_reviews=[])
        result=validate_semantic_assessment(INTENT,broken,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"FAIL")

    def test_missing_claim_evidence_is_unknown_not_an_internal_error(self):
        result=validate_semantic_assessment(
            INTENT, ASSESSMENT, expected_artifacts=ARTIFACTS, evidence_records=[]
        )
        self.assertEqual(result["status"], "UNKNOWN")
        self.assertTrue(result["unresolved_evidence"])

    def test_claim_graph_can_branch_and_merge_but_cannot_point_to_future(self):
        claims=[
            dict(ASSESSMENT["claims"][0],claim_id="root",sequence=1),
            {"claim_id":"left","kind":"REQUIREMENT","statement":"left","status":"SUPPORTED","sequence":2,"derived_from":["root"],"evidence_refs":["semantic-evidence-1"]},
            {"claim_id":"right","kind":"REQUIREMENT","statement":"right","status":"SUPPORTED","sequence":3,"derived_from":["root"],"evidence_refs":["semantic-evidence-1"]},
            {"claim_id":"merge","kind":"ARTIFACT_MEANING","statement":"merged","status":"SUPPORTED","sequence":4,"derived_from":["left","right"],"evidence_refs":["semantic-evidence-1"]},
        ]
        assessment=dict(ASSESSMENT,claims=claims,artifact_reviews=[dict(ASSESSMENT["artifact_reviews"][0],claim_ids=["merge"])])
        result=validate_semantic_assessment(INTENT,assessment,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"PASS")
        broken=dict(assessment,claims=[dict(claims[0],sequence=5),dict(claims[1],sequence=2)])
        result=validate_semantic_assessment(INTENT,broken,expected_artifacts=ARTIFACTS,evidence_records=EVIDENCE)
        self.assertEqual(result["status"],"FAIL")
        self.assertIn("non_causal_claim_edge",result["reason"])

if __name__=="__main__":
    unittest.main()
