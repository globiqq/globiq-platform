# 23 — JSON Schema Validation — Static Only

- `case_create`: **PASS** — Schema compiles and synthetic fixture conforms
- `catalog_item`: **PASS** — Schema compiles and synthetic fixture conforms
- `catalog_release`: **PASS** — Schema compiles and synthetic fixture conforms
- `comparison_detail`: **PASS** — Schema compiles and synthetic fixture conforms
- `comparison_request`: **PASS** — Schema compiles and synthetic fixture conforms
- `error`: **PASS** — Schema compiles and synthetic fixture conforms
- `extraction_request`: **PASS** — Schema compiles and synthetic fixture conforms
- `extraction_result`: **PASS** — Schema compiles and synthetic fixture conforms
- `hold_resolution`: **PASS** — Schema compiles and synthetic fixture conforms
- `link_confirmation`: **PASS** — Schema compiles and synthetic fixture conforms
- `provenance_amendment`: **PASS** — Schema compiles and synthetic fixture conforms
- `review_confirmation`: **PASS** — Schema compiles and synthetic fixture conforms
- `viewer_lifecycle`: **PASS** — Schema compiles and synthetic fixture conforms
- `viewer_lifecycle_negative_fields`: **PASS** — 5 prohibited extra fields rejected by summary schema
- `extraction_result_no_approval`: **PASS** — approval_state extra key rejected

This validates only structured synthetic examples, NOT runtime backend, access control, OCR accuracy or real-world rights.

Additional negative checks: Viewer no protected fields; AI no approval; UNKNOWN goods origin must be null; UNAVAILABLE evidence has no fabricated page; manual fixture does not claim trade-derived; comparison input versions distinct. All PASS in static validation.
