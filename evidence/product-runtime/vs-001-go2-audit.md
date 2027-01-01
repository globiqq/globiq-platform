# VS-001 GO 2 follow-up audit

Draft checkpoint only. The ten commits from e37a8440 through 653b6997 were reviewed against v1.0.2. The follow-up implementation ends at 3bfac7ce. The source-of-truth [index](../../docs/10-backend-implementation/source-of-truth/README.md) and the approved package remain unchanged. GQ-12 NOT_PERFORMED. No Founder verification, risk acceptance, hosted result or product QA is recorded by this audit.

**Corrected on 2026-12-30.** The published head `2fb7c57d` passed 37 of 37 checks in [hosted run 52807445119](https://github.com/globiqq/globiq-platform/actions/runs/52807445119). The later commits and the owner's decisions are in the [final closure](vs-001-backend-final-closure.md). The local results at the end are those of the original audit.

## WP-M2-04 and US-071

The local contract tests compare 59 actions, 472 role/grant combinations, 258 independence pairs, 590 action/path pairs, 4,720 combinations and 360 denial combinations. An unknown action is denied. A missing policy or owner path yields no usable permission. The owner still has to qualify the specific actor, right, target and effect. The PostgreSQL wait tests exercise revocation, expiry, membership and grant changes. These matrices are not executions of 59 real operations.

There are nine older paths, not eight: decision qualification (O35), source read, storage seal, scope review, provenance metadata, extraction processing, link read, finding creation and the field-review read. A tenth, the older authorization port, has no caller in the product. At the time of the audit an unnamed operation could resolve an actor and establish tenant visibility, without eligibility or registry scopes, and the routes for provenance metadata and link state were reachable. Both routes now always refuse, and the internal operations are a closed synthetic list. Require owner review before extending their use. No new permission, worker authority, API or administrative list was added.

AC-EP04-063-16 remains open for member, invitation and history list projections, filtering and pagination. The US-063 active-target rule prevents direct removal of a suspended member. Reactivation is not available. Escalate that lifecycle decision to the membership owner. Never alter a database row to simulate reactivation.

An outage between an item lookup and its authorization was still visible at this point. The final closure fixes it. For AC-EP04-071-04, -06 and -07, shared protected refusals now use the contract error envelope. The PostgreSQL case and upload tests distinguish an independent authority failure from a selector-dependent read error and check private caching. The owner still handles its declared validation, conflict and post-effect failures. The five auth routes keep their own contracts. See [Frontend handoff](../../apps/api/SESSION_API.md). Full owner-by-owner outage injection, response timing and browser integration remain open.

## WP-M2-05

All 24 audit entries are accounted for. The package marks 23 OUTSIDE_VS001 and O30 BLOCKED_POLICY. Eight lack an owner operation. O34 has a mandatory pair but no commissioned implementation or retained policy. Neither O30 nor O34 was enabled. The registry describes the obligation, not authority to execute it.

The writer and historical verifier now match the exact audit intent name. Corrupting that name must give UNKNOWN. The guarded suites assert the evidence on the actual owner paths, including the retained membership and rights versions, exact effects and receipts where owed. Membership commands use events without receipts.

| Owner operations | Local synthetic PostgreSQL evidence | Hosted evidence row at `2fb7c57d` |
| --- | --- | --- |
| O02 invitation, O04 role, O05 suspension and removal, O09 case, O12 upload, O13 version | Exercised | Passed |
| O16 extraction, O20 correction, O21 field review, O22 link, O23 comparison, O24 recheck, O31 provenance | NOT_RUN. Guarded owner suites required | Passed |

These are 13 operations with 14 audited actions. Rollback, concurrent duplicates and lost acknowledgement were exercised locally on representative operations. Do not extrapolate them to every operation. The final closure lists each case. Reconcile with the original key, never a fresh key. Verify current state for unkeyed membership commands. No evidence reader is appointed.

## WP-M2-06 operational handoff

1. Stop traffic and workers. Back up and verify the restoration plan. Use a separate privileged migration identity. Keep the runtime role without ownership, superuser, role memberships, schema creation or BYPASSRLS.
2. Generate a distinct high-entropy secret per environment from at least 32 random bytes in a secret manager. Supply GLOBIQ_TENANT_PROOF_KEY to provisioning and application processes through protected secret injection. Keep keys, pads, SQL parameters, debug traces and backups private.
3. Migrate through 0019 and 0020. Run `python manage.py provision_tenant_isolation` on the intended primary as a database administrator with the same secret. Provisioning uses bound binary parameters. The disposable hosted fixture uses psql COPY on stdin. Keep the resolver NOLOGIN and without members. Reapply provisioning on rotation. Stop on setup failure.
4. Verify the runtime grants against the [isolation record](wp-m2-06-vs-001-tenant-isolation.md). Never copy test-only migrator privileges to runtime. Check the eight forced policies, proof rejection, positive reads, negative cross-company reads and rollback as the runtime login before restoring traffic. Keep waits below the 60-second proof lifetime. The owner-scoped trade tables have separate guards.
5. Do not reverse populated history. The 0020 guard refuses reversal while the key exists. Closing isolation removes the key. Django can then commit removal of 0020 before 0019 refuses reversal because evidence exists. Keep traffic stopped and restore the schema and provisioning before any restart. Never truncate retained evidence to force rollback.

The disposable e37a8440 upgrade preserved nine memberships, nine matching versions and nineteen events through restart. Django check and model drift checks passed. The separate psql setup round trip passed. The developer suite covered isolated logins, forged, expired and replayed proofs, role restrictions, reused connections, immutable evidence and both populated reversal guards. An approved application pool or PgBouncer was unavailable at the time. The owner has since chosen Django's native pool, and its exercises are in the final closure.

## Reproduction and limits

Use the existing Django environment and PostgreSQL 17 on a private synthetic machine. From the repository root run

```powershell
$py = '.devenv/venv-django/Scripts/python.exe'
& $py -m unittest discover -s tests/integration/vs001_session
& $py tests/integration/vs001_session/developer_postgres.py
& $py tests/integration/vs001_session/deliberate_defects.py
& $py -m unittest discover -s tests/integration/stage09_reviewer_reads
& $py -m unittest discover -s tests/contracts/stage09_advisory
python -m unittest discover -s scripts/docs_integrity/tests
python scripts/dev/devenv.py smoke
```

Final local results were 62 contract tests, 403 HTTP checks, 63 exercises, 36 account and migration checks, 23 of 23 defects detected, 23 reviewer tests, 53 advisory passes with 10 skips and 29 integrity tests. Reference smoke passed with PRODUCT_NOT_RUN. Earlier mixed-tree results were discarded. The mutation anchor and the restoration step after partial reversal were corrected before rerunning.

All 18 incoming hosted file changes were inspected. WP-M2-02 through 06, WP-M3-05 through 08, WP-M4-02 and 03, and WP-S09-03 returned BLOCKED_ENV locally. Check hosted migration setup, owner assertions, isolation, worker guards, negative paths and the 15-minute job limits on the published SHA. Formal QA, integration, Founder verification and per-WP FLV-7 risk acceptances remain pending.
