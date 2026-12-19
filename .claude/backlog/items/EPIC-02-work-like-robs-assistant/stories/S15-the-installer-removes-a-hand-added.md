---
id: E02-S15
title: The installer removes a hand-added file whose name holds a line break
type: breakfix
status: backlog
stage: Reported
category: install
priority: P3
size: S
parent: E02
files: [install.sh, install.ps1, tests/test-install.sh]
created: 2026-12-13
updated: 2026-12-19
---

## Goal -- the outcome we want
The installer refuses to update when ANY file under `~/.claude/issue-it-support/` was added or changed by hand, whatever its name, and prints the names safely.

## Who it's for / the pain -- who benefits and why it matters
Anyone who put a file of their own in the support folder. A hand-added file whose name holds a line break is not seen by the "changed or added after it was installed" check, so the installer does not refuse; it updates, and the file goes with the old support folder. A normally named file is refused correctly. Rare, and only the person's own stray file is lost.

## Constraints -- must-haves, limits, non-negotiables
- make-it relies on the installers: `--check` exit codes (0, 2, other), no-argument install, refusal of unknown arguments, and the refusal sentence "changed or added after it was installed" followed by the indented file list. None of that changes. Tell the make-it session before this merges.
- `install.ps1` gets the same check for the same case.

## Definition of done -- how we'll know it's complete
- A test in tests/test-install.sh: install, add a file whose name holds a line break, run the newer installer: it refuses, and the file is still there.
- A file name holding a carriage return or terminal escape sequences is printed in the refusal's list with those characters made visible, not as they are.

## Notes
- Reported 2026-12-13 by the make-it session (its card E12-S17), from a review of make-it's install step. Shown there on 0.14.0 installed, one such file added, then the 0.15.0 installer run, in a throwaway home. The reviewer's reading of the cause, not checked here: the installer walks paths with `find | while read`, which splits that name in two, so neither half matches a real file.
- Also seen, lower weight: under PowerShell with `$PSNativeCommandUseErrorActionPreference = $true`, a caller of `install.ps1 --check` sees PowerShell's own "ended with non-zero exit code" text after the installer's. make-it sets that preference off for its own step.
- Also reported 2026-12-13 by the make-it session, from a second review, shown at 0.15.0 in a throwaway home, not checked here: (1) when `~/.claude/issue-it-support` exists as a regular FILE, not a folder, the installer removes it and installs without naming it, so a hand-made file there is lost silently; (2) when the support folder exists but cannot be read, the check and the installer see nothing in it, so hand-changed files are not found or named. Both belong in this card's fix and tests: refuse and name the path in each case.
