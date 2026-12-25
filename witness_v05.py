#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.5 — независимый свидетель W.

Закрывает пункт 6 плана Operator Genesis: «независимая проверка новизны и корректности»
и формулу W: (e_t, S_{t+1}, ΔO_t, ΔC_t, Π_{t+1}) -> V_t с шестью вердиктами:
  CONFIRMED / PARTIAL / REFUTED / UNKNOWN / NOT_CHECKED / INVALID.

Принцип: свидетель НЕ участвует в генерации и НЕ верит генератору. Он
  - пересчитывает журнал по хэш-цепи (не вызывает verify_ledger — своя реализация);
  - перепроигрывает контрольные случаи родителям и ребёнку (своё исполнение правил);
  - пересчитывает итерацию неподвижной точки по сохранённой траектории (свои шаги);
  - проверяет сверку по провенансу (хэш журнала ветви).
Вердикт может быть отрицательным для собственного же роя — это штатная работа.

stdlib only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from engine_v0_2 import canonical, digest  # noqa: E402
from meta_operator import try_reach_static  # noqa: E402

CONFIRMED, PARTIAL, REFUTED, UNKNOWN, NOT_CHECKED, INVALID = (
    "CONFIRMED", "PARTIAL", "REFUTED", "UNKNOWN", "NOT_CHECKED", "INVALID")


def verify_ledger_independent(events: list) -> bool:
    """Своя реализация сверки хэш-цепи (не engine_v0_2.verify_ledger)."""
    prev = None
    for e in events:
        body = {"seq": e.seq, "kind": e.kind, "before_hash": e.before_hash,
                "after_hash": e.after_hash, "operator_hash": e.operator_hash,
                "payload": e.payload, "previous_event_hash": prev}
        if e.previous_event_hash != prev or digest(body) != e.event_hash:
            return False
        prev = e.event_hash
    return True


class WitnessV05:
    """W: (e_t, S_{t+1}, ΔO_t, ΔC_t, Π_{t+1}) -> V_t."""

    def __init__(self, name: str = "witness-v05"):
        self.name = name

    # ---- новизна: эмерджентная способность действительно эмерджентна?
    def verify_novelty(self, claim: dict, child_rules: tuple, parent_rules_list: list,
                       cases: list) -> dict:
        """claim: {emergent_keys: [...], born_from_version: int}. Свидетель сам исполняет
        правила: ключи, достижимые ребёнком, и union ключей родителей. Подделка новизны
        (ключ уже есть у родителя) => REFUTED. Ребёнок не достигает ключа => INVALID."""
        child_keys: set = set()
        for case in cases:
            r = try_reach_static(child_rules, case)
            if r:
                child_keys |= set(r)
        parent_keys: set = set()
        for pr in parent_rules_list:
            for case in cases:
                r = try_reach_static(pr, case)
                if r:
                    parent_keys |= set(r)
        claimed = set(claim.get("emergent_keys", []))
        truly = child_keys - parent_keys
        if claimed and not claimed.issubset(child_keys):
            return {"verdict": INVALID,
                    "why": "ребёнок не может достичь заявленного ключа ни на одном контрольном случае",
                    "claimed": sorted(claimed), "child_keys": sorted(child_keys)}
        if not claimed.issubset(truly):
            return {"verdict": REFUTED,
                    "why": "заявленная новизна уже достижима родителем",
                    "claimed": sorted(claimed), "truly_emergent": sorted(truly)}
        if not claimed:
            return {"verdict": NOT_CHECKED, "why": "пустая заявка на новизну",
                    "truly_emergent": sorted(truly)}
        return {"verdict": CONFIRMED, "claimed": sorted(claimed),
                "truly_emergent": sorted(truly),
                "method": "свидетель переиграл контрольные случаи родителям и ребёнку независимо"}

    # ---- журнал: корректен ли у компилятора?
    def verify_compiler(self, compiler) -> dict:
        ok = verify_ledger_independent(compiler.events)
        return {"verdict": CONFIRMED if ok else INVALID,
                "events": len(compiler.events), "method": "независимый пересчёт хэш-цепи"}

    # ---- неподвижная точка: траектория честна?
    def verify_fixed_point(self, run_json: dict) -> dict:
        """Пересчитывает заявленную стабилизацию (вход — вывод iterate_fixed_point):
        после stabilized_at все d_q обязаны быть 0, а журнал — строго расти шаг за шагом."""
        steps = run_json["steps"]
        s_at = run_json.get("stabilized_at")
        if s_at is None:
            return {"verdict": UNKNOWN, "why": "стабилизация не заявлена"}
        tail = [s for s in steps if s.get("step", 0) > s_at and "d_q" in s]
        if not tail:
            return {
                "verdict": UNKNOWN,
                "why": "no post-stabilization observation; last-step stabilization is unverified",
                "stabilized_at": s_at,
            }
        stable = all(s["d_q"] == 0.0 for s in tail)
        hl = [s["history_len"] for s in steps if "history_len" in s]
        growing = all(b > a for a, b in zip(hl, hl[1:])) and len(hl) >= 2
        if not stable:
            return {"verdict": REFUTED, "why": "после заявленной стабилизации найден ненулевой d_q",
                    "tail": tail}
        if not growing:
            return {"verdict": INVALID, "why": "журнал не растёт строго — траектория подменена",
                    "history_len": hl}
        return {"verdict": CONFIRMED, "stabilized_at": s_at, "tail_zero_steps": len(tail),
                "history_strictly_growing": True}

    # ---- сведение: происхождение сохранено?
    def verify_reconciliation(self, merged: dict, carrier: dict, account: dict,
                              provenance: dict) -> dict:
        """Independently recompute reconciliation, conflicts and source-journal binding."""
        def canonical_bytes(value):
            return json.dumps(value, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":"), allow_nan=False).encode("utf-8")

        def sha256(value):
            import hashlib
            return hashlib.sha256(canonical_bytes(value)).hexdigest()

        try:
            carrier_history = carrier["history"]
            account_history = account["history"]
            merged_history = merged["history"]
            account_hash = sha256(account_history)
            recorded_relations = provenance.get("R_ij")
            if not isinstance(recorded_relations, list):
                recorded_relations = []

            expected_conflicts = []
            for key, account_value in account["data"].items():
                if key in carrier["data"] and canonical_bytes(carrier["data"][key]) != canonical_bytes(account_value):
                    expected_conflicts.append({
                        "kind": "data-conflict", "key": key,
                        "carrier_value": carrier["data"][key],
                        "account_value": account_value, "resolved": False,
                        "note": "противоречие зафиксировано, не разрешено молча",
                    })
            actual_conflicts = [
                item for item in recorded_relations
                if isinstance(item, dict) and item.get("kind") == "data-conflict"
            ]
            conflicts_match = (
                sorted(canonical_bytes(x) for x in actual_conflicts)
                == sorted(canonical_bytes(x) for x in expected_conflicts)
            )
            expected_data = json.loads(canonical_bytes(carrier["data"]))
            for key, value in account["data"].items():
                if key not in expected_data:
                    expected_data[key] = json.loads(canonical_bytes(value))

            checks = {
                "A_carrier_prefix": merged_history[:len(carrier_history)] == carrier_history,
                "B_account_hash": provenance.get("branch_account_journal_sha256") == account_hash,
                "B_account_journal_kept": provenance.get("branch_account_journal") == account_history,
                "B_carrier_length": provenance.get("branch_carrier_journal_len") == len(carrier_history),
                "C_conflicts_exactly_recorded": conflicts_match,
                "C_conflicts_unresolved": all(item.get("resolved") is False for item in actual_conflicts),
                "data_union_preserves_carrier_and_adds_account_only": merged.get("data") == expected_data,
                "capabilities_union": set(merged["capabilities"]) == set(carrier["capabilities"]) | set(account["capabilities"]),
                "identity_same": merged.get("identity") == carrier.get("identity") == account.get("identity"),
                "account_provenance_marker": f"provenance:{account_hash[:16]}" in merged.get("origin", []),
            }
        except (KeyError, TypeError, ValueError):
            checks = {"input_structure_valid": False}
        all_pass = bool(checks) and all(checks.values())
        verdict = CONFIRMED if all_pass else INVALID
        return {
            "schema": "GENESIS-RECONCILE-WITNESS-0.1",
            "independent_method": "witness-local-canonical-json-sha256-and-merge-recomputation",
            "verdict": verdict,
            "checks": {**checks, "all_pass": all_pass},
            **checks,
            "all_pass": all_pass,
        }

    # ---- сводный вердикт одного такта 𝔊
    def witness_round(self, compiler, delta_O: dict, delta_C: dict, cases: list,
                      claim: dict | None = None) -> dict:
        e = {"ledger": self.verify_compiler(compiler)}
        if delta_O.get("accepted") and child_rules_is_available(delta_O, compiler):
            child = compiler.versions[-1].rules
            parents = [compiler.versions[i].rules for i in range(len(compiler.versions) - 1)]
            if claim is None:
                from meta_operator import detect_emergent
                dC = detect_emergent(child, parents, cases)
                claim = {"emergent_keys": dC["emergent_keys"]}
            e["novelty"] = self.verify_novelty(claim, child, parents, cases)
        verdicts = [v["verdict"] for v in e.values() if isinstance(v, dict) and "verdict" in v]
        if INVALID in verdicts or REFUTED in verdicts:
            overall = INVALID if INVALID in verdicts else REFUTED
        elif PARTIAL in verdicts:
            overall = PARTIAL
        elif verdicts and all(v == CONFIRMED for v in verdicts):
            overall = CONFIRMED
        else:
            overall = UNKNOWN
        return {"schema": "GENESIS-WITNESS-0.5", "witness": self.name,
                "evidence": e, "overall": overall}


def child_rules_is_available(delta_O: dict, compiler) -> bool:
    return delta_O.get("versions_after", 0) > delta_O.get("versions_before", 0)


if __name__ == "__main__":
    # демо: свидетель ловит подделку новизны. Контрольный случай с ПУСТЫМИ данными:
    # счётчик-родитель один падает (нет списка), композит же сначала кладёт список.
    child = (  # композит: кладёт наблюдения И считает
        __import__("engine_v0_2").Rule("set", "observations", ["a", "b", "c"]),
        __import__("engine_v0_2").Rule("derive", "observation_count", "observations"),
    )
    parent_producer = (child[0],)
    parent_counter = (child[1],)
    cases = [{"identity": "PID1", "origin": ["c"], "history": [],
              "data": {}, "capabilities": []}]
    w = WitnessV05()
    honest = w.verify_novelty({"emergent_keys": ["observation_count"]}, child,
                              [parent_producer, parent_counter], cases)
    fake = w.verify_novelty({"emergent_keys": ["observations"]}, child,
                            [parent_producer, parent_counter], cases)
    print(json.dumps({"honest": honest, "fake": fake}, ensure_ascii=False, indent=1))
