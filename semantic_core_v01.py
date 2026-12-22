#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS Semantic Core v0.1 — evidence-bound Intent-to-artifact meaning trace.

This module validates the structure and evidence binding of a semantic review.
It does not decide truth or artistic quality by itself.
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from genesis_contracts_v01 import sha256_value, validate_intent, validate_evidence

SCHEMA = "genesis.semantic-assessment"
VERSION = "0.1.0"
CLAIM_KINDS = {
    "INTENT_INTERPRETATION", "WORLD_CLAIM", "REQUIREMENT",
    "TRANSFORMATION", "ARTIFACT_MEANING", "ASSUMPTION",
}
CLAIM_STATUSES = {"SUPPORTED", "CONTRADICTED", "UNKNOWN", "INCONCLUSIVE", "NOT_ASSESSED"}
REVIEW_VERDICTS = {"ACCEPTED", "REJECTED", "UNKNOWN", "INCONCLUSIVE"}


def _text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be non-empty text")
    return value


def _text_list(value: Any, field: str, *, non_empty: bool = False) -> list[str]:
    if not isinstance(value, list) or (non_empty and not value):
        raise ValueError(f"{field} must be a {'non-empty ' if non_empty else ''}list")
    if any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{field} must contain non-empty strings")
    return list(value)


def validate_semantic_assessment(
    intent: Mapping[str, Any],
    assessment: Mapping[str, Any] | None,
    *,
    expected_artifacts: Mapping[str, Mapping[str, Any]],
    evidence_records: list[Mapping[str, Any]],
) -> dict:
    """Check semantic trace, independent reviewer and exact artifact/evidence binding.

    The causal graph may branch and merge. Its provenance edges must point to
    earlier claims, but the creative process itself is not forced into a fixed
    sequence of stages.
    """
    try:
        spec = validate_intent(intent)
    except (TypeError, ValueError) as exc:
        return {"status": "FAIL", "reason": f"invalid_intent:{exc}"}
    if not isinstance(assessment, Mapping):
        return {"status": "BLOCKED", "reason": "semantic_assessment_absent"}
    try:
        if assessment.get("schema") != SCHEMA or assessment.get("schema_version") != VERSION:
            raise ValueError("unsupported semantic assessment schema/version")
        _text(assessment.get("assessment_id"), "assessment_id")
        if assessment.get("intent_id") != spec["intent_id"]:
            raise ValueError("intent_id_mismatch")
        if assessment.get("intent_sha256") != sha256_value(spec):
            raise ValueError("intent_digest_mismatch")
        reviewer = _text(assessment.get("reviewer_id"), "reviewer_id")
        _text(assessment.get("method"), "method")
        _text(assessment.get("reviewed_at"), "reviewed_at")
        if assessment.get("status") not in {"ACCEPTED", "REJECTED", "UNKNOWN", "INCONCLUSIVE"}:
            raise ValueError("invalid assessment status")

        interpretation = assessment.get("interpretation")
        if not isinstance(interpretation, Mapping):
            raise ValueError("interpretation must be an object")
        _text(interpretation.get("statement"), "interpretation.statement")
        assumptions = _text_list(interpretation.get("assumptions", []), "interpretation.assumptions")
        preserved_constraints = _text_list(
            interpretation.get("constraints_preserved", []),
            "interpretation.constraints_preserved",
        )
        ambiguities = _text_list(interpretation.get("unresolved_ambiguities", []),
                                 "interpretation.unresolved_ambiguities")
        missing_constraints = set(spec["constraints"]) - set(preserved_constraints)
        if missing_constraints:
            raise ValueError("intent_constraints_not_traced:" + ",".join(sorted(missing_constraints)))

        claims = assessment.get("claims")
        if not isinstance(claims, list) or not claims:
            raise ValueError("claims must be a non-empty list")
        claim_by_id = {}
        for index, claim in enumerate(claims):
            if not isinstance(claim, Mapping):
                raise ValueError(f"claims[{index}] must be an object")
            claim_id = _text(claim.get("claim_id"), f"claims[{index}].claim_id")
            if claim_id in claim_by_id:
                raise ValueError(f"duplicate_claim_id:{claim_id}")
            kind = claim.get("kind")
            if kind not in CLAIM_KINDS:
                raise ValueError(f"invalid_claim_kind:{claim_id}")
            _text(claim.get("statement"), f"claims[{index}].statement")
            status = claim.get("status")
            if status not in CLAIM_STATUSES:
                raise ValueError(f"invalid_claim_status:{claim_id}")
            sequence = claim.get("sequence")
            if not isinstance(sequence, int) or isinstance(sequence, bool) or sequence < 0:
                raise ValueError(f"invalid_claim_sequence:{claim_id}")
            parents = _text_list(claim.get("derived_from"), f"claims[{index}].derived_from", non_empty=True)
            refs = _text_list(claim.get("evidence_refs", []), f"claims[{index}].evidence_refs")
            claim_by_id[claim_id] = {
                "claim_id": claim_id, "kind": kind, "status": status,
                "sequence": sequence, "derived_from": parents, "evidence_refs": refs,
            }

        intent_ref = f"intent:{spec['intent_id']}"
        for claim_id, claim in claim_by_id.items():
            for parent in claim["derived_from"]:
                if parent == intent_ref:
                    continue
                if parent not in claim_by_id:
                    raise ValueError(f"unknown_claim_parent:{claim_id}:{parent}")
                if claim_by_id[parent]["sequence"] >= claim["sequence"]:
                    raise ValueError(f"non_causal_claim_edge:{parent}->{claim_id}")

        def traces_to_intent(claim_id: str, seen: set[str] | None = None) -> bool:
            seen = set() if seen is None else seen
            if claim_id in seen:
                return False
            seen.add(claim_id)
            parents = claim_by_id[claim_id]["derived_from"]
            return intent_ref in parents or any(
                parent in claim_by_id and traces_to_intent(parent, seen.copy())
                for parent in parents
            )

        evidence_by_id = {}
        for evidence in evidence_records:
            if not isinstance(evidence, Mapping):
                raise ValueError("semantic evidence record must be an object")
            validated_evidence = validate_evidence(evidence)
            evidence_id = validated_evidence["evidence_id"]
            if evidence_id in evidence_by_id:
                raise ValueError(f"duplicate_semantic_evidence_id:{evidence_id}")
            evidence_by_id[evidence_id] = validated_evidence

        unresolved_evidence = []
        for claim_id, claim in claim_by_id.items():
            for evidence_id in claim["evidence_refs"]:
                evidence = evidence_by_id.get(evidence_id)
                if evidence is None:
                    unresolved_evidence.append(f"missing_claim_evidence:{claim_id}:{evidence_id}")
                elif claim["status"] == "SUPPORTED" and evidence.get("status") != "PASS":
                    unresolved_evidence.append(f"claim_evidence_not_pass:{claim_id}:{evidence_id}")

        artifact_reviews = assessment.get("artifact_reviews")
        if not isinstance(artifact_reviews, list):
            raise ValueError("artifact_reviews must be a list")
        reviews_by_output = {}
        producer_ids = {
            str(record.get("producer_id")) for record in expected_artifacts.values()
            if isinstance(record, Mapping) and record.get("producer_id") is not None
        }
        if reviewer in producer_ids:
            raise ValueError("semantic_reviewer_is_an_artifact_producer")
        for index, review in enumerate(artifact_reviews):
            if not isinstance(review, Mapping):
                raise ValueError(f"artifact_reviews[{index}] must be an object")
            output_name = _text(review.get("output_name"), f"artifact_reviews[{index}].output_name")
            if output_name in reviews_by_output:
                raise ValueError(f"duplicate_artifact_review:{output_name}")
            expected = expected_artifacts.get(output_name)
            if not isinstance(expected, Mapping):
                raise ValueError(f"unexpected_artifact_review:{output_name}")
            if review.get("artifact_id") != expected.get("artifact_id"):
                raise ValueError(f"artifact_id_mismatch:{output_name}")
            if review.get("sha256") != expected.get("content_sha256", expected.get("sha256")):
                raise ValueError(f"artifact_digest_mismatch:{output_name}")
            verdict = review.get("verdict")
            if verdict not in REVIEW_VERDICTS:
                raise ValueError(f"invalid_artifact_review_verdict:{output_name}")
            claim_ids = _text_list(review.get("claim_ids"), f"artifact_reviews[{index}].claim_ids", non_empty=True)
            if any(cid not in claim_by_id or not traces_to_intent(cid) for cid in claim_ids):
                raise ValueError(f"artifact_claim_not_traced_to_intent:{output_name}")
            refs = _text_list(review.get("evidence_refs"), f"artifact_reviews[{index}].evidence_refs", non_empty=True)
            matched = False
            for evidence_id in refs:
                evidence = evidence_by_id.get(evidence_id)
                if not isinstance(evidence, Mapping):
                    unresolved_evidence.append(f"missing:{evidence_id}")
                    continue
                if evidence.get("subject_sha256") != review.get("sha256"):
                    raise ValueError(f"semantic_evidence_subject_mismatch:{evidence_id}")
                if evidence.get("verifier_id") != reviewer:
                    raise ValueError(f"semantic_evidence_reviewer_mismatch:{evidence_id}")
                if evidence.get("producer_id") == reviewer:
                    raise ValueError(f"semantic_evidence_not_independent:{evidence_id}")
                expected_producer = expected.get("producer_id")
                if expected_producer is not None and evidence.get("producer_id") != expected_producer:
                    raise ValueError(f"semantic_evidence_producer_mismatch:{evidence_id}")
                if evidence.get("status") == "PASS":
                    matched = True
            if not matched:
                unresolved_evidence.append(f"no_passing_independent_evidence:{output_name}")
            reviews_by_output[output_name] = {
                "verdict": verdict, "artifact_id": review["artifact_id"],
                "sha256": review["sha256"], "claim_ids": claim_ids,
            }

        missing_outputs = set(spec["required_outputs"]) - set(reviews_by_output)
        extra_outputs = set(reviews_by_output) - set(spec["required_outputs"])
        if missing_outputs:
            raise ValueError("required_outputs_not_reviewed:" + ",".join(sorted(missing_outputs)))
        if extra_outputs:
            raise ValueError("unexpected_reviewed_outputs:" + ",".join(sorted(extra_outputs)))

        transformations = assessment.get("transformations", [])
        if not isinstance(transformations, list):
            raise ValueError("transformations must be a list")
        for index, item in enumerate(transformations):
            if not isinstance(item, Mapping):
                raise ValueError(f"transformations[{index}] must be an object")
            _text(item.get("transformation_id"), f"transformations[{index}].transformation_id")
            _text(item.get("change_reason"), f"transformations[{index}].change_reason")
            inputs = _text_list(item.get("input_claims"), f"transformations[{index}].input_claims", non_empty=True)
            outputs = _text_list(item.get("output_claims"), f"transformations[{index}].output_claims", non_empty=True)
            if any(x not in claim_by_id for x in inputs + outputs):
                raise ValueError(f"transformation_claim_reference_missing:{index}")

        contradictions = assessment.get("contradictions", [])
        if not isinstance(contradictions, list):
            raise ValueError("contradictions must be a list")
        unresolved = []
        for index, item in enumerate(contradictions):
            if not isinstance(item, Mapping):
                raise ValueError(f"contradictions[{index}] must be an object")
            contradiction_id = _text(item.get("contradiction_id"), f"contradictions[{index}].contradiction_id")
            if item.get("status") != "RESOLVED":
                unresolved.append(contradiction_id)
            else:
                _text(item.get("resolution_ref"), f"contradictions[{index}].resolution_ref")
            if any(x not in claim_by_id for x in _text_list(item.get("claim_ids"), f"contradictions[{index}].claim_ids", non_empty=True)):
                raise ValueError(f"contradiction_claim_reference_missing:{contradiction_id}")

    except (TypeError, ValueError) as exc:
        return {"status": "FAIL", "reason": f"semantic_assessment_invalid:{exc}"}

    claim_statuses = {item["status"] for item in claim_by_id.values()}
    review_statuses = {item["verdict"] for item in reviews_by_output.values()}
    if assessment["status"] == "REJECTED" or "REJECTED" in review_statuses or "CONTRADICTED" in claim_statuses:
        status = "FAIL"
    elif assessment["status"] != "ACCEPTED" or "UNKNOWN" in review_statuses or "INCONCLUSIVE" in review_statuses:
        status = "UNKNOWN" if assessment["status"] == "UNKNOWN" or "UNKNOWN" in review_statuses else "INCONCLUSIVE"
    elif unresolved or ambiguities or unresolved_evidence or claim_statuses - {"SUPPORTED"}:
        status = "UNKNOWN" if unresolved or ambiguities or unresolved_evidence else "INCONCLUSIVE"
    else:
        status = "PASS"
    return {
        "status": status,
        "assessment_id": assessment["assessment_id"],
        "intent_id": spec["intent_id"],
        "intent_sha256": sha256_value(spec),
        "reviewer_id": assessment["reviewer_id"],
        "artifact_reviews": reviews_by_output,
        "claim_count": len(claim_by_id),
        "transformation_count": len(transformations),
        "unresolved_contradictions": unresolved,
        "unresolved_ambiguities": ambiguities,
        "evidence_gaps": unresolved_evidence,
        "meaning_hypothesis": "NOT_SELF_CERTIFYING",
    }
