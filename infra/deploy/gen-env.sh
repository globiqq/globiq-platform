#!/bin/sh
# Usage: sh gen-env.sh [development|staging] [file]. Writes random secrets. Never overwrites a file.
set -eu
environment=${1:-development}
file=${2:-"$(dirname "$0")/.env"}
[ -e "$file" ] && { echo "$file already exists"; exit 0; }
random() { head -c 48 /dev/urandom | base64 | tr -d '\n' | tr '+/' '-_'; }
umask 077
cat > "$file" <<EOF
ENVIRONMENT=$environment
SITE_HOST=localhost
IMAGE_TAG=local
GLOBIQ_SECRET_KEY=$(random)
GLOBIQ_TENANT_PROOF_KEY=$(random)
DB_ADMIN_PASSWORD=$(random)
DB_OWNER_PASSWORD=$(random)
DB_APP_PASSWORD=$(random)
EOF
echo "written: $file"
