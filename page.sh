#!/bin/sh
set -eu
if [ "$#" -eq 0 ]; then
  echo "Dry run. Would send: Job finished."
  exit 0
fi
[ "$#" -eq 1 ] && [ "$1" = --send ] || exit 2
: "${PAGEBOY_KEY:?Configure PAGEBOY_KEY first}"
printf 'Authorization: Bearer %s\n' "$PAGEBOY_KEY" |
  curl -q -sS --fail --max-time 15 -H @- --data-raw 'Job finished.' https://api.pageboy.fyi/v1/pages
