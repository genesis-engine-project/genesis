import base64
import hashlib
import unittest

from AAPS.integrations.genesis.source_provenance import ProvenanceError, validate_source_register


def record(payload=b"original source\n"):
    return {
        "source_id": "src-001", "source_class": "PRIMARY", "availability": "AVAILABLE",
        "locator": "archive://capture/source-001",
        "captured_at": "2026-12-27T09:00:00Z",
        "captured_bytes": base64.b64encode(payload).decode("ascii"),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "byte_length": len(payload), "immutable_capture": True,
    }


def register(item=None):
    return {"schema": "protohuman.source-register", "schema_version": "0.1.0",
            "sources": [item or record()]}


class SourceProvenanceTests(unittest.TestCase):
    def test_exact_bytes_are_verified_without_status_promotion(self):
        result = validate_source_register(register())
        self.assertEqual(result["verified_capture_ids"], ["src-001"])
        self.assertEqual(result["provenance_assessment"], "BYTE_INTEGRITY_CHECKED_ONLY")
        self.assertFalse(result["epistemic_status_promotion"])

    def test_tampered_bytes_are_rejected(self):
        item = record()
        item["captured_bytes"] = base64.b64encode(b"tampered").decode("ascii")
        with self.assertRaisesRegex(ProvenanceError, "sha256 does not match"):
            validate_source_register(register(item))

    def test_wrong_byte_length_is_rejected(self):
        item = record()
        item["byte_length"] += 1
        with self.assertRaisesRegex(ProvenanceError, "byte_length does not match"):
            validate_source_register(register(item))

    def test_naive_timestamp_is_rejected(self):
        item = record()
        item["captured_at"] = "2026-12-27T09:00:00"
        with self.assertRaisesRegex(ProvenanceError, "timezone-aware"):
            validate_source_register(register(item))

    def test_duplicate_source_ids_are_rejected(self):
        item = record()
        data = register(item)
        data["sources"].append(dict(item))
        with self.assertRaisesRegex(ProvenanceError, "unique"):
            validate_source_register(data)

    def test_unavailable_source_is_retained_without_fake_digest(self):
        item = {"source_id": "src-002", "source_class": "CONTEMPORARY_RECORD",
                "availability": "UNAVAILABLE", "locator": "archive://missing",
                "captured_at": "2026-12-27T09:00:00+00:00",
                "unavailability_reason": "archive access denied"}
        result = validate_source_register(register(item))
        self.assertEqual(result["verified_capture_ids"], [])
        self.assertEqual(result["sources"][0]["availability"], "UNAVAILABLE")

    def test_unavailable_source_cannot_claim_digest(self):
        item = {"source_id": "src-002", "source_class": "PRIMARY",
                "availability": "UNAVAILABLE", "locator": "archive://missing",
                "captured_at": "2026-12-27T09:00:00Z",
                "unavailability_reason": "not located", "sha256": "a" * 64}
        with self.assertRaisesRegex(ProvenanceError, "cannot claim a verified digest"):
            validate_source_register(register(item))

    def test_mutable_capture_is_rejected(self):
        item = record()
        item["immutable_capture"] = False
        with self.assertRaisesRegex(ProvenanceError, "immutable_capture"):
            validate_source_register(register(item))


if __name__ == "__main__":
    unittest.main()
