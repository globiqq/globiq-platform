#!/bin/sh
# Section 4 of docs/07-operations/vs-001-devops-handoff.md, in order. Safe to run again.
set -eu
name=globiq_${ENVIRONMENT:?}
as() { GLOBIQ_DB_USER=$1 GLOBIQ_DB_PASSWORD=$2; export GLOBIQ_DB_USER GLOBIQ_DB_PASSWORD; }
admin_psql() {
  PGPASSWORD=$DB_ADMIN_PASSWORD PGSSLMODE=verify-full PGSSLROOTCERT=$GLOBIQ_DB_SSLROOTCERT \
    psql -X -q -v ON_ERROR_STOP=1 -h "$GLOBIQ_DB_HOST" -p "$GLOBIQ_DB_PORT" -U "$DB_ADMIN_USER" -d postgres "$@"
}
django() { python -m django "$@" --settings=globiq.config.shared_synthetic; }

admin_psql -v environment="$ENVIRONMENT" -f infra/synthetic/prepare_database.sql > /dev/null
admin_psql <<SQL
ALTER ROLE ${name}_owner PASSWORD '$DB_OWNER_PASSWORD';
ALTER ROLE ${name}_app PASSWORD '$DB_APP_PASSWORD';
SQL

as "${name}_owner" "$DB_OWNER_PASSWORD"; django migrate --no-input
as "$DB_ADMIN_USER" "$DB_ADMIN_PASSWORD"; django provision_tenant_isolation
as "${name}_owner" "$DB_OWNER_PASSWORD"
python scripts/dev/shared_environment.py grant
python scripts/dev/shared_environment.py seed --state "${SEED_DIR:-/seed}"
echo "prepare: done"
