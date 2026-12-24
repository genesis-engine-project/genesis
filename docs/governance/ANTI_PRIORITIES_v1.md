# GENESIS Anti-Priorities v1

**Status:** BINDING operational policy  
**Parent:** `docs/migration/ROADMAP_POST_AUDIT_P0_2026-12-24.md` §15

Do **not**:

1. Bulk-merge open PRs to clear the queue.
2. Lift production freeze without fault-injection PASS and a decision record.
3. Merge retry stack tops (#50–#52, #49) before bottom (#35…) has drill evidence.
4. Weaken branch protection / ruleset to land a PR.
5. Open narrative-only audit census PRs without a unique delta to main `AUDIT.md`.
6. Ship half-migrated `src/` layout without green editable install CI.
7. Silently rewrite SOURCE_BASELINE or review digests.
8. Treat agent action as production release authorization.
9. Treat skipped required checks as success.
10. Force-push `main`.

When speed conflicts with this list, **this list wins**.
