# Reference authorization, rights, hold, and version tests

The reference model exercised: (a) reviewer independent of exact maker, (b) same-person alternate account refusal, (c) cross-tenant refuse, (d) Admin-only not Reviewer, (e) suspended membership, (f) right revocation, (g) provenance revision guard, (h) link requires both qualifying Reviews, (i) reviewer cannot link where Maker of one source, (j) Hold blocks new Review/Compare, (k) Viewer minimal lifecycle only, (l) no detail disclosure, (m) earlier outcome remains in historical record, and (n) v2 causes STALE without inheriting review.

Additional regression tests were added for two subtle failure modes discovered while examining the experiment design:
1. **Replay after revocation/Hold:** idempotency does not grant bypass to a caller whose authority or rights changed after the first successful request. Do not automatically replay privileged response without current disclosure guards.
2. **New comparison on old link after v2:** the existence of an old link is historical and does not qualify a new current comparison. A new version requires fresh eligible Review and Link on that version/scope.

**Not proven:** full D1 membership graph, multiple makers beyond simplified single-person fixture, signed identity, real customer rights, permission enforcement in SQL views, verified provenance, or concurrency across processes. The demonstrator accepts `x-user` header as *test identity* and must NEVER be exposed as production authentication.
