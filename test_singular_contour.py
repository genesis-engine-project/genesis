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


def test_preference_score_from_gates_and_hero():
    prov = {
        "test_only": True,
        "references": {"tim": "a"},
        "files": [
            {"file": "assets/audio/x.wav"},
            {"file": "assets/video/ep/art/s.png",
             "hero_similarity": {"ok": True, "worst": 0.4}},
        ],
        "checks": {
            "loudness": {"ok": True},
            "silence": {"ok": True},
            "audio_duration": {"ok": True},
            "artifact_stability": {"ok": True},
            "audio_stream": True,
            "frames": {"ok_blank": True, "ok_flash": True},
        },
    }
    ev = sc.evaluate_provenance(prov)
    assert ev["preference"]["score"] is not None
    assert 0.0 <= ev["preference"]["score"] <= 1.0
    assert ev["preference"]["n_gates"] >= 2
