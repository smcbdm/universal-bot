#!/usr/bin/env sh
set -eu
if [ "$#" -ne 1 ] || [ ! -s "$1" ]; then
  echo "Usage: scripts/restore-postgres.sh backups/file.dump" >&2
  exit 2
fi
printf 'This replaces data in the universal database. Type RESTORE to continue: '
read ANSWER
[ "$ANSWER" = "RESTORE" ] || { echo "Cancelled."; exit 1; }
docker compose exec -T db pg_restore -U universal -d universal --clean --if-exists --no-owner < "$1"
echo "Restore command completed. Verify application and data before resuming automation."
