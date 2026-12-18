#!/usr/bin/env sh
set -eu
if [ "$#" -ne 1 ] || [ ! -s "$1" ]; then
  echo "Usage: sh scripts/restore-postgres.sh backups/file.dump" >&2
  exit 2
fi
printf 'This replaces data in the universal database. Type RESTORE to continue: '
read ANSWER
[ "$ANSWER" = "RESTORE" ] || { echo "Cancelled."; exit 1; }
restart_services() {
  docker compose start api worker >/dev/null 2>&1 || true
}
trap restart_services EXIT
docker compose stop worker api
docker compose exec -T db pg_restore -U universal -d universal --clean --if-exists --no-owner < "$1"
restart_services
trap - EXIT
echo "Restore command completed. Verify application and data before resuming automation."
