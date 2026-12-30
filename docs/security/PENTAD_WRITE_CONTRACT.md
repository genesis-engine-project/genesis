# Pentad write contract (addendum to THREAT_MODEL.md)


`pentad.yml` holds `contents: write` and `pull-requests: write` and runs only on `main`. `tools/pentad_publish.sh` never pushes to `main`: it appends the journal on the branch `pentad/journal` (pushed with `--force-with-lease`), opens one accumulating PR and requests auto-merge, so `main` rules apply to the bot.

- Writes intended: `dm/**` and one `accountability/records/pentad-<run>.json` per delivery.
- Fail-closed: the branch journal is reused only if it extends the journal on `main`.
- Residual risk: the path limit is checked by the accountability record, which the bot writes itself; `PENTAD_TOKEN`, when set, may carry more rights than the job needs.
