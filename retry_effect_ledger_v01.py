#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Durable, fail-closed side-effect intent and reconciliation ledger.

This is a single-host SQLite ledger. It records an intended external effect
against a retry-fence idempotency token and accepts independently verified
observations. It never executes or automatically replays an external effect.
"""
from __future__ import annotations

import hashlib
import json
from copy import deepcopy
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any, Callable, Mapping


def _canonical(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)


def _sha(value: Any) -> str:
    return hashlib.sha256(_canonical(value).encode("utf-8")).hexdigest()


class EffectLedger:
    """Single-host durable outbox and independent outcome-reconciliation log."""

    SCHEMA_VERSION = "1"
    OUTCOMES = {"APPLIED", "NOT_APPLIED", "UNKNOWN"}

    def __init__(self, database: str | Path, *, busy_timeout_ms: int = 5000):
        self.database = Path(database)
        if not isinstance(busy_timeout_ms, int) or isinstance(busy_timeout_ms, bool) or busy_timeout_ms < 1:
            raise ValueError("busy_timeout_ms must be a positive integer")
        if self.database.is_symlink() or self.database.parent.is_symlink():
            raise ValueError("effect ledger path must not contain symlinks")
        self.database.parent.mkdir(parents=True, exist_ok=True)
        if self.database.is_symlink() or self.database.parent.is_symlink():
            raise ValueError("effect ledger path must not contain symlinks")
        self.busy_timeout_ms = busy_timeout_ms
        with closing(self._connect()) as db:
            db.execute("PRAGMA journal_mode=WAL")
            db.execute("PRAGMA synchronous=FULL")
            db.execute("""CREATE TABLE IF NOT EXISTS effects (
                effect_id TEXT PRIMARY KEY,
                retry_token TEXT NOT NULL,
                effect_name TEXT NOT NULL,
                payload_sha256 TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                state TEXT NOT NULL CHECK(state IN
                    ('PREPARED','APPLIED','NOT_APPLIED','UNKNOWN')),
                evidence_sha256 TEXT,
                observer_id TEXT,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(retry_token, effect_name)
            )""")
            db.execute("""CREATE TABLE IF NOT EXISTS effect_ledger_meta (
                key TEXT PRIMARY KEY, value TEXT NOT NULL
            )""")
            db.execute(
                "INSERT OR IGNORE INTO effect_ledger_meta(key,value) VALUES('schema_version',?)",
                (self.SCHEMA_VERSION,),
            )
            version = db.execute(
                "SELECT value FROM effect_ledger_meta WHERE key='schema_version'"
            ).fetchone()[0]
            if version != self.SCHEMA_VERSION:
                raise ValueError("unsupported effect ledger schema version")
        try:
            os.chmod(self.database, 0o600)
        except OSError:
            pass

    def _connect(self):
        db = sqlite3.connect(str(self.database), timeout=self.busy_timeout_ms / 1000,
                             isolation_level=None)
        db.execute(f"PRAGMA busy_timeout={self.busy_timeout_ms}")
        db.execute("PRAGMA synchronous=FULL")
        return db

    def prepare(self, *, retry_token: str, effect_name: str,
                payload: Mapping[str, Any]) -> dict:
        """Persist one effect intent. Repeated identical calls are idempotent."""
        if not isinstance(retry_token, str) or not retry_token.strip():
            raise ValueError("retry_token must be non-empty")
        if not isinstance(effect_name, str) or not effect_name.strip():
            raise ValueError("effect_name must be non-empty")
        if not isinstance(payload, Mapping):
            raise ValueError("payload must be an object")
        payload_json = _canonical(dict(payload))
        payload_sha = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
        effect_id = _sha({"kind": "GENESIS_EFFECT_V1",
                          "retry_token": retry_token, "effect_name": effect_name})
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT effect_id,payload_sha256,state FROM effects "
                "WHERE retry_token=? AND effect_name=?",
                (retry_token, effect_name),
            ).fetchone()
            if row:
                db.execute("COMMIT")
                if row[1] != payload_sha:
                    return {"status": "BLOCKED", "decision": "CONFLICT",
                            "reason": "effect_intent_payload_conflict",
                            "effect_id": row[0], "state": row[2]}
                return {"status": "PASS", "decision": "ALREADY_PREPARED",
                        "effect_id": row[0], "state": row[2],
                        "payload_sha256": payload_sha}
            db.execute(
                "INSERT INTO effects(effect_id,retry_token,effect_name,payload_sha256,"
                "payload_json,state) VALUES(?,?,?,?,?,'PREPARED')",
                (effect_id, retry_token, effect_name, payload_sha, payload_json),
            )
            db.execute("COMMIT")
        return {"status": "PASS", "decision": "PREPARED", "effect_id": effect_id,
                "state": "PREPARED", "payload_sha256": payload_sha,
                "execution_started": False}

    def begin_dispatch(self, effect_id: str) -> dict:
        """Atomically cross the no-replay boundary before invoking a provider.

        PREPARED -> UNKNOWN is a one-way dispatch-start transition. UNKNOWN is
        deliberately ambiguous after a crash and cannot be dispatched again.
        """
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT state FROM effects WHERE effect_id=?", (effect_id,)
            ).fetchone()
            if row is None:
                db.execute("ROLLBACK")
                return {"status": "NOT_FOUND", "reason": "effect_intent_not_found"}
            state = row[0]
            if state != "PREPARED":
                db.execute("COMMIT")
                return {"status": "BLOCKED", "decision": "DISPATCH_FENCED",
                        "reason": "effect_dispatch_already_started_or_reconciled",
                        "state": state}
            db.execute(
                "UPDATE effects SET state='UNKNOWN', updated_at=CURRENT_TIMESTAMP "
                "WHERE effect_id=? AND state='PREPARED'", (effect_id,)
            )
            changed = db.execute("SELECT changes()").fetchone()[0]
            db.execute("COMMIT")
        if changed != 1:
            return {"status": "BLOCKED", "decision": "DISPATCH_FENCED",
                    "reason": "effect_dispatch_claim_lost"}
        return {"status": "PASS", "decision": "DISPATCH_STARTED",
                "effect_id": effect_id, "state": "UNKNOWN",
                "replay_permitted": False}

    def reconcile(self, effect_id: str, observation: Mapping[str, Any], *,
                  evidence_verifier: Callable[[Mapping[str, Any]], bool] | None) -> dict:
        """Record a witnessed outcome; UNKNOWN is non-terminal and never replayed.

        Observation must bind effect_id, outcome, observer_id and evidence_sha256.
        A terminal state cannot be reversed or contradicted.
        """
        if not isinstance(observation, Mapping):
            return {"status": "BLOCKED", "reason": "observation_must_be_object"}
        if observation.get("effect_id") != effect_id:
            return {"status": "BLOCKED", "reason": "effect_id_mismatch"}
        outcome = observation.get("outcome")
        observer = observation.get("observer_id")
        evidence = observation.get("evidence_sha256")
        if outcome not in self.OUTCOMES:
            return {"status": "BLOCKED", "reason": "invalid_effect_outcome"}
        if not isinstance(observer, str) or not observer.strip():
            return {"status": "BLOCKED", "reason": "observer_id_required"}
        if not isinstance(evidence, str) or len(evidence) != 64:
            return {"status": "BLOCKED", "reason": "evidence_sha256_required"}
        try:
            int(evidence, 16)
        except ValueError:
            return {"status": "BLOCKED", "reason": "evidence_sha256_invalid"}
        if not callable(evidence_verifier):
            return {"status": "BLOCKED", "reason": "independent_evidence_verifier_unavailable"}
        # Verify a detached snapshot. A callback is untrusted code: it must not
        # be able to mutate the observation later persisted as independent proof.
        try:
            verifier_input = deepcopy(dict(observation))
            observation_sha = _sha(verifier_input)
        except Exception as exc:
            return {
                "status": "BLOCKED",
                "reason": f"observation_snapshot_invalid:{type(exc).__name__}",
            }
        try:
            verified = evidence_verifier(verifier_input)
            unchanged = _sha(verifier_input) == observation_sha
        except Exception as exc:
            return {
                "status": "UNKNOWN",
                "reason": f"independent_evidence_verification_error:{type(exc).__name__}",
            }
        if not unchanged:
            return {"status": "BLOCKED", "reason": "evidence_verifier_mutated_observation"}
        if verified is not True:
            return {"status": "BLOCKED", "reason": "independent_evidence_not_verified"}
        evidence_sha = observation_sha
        with closing(self._connect()) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT state,evidence_sha256 FROM effects WHERE effect_id=?",
                (effect_id,),
            ).fetchone()
            if row is None:
                db.execute("ROLLBACK")
                return {"status": "NOT_FOUND", "reason": "effect_intent_not_found"}
            current, previous_evidence = row
            if current in {"APPLIED", "NOT_APPLIED"}:
                db.execute("COMMIT")
                if current == outcome and previous_evidence == evidence_sha:
                    return {"status": "PASS", "decision": "ALREADY_RECONCILED",
                            "effect_id": effect_id, "state": current}
                return {"status": "BLOCKED", "decision": "CONFLICT",
                        "reason": "terminal_effect_outcome_is_immutable",
                        "state": current}
            if current == "UNKNOWN" and outcome == "UNKNOWN" and previous_evidence == evidence_sha:
                db.execute("COMMIT")
                return {"status": "PASS", "decision": "ALREADY_RECONCILED",
                        "effect_id": effect_id, "state": "UNKNOWN"}
            db.execute(
                "UPDATE effects SET state=?, evidence_sha256=?, observer_id=?, "
                "updated_at=CURRENT_TIMESTAMP WHERE effect_id=?",
                (outcome, evidence_sha, observer, effect_id),
            )
            db.execute("COMMIT")
        return {"status": "PASS", "decision": "RECONCILED",
                "effect_id": effect_id, "state": outcome,
                "replay_permitted": False}

    def get(self, effect_id: str) -> dict | None:
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT effect_id,retry_token,effect_name,payload_sha256,payload_json,"
                "state,evidence_sha256,observer_id,updated_at FROM effects WHERE effect_id=?",
                (effect_id,),
            ).fetchone()
        if row is None:
            return None
        keys = ("effect_id","retry_token","effect_name","payload_sha256","payload_json",
                "state","evidence_sha256","observer_id","updated_at")
        result = dict(zip(keys, row))
        result["payload"] = json.loads(result.pop("payload_json"))
        return result
