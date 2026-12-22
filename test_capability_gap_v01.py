import unittest
from capability_gap_v01 import discover_capability_gaps

class GapTests(unittest.TestCase):
 def test_partial_is_gap_and_not_authority(self):
  r=discover_capability_gaps({"required_capabilities":["A","B"]},{"capabilities":[{"id":"A","implementation_status":"PASS","runtime_use":"OBSERVED","tests":["a"]},{"id":"B","implementation_status":"PARTIAL"}]})
  self.assertEqual(r["summary"]["gaps"],1);self.assertFalse(r["execution_authorized"])
 def test_absent(self):
  r=discover_capability_gaps({"required_capabilities":["X"]},{"capabilities":[]})
  self.assertEqual(r["findings"][0]["status"],"ABSENT")
 def test_dependency_order(self):
  r=discover_capability_gaps({"required_capabilities":["C"]},{"capabilities":[{"id":x,"implementation_status":"PASS","runtime_use":"OBSERVED","tests":["t"]} for x in "ABC"]},dependency_graph={"C":["A","B"],"B":["A"]})
  self.assertEqual(r["dependency_order"],["A","B","C"])
 def test_cycle_rejected(self):
  with self.assertRaisesRegex(ValueError,"cycle"):discover_capability_gaps({"required_capabilities":["A"]},{"capabilities":[]},dependency_graph={"A":["B"],"B":["A"]})
 def test_pass_without_observed_runtime_is_partial(self):
  r=discover_capability_gaps({"required_capabilities":["A"]},{"capabilities":[{"id":"A","implementation_status":"PASS","runtime_use":"UNKNOWN","tests":["t"]}]})
  self.assertEqual(r["findings"][0]["status"],"PARTIAL")
 def test_dependency_value_must_be_a_list(self):
  with self.assertRaisesRegex(ValueError,"must be a list"):discover_capability_gaps({"required_capabilities":["A"]},{"capabilities":[]},dependency_graph={"A":"B"})
 def test_duplicates_rejected(self):
  with self.assertRaisesRegex(ValueError,"unique"):discover_capability_gaps({"required_capabilities":["A","A"]},{"capabilities":[]})
if __name__=="__main__":unittest.main()
