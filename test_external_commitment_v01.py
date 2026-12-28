#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import unittest

from external_commitment_v01 import (
    ExternalCommitmentError, TimestampAuthority, TrustPolicy, anchor_commitment,
    canonical_commitment_digest, verify_anchor,
)

ROOT_KEY = "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
ROOT_PIN = "21fe31dfa154a261626bf854046fd2271b7bed4b6abe45aa58877ef47f9721b9"
ROOT_SIG = "71738680261617a0e47650f1cacc02f48e77ba28d4c66c5c5d4bd5509542373b1ab74d9cb5008c66313243dc15db6970fbf93370e25d1a1efc38c437ba637c03"
ALT_ROOT_SIG = "92503b2f5236fa4b5a003e1c454aacf406326afbf98636085c184b32408c64de472bac59648c014e1e52d7019104feb891f8010f36851bbc55ed151ba198a903"
TSA_CERT = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"

def authority_for(submit, verify, policy, signature=ROOT_SIG):
    return TimestampAuthority(submit, verify, policy, ROOT_KEY, ROOT_PIN, signature)


class ExternalCommitmentTests(unittest.TestCase):
    def setUp(self):
        self.commitment = {"reviewer_id": "reviewer-C",
                           "assessment": {"decision": "INCONCLUSIVE"}}
        self.submitted = []

        def submit(digest):
            self.submitted.append(digest)
            return {"token": "test-token", "message_imprint": digest,
                    "gen_time": "2026-12-27T18:00:00Z",
                    "tsa_certificate_sha256": TSA_CERT}

        def verify(digest, receipt):
            return (receipt.get("token") == "test-token"
                    and receipt.get("message_imprint") == digest
                    and receipt.get("gen_time") == "2026-12-27T18:00:00Z")

        self.policy = TrustPolicy("test-tsa", "1", ("aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",))
        self.authority = authority_for(submit, verify, self.policy)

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
        authority = authority_for(lambda digest: {},
                                  lambda digest, receipt: True, self.policy)
        with self.assertRaisesRegex(ExternalCommitmentError, "no receipt"):
            anchor_commitment(self.commitment, authority)

    def test_invalid_signature_or_untrusted_receipt_fails_closed(self):
        authority = authority_for(
            lambda digest: {"token": "forged", "tsa_certificate_sha256": TSA_CERT},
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
        attacker_policy = TrustPolicy("attacker-policy", "1", ("bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",))
        substituted = authority_for(
            self.authority.submit_digest, self.authority.verify_receipt,
            attacker_policy, ALT_ROOT_SIG
        )
        with self.assertRaisesRegex(ExternalCommitmentError, "trust policy"):
            verify_anchor(anchor, self.commitment, substituted)

    def test_policy_digest_tampering_is_rejected(self):
        anchor = anchor_commitment(self.commitment, self.authority)
        anchor["trust_policy_sha256"] = "0" * 64
        with self.assertRaisesRegex(ExternalCommitmentError, "policy digest"):
            verify_anchor(anchor, self.commitment, self.authority)

    def test_unlisted_tsa_certificate_is_rejected_even_if_callback_returns_true(self):
        anchor = anchor_commitment(self.commitment, self.authority)
        anchor["receipt"]["tsa_certificate_sha256"] = "b" * 64
        with self.assertRaisesRegex(ExternalCommitmentError, "not allowed"):
            verify_anchor(anchor, self.commitment, self.authority)

    def test_root_policy_signature_is_required_and_verified(self):
        with self.assertRaisesRegex(ExternalCommitmentError, "root-authenticated TSA policy is invalid"):
            TimestampAuthority(
                lambda digest: {}, lambda digest, receipt: True, self.policy,
                ROOT_KEY, ROOT_PIN, "00" * 64
            )

    def test_policy_is_immutable(self):
        with self.assertRaises(Exception):
            self.policy.version = "2"

    def test_verifier_exception_fails_closed(self):
        authority = authority_for(
            lambda digest: {"token": "opaque", "tsa_certificate_sha256": TSA_CERT},
            lambda digest, receipt: (_ for _ in ()).throw(RuntimeError("bad trust store")),
            self.policy,
        )
        with self.assertRaisesRegex(ExternalCommitmentError, "verification failed"):
            anchor_commitment(self.commitment, authority)


if __name__ == "__main__":
    unittest.main()
