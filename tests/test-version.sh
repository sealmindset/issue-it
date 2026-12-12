#!/usr/bin/env bash
# VERSION is the one source of the version. The help in the command file, the README's first line and the newest
# CHANGELOG entry must each name it; this fails on any drift.
set -uo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
fail=0
ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }

ver="$(tr -d '[:space:]' < "$root/VERSION")"
printf '%s' "$ver" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$' && ok "VERSION is X.Y.Z ($ver)" || bad "VERSION is not X.Y.Z: '$ver'"

help="$(awk '/^## help$/ { on = 1; next } on && /^## / { exit } on' "$root/commands/issue-it.md" | grep -Eo '^\*\*/issue-it [0-9]+\.[0-9]+\.[0-9]+\.\*\*' | head -1)"
[ "$help" = "**/issue-it $ver.**" ] && ok "the help opens with **/issue-it $ver.**" || bad "the help's version line is '$help', VERSION is $ver"

readme="$(grep -v '^#' "$root/README.md" | grep -v '^[[:space:]]*$' | head -1 | grep -Eo '^\*\*/issue-it [0-9]+\.[0-9]+\.[0-9]+\.\*\*')"
[ "$readme" = "**/issue-it $ver.**" ] && ok "the README opens with **/issue-it $ver.**" || bad "the README's first line has '$readme', VERSION is $ver"

newest="$(grep -E '^## [0-9]' "$root/CHANGELOG.md" | head -1)"
printf '%s' "$newest" | grep -Eq "^## $(printf '%s' "$ver" | sed 's/\./\\./g') -- [0-9]{4}-[0-9]{2}-[0-9]{2}$" \
  && ok "the newest CHANGELOG entry is $ver with a date" || bad "the newest CHANGELOG entry is '$newest', VERSION is $ver"

exit $fail
