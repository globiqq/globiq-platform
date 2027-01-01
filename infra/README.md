# Infrastructure and environments

Local development environments, deployment descriptors, infrastructure-as-code and operational templates will live here after deployment topology and hosting constraints are agreed.

System Design considers a simple core deployment first, with separate workers or services only where justified. Do not assume Kubernetes, Kafka, cloud billing or real customer-data processing.

Never commit environment secrets or credentials. Deployment/configuration is **not implemented**.

| Folder | Content |
| --- | --- |
| [`local/`](local/README.md) | WP-M0-05: the reproducible local and CI Backend environment. It covers bootstrap, smoke, the disposable test-database lifecycle, teardown and the synthetic configuration. No deployment. |
| [`synthetic/`](synthetic/prepare_database.sql) | Roles and database of a shared synthetic environment. The steps are in the [VS-001 DevOps handoff](../docs/07-operations/vs-001-devops-handoff.md). Nothing is provisioned. |
