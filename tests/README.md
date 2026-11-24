# Cross-component quality engineering

Expected test layers: application integration, end-to-end journeys, security/tenant isolation, contract compatibility, architectural fitness and AI evaluations. Component-local unit tests should live with their owning code.

`architecture/` captures module-boundary checks; `ai-evals/` captures reproducible AI quality assessment. No test is considered passing merely because its folder or plan exists.

Use synthetic or explicitly permitted, de-identified data; manage real customer material outside Git.
