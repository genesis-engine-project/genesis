"""Operational integrity, identity and continuity checks for GENESIS.

This module deliberately separates:
* integrity of a state/transition against pre-declared mandatory predicates;
* identity of one system across a transition history;
* continuity between distinct systems.

It reports only what the supplied model and observations establish. It is not
a universal physical law and does not infer unobserved behaviour.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, Iterable, Mapping, Sequence
import hashlib
import json


class Finding(str, Enum):
    CONFIRMED_WITHIN_BOUNDS = "ПОДТВЕРЖДЕНО В ЗАДАННЫХ ГРАНИЦАХ"
    VIOLATED = "НАРУШЕНО"
    NOT_ESTABLISHED = "НЕ УСТАНОВЛЕНО"
    OUTSIDE_MODEL = "ВНЕ ОБЛАСТИ МОДЕЛИ"
    IDENTITY_LOST = "ИДЕНТИЧНОСТЬ УТРАЧЕНА"
    IDENTITY_NOT_ESTABLISHED = "ИДЕНТИЧНОСТЬ НЕ УСТАНОВЛЕНА"
    CONTINUITY_NOT_ESTABLISHED = "ПРЕЕМСТВЕННОСТЬ НЕ УСТАНОВЛЕНА"


class ConditionKind(str, Enum):
    MANDATORY = "mandatory"
    CHANGE_WITHIN_LIMITS = "change_within_limits"
    OPTIONAL = "optional"
    CONTINUITY_ONLY = "continuity_only"


@dataclass(frozen=True)
class Condition:
    condition_id: str
    kind: ConditionKind
    predicate: Callable[[Mapping[str, Any], Mapping[str, Any]], bool]
    description: str


@dataclass(frozen=True)
class Criteria:
    criteria_id: str
    version: str
    boundary: str
    identity_rule: Callable[[Sequence[Mapping[str, Any]]], bool]
    continuity_rule: Callable[[Mapping[str, Any], Mapping[str, Any]], bool]
    conditions: tuple[Condition, ...]
    model_scope: str
    allowed_environment: str

    def __post_init__(self) -> None:
        if not self.criteria_id or not self.version or not self.boundary:
            raise ValueError("criteria id, version and system boundary are required")
        ids = [c.condition_id for c in self.conditions]
        if len(ids) != len(set(ids)):
            raise ValueError("condition ids must be unique")
        if not any(c.kind == ConditionKind.MANDATORY for c in self.conditions):
            raise ValueError("at least one mandatory integrity condition is required")


@dataclass(frozen=True)
class Transition:
    source: Mapping[str, Any]
    target: Mapping[str, Any]
    environment: Mapping[str, Any]
    in_model: bool = True
    observation_complete: bool = True
    transition_id: str = ""


@dataclass(frozen=True)
class CheckResult:
    integrity: Finding
    identity: Finding
    continuity: Finding
    criteria_id: str
    criteria_version: str
    boundary: str
    checked_transitions: int
    failed_conditions: tuple[str, ...]
    unknown_conditions: tuple[str, ...]
    assumptions: tuple[str, ...]
    evidence_sha256: str
    failed_continuity_conditions: tuple[str, ...] = ()
    unknown_continuity_conditions: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        return {
            "integrity": self.integrity.value,
            "identity": self.identity.value,
            "continuity": self.continuity.value,
            "criteria_id": self.criteria_id,
            "criteria_version": self.criteria_version,
            "boundary": self.boundary,
            "checked_transitions": self.checked_transitions,
            "failed_conditions": list(self.failed_conditions),
            "unknown_conditions": list(self.unknown_conditions),
            "failed_continuity_conditions": list(self.failed_continuity_conditions),
            "unknown_continuity_conditions": list(self.unknown_continuity_conditions),
            "assumptions": list(self.assumptions),
            "evidence_sha256": self.evidence_sha256,
        }


def _snapshot(value: Mapping[str, Any]) -> dict[str, Any]:
    """Take a detached JSON-compatible snapshot; reject opaque mutable objects."""
    return json.loads(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False))


def evaluate(
    criteria: Criteria,
    transitions: Iterable[Transition],
    *,
    initial_state: Mapping[str, Any],
    final_state: Mapping[str, Any],
    assumptions: Sequence[str] = (),
) -> CheckResult:
    """Evaluate the supplied finite trace; no claim is made beyond its coverage."""
    trace = list(transitions)
    states: list[Mapping[str, Any]] = [_snapshot(initial_state)]
    failed: list[str] = []
    unknown: list[str] = []
    continuity_failed: list[str] = []
    continuity_unknown: list[str] = []
    outside = False

    for index, transition in enumerate(trace):
        if not transition.in_model:
            outside = True
            unknown.append(f"transition[{index}]:outside_model")
            continuity_unknown.append(f"transition[{index}]:outside_model")
            states.append(_snapshot(transition.target))
            continue
        if not transition.observation_complete:
            unknown.append(f"transition[{index}]:incomplete_observation")
        source = _snapshot(transition.source)
        target = _snapshot(transition.target)
        environment = _snapshot(transition.environment)
        # A trace is a sequence, not a bag of individually plausible edges.
        # Reject gaps, forks and a caller-supplied initial state that does not
        # match the first observed source.
        if source != states[-1]:
            failed.append(f"{index}:transition_chain_discontinuity")
        for condition in criteria.conditions:
            if condition.kind == ConditionKind.OPTIONAL:
                continue
            if condition.kind == ConditionKind.CONTINUITY_ONLY:
                try:
                    passed = condition.predicate(source, {"target": target, "environment": environment})
                    if passed is False:
                        continuity_failed.append(f"{index}:{condition.condition_id}")
                    elif passed is not True:
                        continuity_unknown.append(f"{index}:{condition.condition_id}:non_boolean")
                except Exception:
                    continuity_unknown.append(f"{index}:{condition.condition_id}:evaluation_error")
                if not transition.observation_complete:
                    continuity_unknown.append(f"{index}:{condition.condition_id}:incomplete_observation")
                continue
            try:
                passed = condition.predicate(source, {"target": target, "environment": environment})
                if passed is not True:
                    if passed is False:
                        # Mandatory and bounded-change conditions both bind integrity.
                        failed.append(f"{index}:{condition.condition_id}")
                    else:
                        unknown.append(f"{index}:{condition.condition_id}:non_boolean")
            except Exception:
                unknown.append(f"{index}:{condition.condition_id}:evaluation_error")
        if not transition.observation_complete:
            # Missing observations cannot be treated as proof of predicate success.
            unknown.append(f"transition[{index}]:conditions_may_be_unobserved")
        states.append(target)

    if trace and _snapshot(final_state) != states[-1]:
        failed.append("final_state_does_not_match_trace")
    if not trace:
        unknown.append("no_transitions_observed")
        if any(c.kind == ConditionKind.CONTINUITY_ONLY for c in criteria.conditions):
            continuity_unknown.append("no_transitions_observed")
    if failed:
        integrity = Finding.VIOLATED
    elif outside:
        integrity = Finding.OUTSIDE_MODEL
    elif unknown:
        integrity = Finding.NOT_ESTABLISHED
    else:
        integrity = Finding.CONFIRMED_WITHIN_BOUNDS

    # Identity is evaluated on the ordered history, never inferred from a state label.
    try:
        identity_ok = criteria.identity_rule(states)
        identity = (Finding.CONFIRMED_WITHIN_BOUNDS if identity_ok is True
                    else Finding.IDENTITY_LOST if identity_ok is False
                    else Finding.IDENTITY_NOT_ESTABLISHED)
    except Exception:
        identity = Finding.IDENTITY_NOT_ESTABLISHED

    # Continuity is a separate relation between the declared boundary's endpoints.
    try:
        continuity_ok = criteria.continuity_rule(_snapshot(initial_state), _snapshot(final_state))
        if continuity_ok is False:
            continuity_failed.append("endpoint_continuity_rule")
        elif continuity_ok is not True:
            continuity_unknown.append("endpoint_continuity_rule:non_boolean")
    except Exception:
        continuity_unknown.append("endpoint_continuity_rule:evaluation_error")
    continuity = (Finding.CONFIRMED_WITHIN_BOUNDS
                  if not continuity_failed and not continuity_unknown
                  else Finding.CONTINUITY_NOT_ESTABLISHED)

    evidence = {
        "criteria_id": criteria.criteria_id,
        "criteria_version": criteria.version,
        "boundary": criteria.boundary,
        "model_scope": criteria.model_scope,
        "allowed_environment": criteria.allowed_environment,
        "transitions": [
            {
                "id": t.transition_id,
                "source": _snapshot(t.source),
                "target": _snapshot(t.target),
                "environment": _snapshot(t.environment),
                "in_model": t.in_model,
                "observation_complete": t.observation_complete,
            } for t in trace
        ],
        "failed": sorted(failed),
        "unknown": sorted(unknown),
        "continuity_failed": sorted(continuity_failed),
        "continuity_unknown": sorted(continuity_unknown),
        "assumptions": list(assumptions),
    }
    digest = hashlib.sha256(
        json.dumps(evidence, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()
    return CheckResult(
        integrity, identity, continuity, criteria.criteria_id, criteria.version,
        criteria.boundary, len(trace), tuple(sorted(failed)), tuple(sorted(unknown)),
        tuple(assumptions), digest,
        tuple(sorted(continuity_failed)), tuple(sorted(continuity_unknown)),
    )


def robustly_invariant(
    states: Iterable[Mapping[str, Any]],
    allowed_environment: Callable[[Mapping[str, Any]], Iterable[Mapping[str, Any]]],
    post: Callable[[Mapping[str, Any], Mapping[str, Any]], Iterable[Mapping[str, Any]]],
    admissible: Callable[[Mapping[str, Any]], bool],
) -> bool:
    """Finite robust-invariance check: every supplied admissible post-state stays in C."""
    for state in states:
        if not admissible(state):
            return False
        for disturbance in allowed_environment(state):
            successors = list(post(state, disturbance))
            if not successors or any(not admissible(successor) for successor in successors):
                return False
    return True


def controlled_invariant(
    states: Iterable[Mapping[str, Any]],
    allowed_environment: Callable[[Mapping[str, Any]], Iterable[Mapping[str, Any]]],
    admissible_controls: Callable[[Mapping[str, Any]], Iterable[Mapping[str, Any]]],
    post: Callable[[Mapping[str, Any], Mapping[str, Any], Mapping[str, Any]], Iterable[Mapping[str, Any]]],
    admissible: Callable[[Mapping[str, Any]], bool],
    *,
    horizon: int,
) -> bool:
    """Finite-horizon controlled invariance with causal control-before-disturbance.

    At each step a control is selected from the current state before the
    environment disturbance is observed. A control is winning only when every
    allowed disturbance and every resulting successor remains in the
    recursively computed winning set. This is a finite, explicit-state check;
    it is not an infinite-horizon proof or a claim about unenumerated inputs.
    """
    if isinstance(horizon, bool) or not isinstance(horizon, int) or horizon < 0:
        raise ValueError("horizon must be a non-negative integer")

    def key(state: Mapping[str, Any]) -> str:
        return json.dumps(_snapshot(state), sort_keys=True, separators=(",", ":"), allow_nan=False)

    universe = {_key: _state for _key, _state in ((key(s), _snapshot(s)) for s in states)}
    if not universe:
        return False
    if any(not admissible(state) for state in universe.values()):
        return False

    winning = set(universe)
    for _ in range(horizon):
        next_winning: set[str] = set()
        for state_key, state in universe.items():
            controls = list(admissible_controls(state))
            disturbances = list(allowed_environment(state))
            if not controls or not disturbances:
                continue
            for control in controls:
                control_wins = True
                for disturbance in disturbances:
                    successors = list(post(state, control, disturbance))
                    if not successors or any(
                        not admissible(successor) or key(successor) not in winning
                        for successor in successors
                    ):
                        control_wins = False
                        break
                if control_wins:
                    next_winning.add(state_key)
                    break
        winning = next_winning
        if not winning:
            return False
    return all(state_key in winning for state_key in universe)
