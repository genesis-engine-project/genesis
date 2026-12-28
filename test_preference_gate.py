"""preference.score → статус (слой вкуса в решении)."""
from tools.produce_episode import apply_preference_gate


def test_no_threshold_leaves_status():
    rec = {
        "status": "TEST_ONLY",
        "contour": {"preference": {"score": 0.1}},
    }
    out = apply_preference_gate(rec, {})
    assert out["status"] == "TEST_ONLY"


def test_below_threshold_rejects():
    rec = {
        "status": "TEST_ONLY",
        "contour": {"preference": {"score": 0.2, "gates_mean": 1.0}},
    }
    out = apply_preference_gate(rec, {"prefer_min_score": 0.5})
    assert out["status"] == "REJECTED"
    assert out["contour"]["preference_gate"]["ok"] is False
    assert "preference.score" in out["reject_reason"]


def test_above_threshold_keeps_status():
    rec = {
        "status": "TEST_ONLY",
        "contour": {"preference": {"score": 0.8}},
    }
    out = apply_preference_gate(rec, {"prefer_min_score": 0.5})
    assert out["status"] == "TEST_ONLY"
    assert out["contour"]["preference_gate"]["ok"] is True


def test_no_score_does_not_reject():
    rec = {"status": "TEST_ONLY", "contour": {"preference": {"score": None}}}
    out = apply_preference_gate(rec, {"prefer_min_score": 0.5})
    assert out["status"] == "TEST_ONLY"
    assert out["contour"]["preference_gate"]["applied"] is False
