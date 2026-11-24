# Infrastructure and environments

Local development environments, deployment descriptors, infrastructure-as-code and operational templates will live here after deployment topology and hosting constraints are agreed.

System Design considers a simple core deployment first, with separate workers or services only where justified. Do not assume Kubernetes, Kafka, cloud billing or real customer-data processing.

Never commit environment secrets or credentials. Deployment/configuration is **not implemented**.
