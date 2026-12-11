# Changelog

## 0.1.0 -- 2026-12-11

First release.

- `/issue-it` watches the GitHub repos you choose and works their issues: it reads each new problem, finds the
  cause, makes a fix on a branch, opens a pull request, and stops there for you.
- It only acts on issues from you and the people you add. Anyone else's issue gets a label and nothing more.
- Low-risk merging is off. A repo has to opt in.
- `install.sh` (macOS, Linux) and `install.ps1` (Windows). `--check` compares every installed file with the
  latest and changes nothing. A file you changed is named and left alone unless you pass `--overwrite`. An
  argument the installer does not know is refused.
- `/issue-it update` checks, shows what is new, installs, and checks again.
- The installer never touches `~/.claude/issue-it/` (your config, state and lessons) and never turns the
  background job on.
- The background job works on macOS only for now.
