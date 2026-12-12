# Changelog

## 0.2.0 -- 2026-12-12

/issue-it now tells whoever runs it which version is running.

- `/issue-it help` and the README open with the version line, `**/issue-it 0.2.0.**`, how to update and where the
  changes are listed.
- Every run says the version first.
- The installer says the version before and after: `Installed /issue-it 0.1.0 -> 0.2.0` (`none` on a first install,
  `unknown` when the installed version cannot be read). `/issue-it update` says both.
- `tests/test-version.sh` fails when the help, the README or the newest entry here does not match `VERSION`.

It also carries the three fixes merged after 0.1.0 without a new number:

- Watching starts at watch time, so an issue opened before the first check is not lost (#3).
- Session copies live in `~/.local/share/issue-it/work`, outside the Claude folder, where a restricted session can
  edit them (#4).
- A session is told the exact test commands it may run, long text goes through a scratch file git ignores, and an
  issue with an open pull request stays at fix-ready instead of done (#6).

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
