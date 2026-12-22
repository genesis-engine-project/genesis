# Exact source-code overlap report

- Repositories inspected: 92
- Candidate pairs: 18
- Status: **PARTIAL**
- Method: exact Git blob SHA equality across source-code extensions only.
- No repository was modified; no merge/delete decision is made.

| Classification | Left repository | Right repository | Shared blobs | Jaccard | Same paths |
|---|---|---|---:|---:|---:|
| HIGH_OVERLAP_CANDIDATE | `rtynbirf/uace` | `rtynbirf/uace-pml` | 110 | 0.833 | 4 |
| HIGH_OVERLAP_CANDIDATE | `rtynbirf/POLYMATH-ATLAS-GESTALT-CANON` | `rtynbirf/lean-canon` | 310 | 0.683 | 4 |
| HIGH_OVERLAP_CANDIDATE | `rtynbirf/github-doctrine` | `rtynbirf/github-runbook` | 22 | 0.579 | 4 |
| HIGH_OVERLAP_CANDIDATE | `rtynbirf/ekonomika` | `rtynbirf/red-thread-debt-audit` | 41 | 0.562 | 5 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/ekonomika` | `rtynbirf/rent-mechanism-q43` | 33 | 0.452 | 5 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/ruvson` | `rtynbirf/voice-atlas-llm` | 55 | 0.390 | 5 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/domovoy` | `rtynbirf/domovoy-tweaker` | 103 | 0.379 | 5 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/domovenok` | `rtynbirf/domovoy` | 94 | 0.346 | 4 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/ekspozicii` | `rtynbirf/polymath-tools-atlas` | 24 | 0.329 | 4 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/github-doctrine` | `rtynbirf/repo-doctrine` | 13 | 0.325 | 5 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/ruvson` | `rtynbirf/ruvson-lyrics` | 45 | 0.324 | 6 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/lean-canon` | `rtynbirf/polymath-stckg-core` | 143 | 0.316 | 5 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/ekspozicii` | `rtynbirf/global-video-platforms-registry` | 20 | 0.274 | 4 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/H-PE11-PHOENIX` | `rtynbirf/domovoy` | 71 | 0.260 | 5 |
| SUBSTANTIAL_OVERLAP_CANDIDATE | `rtynbirf/ekspozicii` | `rtynbirf/yazyk-skvoz-epohi` | 18 | 0.247 | 4 |
| SHARED_MODULES_CANDIDATE | `rtynbirf/karaoke-dream` | `rtynbirf/ruvson` | 26 | 0.187 | 6 |
| SHARED_MODULES_CANDIDATE | `rtynbirf/ruvson` | `rtynbirf/ruvson-rse2` | 23 | 0.164 | 4 |
| SHARED_MODULES_CANDIDATE | `rtynbirf/ekspozicii` | `rtynbirf/windows-chronicle` | 11 | 0.153 | 4 |

## Limits

- shared blobs do not prove that repositories are duplicates or mirrors
- different code with equivalent behavior is not detected
- license and provenance compatibility are not inferred
- no files are deleted, merged, rewritten or automatically selected
- human/functional comparison is required before any consolidation
