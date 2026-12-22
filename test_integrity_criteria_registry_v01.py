import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from integrity_criteria_registry_v01 import CriteriaRegistry, digest, validate_criteria


def criteria(version="1.0.0", description="Authority cannot change"):
    return {
        "schema": "genesis.integrity-criteria", "schema_version": "1.0.0",
        "criteria_id": "GENESIS-CORE", "version": version,
        "boundary": "intent, authority, decree, journal, state, execution, evidence",
        "identity_rule": "same system identity across every observed transition",
        "continuity_rule": "lineage relation between distinct system instances",
        "model_scope": "finite observed execution trace",
        "allowed_environment": "explicitly declared per transition",
        "falsification_conditions": "any mandatory predicate false or trace discontinuity",
        "conditions": [
            {"condition_id": "authority-stable", "kind": "mandatory",
             "description": description, "rule": "target.authority_id == source.authority_id"},
            {"condition_id": "budget", "kind": "change_within_limits",
             "description": "resource use remains bounded", "rule": "0 <= target.used <= env.limit"},
        ],
    }


class CriteriaRegistryTests(unittest.TestCase):
    def test_append_and_reload_preserves_hash_chained_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "criteria-ledger.json"
            registry = CriteriaRegistry(path)
            first = registry.append(criteria())
            second = registry.append(criteria("1.1.0", "Authority principal remains stable"))
            loaded = CriteriaRegistry(path)
            self.assertEqual(loaded.verify()["status"], "PASS")
            self.assertEqual(loaded.entries[0]["entry_hash"], first["entry_hash"])
            self.assertEqual(loaded.entries[1]["entry_hash"], second["entry_hash"])

    def test_external_checkpoint_binds_registry_head(self):
        registry = CriteriaRegistry()
        entry = registry.append(criteria())
        self.assertEqual(registry.verify(expected_head_sha256=entry["entry_hash"])["status"], "PASS")
        mismatch = registry.verify(expected_head_sha256="f" * 64)
        self.assertEqual(mismatch["status"], "FAIL")
        self.assertEqual(mismatch["reason"], "external_checkpoint_mismatch")

    def test_rehashed_ledger_cannot_reintroduce_an_old_criteria_version(self):
        registry = CriteriaRegistry()
        registry.append(criteria("1.0.0"))
        registry.append(criteria("1.1.0"))
        forged = list(registry.entries)
        forged_entry = dict(forged[1])
        forged_criteria = dict(forged_entry["criteria"])
        # Re-introduce already-accepted 1.0.0 after a later revision was present.
        # Rehash makes the entry self-consistent; monotonicity must still fail.
        forged_criteria["version"] = "1.0.0"
        forged_entry["criteria"] = forged_criteria
        forged_entry["version"] = "1.0.0"
        forged_entry["criteria_sha256"] = digest(forged_criteria)
        body = {key: value for key, value in forged_entry.items() if key != "entry_hash"}
        forged_entry["entry_hash"] = digest(body)
        registry._entries[1] = forged_entry
        result = registry.verify()
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "criteria_version_not_monotonic")

    def test_rehashed_ledger_cannot_downgrade_to_unseen_old_version(self):
        registry = CriteriaRegistry()
        registry.append(criteria("1.0.0"))
        registry.append(criteria("1.2.0"))
        forged = list(registry.entries)
        forged_entry = dict(forged[1])
        forged_criteria = dict(forged_entry["criteria"])
        # 0.9.0 is older than the accepted 1.0.0, but is not a duplicate
        # revision. This isolates the monotonicity invariant from duplicate
        # revision detection.
        forged_criteria["version"] = "0.9.0"
        forged_entry["criteria"] = forged_criteria
        forged_entry["version"] = "0.9.0"
        forged_entry["criteria_sha256"] = digest(forged_criteria)
        body = {key: value for key, value in forged_entry.items() if key != "entry_hash"}
        forged_entry["entry_hash"] = digest(body)
        registry._entries[1] = forged_entry
        result = registry.verify()
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "criteria_version_not_monotonic")
        self.assertEqual(result["index"], 1)

    def test_external_checkpoint_must_be_a_sha256_digest(self):
        registry = CriteriaRegistry()
        result = registry.verify(expected_head_sha256="not-a-digest")
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["reason"], "external_checkpoint_format_invalid")

    def test_same_version_cannot_be_redefined(self):
        registry = CriteriaRegistry()
        registry.append(criteria())
        with self.assertRaisesRegex(ValueError, "immutable"):
            registry.append(criteria(description="Retroactively weaken authority rule"))

    def test_version_must_increase(self):
        registry = CriteriaRegistry()
        registry.append(criteria("1.1.0"))
        with self.assertRaisesRegex(ValueError, "increase monotonically"):
            registry.append(criteria("1.0.1"))

    def test_duplicate_condition_ids_and_missing_mandatory_are_rejected(self):
        duplicate = criteria()
        duplicate["conditions"][1]["condition_id"] = "authority-stable"
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_criteria(duplicate)
        optional_only = criteria()
        optional_only["conditions"] = [dict(optional_only["conditions"][1], kind="optional")]
        with self.assertRaisesRegex(ValueError, "mandatory"):
            validate_criteria(optional_only)

    def test_tampered_persisted_history_fails_on_load(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.json"
            registry = CriteriaRegistry(path)
            registry.append(criteria())
            payload = json.loads(path.read_text())
            payload["entries"][0]["criteria"]["boundary"] = "silently changed"
            path.write_text(json.dumps(payload))
            with self.assertRaisesRegex(ValueError, "verification failed"):
                CriteriaRegistry(path)

    def test_failed_persistence_rolls_back_live_append(self):
        registry = CriteriaRegistry()
        with patch.object(registry, "_persist", side_effect=OSError("disk unavailable")):
            with self.assertRaisesRegex(OSError, "disk unavailable"):
                registry.append(criteria())
        self.assertEqual(registry.entries, ())
        self.assertEqual(registry.verify()["entry_count"], 0)

    def test_unsupported_ledger_schema_version_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.json"
            path.write_text(json.dumps({
                "schema": "genesis.integrity-criteria-ledger",
                "schema_version": "9.9.9",
                "entries": [],
            }))
            with self.assertRaisesRegex(ValueError, "schema/version"):
                CriteriaRegistry(path)

    def test_history_is_detached_from_callers(self):
        registry = CriteriaRegistry()
        entry = registry.append(criteria())
        entry["criteria"]["boundary"] = "caller mutation"
        self.assertEqual(registry.verify()["status"], "PASS")
        self.assertNotEqual(registry.entries[0]["criteria"]["boundary"], "caller mutation")


if __name__ == "__main__":
    unittest.main()
