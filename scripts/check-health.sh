#!/usr/bin/env sh
set -eu
URL="${1:-http://localhost:8000/health}"
curl --fail --silent --show-error "$URL"
printf '\n'
