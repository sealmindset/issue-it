# What a woken session may do

Each watched repo has a `permission` setting: `restricted` (the default) or `full`.

## restricted

The session is started with Claude Code's own restricted mode and a fixed list of what it may use. Anything not
on the list is refused without asking, and the session reports `stuck` with what it needed.

- It starts in a fresh copy of the default branch (a git worktree under `~/.claude/issue-it/work/`), never in
  your own checkout. Its file tools can't reach outside that copy.
- Your user and project Claude Code settings files are not loaded, and no MCP servers are started.
- Tools: read, edit, write and search files; subagents; skills.
- Shell commands: the `issue.py` and `lessons.py` scripts by their full path; `gh pr create --repo <this repo>`
  and `gh pr view --repo <this repo>`; the commands you list for the repo with
  `issue.py set <owner/repo> test_commands "<cmd>" ...` (for example `"npm test"`); and these git commands only:
  `status`, `diff`, `log`, `show`, `rev-parse`, `branch`, `switch`, `add`, `commit`, `checkout -b`, and
  `fetch origin` exactly.
- Always refused, even where an allowed command would match: `git -c`, `git -C`, `git config`, `git remote`,
  every `git push`, and any git command with `--output`, `--upload-pack`, `--receive-pack` or `--exec`.
- The session publishes its work only with `issue.py push <owner/repo> <n> <words>`. It runs
  `git push origin HEAD:refs/heads/issue-it/<n>-<words>` itself: a new branch under `issue-it/`, never forced,
  never the default branch, and only from inside the session's own copy.
- GitHub tokens set in the environment (`GH_TOKEN`, `GITHUB_TOKEN`, `GH_HOST` and the like) and `CLAUDE_*`,
  `ANTHROPIC_*` and `ISSUE_IT_*` variables are removed. It uses your normal `gh` sign-in.

**Restricted is a limit, not a sandbox.** The project's own tests are code from the repo, and running them
runs that code on this computer with your sign-ins. A `git commit` also runs your own git hooks. Restricted stops the
session from wandering; it does not make an untrusted repo safe. Watch only repos whose default branch you
trust, and trust only people you would let change that branch.

## full

The session runs with every permission (`bypassPermissions`). It can run anything on this computer with your
GitHub sign-in. It is set only by:

    issue.py set <owner/repo> permission full --i-understand

which prints: "Every trusted person, and anyone whose words they paste, can run anything on this computer with
your GitHub sign-in."

To go back: `issue.py set <owner/repo> permission restricted`.

## Either way

A session is stopped by the next poll once it has run longer than `session_minutes` (default 60). The poll
checks the process id and the time that process started, so it never stops another program that happens to
reuse the id. Its copy is
kept so nothing is lost. Copies older than 7 days with no unsaved changes are removed.
