#!/bin/sh
# Makes a private CA and the certificate of the database host "db". Runs as root, once for each volume.
set -eu
dir=${CERT_DIR:-/certs}
[ -f "$dir/server.crt" ] && exit 0
cd "$(mktemp -d)"
openssl req -x509 -newkey rsa:2048 -nodes -days 825 -subj "/CN=globiq-local-ca" \
  -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign" \
  -keyout ca.key -out ca.crt 2>/dev/null
openssl req -newkey rsa:2048 -nodes -subj "/CN=db" -keyout server.key -out server.csr 2>/dev/null
printf 'subjectAltName=DNS:db\nextendedKeyUsage=serverAuth\n' > ext
openssl x509 -req -in server.csr -CA ca.crt -CAkey ca.key -CAcreateserial -days 825 -extfile ext -out server.crt 2>/dev/null
install -m 644 ca.crt server.crt "$dir/"
install -m 600 server.key "$dir/"
chown "${CERT_OWNER:-999}" "$dir/server.key"  # the postgres user of the official image
