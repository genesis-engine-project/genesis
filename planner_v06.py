#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.6 — adaptive process ontology and dependency-DAG planner.

The catalog is revisable. For each current goal, the planner selects executable
processes, resolves their required artifacts, builds a dependency DAG, and
schedules resource-compatible parallel batches. Failed capabilities are explicit.
stdlib only.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from math import inf, isfinite, isnan
from typing import Any, Iterable

from engine_v0_2 import digest
from operator_space_v06 import GoalSpec


@dataclass(frozen=True)
class ProcessSpec:
    process_id: str
    requires: tuple[str, ...]
    produces: tuple[str, ...]
    capability: str
    cost: float = 1.0
    risk: float = 0.0
    resources: tuple[str, ...] = ()



def _json_compatible(value: Any) -> bool:
    if value is None or isinstance(value, (str, bool, int)):
        return True
    if isinstance(value, float):
        return isfinite(value)
    if isinstance(value, list):
        return all(_json_compatible(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _json_compatible(item) for key, item in value.items())
    return False


@dataclass(frozen=True)
class ProjectBrief:
    """Optional project brief for the first 30 production setup requirements."""
    work_type: str | None = None
    primary_goal: str | None = None
    target_audience: str | None = None
    age_group: str | None = None
    viewing_platform: str | None = None
    distribution_format: str | None = None
    genre: str | None = None
    subgenre: str | None = None
    artistic_concept: str | None = None
    emotional_impact: str | None = None
    content_purpose: str | None = None
    duration_seconds: float | None = None
    episode_count: int | None = None
    season_count: int | None = None
    technical_specs: dict | None = None
    production_method: str | None = None
    scale: str | None = None
    production_constraints: tuple[str, ...] = ()
    budget: dict | None = None
    schedule: dict | None = None
    team_model: str | None = None
    team: tuple[str, ...] = ()
    decision_owners: tuple[str, ...] = ()
    production_regulations: tuple[str, ...] = ()
    project_structure: dict | None = None
    task_management: dict | None = None
    versioning_policy: dict | None = None
    storage_policy: dict | None = None
    approval_policy: dict | None = None
    quality_policy: dict | None = None
    change_control_policy: dict | None = None
    acceptance_policy: dict | None = None

    @classmethod
    def from_mapping(cls, raw: dict) -> "ProjectBrief":
        if not isinstance(raw, dict):
            raise ValueError("project_brief must be an object")
        unknown = set(raw) - set(cls.__dataclass_fields__)
        if unknown:
            raise ValueError("unknown project_brief fields: " + ", ".join(sorted(str(x) for x in unknown)))
        values = dict(raw)
        for field in ("production_constraints", "team", "decision_owners", "production_regulations"):
            if field in values:
                if not isinstance(values[field], list):
                    raise ValueError(f"project_brief {field} must be a list of strings")
                values[field] = tuple(values[field])
        brief = cls(**values)
        brief.validate()
        return brief

    def validate(self) -> None:
        string_fields = (
            "work_type", "primary_goal", "target_audience", "age_group",
            "viewing_platform", "distribution_format", "genre", "subgenre",
            "artistic_concept", "emotional_impact", "content_purpose",
            "production_method", "scale", "team_model",
        )
        for field in string_fields:
            value = getattr(self, field)
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ValueError(f"project_brief {field} must be a non-empty string")
        if self.duration_seconds is not None and (
            not isinstance(self.duration_seconds, (int, float))
            or isinstance(self.duration_seconds, bool)
            or not isfinite(self.duration_seconds)
            or self.duration_seconds <= 0
        ):
            raise ValueError("project_brief duration_seconds must be finite and positive")
        for field in ("episode_count", "season_count"):
            value = getattr(self, field)
            if value is not None and (
                not isinstance(value, int) or isinstance(value, bool) or value < 1
            ):
                raise ValueError(f"project_brief {field} must be a positive integer")
        for field in ("production_constraints", "team", "decision_owners", "production_regulations"):
            values = getattr(self, field)
            if (not isinstance(values, (tuple, list))
                    or any(not isinstance(item, str) or not item.strip() for item in values)
                    or len(values) != len(set(values))):
                raise ValueError(f"project_brief {field} must contain unique non-empty strings")
        mapping_fields = (
            "technical_specs", "budget", "schedule", "project_structure",
            "task_management", "versioning_policy", "storage_policy",
            "approval_policy", "quality_policy", "change_control_policy",
            "acceptance_policy",
        )
        for field in mapping_fields:
            value = getattr(self, field)
            if value is not None and (not isinstance(value, dict) or not _json_compatible(value)):
                raise ValueError(f"project_brief {field} must be a JSON-compatible object")
        populated = any(
            getattr(self, field) not in (None, (), {})
            for field in (*string_fields, "duration_seconds", "episode_count",
                          "season_count", *mapping_fields, "production_constraints",
                          "team", "decision_owners", "production_regulations")
        )
        if not populated:
            raise ValueError("project_brief must contain at least one populated field")



@dataclass(frozen=True)
class IntentSpec:
    """Machine-readable desired result; constraints shape planning, not a fixed pipeline."""
    intent_id: str
    objective: str
    required_outputs: tuple[str, ...]
    max_cost: float = inf
    max_parallel: int = 4
    initial_artifacts: tuple[str, ...] = ()
    excluded_processes: tuple[str, ...] = ()
    required_approvals: tuple[str, ...] = ()
    acceptance_criteria: dict | None = None
    preferences: dict | None = None
    project_brief: ProjectBrief | None = None

    def validate(self) -> None:
        if not self.intent_id.strip() or not self.objective.strip():
            raise ValueError("intent_id and objective are required")
        if not self.required_outputs or any(
            not isinstance(item, str) or not item.strip()
            for item in self.required_outputs
        ):
            raise ValueError("intent requires at least one named output")
        if len(set(self.required_outputs)) != len(self.required_outputs):
            raise ValueError("required_outputs must be unique")
        if isnan(self.max_cost) or self.max_cost < 0:
            raise ValueError("intent max_cost must be non-negative")
        if not isinstance(self.max_parallel, int) or isinstance(self.max_parallel, bool) or self.max_parallel < 1:
            raise ValueError("intent max_parallel must be a positive integer")
        if not isinstance(self.acceptance_criteria, (dict, type(None))) or not isinstance(self.preferences, (dict, type(None))):
            raise ValueError("acceptance_criteria and preferences must be objects")
        if self.project_brief is not None:
            if not isinstance(self.project_brief, ProjectBrief):
                raise ValueError("project_brief must be a ProjectBrief")
            self.project_brief.validate()
        for group in (self.initial_artifacts, self.excluded_processes, self.required_approvals):
            if not isinstance(group, (tuple, list)) or any(
                not isinstance(item, str) or not item.strip() for item in group
            ):
                raise ValueError("intent list fields must contain non-empty strings")

    @classmethod
    def from_mapping(cls, raw: dict) -> "IntentSpec":
        if not isinstance(raw, dict):
            raise ValueError("intent must be an object")
        allowed = {
            "intent_id", "objective", "required_outputs", "constraints",
            "required_approvals", "acceptance_criteria", "preferences", "project_brief",
        }
        unknown = set(raw) - allowed
        if unknown:
            raise ValueError("unknown intent fields: " + ", ".join(sorted(unknown)))
        if not isinstance(raw.get("intent_id"), str) or not isinstance(raw.get("objective"), str):
            raise ValueError("intent_id and objective must be strings")
        constraints = raw.get("constraints", {})
        if not isinstance(constraints, dict):
            raise ValueError("constraints must be an object")
        allowed_constraints = {"max_cost", "max_parallel", "initial_artifacts", "excluded_processes"}
        unknown_constraints = set(constraints) - allowed_constraints
        if unknown_constraints:
            raise ValueError("unsupported constraints: " + ", ".join(sorted(unknown_constraints)))
        outputs = raw.get("required_outputs", [])
        if not isinstance(outputs, list) or any(not isinstance(x, str) for x in outputs):
            raise ValueError("required_outputs must be a list of strings")
        approvals = raw.get("required_approvals", [])
        if not isinstance(approvals, list) or any(not isinstance(x, str) for x in approvals):
            raise ValueError("required_approvals must be a list of strings")
        for field in ("initial_artifacts", "excluded_processes"):
            value = constraints.get(field, [])
            if not isinstance(value, list) or any(not isinstance(x, str) for x in value):
                raise ValueError(f"{field} must be a list of strings")
        max_parallel = constraints.get("max_parallel", 4)
        if not isinstance(max_parallel, int) or isinstance(max_parallel, bool):
            raise ValueError("max_parallel must be an integer")
        max_cost = constraints.get("max_cost", inf)
        if not isinstance(max_cost, (int, float)) or isinstance(max_cost, bool):
            raise ValueError("max_cost must be numeric")
        acceptance = raw.get("acceptance_criteria", {})
        preferences = raw.get("preferences", {})
        if not isinstance(acceptance, dict) or not isinstance(preferences, dict):
            raise ValueError("acceptance_criteria and preferences must be objects")
        project_brief_raw = raw.get("project_brief")
        project_brief = None if project_brief_raw is None else ProjectBrief.from_mapping(project_brief_raw)
        intent = cls(
            intent_id=str(raw.get("intent_id", "")),
            objective=str(raw.get("objective", "")),
            required_outputs=tuple(outputs),
            max_cost=float(max_cost),
            max_parallel=max_parallel,
            initial_artifacts=tuple(constraints.get("initial_artifacts", ())),
            excluded_processes=tuple(constraints.get("excluded_processes", ())),
            required_approvals=tuple(approvals),
            acceptance_criteria=acceptance,
            preferences=preferences,
            project_brief=project_brief,
        )
        intent.validate()
        return intent


class ProcessCatalog:
    """Versioned, replaceable process knowledge; no process definition is sacred."""

    def __init__(self):
        self.processes: dict[str, ProcessSpec] = {}
        self.history: list[dict] = []
        self._record("bootstrap")

    def _record(self, reason: str) -> None:
        body = {
            "version": len(self.history),
            "reason": reason,
            "processes": [asdict(self.processes[k]) for k in sorted(self.processes)],
        }
        self.history.append({**body, "sha256": digest(body)})

    def upsert(self, process: ProcessSpec, reason: str) -> dict:
        if not process.process_id.strip() or not process.capability.strip():
            raise ValueError("process_id and capability are required")
        if not process.produces or any(not x.strip() for x in process.produces):
            raise ValueError("a process must produce at least one named artifact")
        if process.cost < 0 or process.risk < 0:
            raise ValueError("cost and risk must be non-negative")
        if not reason.strip():
            raise ValueError("a reason is required")
        previous = self.processes.get(process.process_id)
        self.processes[process.process_id] = process
        self._record(reason)
        return {
            "accepted": True, "replaced": previous is not None,
            "catalog_version": len(self.history) - 1,
            "process_id": process.process_id,
        }

    def remove(self, process_id: str, reason: str) -> dict:
        if not reason.strip():
            raise ValueError("a reason is required")
        existed = process_id in self.processes
        self.processes.pop(process_id, None)
        if existed:
            self._record(reason)
        return {"accepted": existed, "catalog_version": len(self.history) - 1}

    def snapshot(self) -> dict:
        return {
            "version": len(self.history) - 1,
            "processes": [asdict(self.processes[k]) for k in sorted(self.processes)],
            "history": self.history,
        }


class DAGPlanner:
    def __init__(self, catalog: ProcessCatalog, risk_weight: float = 1.0):
        if risk_weight < 0:
            raise ValueError("risk_weight must be non-negative")
        self.catalog = catalog
        self.risk_weight = risk_weight

    def _resolve(self, artifact: str, selected: dict[str, ProcessSpec],
                 resolving: frozenset[str], capabilities: set[str],
                 initial: set[str], excluded: set[str]) -> dict[str, ProcessSpec]:
        if artifact in initial:
            return selected
        for process in selected.values():
            if artifact in process.produces:
                return selected
        if artifact in resolving:
            raise ValueError(f"dependency cycle at artifact: {artifact}")

        candidates = [
            p for p in self.catalog.processes.values()
            if artifact in p.produces and p.process_id not in excluded
            and p.capability in capabilities
        ]
        candidates.sort(key=lambda p: (p.cost + self.risk_weight * p.risk, p.process_id))
        if not candidates:
            all_candidates = [
                p for p in self.catalog.processes.values()
                if artifact in p.produces and p.process_id not in excluded
            ]
            if all_candidates:
                needed = sorted({p.capability for p in all_candidates})
                raise LookupError(f"missing capability for {artifact}: {', '.join(needed)}")
            raise LookupError(f"no registered process produces: {artifact}")

        failures = []
        for process in candidates:
            trial = dict(selected)
            try:
                for required in process.requires:
                    trial = self._resolve(
                        required, trial, resolving | {artifact},
                        capabilities, initial, excluded,
                    )
                trial[process.process_id] = process
                return trial
            except (ValueError, LookupError) as exc:
                failures.append(str(exc))
        raise LookupError(
            f"no viable producer for {artifact}; " + " | ".join(failures)
        )

    def plan(self, goal: GoalSpec, available_capabilities: Iterable[str],
             initial_artifacts: Iterable[str] = (), max_cost: float = inf,
             max_parallel: int = 4, excluded_processes: Iterable[str] = ()) -> dict:
        goal.validate()
        if max_cost < 0 or max_parallel < 1:
            raise ValueError("max_cost must be non-negative and max_parallel >= 1")

        capabilities = set(available_capabilities)
        initial = set(initial_artifacts)
        excluded = set(excluded_processes)
        selected: dict[str, ProcessSpec] = {}
        gaps = []
        for output in goal.required_outputs:
            try:
                selected = self._resolve(
                    output, selected, frozenset(), capabilities, initial, excluded
                )
            except (ValueError, LookupError) as exc:
                gaps.append({"output": output, "reason": str(exc)})

        if gaps:
            return self._blocked(
                goal, selected, gaps, "capability_or_dependency_gap",
                initial_artifacts=initial,
            )

        total_cost = sum(p.cost for p in selected.values())
        if total_cost > max_cost:
            return self._blocked(
                goal, selected,
                [{"output": None, "reason": f"budget exceeded: {total_cost}>{max_cost}"}],
                "budget_exceeded", initial_artifacts=initial,
            )

        producer = {}
        for pid, process in selected.items():
            for output in process.produces:
                producer[output] = pid
        dependencies: dict[str, set[str]] = {pid: set() for pid in selected}
        for pid, process in selected.items():
            for required in process.requires:
                parent = producer.get(required)
                if parent and parent != pid:
                    dependencies[pid].add(parent)

        batches = self._schedule(selected, dependencies, max_parallel)
        if batches is None:
            return self._blocked(
                goal, selected,
                [{"output": None, "reason": "dependency graph contains a cycle"}],
                "cycle_detected", initial_artifacts=initial,
            )

        return {
            "schema": "GENESIS-EXECUTION-DAG-0.6",
            "status": "READY",
            "goal_id": goal.goal_id,
            "catalog_version": len(self.catalog.history) - 1,
            "initial_artifacts": sorted(initial),
            "nodes": [
                {"process_id": pid, **asdict(selected[pid]),
                 "depends_on": sorted(dependencies[pid])}
                for pid in sorted(selected)
            ],
            "edges": [
                {"from": parent, "to": child}
                for child in sorted(dependencies)
                for parent in sorted(dependencies[child])
            ],
            "batches": batches,
            "total_cost": total_cost,
            "capability_gaps": [],
            "planner": "deterministic greedy by cost+risk; not a global optimum proof",
        }


    def plan_intent(self, intent: IntentSpec | dict,
                    available_capabilities: Iterable[str]) -> dict:
        """Compile a result intent into the existing process ontology and execution DAG."""
        if isinstance(intent, dict):
            intent = IntentSpec.from_mapping(intent)
        intent.validate()
        goal = GoalSpec(intent.intent_id, intent.required_outputs)
        initial_artifacts = list(intent.initial_artifacts)
        if intent.project_brief is not None and "project_brief" not in initial_artifacts:
            initial_artifacts.append("project_brief")
        plan = self.plan(
            goal,
            available_capabilities,
            initial_artifacts=initial_artifacts,
            max_cost=intent.max_cost,
            max_parallel=intent.max_parallel,
            excluded_processes=intent.excluded_processes,
        )
        plan["intent_id"] = intent.intent_id
        plan["objective"] = intent.objective
        plan["required_approvals"] = list(intent.required_approvals)
        plan["acceptance_criteria"] = dict(intent.acceptance_criteria or {})
        plan["preferences"] = dict(intent.preferences or {})
        plan["project_brief"] = asdict(intent.project_brief) if intent.project_brief is not None else None
        return plan

    def replan(self, goal: GoalSpec, available_capabilities: Iterable[str],
               failed_processes: Iterable[str], **kwargs) -> dict:
        """Rebuild the plan while excluding failed process implementations."""
        return self.plan(
            goal, available_capabilities,
            excluded_processes=set(kwargs.pop("excluded_processes", ())) | set(failed_processes),
            **kwargs,
        )

    ALTERNATIVES_NODE_BUDGET = 512
    ALTERNATIVES_COLLECT_CAP = 32

    def plan_alternatives(self, goal: GoalSpec, available_capabilities: Iterable[str],
                          initial_artifacts: Iterable[str] = (), max_cost: float = inf,
                          max_parallel: int = 4, excluded_processes: Iterable[str] = (),
                          max_alternatives: int = 3) -> dict:
        """Enumerate ranked alternative viable plans for the same goal (law P-04).

        Plural Development: alternative producer choices for the goal outputs are
        first-class — each distinct viable selection is scored and ranked by the
        same cost+risk discipline as the greedy plan, and variants coexist until
        evidence selects one. Supporting (non-goal) artifacts are resolved
        greedily by ``_resolve``; the enumeration branches over goal-output
        producers only, so the search stays deterministic and bounded.

        Read-only: nothing is executed and no journal is written. The node
        budget is fail-closed — when exhausted the result honestly reports
        ``search.truncated = true`` instead of pretending completeness.
        """
        goal.validate()
        if max_cost < 0 or max_parallel < 1:
            raise ValueError("max_cost must be non-negative and max_parallel >= 1")
        if not isinstance(max_alternatives, int) or isinstance(max_alternatives, bool) \
                or max_alternatives < 1:
            raise ValueError("max_alternatives must be a positive integer")

        capabilities = set(available_capabilities)
        initial = set(initial_artifacts)
        excluded = set(excluded_processes)

        greedy = self.plan(goal, available_capabilities, initial_artifacts=initial,
                           max_cost=max_cost, max_parallel=max_parallel,
                           excluded_processes=excluded)

        nodes_visited = 0
        truncated = False
        blocked_variants = 0
        distinct: dict[frozenset, dict[str, ProcessSpec]] = {}

        def candidate_processes(artifact: str) -> list[ProcessSpec]:
            pool = [p for p in self.catalog.processes.values()
                    if artifact in p.produces and p.process_id not in excluded
                    and p.capability in capabilities]
            pool.sort(key=lambda p: (p.cost + self.risk_weight * p.risk, p.process_id))
            return pool

        def cover(index: int, selected: dict[str, ProcessSpec], resolving: frozenset) -> None:
            nonlocal nodes_visited, truncated, blocked_variants
            if truncated or len(distinct) >= self.ALTERNATIVES_COLLECT_CAP:
                return
            if index == len(goal.required_outputs):
                distinct.setdefault(frozenset(selected), dict(selected))
                return
            artifact = goal.required_outputs[index]
            if artifact in initial or any(artifact in p.produces for p in selected.values()):
                cover(index + 1, selected, resolving)
                return
            for process in candidate_processes(artifact):
                if nodes_visited >= self.ALTERNATIVES_NODE_BUDGET:
                    truncated = True
                    return
                nodes_visited += 1
                trial = dict(selected)
                try:
                    for required in process.requires:
                        trial = self._resolve(required, trial, resolving | {artifact},
                                              capabilities, initial, excluded)
                    trial[process.process_id] = process
                except (ValueError, LookupError):
                    blocked_variants += 1
                    continue
                cover(index + 1, trial, resolving)

        cover(0, {}, frozenset())

        alternatives = []
        for selection in distinct.values():
            total_cost = sum(p.cost for p in selection.values())
            total_risk = sum(p.risk for p in selection.values())
            score = total_cost + self.risk_weight * total_risk
            producer = {}
            for pid, process in selection.items():
                for output in process.produces:
                    producer[output] = pid
            dependencies: dict[str, set[str]] = {pid: set() for pid in selection}
            for pid, process in selection.items():
                for required in process.requires:
                    parent = producer.get(required)
                    if parent and parent != pid:
                        dependencies[pid].add(parent)
            batches = self._schedule(selection, dependencies, max_parallel)
            feasible = batches is not None and total_cost <= max_cost
            reason = None
            if batches is None:
                reason = "dependency graph contains a cycle"
            elif total_cost > max_cost:
                reason = f"budget exceeded: {total_cost}>{max_cost}"
            alternatives.append({
                "process_ids": sorted(selection),
                "nodes": [
                    {"process_id": pid, **asdict(selection[pid]),
                     "depends_on": sorted(dependencies[pid])}
                    for pid in sorted(selection)
                ],
                "edges": [
                    {"from": parent, "to": child}
                    for child in sorted(dependencies)
                    for parent in sorted(dependencies[child])
                ],
                "batches": batches,
                "total_cost": total_cost,
                "total_risk": total_risk,
                "score": score,
                "feasible": feasible,
                "reason": reason,
            })

        alternatives.sort(key=lambda a: (not a["feasible"], a["score"],
                                         tuple(a["process_ids"])))
        alternatives = alternatives[:max_alternatives]
        for rank, alt in enumerate(alternatives, start=1):
            alt["rank"] = rank

        greedy_ids = sorted(n["process_id"] for n in greedy.get("nodes", [])) \
            if greedy.get("status") == "READY" else None
        greedy_consistent = greedy_ids is None or any(
            a["process_ids"] == greedy_ids for a in alternatives)

        return {
            "schema": "GENESIS-EXECUTION-DAG-0.6-ALTERNATIVES",
            "status": "ALTERNATIVES" if alternatives else "BLOCKED",
            "goal_id": goal.goal_id,
            "catalog_version": len(self.catalog.history) - 1,
            "initial_artifacts": sorted(initial),
            "greedy_status": greedy["status"],
            "greedy_consistent": greedy_consistent,
            "capability_gaps": [] if alternatives else
                (greedy.get("capability_gaps") or
                 [{"output": None, "reason": "no viable alternative found"}]),
            "alternatives": alternatives,
            "search": {
                "nodes_visited": nodes_visited,
                "node_budget": self.ALTERNATIVES_NODE_BUDGET,
                "truncated": truncated,
                "distinct_found": len(distinct),
                "blocked_variants": blocked_variants,
                "collect_cap": self.ALTERNATIVES_COLLECT_CAP,
            },
            "planner": "deterministic bounded alternatives enumeration over goal-output "
                       "producers; supporting artifacts greedy by cost+risk; "
                       "not a global optimum proof",
        }


    @staticmethod
    def _schedule(selected: dict[str, ProcessSpec],
                  dependencies: dict[str, set[str]], max_parallel: int) -> list[list[str]] | None:
        pending = set(selected)
        completed: set[str] = set()
        batches = []
        while pending:
            ready = sorted(pid for pid in pending if dependencies[pid] <= completed)
            if not ready:
                return None
            batch: list[str] = []
            locked: set[str] = set()
            for pid in ready:
                resources = set(selected[pid].resources)
                if len(batch) < max_parallel and not (locked & resources):
                    batch.append(pid)
                    locked |= resources
            if not batch:
                return None
            batches.append(batch)
            pending.difference_update(batch)
            completed.update(batch)
        return batches

    def _blocked(self, goal: GoalSpec, selected: dict[str, ProcessSpec],
                 gaps: list[dict], reason: str,
                 initial_artifacts: Iterable[str] = ()) -> dict:
        return {
            "schema": "GENESIS-EXECUTION-DAG-0.6",
            "status": "BLOCKED",
            "goal_id": goal.goal_id,
            "catalog_version": len(self.catalog.history) - 1,
            "initial_artifacts": sorted(set(initial_artifacts)),
            "partial_processes": sorted(selected),
            "total_cost": sum(p.cost for p in selected.values()),
            "capability_gaps": gaps,
            "reason": reason,
        }
