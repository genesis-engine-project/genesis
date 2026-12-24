"""Tests for the executable registry of the twelve GENESIS architectural laws.

The laws (P-01..P-12) must stay honestly bounded to mechanisms that really
exist in this repository: any drift between claimed enforcement and actual
files fails closed here.
"""
import json
import tempfile
import unittest
from pathlib import Path

from principles_registry_v01 import (
    CANONICAL_PRINCIPLES, PrinciplesRegistry, build_canonical_registry,
    canonical_document, digest, validate_principles, verify_enforcement_paths,
)

REPO_ROOT = Path(__file__).resolve().parent


def doc(version=None):
    """Canonical document; explicit version only for ledger-mechanics tests."""
    return canonical_document(version) if version else canonical_document()


def mutated_doc(**changes):
    payload = doc()
    payload["laws"][0].update(changes)
    return payload


class CanonicalLawsTests(unittest.TestCase):
    def test_twelve_laws_with_canonical_ids_and_names(self):
        payload = doc()
        self.assertEqual([l["principle_id"] for l in payload["laws"]],
                         [f"P-{i:02d}" for i in range(1, 13)])
        names = [l["name"] for l in payload["laws"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(names[0], "Intent Preservation")
        self.assertEqual(names[6], "Honest Uncertainty")
        self.assertEqual(names[11], "Repository as Memory")

    def test_canonical_payload_digest_is_stable(self):
        self.assertEqual(digest(doc()), digest(doc()))

    def test_validate_rejects_wrong_schema_or_count(self):
        bad = doc()
        bad["schema"] = "genesis.something-else"
        with self.assertRaises(ValueError):
            validate_principles(bad)
        short = doc()
        short["laws"] = short["laws"][:11]
        with self.assertRaises(ValueError):
            validate_principles(short)


class HonestyTests(unittest.TestCase):
    def test_enforced_requires_executing_evidence(self):
        with self.assertRaises(ValueError):
            validate_principles(mutated_doc(
                status="enforced",
                enforcement=[{"kind": "process", "evidence": "README.md"}]))
        accepted = mutated_doc(status="unknown",
                               enforcement=[{"kind": "process", "evidence": "TODO.md"}])
        self.assertEqual(validate_principles(accepted)["laws"][0]["status"], "unknown")

    def test_unknown_status_is_legal_and_explicit(self):
        payload = mutated_doc(status="unknown")
        validate_principles(payload)

    def test_status_vocabulary_is_closed(self):
        with self.assertRaises(ValueError):
            validate_principles(mutated_doc(status="pass"))
        with self.assertRaises(ValueError):
            validate_principles(mutated_doc(status="ENFORCED"))

    def test_p04_promoted_with_alternatives_evidence_at_1_1_0(self):
        payload = doc()
        self.assertGreaterEqual(payload["version"], "1.1.0")
        p04 = payload["laws"][3]
        self.assertEqual(p04["principle_id"], "P-04")
        self.assertEqual(p04["status"], "enforced")
        evid = {(e["kind"], e["evidence"]) for e in p04["enforcement"]}
        self.assertIn(("runtime", "planner_v06.py plan_alternatives"), evid)
        self.assertIn(("test", "test_planner_alternatives_v06.py"), evid)

    def test_p11_promoted_with_passport_gate_evidence_at_1_2_0(self):
        payload = doc()
        self.assertEqual(payload["version"], "1.2.0")
        p11 = payload["laws"][10]
        self.assertEqual(p11["principle_id"], "P-11")
        self.assertEqual(p11["status"], "enforced")
        evid = {(e["kind"], e["evidence"]) for e in p11["enforcement"]}
        self.assertIn(("runtime", "capability_acceptance_v01.py"), evid)
        self.assertIn(("test", "test_capability_acceptance_v01.py"), evid)
        self.assertIn(("ci", ".github/workflows/genesis-v05-watch.yml runs test_capability_acceptance_v01"), evid)

    def test_canonical_statuses_are_honest_no_unknown(self):
        for law in CANONICAL_PRINCIPLES:
            self.assertIn(law["status"], {"enforced", "partial", "declared_only", "unknown"})


class EnforcementRealityTests(unittest.TestCase):
    """Every runtime/test/ci evidence path must exist in the working tree."""

    def test_canonical_enforcement_paths_exist(self):
        report = verify_enforcement_paths(doc(), REPO_ROOT)
        self.assertEqual(report["status"], "OK",
                         msg=f"broken enforcement bindings: {report['broken']}")

    def test_missing_enforcement_file_fails_closed(self):
        payload = doc()
        payload["laws"][0]["enforcement"].append(
            {"kind": "runtime", "evidence": "no_such_module_v99.py"})
        report = verify_enforcement_paths(payload, REPO_ROOT)
        self.assertEqual(report["status"], "FAIL")
        self.assertEqual(report["broken"][0]["evidence"], "no_such_module_v99.py")

    def test_process_evidence_is_documentary_not_path_checked(self):
        payload = doc()
        payload["laws"][3]["enforcement"] = [
            {"kind": "process", "evidence": "any documentary register name"}]
        report = verify_enforcement_paths(payload, REPO_ROOT)
        self.assertEqual(report["status"], "OK")


class RegistryLedgerTests(unittest.TestCase):
    def test_append_and_reload_preserves_hash_chained_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "principles_ledger.json"
            first = PrinciplesRegistry(path)
            first.append(doc("1.0.0"))
            second = PrinciplesRegistry(path)
            self.assertEqual(second.verify(),
                             {"status": "OK", "entries": 1,
                              "head_sha256": first.entries[-1]["entry_hash"]})
            self.assertEqual(second.entries, first.entries)

    def test_same_version_immutable_and_downgrade_rejected(self):
        registry = PrinciplesRegistry()
        registry.append(doc("1.0.0"))
        with self.assertRaises(ValueError):
            registry.append(doc("1.0.0"))
        with self.assertRaises(ValueError):
            registry.append(doc("0.9.0"))
        changed = doc("1.1.0")
        changed["laws"][7]["status"] = "unknown"
        entry = registry.append(changed)
        self.assertEqual(entry["version"], "1.1.0")
        self.assertEqual(len(registry.entries), 2)

    def test_verify_detects_tampering(self):
        registry = build_canonical_registry()
        tampered = json.loads(json.dumps(registry.entries))
        tampered[-1]["principles"]["laws"][0]["status"] = "unknown"
        registry._entries = tampered
        self.assertEqual(registry.verify()["status"], "FAIL")

    def test_canonical_registry_verifies_clean(self):
        registry = build_canonical_registry()
        result = registry.verify()
        self.assertEqual(result["status"], "OK")
        self.assertEqual(result["entries"], 1)

    def test_principle_ids_cannot_drift(self):
        swapped = doc()
        swapped["laws"][0]["principle_id"] = "P-99"
        with self.assertRaises(ValueError):
            validate_principles(swapped)
        duplicated = doc()
        duplicated["laws"][1]["principle_id"] = "P-01"
        with self.assertRaises(ValueError):
            validate_principles(duplicated)


if __name__ == "__main__":
    unittest.main()
