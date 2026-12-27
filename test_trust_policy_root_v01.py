import hashlib, unittest
from trust_policy_root_v01 import TrustRootError,ed25519_verify,verify_signed_trust_policy
PK="d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a"
SIG=("e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
     "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b")
class RootTests(unittest.TestCase):
 def test_rfc8032_vector(self):
  self.assertTrue(ed25519_verify(bytes.fromhex(PK),b"",bytes.fromhex(SIG)))
  self.assertFalse(ed25519_verify(bytes.fromhex(PK),b"x",bytes.fromhex(SIG)))
 def test_policy_signature_and_external_pin(self):
  pin=hashlib.sha256(bytes.fromhex(PK)).hexdigest()
  self.assertEqual(verify_signed_trust_policy({},SIG,PK,pin),hashlib.sha256(b"{}").hexdigest())
  with self.assertRaisesRegex(TrustRootError,"out-of-band pin"):verify_signed_trust_policy({},SIG,PK,"0"*64)
 def test_tampering_rejected(self):
  pin=hashlib.sha256(bytes.fromhex(PK)).hexdigest()
  with self.assertRaisesRegex(TrustRootError,"signature is invalid"):verify_signed_trust_policy({"version":"2"},SIG,PK,pin)
if __name__=="__main__":unittest.main()
