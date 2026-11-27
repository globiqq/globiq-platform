# Cross-stage coverage — design vs actual evidence

| Source | Original count | Stage9 trace treatment |
|---|---:|---|
| Stage6 logical operations | 41 | Referenced through Stage8 operation matrix; **not** 41 endpoint implementations |
| Stage5/6 interaction seams | 16 | Traced through Stage8 seam failure matrix; **not** 16 integration tests |
| Stage6 contract tests | 76 | Prior design list; **none executed on Globiq backend** |
| Stage8 security/reliability test cases | 80 | All crosswalked, marked `NOT_EXECUTED_ON_GLOBIQ_BACKEND` |
| Stage7 validation spikes | 9 | 7 partial/reference-only, 2 blocked; 0 exit criteria fully met |
| Stage7 architecture test candidates | 50 | Still design candidates; not claimed executed |
| Stage6 JSON schemas | 13 | Actually compiled/validated with 13 source fixtures in this session |
| Executed reference + static test cases | 73 | 72 PASS and 1 expected XFAIL; **0 actual product tests** |

All Stage8 test cases in `registers/STAGE8_80_TEST_EXECUTION_CROSSWALK.csv` have original test ID, operation, expected oracle, and explicit product-not-executed status. Any automated test count in Stage9 refers only to local reference/static tests.
