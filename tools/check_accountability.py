#!/usr/bin/env python3
"""Fail-closed: every PR adds an accountability record covering all its changes."""
import argparse
import datetime
import json
import subprocess
import sys

RECORDS = "accountability/records/"
AUTHORITIES = "accountability/authorities.json"


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def filled_list(value):
    return isinstance(value, list) and bool(value) and all(map(filled, value))


def covers(pattern, path):
    return path == pattern or (pattern.endswith("/**") and path.startswith(pattern[:-2]))


def validate(record, authorities, today):
    if not isinstance(record, dict) or record.get("schema") != "genesis.accountability.v1":
        return ["schema must be genesis.accountability.v1"]
    actor, mandate = record.get("actor"), record.get("mandate")
    if not isinstance(actor, dict) or not isinstance(mandate, dict):
        return ["actor and mandate must be objects"]
    errors = []
    if actor.get("kind") not in ("human", "agent") or not filled(actor.get("id")):
        errors.append("actor needs kind (human|agent) and id")
    humans = authorities["humans"]
    if record.get("accountable_human") not in humans:
        errors.append("accountable_human is not listed in authorities")
    if mandate.get("granted_by") not in humans:
        errors.append("mandate.granted_by is not listed in authorities")
    chain = record.get("delegation_chain")
    if not filled_list(chain) or chain[0] != mandate.get("granted_by") or chain[-1] != actor.get("id"):
        errors.append("delegation_chain must run from the grantor to the actor")
    for key in ("id", "scope"):
        if not filled(mandate.get(key)):
            errors.append(f"mandate.{key} is empty")
    if mandate.get("id") in authorities.get("revoked", []):
        errors.append("mandate is revoked")
    if not filled_list(mandate.get("paths")):
        errors.append("mandate.paths is empty")
    try:
        if datetime.date.fromisoformat(mandate.get("expires", "")) < today:
            errors.append("mandate has expired")
    except (TypeError, ValueError):
        errors.append("mandate.expires must be YYYY-MM-DD")
    for key in ("criteria", "evidence"):
        if not filled_list(record.get(key)):
            errors.append(f"{key} is empty")
    return errors


def check(changes, read_base, read_head, today):
    """changes: [(status, path)] of the PR."""
    text = read_base(AUTHORITIES) or read_head(AUTHORITIES)
    if text is None:
        return ["authorities file is missing"]
    authorities = json.loads(text)
    errors, patterns, added = [], [], 0
    for status, path in changes:
        if not path.startswith(RECORDS):
            continue
        if status != "A" or not path.endswith(".json"):
            errors.append(f"{path}: records are append-only .json files")
            continue
        added += 1
        try:
            record = json.loads(read_head(path))
        except (TypeError, ValueError):
            errors.append(f"{path}: not valid JSON")
            continue
        found = validate(record, authorities, today)
        errors += [f"{path}: {e}" for e in found]
        if not found:
            patterns += record["mandate"]["paths"]
    if not added:
        errors.append(f"no new record in {RECORDS}")
    errors += [f"{path}: outside every mandate" for _, path in changes
               if not path.startswith(RECORDS) and not any(covers(p, path) for p in patterns)]
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    parser.add_argument("--head", default="HEAD")
    args = parser.parse_args()

    def git(*cmd):
        return subprocess.run(["git", *cmd], capture_output=True, encoding="utf-8")

    def reader(ref):
        def read(path):
            result = git("show", f"{ref}:{path}")
            return result.stdout if result.returncode == 0 else None
        return read

    diff = git("diff", "--name-status", "--no-renames", "-z", f"{args.base}...{args.head}")
    if diff.returncode != 0:
        print(diff.stderr, file=sys.stderr)
        return 2
    parts = diff.stdout.split("\0")[:-1]
    changes = list(zip(parts[::2], parts[1::2]))
    errors = check(changes, reader(args.base), reader(args.head), datetime.date.today())
    for error in errors:
        print("FAIL", error)
    print(f"accountability: {len(changes)} files, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
