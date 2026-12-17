#!/usr/bin/env bash
# install.sh and install.ps1 (under pwsh, when it is there) install into a throwaway HOME, from a small fixture
# copy of the repo layout: the files land, ~/.claude/issue-it/ stays byte-identical, a changed installed file is
# refused unless --overwrite, --check changes nothing, an unknown argument is refused, no background job is set up.
set -uo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
fail=0
ok() { echo "ok   $1"; }; bad() { echo "FAIL $1"; fail=1; }
# A check reads $out from a here-string, never `printf | grep -q`: grep -q stops at the first match, and with
# pipefail the printf then fails on the closed pipe when $out is larger than the pipe (CHANGELOG grew past it).
sha() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT

# the repo layout in miniature: the real installers and VERSION, stand-in content files
R="$t/repo"; mkdir -p "$R/commands" "$R/support/scripts" "$R/support/references"
cp "$root/install.sh" "$root/install.ps1" "$root/VERSION" "$root/CHANGELOG.md" "$R/"
echo "command v1" > "$R/commands/issue-it.md"
echo "print('issue')" > "$R/support/scripts/issue.py"
echo "low risk v1" > "$R/support/references/low-risk.md"
echo "session page v1" > "$R/support/references/session.md"     # the page a fixing session gets (Task 6)
echo "review page v1" > "$R/support/references/review.md"       # the page a review session gets (Task 6)
ver="$(cat "$R/VERSION")"

shells=(sh); command -v pwsh >/dev/null 2>&1 && shells+=(ps)
for kind in "${shells[@]}"; do
  echo "low risk v1" > "$R/support/references/low-risk.md"
  H="$t/$kind/home"; C="$H/.claude"; S="$C/issue-it-support"; mkdir -p "$C/issue-it/state"
  printf '{"repos":["o/r"]}\n' > "$C/issue-it/config.json"; chmod 600 "$C/issue-it/config.json"
  echo '{"x":1}' > "$C/issue-it/lessons.jsonl"; echo cursor > "$C/issue-it/state/cursor"
  snap() { ( cd "$C/issue-it" && find . -type f | LC_ALL=C sort | while read -r f; do echo "$f $(sha "$f")"; done ); }
  before="$(snap)"
  inst() {
    if [ "$kind" = sh ]; then HOME="$H" bash "$R/install.sh" "$@" 2>&1
    else HOME="$H" USERPROFILE="$H" pwsh -NoProfile -File "$R/install.ps1" "$@" 2>&1; fi
  }
  mine_same() { [ "$(snap)" = "$before" ]; }
  cp_name="install.sh"; [ "$kind" = ps ] && cp_name="install.ps1"

  out="$(inst --check)"; rc=$?
  [ $rc -eq 2 ] && grep -q "installed none, latest $ver" <<<"$out" && [ ! -e "$C/commands" ] && [ ! -e "$S" ] \
    && ok "$kind: --check before any install says an update is there (exit 2) and installs nothing" || bad "$kind: --check, nothing installed (exit $rc: $out)"

  out="$(inst --chek)"; rc=$?
  [ $rc -eq 1 ] && grep -q "unknown argument '--chek'" <<<"$out" && [ ! -e "$C/commands" ] && [ ! -e "$S" ] \
    && ok "$kind: an unknown argument is refused, named, and nothing is installed" || bad "$kind: unknown argument (exit $rc: $out)"

  out="$(inst)"; rc=$?
  [ $rc -eq 0 ] && cmp -s "$R/commands/issue-it.md" "$C/commands/issue-it.md" && [ -f "$S/scripts/issue.py" ] \
    && [ -f "$S/references/low-risk.md" ] && [ -f "$S/INSTALLED" ] && [ -f "$S/VERSION" ] && [ -f "$S/CHANGELOG.md" ] && [ -f "$S/$cp_name" ] \
    && cmp -s "$R/support/references/session.md" "$S/references/session.md" && cmp -s "$R/support/references/review.md" "$S/references/review.md" \
    && ok "$kind: a fresh install lands the command, scripts, references (both session pages), installer, VERSION and CHANGELOG" || bad "$kind: fresh install (exit $rc: $out)"
  grep -q "  commands/issue-it.md$" "$S/INSTALLED" && grep -q "  issue-it-support/scripts/issue.py$" "$S/INSTALLED" \
    && grep -q "  issue-it-support/references/session.md$" "$S/INSTALLED" && grep -q "  issue-it-support/references/review.md$" "$S/INSTALLED" \
    && ok "$kind: INSTALLED records sha256 and path" || bad "$kind: INSTALLED content"
  [ "$(printf '%s\n' "$out" | grep -c .)" -eq 1 ] && grep -q "^Installed /issue-it none -> $ver: " <<<"$out" \
    && grep -q "/issue-it watch <owner/repo>" <<<"$out" && ok "$kind: it prints one plain line, none -> $ver, that points to watch" || bad "$kind: output was: $out"
  mine_same && ok "$kind: ~/.claude/issue-it/ is byte-identical after an install" || bad "$kind: user data changed"
  [ "$(stat -f %Lp "$C/issue-it/config.json" 2>/dev/null || stat -c %a "$C/issue-it/config.json")" = 600 ] && ok "$kind: config.json kept mode 600" || bad "$kind: config mode"
  [ ! -e "$H/Library/LaunchAgents" ] && [ -z "$(find "$H" -name '*.plist' 2>/dev/null)" ] && ok "$kind: no background job (no plist) was written" || bad "$kind: a plist exists"

  out="$(inst --check)"; rc=$?
  [ $rc -eq 0 ] && grep -q "is up to date" <<<"$out" && ok "$kind: --check after install says up to date (exit 0)" || bad "$kind: --check, current (exit $rc: $out)"

  # a repo file changes: --check exits 2 and names it, and changes nothing
  echo "low risk v2" > "$R/support/references/low-risk.md"; rec="$(sha "$S/INSTALLED")"
  out="$(inst --check)"; rc=$?
  [ $rc -eq 2 ] && grep -q "issue-it-support/references/low-risk.md" <<<"$out" && [ "$(sha "$S/INSTALLED")" = "$rec" ] \
    && grep -q "v1" "$S/references/low-risk.md" && ok "$kind: a changed repo file makes --check exit 2, names it, changes nothing" || bad "$kind: --check, changed (exit $rc: $out)"
  # update over unchanged installed files works and leaves the user's data alone
  out="$(inst)"; rc=$?
  [ $rc -eq 0 ] && grep -q "v2" "$S/references/low-risk.md" && mine_same && grep -q "^Installed /issue-it $ver -> $ver: " <<<"$out" \
    && ok "$kind: an update replaces unchanged files, says $ver -> $ver; user data byte-identical" || bad "$kind: update (exit $rc: $out)"
  out="$(inst --check)"; [ $? -eq 0 ] && ok "$kind: --check is current after the update" || bad "$kind: --check after update ($out)"

  # an older installed version: both versions and what is new
  echo "0.0.1" > "$S/VERSION"; printf '## 0.0.1 -- x\n' > /dev/null
  out="$(inst --check)"; rc=$?
  [ $rc -eq 2 ] && grep -q "installed 0.0.1, latest $ver" <<<"$out" && ok "$kind: --check on an older install gives both versions (exit 2)" || bad "$kind: --check, older (exit $rc: $out)"
  out="$(inst --overwrite)"; rc=$?
  [ $rc -eq 0 ] && grep -q "^Installed /issue-it 0.0.1 -> $ver: " <<<"$out" && [ "$(cat "$S/VERSION")" = "$ver" ] \
    && ok "$kind: an install over 0.0.1 says 0.0.1 -> $ver" || bad "$kind: before -> after over an older install (exit $rc: $out)"
  rm -f "$S/VERSION"
  out="$(inst)"; rc=$?
  [ $rc -eq 0 ] && grep -q "^Installed /issue-it unknown -> $ver: " <<<"$out" \
    && ok "$kind: an install whose installed VERSION cannot be read says unknown -> $ver, never a guess" || bad "$kind: unknown before (exit $rc: $out)"

  # Python's cache and a .DS_Store are nobody's edits
  mkdir -p "$S/scripts/__pycache__"; echo x > "$S/scripts/__pycache__/issue.cpython-313.pyc"; touch "$S/references/.DS_Store"
  out="$(inst)"; [ $? -eq 0 ] && ok "$kind: a Python cache or .DS_Store is not refused" || bad "$kind: cache refused ($out)"

  # a hand-edited installed file is named and kept; --overwrite replaces it
  echo "# my note" >> "$S/references/low-risk.md"; edited="$(sha "$S/references/low-risk.md")"
  echo x > "$S/scripts/mine.py"
  out="$(inst)"; rc=$?
  [ $rc -ne 0 ] && grep -q "low-risk.md" <<<"$out" && grep -q "mine.py" <<<"$out" \
    && [ "$(sha "$S/references/low-risk.md")" = "$edited" ] && [ -f "$S/scripts/mine.py" ] \
    && ok "$kind: a hand-edited or added file is named and left alone" || bad "$kind: edited file (exit $rc: $out)"
  out="$(inst --overwrite)"; rc=$?
  [ $rc -eq 0 ] && cmp -s "$R/support/references/low-risk.md" "$S/references/low-risk.md" && [ ! -e "$S/scripts/mine.py" ] \
    && ok "$kind: --overwrite replaces them" || bad "$kind: --overwrite (exit $rc: $out)"
  # a hand-edited command is refused too
  echo "# mine" >> "$C/commands/issue-it.md"
  out="$(inst)"; [ $? -ne 0 ] && grep -q "commands.issue-it.md" <<<"$out" && ok "$kind: a hand-edited command is refused and named" || bad "$kind: edited command ($out)"
  inst --overwrite >/dev/null
  # a link inside the support folder
  mkdir -p "$t/elsewhere"; ln -s "$t/elsewhere" "$S/linked"
  out="$(inst)"; [ $? -ne 0 ] && grep -q "linked (a link)" <<<"$out" && [ -L "$S/linked" ] && ok "$kind: a link inside the support folder is refused and left alone" || bad "$kind: link ($out)"
  rm "$S/linked"
  mine_same && ok "$kind: ~/.claude/issue-it/ is byte-identical at the end" || bad "$kind: user data changed"
  [ -z "$(find "$H" -name '*.plist' 2>/dev/null)" ] && ok "$kind: still no plist at the end" || bad "$kind: a plist exists"
  # the installed copy of the installer is the one /issue-it update runs: with no download it exits 1, never "up to date"
  if [ "$kind" = sh ]; then
    mkdir -p "$t/nogit"; printf '#!/bin/sh\nexit 1\n' > "$t/nogit/git"; chmod +x "$t/nogit/git"
    out="$(HOME="$H" PATH="$t/nogit:$PATH" bash "$S/install.sh" --check 2>&1)"; rc=$?
    [ $rc -eq 1 ] && grep -q "could not download" <<<"$out" && ok "sh: the installed copy of install.sh runs --check (exit 1 with no download)" || bad "sh: installed copy (exit $rc: $out)"
  fi
done

# the check could not be made (no download): exit 1, never "up to date". install.sh alone, with a git that fails.
mkdir -p "$t/alone" "$t/nogit" "$t/alone-home"; cp "$root/install.sh" "$t/alone/install.sh"
printf '#!/bin/sh\nexit 1\n' > "$t/nogit/git"; chmod +x "$t/nogit/git"
out="$(HOME="$t/alone-home" PATH="$t/nogit:$PATH" bash "$t/alone/install.sh" --check 2>&1)"; rc=$?
[ $rc -eq 1 ] && grep -q "could not download" <<<"$out" && ! grep -q "up to date" <<<"$out" && [ ! -e "$t/alone-home/.claude" ] \
  && ok "sh: --check that cannot download exits 1, does not say up to date, writes nothing" || bad "sh: --check, no download (exit $rc: $out)"
[ "${#shells[@]}" -eq 1 ] && echo "note pwsh is not installed: install.ps1 was not run"
exit $fail
