#!/usr/bin/env bash
# Check the messages of the commits that are not on origin/master yet with the
# commit-msg hook, for commits made without the hooks.
set -euo pipefail

message=$(mktemp)
trap 'rm -f "$message"' EXIT
status=0
commits=$(git rev-list --no-merges origin/master..HEAD)
for commit in $commits; do
  git log -1 --format=%B "$commit" >"$message"
  if ! output=$(prek run conventional-pre-commit --hook-stage commit-msg \
    --commit-msg-filename "$message" 2>&1); then
    git log -1 --format='Bad commit message: %h %s' "$commit"
    printf '%s\n' "$output"
    status=1
  fi
done
exit $status
