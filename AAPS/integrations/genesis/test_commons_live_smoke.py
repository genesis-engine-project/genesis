"""Smoke test against the pinned, real COMMONS package (not a fake)."""
import unittest, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import taskgraph  # noqa: F401  -- pinned COMMONS upstream, installed by integration CI
    HAS_PINNED_COMMONS = True
except ImportError:
    # Honest skip instead of ENV-fail: same policy as
    # AAPS/integrations/test_commons_taskgraph_adapter.py (AUDIT.md §17.4, CD-19).
    HAS_PINNED_COMMONS = False
from commons_taskgraph_adapter import build_task_graph

@unittest.skipUnless(HAS_PINNED_COMMONS,
                     "pinned COMMONS package is installed by integration CI")
class CommonsLiveSmoke(unittest.TestCase):
    def test_explicit_dag_is_planned_by_pinned_commons(self):
        graph, order = build_task_graph({
            "schema_version":"aaps.commons-taskgraph.v1",
            "tasks":[{"id":"inspect","duration":1},{"id":"report","duration":1}],
            "dependencies":[{"from":"inspect","to":"report","weight":0,"cost":0,"capacity":None}]
        })
        self.assertEqual(set(order), {"inspect","report"})
        self.assertLess(order.index("inspect"), order.index("report"))

if __name__=="__main__": unittest.main()
