#!/usr/bin/env bash
# Тик pentad и доставка журнала в main через один накопительный PR бота.
set -euo pipefail
BRANCH=pentad/journal
git config user.name "pentad-bot"
git config user.email "pentad-bot@users.noreply.github.com"

# Неслитые тики не теряются: журнал ветки берётся, только если он продолжает журнал main.
if git fetch -q origin "$BRANCH" 2>/dev/null; then
  main_size=$(wc -c < dm/ledger.jsonl)
  if git show FETCH_HEAD:dm/ledger.jsonl | head -c "$main_size" | cmp -s - dm/ledger.jsonl; then
    git checkout -q FETCH_HEAD -- dm/ledger.jsonl
  else
    echo "::error::журнал ветки $BRANCH не продолжает журнал main" >&2
    exit 1
  fi
fi

rc=0
python3 pentad/pentad.py --tick dm/ledger.jsonl \
  --observe "https://api.github.com/repos/genesis-engine-project/genesis" --emit dm/state.json || rc=$?
case "$rc" in
  0|2) ;;
  3) echo "::warning::наблюдение не состоялось (сеть/лимиты)" ;;
  *) exit "$rc" ;;
esac

if git diff --quiet HEAD -- dm/ledger.jsonl; then
  echo "журнал не изменился — PR не нужен"
  exit 0
fi

record="accountability/records/pentad-${GITHUB_RUN_ID}.json"
cat > "$record" <<JSON
{
  "schema": "genesis.accountability.v1",
  "actor": {"kind": "agent", "id": "pentad-bot"},
  "accountable_human": "rtynbirf",
  "delegation_chain": ["rtynbirf", "pentad-bot"],
  "mandate": {"id": "pentad-journal", "granted_by": "rtynbirf", "scope": "дозапись журнала pentad",
              "paths": ["dm/**"], "expires": "2027-03-31"},
  "criteria": ["цепочка журнала цела"],
  "evidence": ["workflow pentad, run ${GITHUB_RUN_ID}"]
}
JSON
git checkout -q -B "$BRANCH"
git add dm/ "$record"
git commit -qm "[pentad] тик: свидетельство записано, состояние пересчитано"
git push -q --force-with-lease origin "$BRANCH"

if [ -z "$(gh pr list --head "$BRANCH" --base main --state open --json number --jq '.[].number')" ]; then
  gh pr create --head "$BRANCH" --base main --title "[pentad] журнал свидетельств" \
    --body "Накопительный PR бота pentad. Обновляется каждым тиком."
fi
gh pr merge "$BRANCH" --auto --merge || echo "::warning::автослияние не включено"
