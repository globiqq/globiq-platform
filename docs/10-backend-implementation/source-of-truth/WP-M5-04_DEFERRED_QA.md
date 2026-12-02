# WP-M5-04 — Deferred Backend QA handoff

Delivery scope `NO_EGRESS_PARTIAL_ENGINEERING_SLICE`. Human QA is
`NOT_PERFORMED`. The Founder owns the later QA handoff. Samar remains a
proposed infrastructure owner.

The isolated CI job uses a private Linux network, mount and PID namespace for
each child. The kernel boundary permits loopback and one PostgreSQL relay to
the verified run-owned instance. The relay validates the startup database and
login, and PostgreSQL enforces SCRAM and role privileges. Scoped source
mounts are read-only for the executor. The dispatcher has no source mount or
executor credentials. There is no external provider registration or operation.
The local collector exercises the control probes with harmless markers.

A future internal adapter would require a Backend-bound envelope containing
organization, case, document, exact version, attempt, digest, family and
profile, purpose, operation, provider and destination identity, independent
authorization reference and revision, expiry, revocation, correlation and
audit identity, and qualified retention and residency references. The server
must bind channel identity and recheck current rights before access or
transmission. Read, derive, transmit, disclose, retain and train each require
their own authority. A future destination policy must also govern redirects,
DNS and proxy behavior. A provider response conveys candidate information
only. Human review and protected business decisions remain Backend-owned.

Before a production qualification, independently review OS isolation,
privilege drop, allowed PostgreSQL traffic, IPC and credential custody,
destination and egress policy enforcement, log redaction and incident
response. Provider contracts, residence, retention and data rights require
separate decisions. Production controls and full Stage 11 are `NOT_RUN`.
L-018 covers IV-01, IV-02 and PV-01 for Backend test and interface use.
IV-05 and PV-05 stay synchronous-only, the PV-05 discrepancy stays open,
and L-019 remains not qualified. ADR-05 remains `RECOMMENDED_UNVALIDATED`,
ADR-11 remains `RECOMMENDED_SCOPE_GATED`, and live O35 remains fail-closed.
