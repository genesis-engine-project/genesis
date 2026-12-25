#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Durable idempotency claims with fencing tokens for distributed GENESIS workers.

A claim is an execution reservation, not proof that external side effects are
exactly-once. External adapters must pass the fencing token to a downstream
system that enforces it, or use an idempotency key at that boundary.
"""
from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import hashlib
import sqlite3
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Claim:
    execution_id: str
    idempotency_key: str
    owner: str
    fencing_token: int
    lease_expires_at: str
    status: str


class ExecutionClaimLedger:
    """SQLite-backed atomic claim/commit ledger; safe across processes."""

    def __init__(self, path: str | Path):
        self.path = str(path)
        if self.path == ":memory:":
            raise ValueError("file-backed database required for durable claims")
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with closing(self._connect()) as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS execution_claims (
                    idempotency_key TEXT PRIMARY KEY,
                    execution_id TEXT NOT NULL,
                    request_sha256 TEXT NOT NULL,
                    owner TEXT NOT NULL,
                    fencing_token INTEGER NOT NULL CHECK(fencing_token > 0),
                    lease_expires_at TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('CLAIMED','COMMITTED')),
                    result_sha256 TEXT,
                    updated_at TEXT NOT NULL
                )
            """)

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA busy_timeout=30000")
        return db

    @staticmethod
    def _required(value: Any, name: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be non-empty text")
        return value.strip()

    @staticmethod
    def _time(value: datetime) -> datetime:
        if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("now must be timezone-aware")
        return value.astimezone(timezone.utc)

    def claim(self, *, idempotency_key: str, execution_id: str,
              request_sha256: str, owner: str, lease_seconds: int,
              now: datetime | None = None) -> dict:
        key = self._required(idempotency_key, "idempotency_key")
        execution = self._required(execution_id, "execution_id")
        worker = self._required(owner, "owner")
        if not isinstance(request_sha256, str) or len(request_sha256) != 64:
            raise ValueError("request_sha256 must be a SHA-256 hex digest")
        try:
            int(request_sha256, 16)
        except ValueError as exc:
            raise ValueError("request_sha256 must be a SHA-256 hex digest") from exc
        if not isinstance(lease_seconds, int) or isinstance(lease_seconds, bool) or lease_seconds <= 0:
            raise ValueError("lease_seconds must be a positive integer")
        current = self._time(now or datetime.now(timezone.utc))
        expires = (current + timedelta(seconds=lease_seconds)).isoformat()
        stamp = current.isoformat()
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT execution_id,request_sha256,owner,fencing_token,lease_expires_at,status,result_sha256 "
                "FROM execution_claims WHERE idempotency_key=?", (key,)
            ).fetchone()
            if row is None:
                token = 1
                db.execute(
                    "INSERT INTO execution_claims VALUES (?,?,?,?,?,?,?,NULL,?)",
                    (key, execution, request_sha256, worker, token, expires, "CLAIMED", stamp)
                )
                decision = "CLAIMED"
            else:
                old_execution, old_digest, old_owner, old_token, old_expiry, status, result = row
                if old_execution != execution or old_digest != request_sha256:
                    db.execute("ROLLBACK")
                    return {"status": "CONFLICT", "reason": "idempotency_key_reused_for_different_request"}
                if status == "COMMITTED":
                    db.execute("ROLLBACK")
                    return {"status": "ALREADY_COMMITTED", "fencing_token": old_token,
                            "result_sha256": result}
                if datetime.fromisoformat(old_expiry) > current:
                    db.execute("ROLLBACK")
                    return {"status": "BUSY", "owner": old_owner, "fencing_token": old_token,
                            "lease_expires_at": old_expiry}
                token = old_token + 1
                db.execute(
                    "UPDATE execution_claims SET owner=?,fencing_token=?,lease_expires_at=?,updated_at=? "
                    "WHERE idempotency_key=?",
                    (worker, token, expires, stamp, key)
                )
                decision = "RECLAIMED"
            db.execute("COMMIT")
            return {"status": decision, "claim": Claim(execution, key, worker, token, expires, "CLAIMED")}
        except Exception:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    def commit(self, *, idempotency_key: str, execution_id: str,
               owner: str, fencing_token: int, result_sha256: str,
               now: datetime | None = None) -> dict:
        key = self._required(idempotency_key, "idempotency_key")
        execution = self._required(execution_id, "execution_id")
        worker = self._required(owner, "owner")
        if not isinstance(fencing_token, int) or isinstance(fencing_token, bool) or fencing_token < 1:
            raise ValueError("fencing_token must be a positive integer")
        if not isinstance(result_sha256, str) or len(result_sha256) != 64:
            raise ValueError("result_sha256 must be a SHA-256 hex digest")
        try:
            int(result_sha256, 16)
        except ValueError as exc:
            raise ValueError("result_sha256 must be a SHA-256 hex digest") from exc
        current = self._time(now or datetime.now(timezone.utc)).isoformat()
        db = self._connect()
        try:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT execution_id,owner,fencing_token,lease_expires_at,status,result_sha256 "
                "FROM execution_claims WHERE idempotency_key=?", (key,)
            ).fetchone()
            if row is None:
                db.execute("ROLLBACK")
                return {"status": "REJECTED", "reason": "claim_missing"}
            old_execution, old_owner, old_token, expiry, status, old_result = row
            if (old_execution != execution or old_owner != worker or old_token != fencing_token):
                db.execute("ROLLBACK")
                return {"status": "REJECTED", "reason": "stale_or_foreign_fencing_token"}
            if status == "COMMITTED":
                db.execute("ROLLBACK")
                return {"status": "ALREADY_COMMITTED" if old_result == result_sha256 else "CONFLICT",
                        "result_sha256": old_result}
            if datetime.fromisoformat(expiry) <= datetime.fromisoformat(current):
                db.execute("ROLLBACK")
                return {"status": "REJECTED", "reason": "claim_lease_expired"}
            db.execute(
                "UPDATE execution_claims SET status='COMMITTED',result_sha256=?,updated_at=? "
                "WHERE idempotency_key=? AND fencing_token=?",
                (result_sha256, current, key, fencing_token)
            )
            db.execute("COMMIT")
            return {"status": "COMMITTED", "result_sha256": result_sha256}
        except Exception:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()

    def get(self, idempotency_key: str) -> dict | None:
        key = self._required(idempotency_key, "idempotency_key")
        with closing(self._connect()) as db:
            row = db.execute(
                "SELECT execution_id,request_sha256,owner,fencing_token,lease_expires_at,status,result_sha256 "
                "FROM execution_claims WHERE idempotency_key=?", (key,)
            ).fetchone()
        if row is None:
            return None
        return dict(zip(("execution_id","request_sha256","owner","fencing_token",
                         "lease_expires_at","status","result_sha256"), row))
