"""Сингулярный контур — роли, не вендорные веса."""
from tools import singular_contour as sc


def test_roles_catalog_complete():
    assert "encoder_space" in sc.ROLES
    assert "preference" in sc.ROLES
    assert "joint_multimodal" in sc.ROLES
    assert sc.ABSENT  # честно: neural weights отсутствуют


def test_evaluate_minimal_provenance():
    prov = {
        "test_only": True,
        "references": {"tim": "abc"},
        "files": [
            {"file": "assets/audio/ep999/v01.wav", "sha256": "1"},
            {"file": "assets/video/ep999/art/s1.png", "sha256": "2",
             "hero_similarity": {"ok": True, "worst": 0.5}},
        ],
    }
    ev = sc.evaluate_provenance(prov)
    assert ev["schema"] == "singular.contour.eval.v1"
    assert ev["roles_present"]["encoder_space"] is True
    assert ev["roles_present"]["generator_art"] is True
    assert ev["roles_present"]["generator_voice"] is True
    assert ev["roles_present"]["joint"] is True
    assert ev["test_only"] is True
