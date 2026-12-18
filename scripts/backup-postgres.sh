#!/usr/bin/env sh
set -eu
mkdir -p backups
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
FILE="backups/universal-${STAMP}.dump"
umask 077
docker compose exec -T db pg_dump -U universal -d universal -Fc > "$FILE"
test -s "$FILE"
printf 'Backup created: %s\n' "$FILE"
