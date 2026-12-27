#!/usr/bin/env bash
# Run a command until it succeeds, at most <attempts> times, <delay> seconds apart.
# Usage: retry.sh <attempts> <delay> <command> [args...]
# Exits 0 on the first success, or with the last attempt's status.
set -u

attempts=$1 delay=$2
shift 2
for ((i = 1; ; i++)); do
  "$@" && exit 0
  status=$?
  echo "Attempt $i of $attempts failed (exit $status)" >&2
  ((i < attempts)) || exit "$status"
  sleep "$delay"
done
