#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.9 — distributed queues, shared-storage leases and release gate.

Additive layer over GENESIS v0.6/v0.7 contracts. The planning and artifact
semantics of runtime_v06 are preserved; this module coordinates several OS
processes that share one storage root:

- A durable queue in SQLite (WAL): tasks of a READY plan become rows.
- Atomic claim: exactly one claimant wins a queued task; RUNNING tasks carry
  a lease with TTL. Lease expiry alone never proves that a worker stopped.
  An expired task remains blocked until an independent NOT_EXECUTED observation
  is verified by the execution supervisor and explicitly authorizes requeue.
- Fenced completion: only the live lease holder with the exact per-claim
  capability token can heartbeat, complete, fail or abandon; stale processes
  remain fenced even when a worker identity is reused.
- Worker-reported exceptions never auto-retry: they expire the current lease and
  leave the run BLOCKED until independent supervisor evidence is supplied. The
  persisted max_attempts budget is enforced on every path back to QUEUED:
  authorized requeues (supervisor), worker abandons and fresh claims. A task
  whose attempts are exhausted becomes FAILED — budget exhaustion is pure
  arithmetic, so no assumption about side effects is required and a run can
  reach its terminal FAILED state instead of looping forever.
- Content-addressed JSON artifacts (same id formula as runtime_v06) and an
  append-only event journal live in the same store.
- A fail-closed release gate re-verifies record integrity and QA verdicts
  before a goal is declared released.

Scope is honest: this coordinates processes on one shared filesystem. A
networked multi-host store is a later task. stdlib only.
"""
from __future__ import annotations

from contextlib import closing
from datetime import datetime, timezone
import json
import math
import sqlite3
import secrets
import sys
from pathlib import Path
from time import monotonic, sleep, time
from typing import Callable

from engine_v0_2 import canonical, digest
from runtime_v06 import ExecutionEngine, WorkerRegistry
from execution_supervisor_v01 import evaluate_failover

STORE_SCHEMA = "GENESIS-DISTRIBUTED-STORE-1"
RUN_SCHEMA = "GENESIS-RUNTIME-RUN-0.9"
RELEASE_SCHEMA = "GENESIS-RELEASE-MANIFEST-1"

# CD-02 / issue #58 (2026-12-24): process exit codes per terminal run state,
# so CI/schedulers can distinguish success from worker failure by exit code
# instead of parsing JSON. Fail-closed: only ACCEPTED/EMPTY are success;
# FAILED/BLOCKED/STUCK and a timeout (still RUNNING) are distinct non-zero
# codes. JSON state is printed on every path regardless of the code.
TERMINAL_EXIT_CODES = {
    "ACCEPTED": 0,  # every task DONE: the run is verified end-to-end
    "EMPTY": 0,     # nothing queued: clean no-op (idempotent invocation)
    "FAILED": 1,    # recorded failures exist and no work is executable
    "BLOCKED": 2,   # only expired leases remain: supervision is required
    "STUCK": 3,     # queued work exists but nothing is executable
}
TERMINAL_EXIT_TIMEOUT = 5  # run_until_terminal returned while still RUNNING


def terminal_exit_code(state: dict) -> int:
    """Map a run state (see run_state) to a process exit code.

    Success only for ACCEPTED (all tasks DONE) and EMPTY (nothing queued,
    documented deliberate choice from issue #58's non-zero list which covers
    FAILED/BLOCKED/STUCK/timeout only). Unknown final states fail closed
    with a non-zero code.
    """
    final = state.get("final")
    if final == "RUNNING" and state.get("terminal") is not True:
        return TERMINAL_EXIT_TIMEOUT
    return TERMINAL_EXIT_CODES.get(final, 1)

BUSY_TIMEOUT_MS = 20000

_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
  process_id   TEXT PRIMARY KEY,
  capability   TEXT NOT NULL,
  requires     TEXT NOT NULL,
  produces     TEXT NOT NULL,
  resources    TEXT NOT NULL,
  acceptance   TEXT NOT NULL,
  status       TEXT NOT NULL,
  attempt      INTEGER NOT NULL DEFAULT 0,
  max_attempts INTEGER NOT NULL,
  claim_owner  TEXT,
  claim_token  TEXT,
  claim_expires REAL,
  last_error   TEXT,
  created_at   REAL NOT NULL,
  updated_at   REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS artifacts (
  name             TEXT NOT NULL,
  artifact_id      TEXT NOT NULL,
  content_sha256   TEXT NOT NULL,
  producer         TEXT NOT NULL,
  task_id          TEXT,
  parent_artifacts TEXT NOT NULL,
  value            TEXT NOT NULL,
  record_sha256    TEXT NOT NULL,
  created_at       REAL NOT NULL,
  PRIMARY KEY (name, artifact_id)
);
CREATE TABLE IF NOT EXISTS latest (
  name        TEXT PRIMARY KEY,
  artifact_id TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
  seq    INTEGER PRIMARY KEY AUTOINCREMENT,
  at     REAL NOT NULL,
  event  TEXT NOT NULL,
  fields TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status, created_at);
"""


def _connect(db_path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path), timeout=BUSY_TIMEOUT_MS / 1000.0)
    conn.execute(f"PRAGMA busy_timeout={BUSY_TIMEOUT_MS}")
    conn.execute("PRAGMA synchronous=FULL")
    return conn


class DistributedStore:
    """Durable shared queue, artifact registry and journal on one filesystem."""

    def __init__(self, root: str | Path, *, clock_skew_tolerance: float = 0.0):
        # CD-14: leases use wall clocks of several hosts. A lease is treated as
        # live until expires + tolerance; 0 keeps the strict behaviour.
        if (isinstance(clock_skew_tolerance, bool)
                or not isinstance(clock_skew_tolerance, (int, float))
                or not math.isfinite(clock_skew_tolerance) or clock_skew_tolerance < 0):
            raise ValueError("clock_skew_tolerance must be finite and non-negative")
        self.clock_skew_tolerance = float(clock_skew_tolerance)
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.db_path = self.root / "state.db"
        with closing(_connect(self.db_path)) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.executescript(_SCHEMA_SQL)
            columns = {row[1] for row in conn.execute("PRAGMA table_info(tasks)")}
            if "claim_token" not in columns:
                conn.execute("ALTER TABLE tasks ADD COLUMN claim_token TEXT")
            created = conn.execute(
                "SELECT COUNT(*) FROM events WHERE event='STORE_CREATED'"
            ).fetchone()[0]
            if not created:
                conn.execute(
                    "INSERT INTO events(at, event, fields) VALUES (?,?,?)",
                    (time(), "STORE_CREATED",
                     canonical({"schema": STORE_SCHEMA, "root": str(self.root)})),
                )
            conn.commit()

    # ---------------------------------------------------------------- journal
    @staticmethod
    def _event(conn: sqlite3.Connection, event: str, **fields) -> None:
        conn.execute(
            "INSERT INTO events(at, event, fields) VALUES (?,?,?)",
            (time(), event, canonical(fields)),
        )

    def journal(self, limit: int | None = None) -> list[dict]:
        with closing(_connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT seq, at, event, fields FROM events ORDER BY seq"
            ).fetchall()
        entries = [
            {"seq": seq, "at": at, "event": event, "fields": json.loads(fields)}
            for seq, at, event, fields in rows
        ]
        return entries[-limit:] if limit else entries

    # ------------------------------------------------------------- enqueueing
    def enqueue_plan(self, plan: dict, *, max_attempts: int = 2) -> dict:
        if plan.get("status") != "READY":
            raise ValueError("only a READY plan can be enqueued")
        if max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        acceptance = plan.get("acceptance_criteria", {})
        if not isinstance(acceptance, dict):
            raise ValueError("acceptance_criteria must be an object")
        now = time()
        staged = []
        for node in plan["nodes"]:
            rules = {name: acceptance.get(name, {}) for name in node["produces"]}
            staged.append((
                node["process_id"], node["capability"],
                canonical(list(node["requires"])),
                canonical(list(node["produces"])),
                canonical(list(node.get("resources", ()))),
                canonical(rules), max_attempts, now, now,
            ))
        inserted = 0
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                for row in staged:
                    cursor = conn.execute(
                        "INSERT OR IGNORE INTO tasks"
                        "(process_id, capability, requires, produces, resources,"
                        " acceptance, status, max_attempts, created_at, updated_at)"
                        " VALUES (?,?,?,?,?,?,'QUEUED',?,?,?)",
                        row,
                    )
                    if cursor.rowcount == 1:
                        inserted += 1
                        self._event(conn, "TASK_ENQUEUED", task_id=row[0],
                                    capability=row[1])
                        continue
                    existing = conn.execute(
                        "SELECT process_id, capability, requires, produces, resources,"
                        " acceptance, max_attempts FROM tasks WHERE process_id=?",
                        (row[0],),
                    ).fetchone()
                    expected = row[:6] + (row[6],)
                    if existing is None or tuple(existing) != expected:
                        raise ValueError(
                            "task already exists with a different plan contract: "
                            + str(row[0])
                        )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return {"enqueued": inserted, "plan_goal": plan.get("goal_id")}

    def seed_artifacts(self, values: dict) -> dict:
        """Publish externally produced inputs (producer='external')."""
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                ids = self._publish_locked(conn, values, producer="external",
                                           task_id=None, parent_artifacts={})
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return ids

    # ------------------------------------------------------------- artifacts
    @staticmethod
    def _publish_locked(conn: sqlite3.Connection, values: dict, producer: str,
                        task_id: str | None,
                        parent_artifacts: dict[str, str]) -> dict[str, str]:
        if not isinstance(values, dict) or not values:
            raise ValueError("artifact values must be a non-empty object")
        now = time()
        published = {}
        for name, value in values.items():
            frozen = json.loads(canonical(value))
            value_sha = digest(frozen)
            artifact_id = digest({"name": name, "content_sha256": value_sha})
            record = {
                "artifact_id": artifact_id, "name": name,
                "content_sha256": value_sha, "value": frozen,
                "producer": producer, "task_id": task_id,
                "parent_artifacts": dict(parent_artifacts), "created_at": now,
            }
            record_sha = digest(record)
            conn.execute(
                "INSERT OR IGNORE INTO artifacts"
                "(name, artifact_id, content_sha256, producer, task_id,"
                " parent_artifacts, value, record_sha256, created_at)"
                " VALUES (?,?,?,?,?,?,?,?,?)",
                (name, artifact_id, value_sha, producer, task_id,
                 canonical(parent_artifacts), canonical(frozen), record_sha, now),
            )
            conn.execute(
                "INSERT INTO latest(name, artifact_id) VALUES (?,?)"
                " ON CONFLICT(name) DO UPDATE SET artifact_id=excluded.artifact_id",
                (name, artifact_id),
            )
            published[name] = artifact_id
        DistributedStore._event(conn, "ARTIFACTS_PUBLISHED", producer=producer,
                                task_id=task_id, artifacts=dict(published))
        return published

    def latest_artifacts(self) -> dict[str, str]:
        with closing(_connect(self.db_path)) as conn:
            return dict(conn.execute("SELECT name, artifact_id FROM latest"))

    def get_value(self, name: str) -> dict:
        with closing(_connect(self.db_path)) as conn:
            found = conn.execute(
                "SELECT artifact_id FROM latest WHERE name=?", (name,)
            ).fetchone()
            if found is None:
                raise KeyError(f"artifact not published: {name}")
            artifact_id = found[0]
            row = conn.execute(
                "SELECT name, artifact_id, content_sha256, producer, task_id,"
                " parent_artifacts, value, record_sha256, created_at"
                " FROM artifacts WHERE name=? AND artifact_id=?",
                (name, artifact_id),
            ).fetchone()
        if row is None:
            raise KeyError(f"latest pointer references missing artifact: {name}")
        record = {
            "artifact_id": row[1], "name": row[0], "content_sha256": row[2],
            "producer": row[3], "task_id": row[4],
            "parent_artifacts": json.loads(row[5]), "value": json.loads(row[6]),
            "created_at": row[8],
        }
        if digest(record) != row[7]:
            raise ValueError(f"artifact provenance integrity failure: {name}")
        return record

    def verify_integrity(self, names: list[str] | None = None) -> list[str]:
        """Recompute every record/content hash; return failures (empty = clean)."""
        failures = []
        with closing(_connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT name, artifact_id, content_sha256, producer, task_id,"
                " parent_artifacts, value, record_sha256, created_at"
                " FROM artifacts"
            ).fetchall()
        for (name, artifact_id, content_sha, producer, task_id, parents_json,
             value_json, record_sha, created_at) in rows:
            if names is not None and name not in names:
                continue
            record = {
                "artifact_id": artifact_id, "name": name,
                "content_sha256": content_sha, "producer": producer,
                "task_id": task_id, "parent_artifacts": json.loads(parents_json),
                "value": json.loads(value_json), "created_at": created_at,
            }
            if digest(record) != record_sha:
                failures.append(f"record hash mismatch: {name}/{artifact_id[:12]}")
            elif digest(json.loads(value_json)) != content_sha:
                failures.append(f"content hash mismatch: {name}/{artifact_id[:12]}")
        return failures

    # ------------------------------------------------------------- claiming
    def claim(self, owner: str, ttl_seconds: float = 60.0) -> dict | None:
        """Atomically claim queued work; stale RUNNING work requires supervision."""
        if (not isinstance(owner, str) or not owner.strip()
                or not isinstance(ttl_seconds, (int, float)) or isinstance(ttl_seconds, bool)
                or not math.isfinite(ttl_seconds) or ttl_seconds <= 0):
            raise ValueError("owner and finite positive ttl_seconds are required")
        now = time()
        chosen = None
        exhausted = 0
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                latest = dict(conn.execute("SELECT name, artifact_id FROM latest"))
                rows = conn.execute(
                    "SELECT process_id, capability, requires, produces, status,"
                    " attempt, max_attempts"
                    " FROM tasks ORDER BY created_at, process_id"
                ).fetchall()
                for (pid, cap, req_json, prod_json, status,
                     attempt, max_attempts) in rows:
                    if status != "QUEUED":
                        # An expired RUNNING lease is not proof the previous
                        # worker did not execute its side effect.
                        continue
                    if attempt >= max_attempts:
                        # Fail-closed budget enforcement (CD-04/CD-05): exhaustion
                        # is pure arithmetic about attempt counters, so marking
                        # FAILED assumes nothing about worker side effects and
                        # keeps the run's terminal FAILED state reachable.
                        conn.execute(
                            "UPDATE tasks SET status='FAILED', claim_owner=NULL,"
                            " claim_token=NULL, claim_expires=NULL, last_error=?,"
                            " updated_at=?"
                            " WHERE process_id=? AND status='QUEUED' AND attempt>=?",
                            (f"attempts exhausted: {attempt}/{max_attempts}",
                             now, pid, attempt),
                        )
                        self._event(conn, "TASK_ATTEMPTS_EXHAUSTED", task_id=pid,
                                    attempt=attempt, max_attempts=max_attempts,
                                    reason="claim_budget_exhausted")
                        exhausted += 1
                        continue
                    requires = json.loads(req_json)
                    if any(name not in latest for name in requires):
                        continue
                    chosen = {
                        "task_id": pid, "capability": cap,
                        "requires": requires, "produces": json.loads(prod_json),
                    }
                    break
                if chosen is None:
                    # Exhaustion transitions are committed even when nothing
                    # is claimable; only the pure no-work case rolls back.
                    if exhausted:
                        conn.commit()
                    else:
                        conn.rollback()
                    return None
                claim_token = secrets.token_urlsafe(32)
                updated = conn.execute(
                    "UPDATE tasks SET status='RUNNING', claim_owner=?, claim_token=?,"
                    " claim_expires=?, attempt=attempt+1, updated_at=?"
                    " WHERE process_id=? AND status='QUEUED' AND claim_owner IS NULL",
                    (owner, claim_token, now + ttl_seconds, now, chosen["task_id"]),
                ).rowcount
                if updated != 1:
                    if exhausted:
                        conn.commit()
                    else:
                        conn.rollback()
                    return None
                attempt = conn.execute(
                    "SELECT attempt FROM tasks WHERE process_id=?",
                    (chosen["task_id"],),
                ).fetchone()[0]
                self._event(conn, "TASK_CLAIMED", task_id=chosen["task_id"],
                            owner=owner, claim_token_sha256=digest(claim_token),
                            takeover=False, attempt=attempt,
                            ttl_seconds=ttl_seconds)
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        chosen["attempt"] = attempt
        chosen["claim_token"] = claim_token
        chosen["takeover"] = False
        chosen["lease_expires_at"] = now + ttl_seconds
        return chosen

    def authorize_failover(
        self,
        task_id: str,
        observation: dict | None,
        *,
        policy: dict | None,
        evidence_verifier: Callable | None,
        now: datetime | None = None,
    ) -> dict:
        """Requeue stale work only after independent, exact-attempt NOT_EXECUTED proof.

        Verification runs outside the SQLite write transaction. A compare-and-swap
        then ensures the lease and attempt did not change during verification.
        The persisted task retry budget is authoritative.
        """
        if not isinstance(task_id, str) or not task_id.strip():
            return {"status": "FAIL", "decision": "NO_RETRY", "reason": "task_id_invalid"}
        current = now or datetime.now(timezone.utc)
        with closing(_connect(self.db_path)) as conn:
            row = conn.execute(
                "SELECT status, claim_owner, claim_expires, attempt, max_attempts, claim_token"
                " FROM tasks WHERE process_id=?", (task_id,),
            ).fetchone()
        if row is None:
            return {"status": "ABSENT", "decision": "NO_RETRY", "reason": "task_not_found"}
        status, previous_worker, lease_expires, attempt, max_attempts, claim_token = row
        if status != "RUNNING":
            return {"status": "BLOCKED", "decision": "NO_RETRY", "reason": "task_not_running"}
        if not previous_worker or lease_expires is None:
            return {"status": "FAIL", "decision": "NO_RETRY",
                    "reason": "running_task_has_no_valid_lease"}
        invocation = {
            "execution_id": f"{task_id}:{attempt}",
            "worker_id": previous_worker,
            "attempt": attempt,
            "lease_expires_at": datetime.fromtimestamp(
                float(lease_expires) + self.clock_skew_tolerance, timezone.utc
            ).isoformat().replace("+00:00", "Z"),
        }
        effective_policy = dict(policy) if isinstance(policy, dict) else policy
        if isinstance(effective_policy, dict):
            effective_policy["max_attempts"] = max_attempts
        decision = evaluate_failover(
            invocation, observation, policy=effective_policy,
            evidence_verifier=evidence_verifier, now=current,
        )
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                current_row = conn.execute(
                    "SELECT status, claim_owner, claim_expires, attempt, max_attempts, claim_token"
                    " FROM tasks WHERE process_id=?", (task_id,),
                ).fetchone()
                if current_row != row:
                    result = {"status": "BLOCKED", "decision": "NO_RETRY",
                              "reason": "task_lease_changed_during_verification"}
                    self._event(conn, "TASK_FAILOVER_BLOCKED", task_id=task_id,
                                status=result["status"], reason=result["reason"])
                    conn.commit()
                    return result
                if decision.get("decision") != "RETRY_ALLOWED":
                    self._event(
                        conn, "TASK_FAILOVER_BLOCKED", task_id=task_id,
                        status=decision.get("status"), reason=decision.get("reason"),
                        previous_worker=previous_worker, previous_attempt=attempt,
                    )
                    conn.commit()
                    return decision
                updated = conn.execute(
                    "UPDATE tasks SET status='QUEUED', claim_owner=NULL, claim_token=NULL,"
                    " claim_expires=NULL, updated_at=?"
                    " WHERE process_id=? AND status='RUNNING' AND claim_owner=?"
                    " AND attempt=? AND claim_expires=? AND claim_token=?",
                    (time(), task_id, previous_worker, attempt, lease_expires, claim_token),
                ).rowcount
                if updated != 1:
                    conn.rollback()
                    return {"status": "BLOCKED", "decision": "NO_RETRY",
                            "reason": "task_lease_changed_before_requeue"}
                self._event(
                    conn, "TASK_FAILOVER_AUTHORIZED", task_id=task_id,
                    execution_id=invocation["execution_id"],
                    previous_worker=previous_worker, previous_attempt=attempt,
                    next_attempt=attempt + 1,
                    observer_id=decision["observer_id"],
                    evidence_sha256=decision["evidence_sha256"],
                )
                self._event(
                    conn, "TASK_REQUEUED", task_id=task_id,
                    owner=previous_worker, attempt=attempt,
                    reason="independent_not_executed_evidence",
                )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return dict(decision, task_id=task_id, queue_status="QUEUED")

    def heartbeat(self, task_id: str, owner: str, ttl_seconds: float, *, claim_token: str | None = None) -> bool:
        if (not isinstance(ttl_seconds, (int, float)) or isinstance(ttl_seconds, bool)
                or not math.isfinite(ttl_seconds) or ttl_seconds <= 0):
            raise ValueError("ttl_seconds must be finite and positive")
        if not isinstance(claim_token, str) or not claim_token:
            return False
        now = time()
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                updated = conn.execute(
                    "UPDATE tasks SET claim_expires=?, updated_at=?"
                    " WHERE process_id=? AND claim_owner=? AND claim_token=? AND status='RUNNING'"
                    " AND claim_expires IS NOT NULL AND claim_expires >= ?",
                    (now + ttl_seconds, now, task_id, owner, claim_token,
                     now - self.clock_skew_tolerance),
                ).rowcount
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return updated == 1

    def complete(self, task_id: str, owner: str, outputs: dict, *, claim_token: str | None = None) -> bool:
        """Publish outputs and finish the task; only the live lease owner wins."""
        if not isinstance(claim_token, str) or not claim_token:
            return False
        now = time()
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT status, claim_owner, claim_expires, requires,"
                    " produces, acceptance, claim_token FROM tasks WHERE process_id=?",
                    (task_id,),
                ).fetchone()
                if row is None:
                    conn.rollback()
                    return False
                status, lease_owner, claim_expires = row[0], row[1], row[2]
                if (status != "RUNNING" or lease_owner != owner
                        or row[6] != claim_token
                        or claim_expires is None
                        or float(claim_expires) + self.clock_skew_tolerance < now):
                    self._event(conn, "TASK_COMPLETION_REJECTED", task_id=task_id,
                                owner=owner, reason="stale_or_foreign_lease")
                    conn.commit()
                    return False
                produces = json.loads(row[4])
                if not isinstance(outputs, dict) or set(outputs) != set(produces):
                    raise ValueError(
                        "output contract mismatch: expected="
                        f"{sorted(produces)}, actual={sorted(outputs or ())}"
                    )
                acceptance = json.loads(row[5])
                rules = {name: acceptance.get(name, {}) for name in produces}
                ExecutionEngine._verify_output_contract(outputs, rules)
                requires = json.loads(row[3])
                latest = dict(conn.execute("SELECT name, artifact_id FROM latest"))
                parents = {name: latest[name] for name in requires
                           if name in latest}
                self._publish_locked(conn, outputs, producer=task_id,
                                     task_id=task_id, parent_artifacts=parents)
                updated = conn.execute(
                    "UPDATE tasks SET status='DONE', claim_owner=NULL, claim_token=NULL,"
                    " claim_expires=NULL, last_error=NULL, updated_at=?"
                    " WHERE process_id=? AND claim_owner=? AND claim_token=? AND status='RUNNING'",
                    (now, task_id, owner, claim_token),
                ).rowcount
                if updated != 1:
                    conn.rollback()
                    return False
                self._event(conn, "TASK_COMPLETED", task_id=task_id, owner=owner)
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return True

    def fail(self, task_id: str, owner: str, error: str, *, claim_token: str | None = None) -> bool:
        """Record a worker exception without assuming its side effects did not occur.

        The lease is expired immediately so the run becomes BLOCKED and can be
        considered by the independent supervisor. No automatic retry is safe
        without an exact-attempt NOT_EXECUTED observation.
        """
        if not isinstance(claim_token, str) or not claim_token:
            return False
        now = time()
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT status, claim_owner, claim_expires, attempt, claim_token"
                    " FROM tasks WHERE process_id=?", (task_id,)
                ).fetchone()
                if row is None:
                    conn.rollback()
                    return False
                status, lease_owner, claim_expires, attempt, current_token = row
                if (status != "RUNNING" or lease_owner != owner or current_token != claim_token
                        or claim_expires is None or float(claim_expires) < now):
                    self._event(conn, "TASK_FAILURE_REJECTED", task_id=task_id,
                                owner=owner, reason="stale_or_foreign_lease")
                    conn.commit()
                    return False
                conn.execute(
                    "UPDATE tasks SET claim_expires=?, last_error=?, updated_at=?"
                    " WHERE process_id=? AND status='RUNNING' AND claim_owner=?"
                    " AND attempt=? AND claim_token=?",
                    (now, str(error)[:2000], now, task_id, owner, attempt, claim_token),
                )
                self._event(
                    conn, "TASK_FAILURE_REPORTED", task_id=task_id,
                    owner=owner, attempt=attempt, error=str(error)[:2000],
                    retry_requires="independent_NOT_EXECUTED_evidence",
                )
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return True

    def abandon(self, task_id: str, owner: str, reason: str, *, claim_token: str | None = None) -> bool:
        """Release an unstarted claim only while its lease is still live.

        Requeueing is allowed only while the attempt budget has room left;
        an exhausted task becomes FAILED instead of returning to QUEUED.
        """
        if not isinstance(claim_token, str) or not claim_token:
            return False
        now = time()
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT status, claim_owner, claim_token, claim_expires,"
                    " attempt, max_attempts FROM tasks WHERE process_id=?",
                    (task_id,),
                ).fetchone()
                if row is None:
                    conn.rollback()
                    return False
                (status, lease_owner, current_token, claim_expires,
                 attempt, max_attempts) = row
                live_lease = (
                    status == "RUNNING" and lease_owner == owner
                    and current_token == claim_token
                    and claim_expires is not None
                    and float(claim_expires) + self.clock_skew_tolerance >= now
                )
                if not live_lease:
                    conn.commit()
                    return False
                if attempt >= max_attempts:
                    # Fail-closed budget enforcement (CD-04/CD-05).
                    updated = conn.execute(
                        "UPDATE tasks SET status='FAILED', claim_owner=NULL,"
                        " claim_token=NULL, claim_expires=NULL, last_error=?,"
                        " updated_at=?"
                        " WHERE process_id=? AND status='RUNNING'"
                        " AND claim_owner=? AND claim_token=? AND attempt=?",
                        (f"attempts exhausted: {attempt}/{max_attempts}",
                         now, task_id, owner, claim_token, attempt),
                    ).rowcount
                    if updated == 1:
                        self._event(conn, "TASK_ATTEMPTS_EXHAUSTED",
                                    task_id=task_id, owner=owner,
                                    attempt=attempt, max_attempts=max_attempts,
                                    reason="abandon_budget_exhausted")
                else:
                    updated = conn.execute(
                        "UPDATE tasks SET status='QUEUED', claim_owner=NULL,"
                        " claim_token=NULL, claim_expires=NULL, updated_at=?"
                        " WHERE process_id=? AND claim_owner=? AND claim_token=?"
                        " AND status='RUNNING'"
                        " AND claim_expires IS NOT NULL AND claim_expires >= ?",
                        (now, task_id, owner, claim_token,
                         now - self.clock_skew_tolerance),
                    ).rowcount
                    if updated:
                        self._event(conn, "TASK_ABANDONED", task_id=task_id,
                                    owner=owner, reason=str(reason)[:500])
                conn.commit()
            except Exception:
                conn.rollback()
                raise
        return updated == 1

    # ------------------------------------------------------------- run state
    def run_state(self) -> dict:
        now = time()
        with closing(_connect(self.db_path)) as conn:
            rows = conn.execute(
                "SELECT process_id, status, requires, claim_expires, last_error"
                " FROM tasks ORDER BY created_at, process_id"
            ).fetchall()
            latest = dict(conn.execute("SELECT name, artifact_id FROM latest"))
        counts = {"DONE": 0, "FAILED": 0, "QUEUED": 0, "RUNNING": 0}
        stale_running, runnable, errors = [], [], {}
        for (pid, status, req_json, claim_expires, last_error) in rows:
            counts[status] = counts.get(status, 0) + 1
            if last_error:
                errors[pid] = last_error
            if status == "RUNNING" and (
                    claim_expires is None
                    or float(claim_expires) + self.clock_skew_tolerance < now):
                stale_running.append(pid)
            if status == "QUEUED":
                requires = json.loads(req_json)
                if all(name in latest for name in requires):
                    runnable.append(pid)
        total = len(rows)
        active_running = counts["RUNNING"] - len(stale_running)
        nothing_executable = (not active_running and not stale_running
                              and not runnable)
        supervision_blocked = bool(stale_running) and not active_running and not runnable
        if total == 0:
            final, terminal = "EMPTY", True
        elif counts["DONE"] == total:
            final, terminal = "ACCEPTED", True
        elif counts["DONE"] + counts["FAILED"] == total:
            final, terminal = "FAILED", True
        elif supervision_blocked:
            # An expired lease requires independent NOT_EXECUTED evidence.
            final, terminal = "BLOCKED", True
        elif counts["FAILED"] and nothing_executable:
            final, terminal = "FAILED", True
        elif nothing_executable:
            final, terminal = "STUCK", True
        else:
            final, terminal = "RUNNING", False
        return {
            "schema": RUN_SCHEMA,
            "final": final,
            "terminal": terminal,
            "total": total,
            "done": counts["DONE"], "failed": counts["FAILED"],
            "queued": counts["QUEUED"], "running": counts["RUNNING"],
            "stale_running": stale_running,
            "supervision_required": stale_running,
            "runnable_now": runnable,
            "errors": errors,
            "published": sorted(latest),
        }

    def await_terminal(self, timeout: float = 120.0, poll: float = 0.05) -> dict:
        deadline = monotonic() + timeout
        state = self.run_state()
        while not state["terminal"] and monotonic() < deadline:
            sleep(poll)
            state = self.run_state()
        return state

    # ---------------------------------------------------------- release gate
    def build_release_manifest(self, goal_id: str, required_outputs: list[str],
                               *, require_qa_pass: bool = True,
                               required_qa_outputs: list[str] | None = None,
                               qa_subjects: dict[str, str] | None = None) -> dict:
        """Verify integrity and explicitly require QA verdicts for selected outputs.

        required_qa_outputs names artifacts whose value must carry an
        explicit {"status": "PASS"} verdict. This keeps ordinary build
        outputs distinct from QA attestations and prevents absent verdicts
        from being mistaken for passing verdicts.
        """
        if not isinstance(required_outputs, list) or not required_outputs or any(
            not isinstance(name, str) or not name for name in required_outputs
        ):
            raise ValueError("required_outputs must be a non-empty list of names")
        if not isinstance(require_qa_pass, bool):
            raise TypeError("require_qa_pass must be boolean")
        qa_required = required_qa_outputs or []
        if (not isinstance(qa_required, list)
                or any(not isinstance(name, str) or not name for name in qa_required)
                or len(set(qa_required)) != len(qa_required)
                or not set(qa_required).issubset(set(required_outputs))):
            raise ValueError("required_qa_outputs must be unique names included in required_outputs")
        if qa_required and not require_qa_pass:
            raise ValueError("required_qa_outputs require require_qa_pass=True")
        subject_map = qa_subjects or {}
        if (not isinstance(subject_map, dict)
                or any(not isinstance(key, str) or not key for key in subject_map)
                or any(not isinstance(value, str) or not value for value in subject_map.values())
                or set(subject_map) != set(qa_required)
                or not set(subject_map.values()).issubset(set(required_outputs))):
            raise ValueError("qa_subjects must map every required QA output to a required subject output")
        failures = list(self.verify_integrity(names=required_outputs))
        outputs, qa, qa_subject_bindings = {}, {}, {}
        latest = self.latest_artifacts()
        for name in required_outputs:
            if name not in latest:
                failures.append(f"required output not produced: {name}")
                continue
            try:
                record = self.get_value(name)
            except (KeyError, ValueError) as exc:
                failures.append(f"output unreadable: {name}: {exc}")
                continue
            outputs[name] = {
                "artifact_id": record["artifact_id"],
                "content_sha256": record["content_sha256"],
            }
            value = record["value"]
            if isinstance(value, dict) and "status" in value:
                qa[name] = value.get("status")
            if require_qa_pass and name in qa_required:
                verdict = qa.get(name)
                if verdict != "PASS":
                    failures.append(f"required qa verdict for {name}: {verdict if verdict is not None else 'MISSING'}")
                try:
                    subject_record = self.get_value(subject_map[name])
                except (KeyError, ValueError) as exc:
                    failures.append(f"required qa subject unavailable for {name}: {exc}")
                    continue
                subject_value = subject_record.get("value")
                # Binary descriptors have their own content-addressed identity
                # (artifact_id == sha256), distinct from the JSON envelope
                # record ID held by DistributedStore. QA must attest the bytes,
                # while the release manifest records both identities.
                if isinstance(subject_value, dict) and (
                    "artifact_id" in subject_value or "sha256" in subject_value
                ):
                    expected_subject_id = subject_value.get("artifact_id")
                    expected_subject_sha = subject_value.get("sha256")
                    if (not isinstance(expected_subject_id, str)
                            or not isinstance(expected_subject_sha, str)
                            or expected_subject_id != expected_subject_sha):
                        failures.append(f"required subject binary descriptor identity invalid for {subject_map[name]}")
                else:
                    expected_subject_id = subject_record.get("artifact_id")
                    expected_subject_sha = subject_record.get("content_sha256")
                attested_sha = value.get("artifact_sha256", value.get("subject_sha256")) if isinstance(value, dict) else None
                attested_id = value.get("artifact_id", value.get("subject_artifact_id")) if isinstance(value, dict) else None
                if attested_id != expected_subject_id:
                    failures.append(f"required qa subject artifact id mismatch for {name}")
                if attested_sha != expected_subject_sha:
                    failures.append(f"required qa subject digest mismatch for {name}")
                qa_subject_bindings[name] = {
                    "subject_output": subject_map[name],
                    "artifact_id": expected_subject_id,
                    "record_id": subject_record.get("artifact_id"),
                    "sha256": expected_subject_sha,
                    "attested_artifact_id": attested_id,
                    "attested_sha256": attested_sha,
                }
            elif require_qa_pass and name in qa and qa[name] != "PASS":
                failures.append(f"qa verdict for {name}: {qa[name]}")
        status = "RELEASED" if not failures else "REJECTED"
        manifest = {
            "schema": RELEASE_SCHEMA,
            "goal_id": goal_id,
            "status": status,
            "outputs": outputs,
            "qa": qa,
            "qa_subjects": qa_subject_bindings,
            "failures": failures,
            "built_at": time(),
        }
        manifest["manifest_sha256"] = digest(
            {k: v for k, v in manifest.items() if k != "manifest_sha256"}
        )
        with closing(_connect(self.db_path)) as conn:
            conn.execute("BEGIN IMMEDIATE")
            self._event(conn, "RELEASE_DECISION", goal_id=goal_id,
                        release_status=status, failures=failures)
            conn.commit()
        return manifest


class DistributedWorker:
    """One executor process: claim → execute locally → publish → release lease."""

    def __init__(self, owner_id: str, store: DistributedStore,
                 registry: WorkerRegistry, *, ttl_seconds: float = 60.0,
                 poll_interval: float = 0.05):
        if (not isinstance(ttl_seconds, (int, float)) or isinstance(ttl_seconds, bool)
                or not math.isfinite(ttl_seconds) or ttl_seconds <= 0
                or not isinstance(poll_interval, (int, float)) or isinstance(poll_interval, bool)
                or not math.isfinite(poll_interval) or poll_interval <= 0):
            raise ValueError("ttl_seconds and poll_interval must be finite and positive")
        self.owner = owner_id
        self.store = store
        self.registry = registry
        self.ttl = ttl_seconds
        self.poll = poll_interval

    def run_once(self) -> dict | None:
        task = self.store.claim(self.owner, ttl_seconds=self.ttl)
        if task is None:
            return None
        task_id, capability = task["task_id"], task["capability"]
        claim_token = task["claim_token"]
        worker = self.registry.get(capability)
        if worker is None:
            self.store.abandon(
                task_id, self.owner,
                reason=f"capability not registered locally: {capability}",
                claim_token=claim_token,
            )
            return dict(task, result="ABANDONED")
        try:
            inputs = {}
            for name in task["requires"]:
                inputs[name] = self.store.get_value(name)["value"]
            outputs = worker(dict(inputs))
            if not isinstance(outputs, dict):
                raise TypeError("worker must return a dict of named outputs")
            accepted = self.store.complete(task_id, self.owner, outputs, claim_token=claim_token)
            return dict(task, result="COMPLETED" if accepted else "LOST_LEASE")
        except Exception as exc:
            self.store.fail(task_id, self.owner, f"{type(exc).__name__}: {exc}", claim_token=claim_token)
            return dict(task, result="FAILED")

    def run_until_terminal(self, timeout: float = 120.0) -> dict:
        deadline = monotonic() + timeout
        while monotonic() < deadline:
            self.run_once()
            state = self.store.run_state()
            if state["terminal"]:
                return state
            sleep(self.poll)
        return self.store.run_state()


def _load_registry_from_module(module_name: str, store_root: str) -> WorkerRegistry:
    module = __import__(module_name)
    builder: Callable[[str], WorkerRegistry] = module.build_registry
    return builder(store_root)


def main(argv: list[str] | None = None) -> int:
    import argparse
    parser = argparse.ArgumentParser(
        description="GENESIS v0.9 distributed worker process",
    )
    parser.add_argument("--store", required=True, help="shared storage root")
    parser.add_argument("--owner", required=True, help="unique worker id")
    parser.add_argument("--module", required=True,
                        help="module exposing build_registry(store_root)")
    parser.add_argument("--ttl", type=float, default=60.0)
    parser.add_argument("--timeout", type=float, default=180.0)
    args = parser.parse_args(argv)
    registry = _load_registry_from_module(args.module, args.store)
    store = DistributedStore(args.store)
    worker = DistributedWorker(args.owner, store, registry, ttl_seconds=args.ttl)
    state = worker.run_until_terminal(timeout=args.timeout)
    print(json.dumps(state, ensure_ascii=False, sort_keys=True))
    return terminal_exit_code(state)


if __name__ == "__main__":
    sys.exit(main())
