# Main merge gate (manual / platform)

**Status:** active process gate for `main` after STREAM-0 closeout  
**Native GitHub branch protection:** may be unavailable on private free (403 Pro/Team). When unavailable, this document is the operational gate.

## Required before merge to main

1. PR against `main` (no direct force-push).
2. Local or CI evidence: `python3 -m unittest` relevant packs PASS.
3. If REVIEW_PACKAGE touched: `python3 tools/refresh_review_package_digests.py --check` PASS.
4. No silent SOURCE_BASELINE rewrite.
5. Release remains DENY unless scoped decision exists.

## Forbidden

- Force-push to `main`
- Treating green CI as production release
- Self-attestation as sole release evidence
