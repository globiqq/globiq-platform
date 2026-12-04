<img src="../.github/assets/header-tests.png" alt="Globiq Quality Engineering" width="100%">

# Cross-component quality engineering

Expected test layers: application integration, end-to-end journeys, security/tenant isolation, contract compatibility, architectural fitness and AI evaluations. Component-local unit tests should live with their owning code.

`harness/` is the Backend test and contract harness (WP-M0-03). It is the single entry point, it sets the negative-test convention, and it reports product tests as NOT_RUN until a product exists. See [harness/README.md](harness/README.md).

`architecture/` captures module-boundary checks; `ai-evals/` captures reproducible AI quality assessment. No test is considered passing merely because its folder or plan exists.

Use synthetic or explicitly permitted, de-identified data; manage real customer material outside Git.
