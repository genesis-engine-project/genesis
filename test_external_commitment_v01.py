#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest

from external_commitment_v01 import (
    ExternalCommitmentError, TimestampAuthority, TrustPolicy, anchor_commitment,
    canonical_commitment_digest, verify_anchor,
)


class ExternalCommitmentTests(unittest.TestCase):
    def setUp(self):
        self.commitment = {"reviewer_id": "reviewer-C",
                           "assessment": {"decision": "INCONCLUSIVE"}}
        self.submitted = []

        def submit(digest):
            self.submitted.append(digest)
            return {"token": "test-token", "message_imprint": digest,
                    "gen_time": "2026-12-27T18:00:00Z"}

        def verify(digest, receipt):
            return (receipt.get("token") == "test-token"
                    and receipt.get("message_imprint") == digest
                    and receipt.get("gen_time") == "2026-12-27T18:00:00Z")

        self.policy = TrustPolicy("test-tsa", "1", ("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",))
        self.authority = TimestampAuthority(submit, verify, self.policy)

    def test_anchor_binds_exact_commitment(self):
        anchor = anchor_commitment(self.commitment, self.authority)
        self.assertEqual(self.submitted, [canonical_commitment_digest(self.commitment)])
        self.assertTrue(verify_anchor(anchor, self.commitment, self.authority))

    def test_modified_commitment_is_rejected(self):
        anchor = anchor_commitment(self.commitment, self.authority)
        changed = {"reviewer_id": "reviewer-C",
                   "assessment": {"decision": "ACCEPTED"}}
        with self.assertRaisesRegex(ExternalCommitmentError, "does not bind"):
            verify_anchor(anchor, changed, self.authority)

    def test_missing_receipt_fails_closed(self):
        authority = TimestampAuthority(lambda digest: {},
                                       lambda digest, receipt: True, self.policy)
        with self.assertRaisesRegex(ExternalCommitmentError, "no receipt"):
            anchor_commitment(self.commitment, authority)

    def test_invalid_signature_or_untrusted_receipt_fails_closed(self):
        authority = TimestampAuthority(
            lambda digest: {"token": "forged"},
            lambda digest, receipt: False,
            self.policy,
        )
        with self.assertRaisesRegex(ExternalCommitmentError, "invalid"):
            anchor_commitment(self.commitment, authority)

    def test_receipt_replay_for_another_digest_is_rejected(self):
        anchor = anchor_commitment(self.commitment, self.authority)
        replayed = dict(anchor)
        replayed["commitment_sha256"] = "0" * 64
        with self.assertRaisesRegex(ExternalCommitmentError, "does not bind"):
            verify_anchor(replayed, self.commitment, self.authority)

    def test_policy_substitution_is_rejected(self):
        anchor = anchor_commitment(self.commitment, self.authority)
        substituted = TimestampAuthority(
            self.authority.submit_digest, self.authority.verify_receipt,
            TrustPolicy("attacker-policy", "1", ("bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",))
        )
        with self.assertRaisesRegex(ExternalCommitmentError, "trust policy"):
            verify_anchor(anchor, self.commitment, substituted)

    def test_policy_digest_tampering_is_rejected(self):
        anchor = anchor_commitment(self.commitment, self.authority)
        anchor["trust_policy_sha256"] = "0" * 64
        with self.assertRaisesRegex(ExternalCommitmentError, "policy digest"):
            verify_anchor(anchor, self.commitment, self.authority)

    def test_policy_is_immutable(self):
        with self.assertRaises(Exception):
            self.policy.version = "2"

    def test_verifier_exception_fails_closed(self):
        authority = TimestampAuthority(
            lambda digest: {"token": "opaque"},
            lambda digest, receipt: (_ for _ in ()).throw(RuntimeError("bad trust store")),
            self.policy,
        )
        with self.assertRaisesRegex(ExternalCommitmentError, "verification failed"):
            anchor_commitment(self.commitment, authority)


if __name__ == "__main__":
    unittest.main()
