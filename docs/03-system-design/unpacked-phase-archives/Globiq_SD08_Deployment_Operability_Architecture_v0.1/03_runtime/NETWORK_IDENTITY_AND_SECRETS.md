# Candidate security controls of the runtime boundary
- Private/internal paths for DB, evidence store and worker where the selected environment supports them; do not assume all jobs require HTTP/public ingress.
- Short-lived per-unit technical identities; least-privileged credentials for process, backup, restore, telemetry and external providers. Technical service accounts do not own commercial authority.
- Secrets supplied out of repo/build artifact and scrubbed from logs and support dumps. Rotation must not lose recovery access; break-glass access requires dual-control or compensating review as feasible.
- Artifact provenance and signed/verified builds are desirable; exact mechanism and vendor unselected.
- Backups and logs are separate disclosure surfaces, scoped for access and permissible region. A restored artifact must not bypass rights enforcement.
- Callback authenticity/replay/time-window validation depends on actual provider contract; do not claim signature validation is supported when no provider selected.
- No automated failover to prohibited region/provider, including AI processing, telemetry or backup. Residency control must consider subprocessors.
- Tenant isolation proof includes end-user request, internal jobs, queue payload, cache, telemetry, temporary files and backup restore.
