#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Durable multi-host fencing for GENESIS external side effects.

Problem. The durable retry fence (PR #35), the side-effect ledger (PR #38)
and the supervised continuation (PR #42) protect a single GENESIS host.
When two hosts can drive the same external resource (same provider account,
same output directory, same publication target), a crashed host may wake up
while a takeover host is already executing, and both may apply the same
external side effect. Python exceptions are not proof that an external
operation did not happen (PR #40), and they are not proof that another host
did not happen either.

Mechanism. Chubby/ZooKeeper-style fail-closed fencing tokens, adapted to the
GENESIS status vocabulary:

- Every grant, renewal, takeover and release is an append-only record in a
  durable SQLite journal (WAL, synchronous=FULL, BEGIN IMMEDIATE). The
  record is committed before the caller receives PASS — never after.
- Records form a tamper-evident hash chain (prev_hash -> record_hash).
- Each resource has a strictly increasing epoch. A takeover always issues
  epoch+1, so an older epoch becomes unfalsifiable history: a host that
  still believes it holds the lease can be detected and rejected.
- check_write is read-only and never mutates state:
    PASS    - the token is the current epoch, its lease is HELD and valid;
    FAIL    - the epoch was superseded or released (fenced out);
    BLOCKED - the epoch is still the latest but its lease expired: the host
              must re-acquire (a fresh epoch) before any external effect;
    forged or malformed tokens are rejected as FAIL, never trusted.
- Storage contention is fail-closed: bounded retries on SQLite lock errors,
  then FencingUnavailable. UNAVAILABLE is never converted into PASS.

The module never executes a side effect itself. It only decides whether a
caller may present a fencing token to the executor. Callers that skip this
check are outside the safety envelope by definition.
"""
from __future__ import annotations

import json
import sqlite3
import time
import uuid
from pathlib import Path
from typing import Any, Callable

from genesis_contracts_v01 import sha256_value

SCHEMA = "genesis.multihost-fencing.v1"

STATE_GRANT = "GRANT"
STATE_EXTEND = "EXTEND"
STATE_RELEASE = "RELEASE"

ACTION_GRANT = "GRANT"
ACTION_EXTEND = "EXTEND"
ACTION_RELEASE = "RELEASE"

STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_BLOCKED = "BLOCKED"

MAX_RESOURCE_BYTES = 256
MAX_HOST_ID_BYTES = 256
MAX_TTL_SECONDS = 24 * 3600
MIN_TTL_SECONDS = 0.001
DEFAULT_BUSY_TIMEOUT_MS = 5_000
DEFAULT_LOCK_RETRY_DEADLINE_S = 15.0
RETRY_BASE_DELAY_S = 0.02

_TOKEN_FIELDS = (
    "seq",
    "resource",
    "epoch",
    "host_id",
    "token_id",
    "action",
    "state",
    "granted_at",
    "expires_at",
    "prev_hash",
    "record_hash",
)


class FencingError(ValueError):
    """Malformed argument or forged token — rejected, never trusted."""


class FencingUnavailable(RuntimeError):
    """Storage did not grant a write lock in time — fail-closed."""


def _validate_short(name: str, value: str, limit: int) -> str:
    if not isinstance(value, str) or not value.strip():
        raise FencingError(f"{name} must be a non-empty string")
    if len(value.encode("utf-8")) > limit:
        raise FencingError(f"{name} exceeds the {limit}-byte limit")
    return value


def _validate_ttl(ttl_s: float) -> float:
    if not isinstance(ttl_s, (int, float)) or isinstance(ttl_s, bool):
        raise FencingError("ttl_s must be a number")
    if not MIN_TTL_SECONDS <= float(ttl_s) <= MAX_TTL_SECONDS:
        raise FencingError(
            f"ttl_s must be within [{MIN_TTL_SECONDS}, {MAX_TTL_SECONDS}]"
        )
    return float(ttl_s)


def _record_payload(record: dict[str, Any]) -> dict[str, Any]:
    payload = {k: v for k, v in record.items() if k != "record_hash"}
    payload["prev_hash"] = record.get("prev_hash", "")
    return payload


class FencingStore:
    """Durable, append-only, hash-chained fencing ledger for one path."""

    def __init__(
        self,
        store_path: str | Path,
        *,
        clock: Callable[[], float] | None = None,
        busy_timeout_ms: int = DEFAULT_BUSY_TIMEOUT_MS,
        lock_retry_deadline_s: float = DEFAULT_LOCK_RETRY_DEADLINE_S,
    ) -> None:
        self._path = Path(store_path)
        if self._path.is_symlink():
            raise FencingError("store path must not be a symlink")
        self._clock = clock or time.time
        self._busy_timeout_ms = int(busy_timeout_ms)
        self._lock_retry_deadline_s = float(lock_retry_deadline_s)
        self._conn = self._open()

    # ------------------------------------------------------------------
    # storage
    # ------------------------------------------------------------------
    def _open(self) -> sqlite3.Connection:
        parent = self._path.parent
        if str(parent):
            parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(
            str(self._path),
            timeout=self._busy_timeout_ms / 1000.0,
            isolation_level=None,
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=FULL")
        conn.execute(f"PRAGMA busy_timeout={self._busy_timeout_ms}")
        self._migrate(conn)
        return conn

    def _migrate(self, conn: sqlite3.Connection) -> None:
        self._write_txn(
            conn,
            [
                (
                    "CREATE TABLE IF NOT EXISTS fencing_journal ("
                    " seq INTEGER PRIMARY KEY AUTOINCREMENT,"
                    " resource TEXT NOT NULL,"
                    " epoch INTEGER NOT NULL,"
                    " host_id TEXT NOT NULL,"
                    " token_id TEXT NOT NULL UNIQUE,"
                    " action TEXT NOT NULL,"
                    " state TEXT NOT NULL,"
                    " granted_at REAL NOT NULL,"
                    " expires_at REAL NOT NULL,"
                    " prev_hash TEXT NOT NULL,"
                    " record_hash TEXT NOT NULL)"
                ),
                (
                    "CREATE TABLE IF NOT EXISTS fencing_epoch ("
                    " resource TEXT PRIMARY KEY,"
                    " current_epoch INTEGER NOT NULL)"
                ),
            ],
        )

    def _write_txn(
        self,
        conn: sqlite3.Connection,
        statements: list[str] | list[tuple[str, tuple]],
    ) -> None:
        deadline = time.monotonic() + self._lock_retry_deadline_s
        delay = RETRY_BASE_DELAY_S
        while True:
            try:
                conn.execute("BEGIN IMMEDIATE")
                for stmt in statements:
                    if isinstance(stmt, str):
                        sql, args = stmt, ()
                    else:
                        sql, args = stmt[0], (stmt[1] if len(stmt) > 1 else ())
                    conn.execute(sql, args)
                conn.execute("COMMIT")
                return
            except sqlite3.OperationalError as exc:
                try:
                    conn.execute("ROLLBACK")
                except sqlite3.OperationalError:
                    pass
                message = str(exc).lower()
                if ("locked" in message or "busy" in message) and time.monotonic() < deadline:
                    time.sleep(delay)
                    delay = min(delay * 2, 0.5)
                    continue
                raise FencingUnavailable(
                    f"fencing storage is unavailable (fail-closed): {exc}"
                ) from exc

    def close(self) -> None:
        self._conn.close()

    # ------------------------------------------------------------------
    # journal primitives
    # ------------------------------------------------------------------
    def _append(
        self,
        conn: sqlite3.Connection,
        *,
        resource: str,
        epoch: int,
        host_id: str,
        action: str,
        state: str,
        granted_at: float,
        expires_at: float,
    ) -> dict[str, Any]:
        row = conn.execute(
            "SELECT record_hash FROM fencing_journal ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        prev_hash = row["record_hash"] if row is not None else ""
        # seq is allocated inside the serialized write transaction BEFORE the
        # hash is computed, so the stored hash always covers the real seq.
        next_seq = int(
            conn.execute(
                "SELECT COALESCE(MAX(seq), 0) + 1 FROM fencing_journal"
            ).fetchone()[0]
        )
        record: dict[str, Any] = {
            "seq": next_seq,
            "resource": resource,
            "epoch": epoch,
            "host_id": host_id,
            "token_id": uuid.uuid4().hex,
            "action": action,
            "state": state,
            "granted_at": granted_at,
            "expires_at": expires_at,
            "prev_hash": prev_hash,
        }
        record["record_hash"] = sha256_value(_record_payload(record))
        conn.execute(
            "INSERT INTO fencing_journal"
            " (seq, resource, epoch, host_id, token_id, action, state,"
            "  granted_at, expires_at, prev_hash, record_hash)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (
                record["seq"],
                record["resource"],
                record["epoch"],
                record["host_id"],
                record["token_id"],
                record["action"],
                record["state"],
                record["granted_at"],
                record["expires_at"],
                record["prev_hash"],
                record["record_hash"],
            ),
        )
        return record

    def _current_epoch(self, conn: sqlite3.Connection, resource: str) -> int:
        row = conn.execute(
            "SELECT current_epoch FROM fencing_epoch WHERE resource=?",
            (resource,),
        ).fetchone()
        return int(row["current_epoch"]) if row is not None else 0

    def _latest_record(
        self, conn: sqlite3.Connection, resource: str, epoch: int
    ) -> dict[str, Any] | None:
        row = conn.execute(
            "SELECT * FROM fencing_journal WHERE resource=? AND epoch=?"
            " ORDER BY seq DESC LIMIT 1",
            (resource, epoch),
        ).fetchone()
        return dict(row) if row is not None else None

    # ------------------------------------------------------------------
    # public API
    # ------------------------------------------------------------------
    def acquire(self, resource: str, host_id: str, ttl_s: float) -> dict[str, Any]:
        """Grant (or take over) the fence for `resource`.

        PASS -> {"token": record}; BLOCKED -> held_by / expires_at; the
        epoch always advances on every successful grant, so any previously
        issued token for this resource becomes fenced-out history.
        """
        resource = _validate_short("resource", resource, MAX_RESOURCE_BYTES)
        host_id = _validate_short("host_id", host_id, MAX_HOST_ID_BYTES)
        ttl = _validate_ttl(ttl_s)
        now = float(self._clock())

        def plan(conn: sqlite3.Connection) -> dict[str, Any]:
            current = self._current_epoch(conn, resource)
            latest = self._latest_record(conn, resource, current)
            if (
                latest is not None
                and latest["state"] == STATE_GRANT
                and latest["host_id"] != host_id
                and float(latest["expires_at"]) > now
            ):
                return {
                    "schema": SCHEMA,
                    "status": STATUS_BLOCKED,
                    "resource": resource,
                    "held_by": latest["host_id"],
                    "expires_at": latest["expires_at"],
                    "current_epoch": current,
                    "reason": "lease held by another host",
                }
            epoch = current + 1
            record = self._append(
                conn,
                resource=resource,
                epoch=epoch,
                host_id=host_id,
                action=ACTION_GRANT,
                state=STATE_GRANT,
                granted_at=now,
                expires_at=now + ttl,
            )
            conn.execute(
                "INSERT INTO fencing_epoch (resource, current_epoch) VALUES (?,?)"
                " ON CONFLICT(resource) DO UPDATE SET current_epoch=excluded.current_epoch",
                (resource, epoch),
            )
            return {
                "schema": SCHEMA,
                "status": STATUS_PASS,
                "resource": resource,
                "token": record,
            }

        return self._transact(plan)

    def renew(self, token: dict[str, Any], ttl_s: float) -> dict[str, Any]:
        """Extend the lease of a currently valid token (same epoch)."""
        ttl = _validate_ttl(ttl_s)
        now = float(self._clock())
        check = self._check_token(token, now=now)
        if check["status"] != STATUS_PASS:
            return dict(
                check,
                schema=SCHEMA,
                action=ACTION_EXTEND,
                reason="renewal refused: token is not currently valid",
            )

        def plan(conn: sqlite3.Connection) -> dict[str, Any]:
            record = self._append(
                conn,
                resource=token["resource"],
                epoch=int(token["epoch"]),
                host_id=token["host_id"],
                action=ACTION_EXTEND,
                state=STATE_EXTEND,
                granted_at=float(token["granted_at"]),
                expires_at=now + ttl,
            )
            return {
                "schema": SCHEMA,
                "status": STATUS_PASS,
                "resource": token["resource"],
                "token": record,
            }

        return self._transact(plan)

    def release(self, token: dict[str, Any]) -> dict[str, Any]:
        """Voluntarily release the fence; the epoch is never reused."""
        now = float(self._clock())
        check = self._check_token(token, now=now)
        if check["status"] == STATUS_FAIL:
            return dict(
                check,
                schema=SCHEMA,
                action=ACTION_RELEASE,
                reason="release refused: token is fenced out",
            )

        def plan(conn: sqlite3.Connection) -> dict[str, Any]:
            record = self._append(
                conn,
                resource=token["resource"],
                epoch=int(token["epoch"]),
                host_id=token["host_id"],
                action=ACTION_RELEASE,
                state=STATE_RELEASE,
                granted_at=float(token["granted_at"]),
                expires_at=float(token["expires_at"]),
            )
            return {
                "schema": SCHEMA,
                "status": STATUS_PASS,
                "resource": token["resource"],
                "token": record,
            }

        return self._transact(plan)

    def check_write(self, token: dict[str, Any]) -> dict[str, Any]:
        """Read-only verdict: may this token drive an external effect now?"""
        return self._check_token(token, now=float(self._clock()))

    def _check_token(self, token: dict[str, Any], *, now: float) -> dict[str, Any]:
        if not isinstance(token, dict):
            raise FencingError("token must be a dict")
        missing = [f for f in _TOKEN_FIELDS if f not in token]
        if missing:
            raise FencingError(f"token is missing fields: {sorted(missing)}")
        row = self._conn.execute(
            "SELECT * FROM fencing_journal WHERE token_id=?",
            (str(token["token_id"]),),
        ).fetchone()
        if row is None:
            return {
                "schema": SCHEMA,
                "status": STATUS_FAIL,
                "reason": "unknown token: never granted by this ledger",
            }
        stored = dict(row)
        if stored["record_hash"] != token.get("record_hash"):
            return {
                "schema": SCHEMA,
                "status": STATUS_FAIL,
                "reason": "forged token: content does not match the ledger",
            }
        epoch = int(token["epoch"])
        current = self._current_epoch(self._conn, str(token["resource"]))
        if epoch < current:
            return {
                "schema": SCHEMA,
                "status": STATUS_FAIL,
                "reason": f"epoch {epoch} superseded by epoch {current}",
            }
        if epoch > current:
            return {
                "schema": SCHEMA,
                "status": STATUS_FAIL,
                "reason": "epoch ahead of the ledger: forged token",
            }
        latest = self._latest_record(self._conn, str(token["resource"]), epoch)
        if latest is None or latest["state"] == STATE_RELEASE:
            return {
                "schema": SCHEMA,
                "status": STATUS_FAIL,
                "reason": "lease released",
            }
        if float(latest["expires_at"]) <= now:
            return {
                "schema": SCHEMA,
                "status": STATUS_BLOCKED,
                "reason": "lease expired: re-acquire a fresh epoch before any effect",
                "expired_at": latest["expires_at"],
            }
        return {
            "schema": SCHEMA,
            "status": STATUS_PASS,
            "resource": token["resource"],
            "epoch": epoch,
            "valid_until": latest["expires_at"],
        }

    # ------------------------------------------------------------------
    # integrity and evidence
    # ------------------------------------------------------------------
    def verify_store(self) -> dict[str, Any]:
        """Recompute the full hash chain; tampering flips PASS to FAIL."""
        rows = [
            dict(r)
            for r in self._conn.execute(
                "SELECT * FROM fencing_journal ORDER BY seq ASC"
            ).fetchall()
        ]
        prev = ""
        for i, rec in enumerate(rows, start=1):
            if rec["prev_hash"] != prev:
                return {
                    "schema": SCHEMA,
                    "status": STATUS_FAIL,
                    "records": len(rows),
                    "reason": f"chain break at seq {rec['seq']}: prev_hash mismatch",
                }
            if rec["record_hash"] != sha256_value(_record_payload(rec)):
                return {
                    "schema": SCHEMA,
                    "status": STATUS_FAIL,
                    "records": len(rows),
                    "reason": f"record tampered at seq {rec['seq']}",
                }
            if rec["seq"] != i:
                return {
                    "schema": SCHEMA,
                    "status": STATUS_FAIL,
                    "records": len(rows),
                    "reason": "non-contiguous sequence numbers",
                }
            prev = rec["record_hash"]
        return {
            "schema": SCHEMA,
            "status": STATUS_PASS,
            "records": len(rows),
            "head": prev,
        }

    def history(self, resource: str) -> list[dict[str, Any]]:
        resource = _validate_short("resource", resource, MAX_RESOURCE_BYTES)
        return [
            dict(r)
            for r in self._conn.execute(
                "SELECT * FROM fencing_journal WHERE resource=? ORDER BY seq ASC",
                (resource,),
            ).fetchall()
        ]

    def evidence(self, resource: str) -> dict[str, Any]:
        """Witness-ready snapshot: journal + chain verification verdict."""
        resource = _validate_short("resource", resource, MAX_RESOURCE_BYTES)
        verdict = self.verify_store()
        return {
            "schema": SCHEMA,
            "kind": "multihost-fencing-evidence",
            "resource": resource,
            "records": self.history(resource),
            "chain_verification": verdict,
        }

    def _transact(
        self,
        plan: Callable[[sqlite3.Connection], dict[str, Any]],
        extra_statements: list | None = None,
    ) -> dict[str, Any]:
        conn = self._conn
        deadline = time.monotonic() + self._lock_retry_deadline_s
        delay = RETRY_BASE_DELAY_S
        while True:
            try:
                conn.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as exc:
                message = str(exc).lower()
                if ("locked" in message or "busy" in message) and time.monotonic() < deadline:
                    time.sleep(delay)
                    delay = min(delay * 2, 0.5)
                    continue
                raise FencingUnavailable(
                    f"fencing storage is unavailable (fail-closed): {exc}"
                ) from exc
            try:
                result = plan(conn)
                conn.execute("COMMIT")
                return result
            except sqlite3.OperationalError as exc:
                try:
                    conn.execute("ROLLBACK")
                except sqlite3.OperationalError:
                    pass
                message = str(exc).lower()
                if ("locked" in message or "busy" in message) and time.monotonic() < deadline:
                    time.sleep(delay)
                    delay = min(delay * 2, 0.5)
                    continue
                raise FencingUnavailable(
                    f"fencing storage is unavailable (fail-closed): {exc}"
                ) from exc
            except Exception:
                try:
                    conn.execute("ROLLBACK")
                except sqlite3.OperationalError:
                    pass
                raise
