#!/bin/sh
# Usage: sh pin-images.sh <publisher> <tag>. Pulls the published images and writes their digests to images.env.
set -eu
[ $# -eq 2 ] || { echo "usage: sh pin-images.sh <publisher> <tag>"; exit 2; }
prefix=ghcr.io/$1
digest() {
  docker pull -q "$prefix/$1:$2" > /dev/null
  docker image inspect --format '{{range .RepoDigests}}{{println .}}{{end}}' "$prefix/$1:$2" | grep -m1 "^$prefix/$1@sha256:"
}
api=$(digest globiq-api "$2")
web=$(digest globiq-web "$2")
file="$(dirname "$0")/images.env"
printf '# Built from tag %s\nAPI_IMAGE=%s\nWEB_IMAGE=%s\n' "$2" "$api" "$web" > "$file"
cat "$file"
