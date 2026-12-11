# What a woken session may do

Each watched repo has a `permission` setting: `restricted` (the default) or `full`.

## Either way

- The session starts in a fresh, independent copy of the default branch (a clone under
  `~/.claude/issue-it/work/`), never in your own checkout. The copy has its own branches, so nothing done in it
  can move or delete yours. Its origin is your checkout's origin.
- It can't change what is watched, who is trusted, the permission, the test commands, the schedule, or whether a
  lesson is confirmed. `issue.py` and `lessons.py` refuse those to any session, whoever asks.
- Its environment is built from a short list only: `PATH`, `HOME`, `USER`, `LOGNAME`, `SHELL`, `LANG`, `LC_*`,
  `TERM`, `TMPDIR`, `SSH_AUTH_SOCK`, plus `ISSUE_IT_HOME` and `ISSUE_IT_SESSION`. Nothing else passes, so a token
  in your shell (`GH_TOKEN` and the like) never reaches it. It uses your normal `gh` sign-in.
- It is stopped by the next poll once it has run longer than `session_minutes` (default 60). The poll checks the
  process id and the time that process started, so it never stops another program that reuses the id. Its copy
  is kept. Copies older than 7 days with no unsaved changes and no unpublished commits are removed.

## restricted

The session is started with Claude Code's own restricted mode and a fixed list of what it may use. Anything not
on the list is refused without asking.

- Your user and project Claude Code settings are not loaded, no MCP servers start, and installed skills (such as
  `/resolve-it` and `/debug-it`) are not available. Its file tools can't reach outside the copy.
- Tools: read, edit, write and search files, and subagents.
- `issue.py`, by its full path, for these only: `thread`, `status`, `ask`, `result`, `commit`, `push`, `pr`,
  `check-text`, `problem list`, `lowrisk`. `lessons.py` for `search` and `add` only.
- git: `status`, `diff`, `log`, `show`, `rev-parse`, `add`, `branch` (no arguments) and `branch --show-current`,
  `switch -c issue-it/...`, `checkout -b issue-it/...`, and `fetch origin` exactly.
- Always refused, even where an allowed command would match: `git -c`, `git -C`, `git config`, `git remote`, every
  `git push` and `git commit`, deleting a branch, and any git command with `--output`, `--upload-pack`,
  `--receive-pack` or `--exec`.
- It commits only with `issue.py commit` (message on stdin, checked for secrets), so no message can be read from a
  file outside the copy.
- It publishes only with `issue.py push`, which first checks every line added since the default branch and refuses
  if one looks like a secret (it names the file, never the secret). Then it runs
  `git push origin HEAD:refs/heads/issue-it/<n>-<words>`: a new branch, never forced, never the default branch.
- It opens the pull request only with `issue.py pr`, on the watched repo, from an `issue-it/` branch, with the
  title and body checked for secrets and "Fixes #n" added. It can't read GitHub any other way than `issue.py thread`.
- It can't merge. Low-risk merging needs `full`.
- The commands you list with `issue.py set <owner/repo> test_commands "<cmd>" ...` (for example `"npm test"`).

**With a test command set, a session can run any code it writes. Restricted is only as safe as the text it
reads.** The tests are code from the repo, and the session can change them before it runs them. Restricted stops
the session from wandering; it does not make an untrusted repo or an untrusted reporter safe. Watch only repos
whose default branch you trust, and trust only people you would let change that branch.

## full

The session runs with every permission (`bypassPermissions`). It can run anything on this computer with your
GitHub sign-in. It is set only by:

    issue.py set <owner/repo> permission full --i-understand

which prints: "Every trusted person, and anyone whose words they paste, can run anything on this computer with
your GitHub sign-in."

To go back: `issue.py set <owner/repo> permission restricted`.
