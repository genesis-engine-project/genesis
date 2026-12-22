import unittest

from integrity_model_v01 import (
    Condition, ConditionKind, Criteria, Finding, Transition,
    controlled_invariant, evaluate, robustly_invariant,
)


def make_criteria():
    return Criteria(
        criteria_id="GENESIS-CORE-INTEGRITY",
        version="1.0.0",
        boundary="Intent + authority + decree + journal + state + execution + evidence",
        model_scope="finite observed transition trace",
        allowed_environment="environment mappings explicitly supplied per transition",
        conditions=(
            Condition(
                "authority_preserved", ConditionKind.MANDATORY,
                lambda source, ctx: ctx["target"].get("authority_id") == source.get("authority_id"),
                "authority identity cannot silently change",
            ),
            Condition(
                "journal_monotonic", ConditionKind.MANDATORY,
                lambda source, ctx: ctx["target"].get("journal_seq", -1) > source.get("journal_seq", -1),
                "journal sequence must advance",
            ),
            Condition(
                "resource_budget", ConditionKind.CHANGE_WITHIN_LIMITS,
                lambda source, ctx: 0 <= ctx["target"].get("resource_used", -1) <= ctx["environment"].get("resource_limit", -1),
                "resource usage stays within declared bound",
            ),
        ),
        identity_rule=lambda history: all(
            item.get("system_id") == history[0].get("system_id") for item in history
        ),
        continuity_rule=lambda before, after: before.get("lineage_id") == after.get("lineage_id"),
    )


class IntegrityModelTests(unittest.TestCase):
    def setUp(self):
        self.criteria = make_criteria()
        self.start = {"system_id": "g-1", "authority_id": "a-1", "journal_seq": 1,
                      "resource_used": 1, "lineage_id": "lineage-1"}

    def test_valid_adaptation_preserves_integrity_identity_and_continuity(self):
        end = {**self.start, "journal_seq": 2, "resource_used": 3, "layout": "reorganized"}
        result = evaluate(self.criteria, [Transition(
            self.start, end, {"resource_limit": 5}, transition_id="t-1"
        )], initial_state=self.start, final_state=end)
        self.assertEqual(result.integrity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.identity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.continuity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(len(result.evidence_sha256), 64)

    def test_mandatory_violation_is_not_hidden_by_continuity(self):
        end = {**self.start, "authority_id": "a-2", "journal_seq": 2}
        result = evaluate(self.criteria, [Transition(
            self.start, end, {"resource_limit": 5}
        )], initial_state=self.start, final_state=end)
        self.assertEqual(result.integrity, Finding.VIOLATED)
        # Integrity violation does not automatically decide identity: the
        # explicit identity rule still sees the same system_id in this trace.
        self.assertEqual(result.identity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.continuity, Finding.CONFIRMED_WITHIN_BOUNDS)

    def test_identity_loss_is_reported_separately_from_integrity_and_continuity(self):
        end = {**self.start, "system_id": "g-2", "journal_seq": 2}
        result = evaluate(self.criteria, [Transition(
            self.start, end, {"resource_limit": 5}, transition_id="identity-loss"
        )], initial_state=self.start, final_state=end)
        self.assertEqual(result.integrity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.identity, Finding.IDENTITY_LOST)
        self.assertEqual(result.continuity, Finding.CONFIRMED_WITHIN_BOUNDS)

    def test_continuity_failure_does_not_imply_identity_loss(self):
        criteria = Criteria(
            criteria_id=self.criteria.criteria_id,
            version=self.criteria.version,
            boundary=self.criteria.boundary,
            identity_rule=self.criteria.identity_rule,
            continuity_rule=lambda before, after: False,
            conditions=self.criteria.conditions,
            model_scope=self.criteria.model_scope,
            allowed_environment=self.criteria.allowed_environment,
        )
        end = {**self.start, "journal_seq": 2}
        result = evaluate(criteria, [Transition(
            self.start, end, {"resource_limit": 5}, transition_id="continuity-break"
        )], initial_state=self.start, final_state=end)
        self.assertEqual(result.integrity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.identity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.continuity, Finding.CONTINUITY_NOT_ESTABLISHED)

    def test_incomplete_observation_is_not_accepted(self):
        end = {**self.start, "journal_seq": 2}
        result = evaluate(self.criteria, [Transition(
            self.start, end, {"resource_limit": 5}, observation_complete=False
        )], initial_state=self.start, final_state=end)
        self.assertEqual(result.integrity, Finding.NOT_ESTABLISHED)

    def test_outside_model_is_not_reported_as_confirmed(self):
        end = {**self.start, "journal_seq": 2}
        result = evaluate(self.criteria, [Transition(
            self.start, end, {"resource_limit": 5}, in_model=False
        )], initial_state=self.start, final_state=end)
        self.assertEqual(result.integrity, Finding.OUTSIDE_MODEL)

    def test_disconnected_transition_trace_is_rejected(self):
        middle = {**self.start, "journal_seq": 2}
        end = {**self.start, "journal_seq": 3}
        result = evaluate(self.criteria, [
            Transition(self.start, middle, {"resource_limit": 5}),
            Transition({**middle, "authority_id": "fork"}, end, {"resource_limit": 5}),
        ], initial_state=self.start, final_state=end)
        self.assertEqual(result.integrity, Finding.VIOLATED)
        self.assertIn("1:transition_chain_discontinuity", result.failed_conditions)

    def test_final_state_must_match_last_observed_target(self):
        end = {**self.start, "journal_seq": 2}
        claimed = {**end, "journal_seq": 99}
        result = evaluate(self.criteria, [Transition(
            self.start, end, {"resource_limit": 5}
        )], initial_state=self.start, final_state=claimed)
        self.assertEqual(result.integrity, Finding.VIOLATED)
        self.assertIn("final_state_does_not_match_trace", result.failed_conditions)

    def test_continuity_only_condition_does_not_violate_integrity(self):
        continuity_condition = Condition(
            "lineage_relation", ConditionKind.CONTINUITY_ONLY,
            lambda source, ctx: ctx["target"].get("lineage_id") == source.get("lineage_id"),
            "lineage relation must hold for every observed transition",
        )
        criteria = Criteria(
            criteria_id=self.criteria.criteria_id,
            version=self.criteria.version,
            boundary=self.criteria.boundary,
            identity_rule=self.criteria.identity_rule,
            continuity_rule=lambda before, after: True,
            conditions=self.criteria.conditions + (continuity_condition,),
            model_scope=self.criteria.model_scope,
            allowed_environment=self.criteria.allowed_environment,
        )
        end = {**self.start, "journal_seq": 2, "lineage_id": "different-lineage"}
        result = evaluate(
            criteria, [Transition(self.start, end, {"resource_limit": 5})],
            initial_state=self.start, final_state=end,
        )
        self.assertEqual(result.integrity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.identity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.continuity, Finding.CONTINUITY_NOT_ESTABLISHED)
        self.assertEqual(result.failed_conditions, ())
        self.assertIn("0:lineage_relation", result.failed_continuity_conditions)

    def test_unknown_continuity_only_condition_is_reported_separately(self):
        continuity_condition = Condition(
            "lineage_relation", ConditionKind.CONTINUITY_ONLY,
            lambda source, ctx: None,
            "lineage relation is not observable in this trace",
        )
        criteria = Criteria(
            criteria_id=self.criteria.criteria_id,
            version=self.criteria.version,
            boundary=self.criteria.boundary,
            identity_rule=self.criteria.identity_rule,
            continuity_rule=lambda before, after: True,
            conditions=self.criteria.conditions + (continuity_condition,),
            model_scope=self.criteria.model_scope,
            allowed_environment=self.criteria.allowed_environment,
        )
        end = {**self.start, "journal_seq": 2}
        result = evaluate(
            criteria, [Transition(self.start, end, {"resource_limit": 5})],
            initial_state=self.start, final_state=end,
        )
        self.assertEqual(result.integrity, Finding.CONFIRMED_WITHIN_BOUNDS)
        self.assertEqual(result.continuity, Finding.CONTINUITY_NOT_ESTABLISHED)
        self.assertEqual(result.unknown_conditions, ())
        self.assertIn("0:lineage_relation:non_boolean", result.unknown_continuity_conditions)

    def test_empty_trace_cannot_confirm_integrity(self):
        result = evaluate(self.criteria, [], initial_state=self.start, final_state=self.start)
        self.assertEqual(result.integrity, Finding.NOT_ESTABLISHED)

    def test_empty_trace_does_not_confirm_transition_based_continuity(self):
        continuity_condition = Condition(
            "lineage_relation", ConditionKind.CONTINUITY_ONLY,
            lambda source, ctx: True,
            "lineage relation must be checked on each transition",
        )
        criteria = Criteria(
            criteria_id=self.criteria.criteria_id,
            version=self.criteria.version,
            boundary=self.criteria.boundary,
            identity_rule=self.criteria.identity_rule,
            continuity_rule=lambda before, after: True,
            conditions=self.criteria.conditions + (continuity_condition,),
            model_scope=self.criteria.model_scope,
            allowed_environment=self.criteria.allowed_environment,
        )
        result = evaluate(criteria, [], initial_state=self.start, final_state=self.start)
        self.assertEqual(result.integrity, Finding.NOT_ESTABLISHED)
        self.assertEqual(result.continuity, Finding.CONTINUITY_NOT_ESTABLISHED)
        self.assertIn("no_transitions_observed", result.unknown_continuity_conditions)

    def test_controlled_invariance_is_distinct_from_robust_invariance(self):
        states = [{"x": -1}, {"x": 0}, {"x": 1}]
        disturbances = lambda state: [{"d": -1}, {"d": 1}]
        controls = lambda state: [{"u": -state["x"]}]
        post = lambda state, control, disturbance: [
            {"x": state["x"] + control["u"] + disturbance["d"]}
        ]
        admissible = lambda state: -1 <= state["x"] <= 1

        # Without control, the +1 state can leave C under disturbance +1.
        self.assertFalse(robustly_invariant(
            states, disturbances,
            lambda state, disturbance: [{"x": state["x"] + disturbance["d"]}],
            admissible,
        ))
        # A causal control selected from the current state before the
        # disturbance keeps every successor in C for the finite horizon.
        self.assertTrue(controlled_invariant(
            states, disturbances, controls, post, admissible, horizon=3
        ))

    def test_controlled_invariance_rejects_unavailable_future_dependent_escape(self):
        states = [{"x": 0}, {"x": 1}]
        result = controlled_invariant(
            states,
            lambda state: [{"d": -1}, {"d": 1}],
            lambda state: [{"u": 0}],
            lambda state, control, disturbance: [
                {"x": state["x"] + control["u"] + disturbance["d"]}
            ],
            lambda state: 0 <= state["x"] <= 1,
            horizon=1,
        )
        self.assertFalse(result)

    def test_robust_invariance_checks_every_successor(self):
        ok = robustly_invariant(
            [{"x": 0}], lambda s: [{"d": -1}, {"d": 1}],
            lambda s, d: [{"x": s["x"] + d["d"]}],
            lambda s: -1 <= s["x"] <= 1,
        )
        self.assertTrue(ok)
        bad = robustly_invariant(
            [{"x": 0}], lambda s: [{"d": -1}, {"d": 1}],
            lambda s, d: [{"x": s["x"] + 2 * d["d"]}],
            lambda s: -1 <= s["x"] <= 1,
        )
        self.assertFalse(bad)


if __name__ == "__main__":
    unittest.main()
