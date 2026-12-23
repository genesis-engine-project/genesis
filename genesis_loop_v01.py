#!/usr/bin/env python3
"""GENESIS loop v0.1: intent -> frozen contract -> workers -> plan -> run -> integrity law.

Criterion: docs/principles/LAW_OF_INTEGRITY_PRESERVATION_v1.0.md
  * conditions are fixed and hashed BEFORE any worker is written (sec. 3, 9);
  * the worker author never edits the conditions; repair changes only the worker;
  * every transition is checked, not only the final state (sec. 5.4);
  * integrity, identity and continuity are reported separately (sec. 10);
  * no check -> NOT ESTABLISHED, never accepted (sec. 8).

The LLM is any command: prompt on stdin, answer on stdout.
WARNING: generated code runs in a child process with time/memory limits only.
That is NOT a security sandbox (files and network stay reachable).
"""
from __future__ import annotations

import argparse, json, shlex, subprocess, sys, tempfile
from pathlib import Path

from integrity_criteria_registry_v01 import CriteriaRegistry, digest
from integrity_model_v01 import (Condition, ConditionKind, Criteria, Finding,
                                 Transition, evaluate)
from intent_runtime_v08 import execute_intent
from planner_v06 import IntentSpec, ProcessCatalog, ProcessSpec
from runtime_v06 import WorkerRegistry

JUNK = [None, "", "лол", "ok", 0, [], {}]

CONTRACT_PROMPT = """CONTRACT
Turn the objective into a JSON contract. Answer with JSON only:
{"required_outputs":["name"],
 "processes":[{"id":"p1","requires":[],"produces":["name"],"task":"what to do"}],
 "checks":{"name":[{"id":"c1","description":"...",
   "code":"def check(value, inputs):\\n    return True or False"}]}}
Rules: every produced name has checks; checks test substance (structure,
arithmetic, consistency with inputs and objective), never mere non-emptiness;
values are JSON. Put the facts given in the objective into the checks.
OBJECTIVE: """

WORKER_PROMPT = """WORKER
Write Python (standard library only). Answer with code only:
def run(inputs):  # dict of required artifacts
    return {...}  # dict: produced name -> JSON value
"""

CHILD = r"""
import json, sys
try:
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
    resource.setrlimit(resource.RLIMIT_AS, (1 << 29, 1 << 29))
except Exception:
    pass
req = json.load(sys.stdin)
real, sys.stdout = sys.stdout, sys.stderr
ns = {}
exec(req["code"], ns)
out = ns[req["func"]](*req["args"])
real.write(json.dumps({"out": out}, allow_nan=False))
"""


def call_code(code: str, func: str, *args, timeout: int = 30):
    """Run generated code in a separate process; raise on any failure."""
    with tempfile.TemporaryDirectory() as cwd:
        p = subprocess.run([sys.executable, "-I", "-c", CHILD], cwd=cwd, env={},
                           input=json.dumps({"code": code, "func": func, "args": args}),
                           capture_output=True, text=True, timeout=timeout)
    if p.returncode:
        raise RuntimeError(p.stderr.strip()[-800:])
    return json.loads(p.stdout)["out"]


def strip_fence(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    return text.strip()


def failures(checks: list, value, inputs) -> list[str]:
    bad = []
    for c in checks:
        try:
            if call_code(c["code"], "check", value, inputs) is not True:
                bad.append(f"{c['id']}: {c['description']}")
        except Exception as exc:
            bad.append(f"{c['id']}: check error: {str(exc)[-200:]}")
    return bad


def validate_contract(k: dict) -> None:
    if not isinstance(k, dict):
        raise ValueError("contract must be an object")
    processes = k.get("processes")
    required = k.get("required_outputs")
    checks_by_output = k.get("checks")
    if not isinstance(processes, list) or not processes:
        raise ValueError("processes must be a non-empty list")
    if not isinstance(required, list) or not required:
        raise ValueError("required_outputs must be a non-empty list")
    if any(not isinstance(x, str) or not x.strip() for x in required):
        raise ValueError("required_outputs must contain non-empty strings")
    if len(required) != len(set(required)):
        raise ValueError("required_outputs contains duplicate names")
    if not isinstance(checks_by_output, dict):
        raise ValueError("checks must be an object")

    process_ids = []
    produced = []
    for index, proc in enumerate(processes):
        if not isinstance(proc, dict):
            raise ValueError(f"processes[{index}] must be an object")
        process_id = proc.get("id")
        if not isinstance(process_id, str) or not process_id.strip():
            raise ValueError(f"processes[{index}].id must be a non-empty string")
        process_ids.append(process_id)
        for field in ("requires", "produces"):
            values = proc.get(field)
            if not isinstance(values, list):
                raise ValueError(f"process {process_id}: {field} must be a list")
            if any(not isinstance(x, str) or not x.strip() for x in values):
                raise ValueError(f"process {process_id}: {field} must contain non-empty strings")
            if len(values) != len(set(values)):
                raise ValueError(f"process {process_id}: {field} contains duplicates")
        if not isinstance(proc.get("task"), str) or not proc["task"].strip():
            raise ValueError(f"process {process_id}: task must be a non-empty string")
        produced.extend(proc["produces"])

    if len(process_ids) != len(set(process_ids)):
        raise ValueError("process IDs must be unique; duplicate IDs overwrite catalog entries")
    if not set(required) <= set(produced):
        raise ValueError("required outputs are not produced by the processes")
    if len(produced) != len(set(produced)):
        raise ValueError("one output has two producers")

    available = set(produced)
    for proc in processes:
        missing = set(proc["requires"]) - available
        if missing:
            raise ValueError(f"process {proc['id']} requires unknown outputs: {sorted(missing)}")
        if set(proc["requires"]) & set(proc["produces"]):
            raise ValueError(f"process {proc['id']} cannot require its own outputs")

    for name in produced:
        checks = checks_by_output.get(name)
        if not isinstance(checks, list) or not checks:
            raise ValueError(f"no checks for {name}: integrity cannot be established")
        for check in checks:
            if not isinstance(check, dict) or not isinstance(check.get("id"), str) or not check["id"].strip():
                raise ValueError(f"checks for {name} must have non-empty IDs")
            if not isinstance(check.get("description"), str) or not check["description"].strip():
                raise ValueError(f"checks for {name} must have descriptions")
            if not isinstance(check.get("code"), str) or not check["code"].strip():
                raise ValueError(f"checks for {name} must contain executable code")
        if len([c["id"] for c in checks]) != len(set(c["id"] for c in checks)):
            raise ValueError(f"checks for {name} contain duplicate IDs")
        # Falsifiability: a set of conditions that lets junk through is void.
        for junk in JUNK:
            if not failures(checks, junk, {}):
                raise ValueError(f"checks for {name} accept junk {junk!r}")


def freeze(objective: str, k: dict, run_dir: Path) -> str:
    """Append the criteria to the existing hash-chained registry before execution."""
    conditions = [{"condition_id": f"{n}.{c['id']}", "kind": "mandatory",
                   "description": c["description"], "rule": c["code"]}
                  for n, cs in k["checks"].items() for c in cs]
    CriteriaRegistry(run_dir / "criteria.jsonl").append({
        "schema": "genesis.integrity-criteria", "schema_version": "1.0.0",
        "criteria_id": "loop-" + digest(objective)[:12], "version": "1.0.0",
        "boundary": "artifacts produced by the contract processes",
        "identity_rule": "objective and contract digest unchanged over the history",
        "continuity_rule": "same objective at both ends",
        "model_scope": "one finite run", "allowed_environment": "local child processes",
        "falsification_conditions": "any mandatory check returns not True",
        "conditions": conditions})
    return digest({"objective": objective, "contract": k})


def run_loop(objective: str, llm, run_dir: str | Path, *, contract: dict | None = None,
             attempts: int = 3, allow_local_exec: bool = False) -> dict:
    run_dir = Path(run_dir)
    run_dir.mkdir(parents=True, exist_ok=True)
    log = []

    def done(status, **extra):
        report = {"status": status, "objective": objective, "log": log, **extra}
        (run_dir / "report.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report

    # Generated contract checks, workers and final transition predicates all run
    # as Python code. A programmatic caller must opt in explicitly too; the CLI
    # flag alone is not a security boundary and must not be bypassed via API use.
    if allow_local_exec is not True:
        return done("BLOCKED", reason=(
            "generated code execution is disabled; pass allow_local_exec=True only "
            "in a deliberately trusted environment. This is not a sandbox."
        ), execution_started=False)

    try:
        k = contract or json.loads(strip_fence(llm(CONTRACT_PROMPT + objective)))
        validate_contract(k)
        seal = freeze(objective, k, run_dir)
    except Exception as exc:
        return done("BLOCKED", reason=f"contract rejected: {exc}")
    (run_dir / "contract.json").write_text(
        json.dumps(k, ensure_ascii=False, indent=2), encoding="utf-8")

    catalog, workers, trace, seen = ProcessCatalog(), WorkerRegistry(), [], {}

    def state():
        return {"objective": objective, "seal": digest({"objective": objective, "contract": k}),
                "artifacts": json.loads(json.dumps(seen))}

    def make_worker(proc):
        def worker(inputs):
            feedback = ""
            for n in range(1, attempts + 1):
                code = strip_fence(llm(
                    WORKER_PROMPT + f"OBJECTIVE: {objective}\nTASK: {proc['task']}\n"
                    f"PRODUCES: {proc['produces']}\nINPUTS: {json.dumps(inputs, ensure_ascii=False)}\n"
                    f"CHECKS: {json.dumps({x: k['checks'][x] for x in proc['produces']}, ensure_ascii=False)}\n"
                    + feedback))
                try:
                    out = call_code(code, "run", inputs)
                    bad = [f"{x}.{m}" for x in proc["produces"]
                           for m in failures(k["checks"][x], out[x], inputs)]
                except Exception as exc:
                    bad = [f"run error: {str(exc)[-400:]}"]
                log.append({"process": proc["id"], "attempt": n, "failed": bad})
                if not bad:
                    before = state()
                    seen.update({x: out[x] for x in proc["produces"]})
                    trace.append(Transition(before, state(), {"inputs": inputs},
                                            transition_id=proc["id"]))
                    (run_dir / f"worker_{proc['id']}.py").write_text(code, encoding="utf-8")
                    return {x: out[x] for x in proc["produces"]}
                feedback = f"PREVIOUS CODE FAILED, fix the worker: {bad}\n{code}"
            raise RuntimeError(f"{proc['id']}: conditions not met after {attempts} attempts")
        return worker

    for proc in k["processes"]:
        cap = "gen." + proc["id"]
        catalog.upsert(ProcessSpec(process_id=proc["id"], requires=tuple(proc["requires"]),
                                   produces=tuple(proc["produces"]), capability=cap),
                       reason="contract")
        workers.register(cap, make_worker(proc), version=seal[:16])

    initial = state()
    # max_parallel=1: the trace must be one ordered history.
    result = execute_intent(
        IntentSpec("loop", objective, tuple(k["required_outputs"]), max_parallel=1),
        catalog, workers, journal_path=run_dir / "journal.jsonl", max_retries=0)

    # Re-check the recorded history with the law model, using the frozen conditions.
    def make_condition(name, c):
        def predicate(source, ctx):
            after = ctx["target"]["artifacts"]
            if name not in after or name in source["artifacts"]:
                return source["artifacts"].get(name) == after.get(name)  # no silent mutation
            return call_code(c["code"], "check", after[name], ctx["environment"]["inputs"])
        return Condition(f"{name}.{c['id']}", ConditionKind.MANDATORY, predicate, c["description"])

    criteria = Criteria(
        "loop-" + digest(objective)[:12], "1.0.0", "contract artifacts",
        identity_rule=lambda states: all(s["seal"] == seal and s["objective"] == objective
                                         for s in states),
        continuity_rule=lambda a, b: a["objective"] == b["objective"],
        conditions=tuple(make_condition(n, c) for n, cs in k["checks"].items() for c in cs),
        model_scope="one finite run", allowed_environment="local child processes")
    law = evaluate(criteria, trace, initial_state=initial, final_state=state(),
                   assumptions=("checks are correct for the objective (not proven)",))
    ok = (result["status"] == "ACCEPTED"
          and law.integrity == Finding.CONFIRMED_WITHIN_BOUNDS
          and law.identity == Finding.CONFIRMED_WITHIN_BOUNDS)
    return done("ACCEPTED" if ok else "REJECTED", law=law.as_dict(), seal=seal,
                outputs={n: seen[n] for n in k["required_outputs"] if n in seen} if ok else {})


def command_llm(command: str):
    def llm(prompt: str) -> str:
        p = subprocess.run(shlex.split(command), input=prompt, capture_output=True,
                           text=True, timeout=600)
        if p.returncode:
            raise RuntimeError(f"llm command failed: {p.stderr[-400:]}")
        return p.stdout
    return llm


def main() -> int:
    ap = argparse.ArgumentParser(description="GENESIS: objective -> verified result")
    ap.add_argument("objective")
    ap.add_argument("--llm", default=f"{sys.executable} llm_anthropic_v01.py")
    ap.add_argument("--contract", help="your own frozen contract JSON")
    ap.add_argument("--run-dir", default="loop_run")
    ap.add_argument("--allow-local-exec", action="store_true")
    a = ap.parse_args()
    if not a.allow_local_exec:
        print("Refused: generated code is not sandboxed. Add --allow-local-exec.")
        return 2
    if (Path(a.run_dir) / "criteria.jsonl").exists():
        print("Refused: run dir already holds frozen criteria. Use a new --run-dir.")
        return 2
    k = json.loads(Path(a.contract).read_text(encoding="utf-8")) if a.contract else None
    r = run_loop(a.objective, command_llm(a.llm), a.run_dir, contract=k,
                 allow_local_exec=a.allow_local_exec)
    print(json.dumps({x: r.get(x) for x in ("status", "reason", "outputs", "law")},
                     ensure_ascii=False, indent=2))
    return 0 if r["status"] == "ACCEPTED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
