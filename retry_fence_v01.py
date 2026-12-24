#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Durable, single-host fencing for supervisor-authorized retry attempts.

This module consumes the existing failover decision; it does not execute work
and does not claim exactly-once side effects. SQLite BEGIN IMMEDIATE plus
unique constraints makes a retry authorization single-use across processes
sharing this database on one host. Multi-host fencing requires a shared
transactional service and is deliberately not claimed here.
"""
from __future__ import annotations

import json
import os
from contextlib import closing
from pathlib import Path
import sqlite3
import time
from typing import Any, Callable, Mapping

from execution_supervisor_v01 import evaluate_failover
from genesis_contracts_v01 import sha256_value


class RetryFence:
    """Persistent single-use retry claims backed by SQLite WAL."""

    SCHEMA_VERSION = 1

    def __init__(self, database: str | Path, *, busy_timeout_ms: int = 5000):
        self.database = Path(database)
        if not isinstance(busy_timeout_ms, int) or isinstance(busy_timeout_ms, bool) or busy_timeout_ms < 1:
            raise ValueError("busy_timeout_ms must be a positive integer")
        if self.database.is_symlink():
            raise ValueError("retry fence database must not be a symlink")
        self.database.parent.mkdir(parents=True, exist_ok=True)
        if self.database.parent.is_symlink():
            raise ValueError("retry fence database directory must not be a symlink")
        self.busy_timeout_ms = busy_timeout_ms
        with closing(self._connect()) as connection:
            # Several processes may construct the fence simultaneously. SQLite's
            # journal-mode transition can return SQLITE_BUSY before the configured
            # busy handler helps; retry only this idempotent initialization step.
            deadline = time.monotonic() + self.busy_timeout_ms / 1000
            delay = 0.005
            while True:
                try:
                    mode = connection.execute("PRAGMA journal_mode=WAL").fetchone()
                    if not mode or str(mode[0]).lower() != "wal":
                        raise sqlite3.OperationalError("SQLite refused WAL journal mode")
                    break
                except sqlite3.OperationalError as exc:
                    message = str(exc).lower()
                    if not ("locked" in message or "busy" in message):
                        raise
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise
                    time.sleep(min(delay, remaining))
                    delay = min(delay * 2, 0.1)
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS retry_claims (
                    execution_id TEXT NOT NULL,
                    next_attempt INTEGER NOT NULL,
                    previous_attempt INTEGER NOT NULL,
                    authorization_sha256 TEXT NOT NULL,
                    idempotency_token TEXT NOT NULL UNIQUE,
                    authorization_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (execution_id, next_attempt)
                )
            """)
            connection.execute("""
                CREATE TABLE IF NOT EXISTS retry_fence_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                )
            """)
            row = connection.execute(
                "SELECT value FROM retry_fence_meta WHERE key='schema_version'"
            ).fetchone()
            if row is None:
                connection.execute(
                    "INSERT OR IGNORE INTO retry_fence_meta(key, value) VALUES('schema_version', ?)",
                    (str(self.SCHEMA_VERSION),),
                )
            elif row[0] != str(self.SCHEMA_VERSION):
                raise ValueError("unsupported retry fence schema version")
        try:
            os.chmod(self.database, 0o600)
        except OSError:
            # Permission hardening is best effort on platforms without POSIX modes;
            # SQLite transaction/uniqueness semantics remain mandatory.
            pass

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            str(self.database), timeout=self.busy_timeout_ms / 1000,
            isolation_level=None,
        )
        connection.execute(f"PRAGMA busy_timeout={self.busy_timeout_ms}")
        connection.execute("PRAGMA synchronous=FULL")
        return connection

    def claim_retry(
        self,
        invocation: Mapping[str, Any],
        observation: Mapping[str, Any] | None,
        *,
        policy: Mapping[str, Any] | None,
        evidence_verifier: Callable[[Mapping[str, Any]], bool] | None,
        now=None,
    ) -> dict:
        """Verify and atomically consume one retry authorization.

        Replaying the same verified authorization returns ALREADY_CLAIMED with
        the same idempotency token. A conflicting authorization for the same
        attempt, or an attempt-number gap, is rejected.
        """
        decision = evaluate_failover(
            invocation, observation, policy=policy,
            evidence_verifier=evidence_verifier, now=now,
        )
        if decision.get("decision") != "RETRY_ALLOWED" or decision.get("status") != "PASS":
            return {
                "status": decision.get("status", "UNKNOWN"),
                "decision": "NO_CLAIM",
                "reason": decision.get("reason", "retry_not_authorized"),
            }

        execution_id = decision["execution_id"]
        previous_attempt = decision["previous_attempt"]
        next_attempt = decision["next_attempt"]
        authorization_sha = sha256_value(decision)
        token = sha256_value({
            "kind": "GENESIS_RETRY_IDEMPOTENCY_V1",
            "execution_id": execution_id,
            "next_attempt": next_attempt,
            "authorization_sha256": authorization_sha,
        })
        authorization_json = json.dumps(
            decision, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        )

        try:
            with closing(self._connect()) as connection:
                connection.execute("BEGIN IMMEDIATE")
                existing = connection.execute(
                    """SELECT authorization_sha256, idempotency_token
                       FROM retry_claims WHERE execution_id=? AND next_attempt=?""",
                    (execution_id, next_attempt),
                ).fetchone()
                if existing is not None:
                    connection.execute("COMMIT")
                    if existing[0] == authorization_sha:
                        return {
                            "status": "PASS", "decision": "ALREADY_CLAIMED",
                            "execution_id": execution_id, "next_attempt": next_attempt,
                            "idempotency_token": existing[1],
                        }
                    return {
                        "status": "BLOCKED", "decision": "FENCED",
                        "reason": "attempt_already_claimed_by_different_authorization",
                    }

                latest = connection.execute(
                    "SELECT MAX(next_attempt) FROM retry_claims WHERE execution_id=?",
                    (execution_id,),
                ).fetchone()[0]
                expected_previous = latest if latest is not None else 1
                if previous_attempt != expected_previous:
                    connection.execute("ROLLBACK")
                    return {
                        "status": "BLOCKED", "decision": "FENCED",
                        "reason": "retry_attempt_sequence_gap_or_stale_authorization",
                        "expected_previous_attempt": expected_previous,
                        "actual_previous_attempt": previous_attempt,
                    }

                connection.execute(
                    """INSERT INTO retry_claims
                       (execution_id, next_attempt, previous_attempt,
                        authorization_sha256, idempotency_token, authorization_json)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (execution_id, next_attempt, previous_attempt,
                     authorization_sha, token, authorization_json),
                )
                connection.execute("COMMIT")
        except sqlite3.Error as exc:
            return {
                "status": "UNAVAILABLE", "decision": "NO_CLAIM",
                "reason": f"retry_fence_storage_error:{type(exc).__name__}",
            }

        return {
            "status": "PASS", "decision": "CLAIMED",
            "execution_id": execution_id, "previous_attempt": previous_attempt,
            "next_attempt": next_attempt, "idempotency_token": token,
            "authorization_sha256": authorization_sha,
            "execution_started": False,
        }

    def claims(self, execution_id: str | None = None) -> list[dict]:
        """Return an immutable-style snapshot of persisted claims."""
        with self._connect() as connection:
            if execution_id is None:
                rows = connection.execute(
                    """SELECT execution_id, previous_attempt, next_attempt,
                              authorization_sha256, idempotency_token, created_at
                       FROM retry_claims ORDER BY execution_id, next_attempt"""
                ).fetchall()
            else:
                rows = connection.execute(
                    """SELECT execution_id, previous_attempt, next_attempt,
                              authorization_sha256, idempotency_token, created_at
                       FROM retry_claims WHERE execution_id=? ORDER BY next_attempt""",
                    (execution_id,),
                ).fetchall()
        fields = (
            "execution_id", "previous_attempt", "next_attempt",
            "authorization_sha256", "idempotency_token", "created_at",
        )
        return [dict(zip(fields, row)) for row in rows]
