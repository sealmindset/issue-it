# What a woken session may do

Each watched repo has a `permission` setting: `full` or `restricted`. A newly watched repo starts in full
permission. Setting it either way is one command with no extra step: `issue.py set <owner/repo> permission
restricted`, or `full`. A repo watched before 0.13.0 keeps the permission it had, and upgrading changes no repo's
permission. Unwatching forgets a repo's settings: watching it again is a new watch and starts in full. A member's session and a review session always run restricted, whatever the repo's permission, and so does a session for a pull request it did not open.
With `merge_low_risk`, on for a new watch, a document change someone asked for can merge with no person reading it,
from the first issue. Choose restricted for any repo where you don't want sessions loose on this computer. Read
the last section before you set a test command or keep `full`.

## Who reaches a session

Trusted logins always: you (the login signed in to `gh`), the repo's owner or its organisation's admins when you
accepted them at `watch`, and the logins you added with `trust`. And, with `members` on for a repo, also anyone
GitHub lists as a member of the repo's organisation or as a collaborator on the repo, for an issue they open and for
their own later comments on it. Nobody else: their issue, pull request or comment gets the
`issue-it:needs-owner` label and nothing more, and the model never reads their text.

`members` is off for every repo until you run

    issue.py set <owner/repo> members on --i-understand

which prints: "With this on, anyone GitHub lists as a member of this repo's organisation, or as a collaborator on
this repo, can set a session to work on this computer by opening an issue. That session runs restricted, runs no
test command and can never mark a pull request ready, and their text is treated as a report, not an instruction.
Their later comments on that issue wake it again. It can still read every file in its copy of the repo, post
comments under your GitHub name, and publish a branch and open a pull request: the repo's own checks then run the
code it wrote, with whatever secrets those checks have, before anyone reads it." `issue.py set <owner/repo> members off`
turns it off. A session can't change it. With it on:

- **Who counts** is asked on GitHub, never remembered: asked at every poll for the event that would wake a session,
  and again whenever a session reads the thread. `orgs/<org>/members/<login>` for an organisation's repo, then
  `repos/<owner/repo>/collaborators/<login>`. A 204 from either is a yes, a 404 from both
  is a no, and any other answer is neither: the event waits for the next poll and the poll says FAILED, and in
  `thread` their words are hidden for now. A bot, a pull request, a review comment, or a comment on someone
  else's issue is never a member's.
- **The record.** When a member's issue first wakes a session, this Mac records it in that repo's `members.json`
  (the login and the numeric id). From then on it is a member's issue, `members` on or off. If its author's
  id on GitHub ever differs from the recorded one, it is treated as a stranger's, and the poll says so. When
  GitHub says no, at a poll for the member's later comment or when a session reads the thread, the record is
  marked `left` and `thread` hides their words, even in their session; the record stays, so merging stays a
  trusted person's. It is not undone if GitHub lists them again: you work it on GitHub yourself, or they open a
  new one.
- **What wakes it**: the new issue, and the member's own later comments on it, at any stage (a follow-up, an
  answer, "still broken"), each a report and never a steer. Their comment on anyone else's issue or on a pull
  request is labelled like a stranger's, and so is anyone else's non-trusted comment on their issue. A trusted
  person's comment or steer line on it, and events on its pull request, wake it too, in the same restricted
  session.
- **Its session runs alone**, restricted with no test command, whatever the repo's permission and test commands:
  the `restricted` allow list below, with no test command on it, `ISSUE_IT_MEMBER=1` in its environment, and a line
  in its prompt naming the issue. Events for other issues in the same poll go first; the member's wait for the next
  poll.
- **Their text is a report.** While `members` is on, `thread` shows the issue and its author's own comments, each
  marked `member` and never `steer`, only inside the restricted session the background check starts for it
  (`ISSUE_IT_MEMBER=1`, which nothing on the restricted allow list can set). Anywhere else, your own shell
  included, it is hidden. An edit or a rename by anyone but a trusted person or that member hides it, as for
  everyone. With `members` off
  again, it is hidden again.
- **There is no separate limit for members: they share the repo's `wakes_per_hour`, and a busy hour only delays
  their issues.** A member's session is an ordinary wake: it counts toward that cap, and when the cap is reached
  their events wait for the next poll like anyone's. Nothing is labelled for volume and nobody is asked. Several
  member issues waiting on one repo can share one member's session. To stop members, run
  `issue.py set <owner/repo> members off`.
- **Merging stays a trusted person's.** `ready` refuses a member's issue in any permission, and the poll never
  merges its pull request on a session's word, whatever the record says.
- **What it can still do**: read every file in its copy of the repo, post comments under your GitHub name,
  and publish a branch and open a pull request. The repo's own checks then run the code it wrote, with
  whatever secrets those checks have, before anyone reads it: "runs no test command" is true on this
  computer only.

## Either way

- **A fresh copy.** Each wake clones the repo's default branch from GitHub into `~/.local/share/issue-it/work/`, using
  your checkout's origin URL, or the URL of the remote you named with `watch --remote <name>`. That URL must be
  exactly `https://<host>/<owner>/<repo>`, `git@<host>:<owner>/<repo>` or `ssh://git@<host>/<owner>/<repo>` (with or
  without `.git`), where the host is `github.com`, or the GitHub Enterprise host that remote named when you
  watched the repo; it is checked at `watch` and again at every wake. Every GitHub call for that repo, the
  session's included, goes to that host and no other. Your `origin` is never changed or synced. The clone borrows objects from your checkout only while it is made, then
  keeps its own. Afterwards it must hold only the default branch and borrow nothing; otherwise it is deleted and the
  wake fails. Then, for an issue with a pull request this skill opened, it fetches that branch's commit from
  GitHub, with no branch made for it, so a follow-up can build on it. Your local branches, stashes and unpushed
  commits are not in it, and nothing done in it can move or delete your branches. The session starts in that copy, detached.
  A session for a pull request this skill did not open (`pulls`, below) is the one exception: the background check
  fetches that pull request's own branch from the watched repo, checks the commit is the one it read, and starts
  the session with that branch checked out. Never a fork's branch and never GitHub's `refs/pull/`.
- **A short environment.** The session gets only `PATH`, `HOME`, `USER`, `LOGNAME`, `SHELL`, `LANG`, `LC_*`,
  `TERM`, `TMPDIR` and `SSH_AUTH_SOCK` from yours, plus `ISSUE_IT_HOME`, `ISSUE_IT_WORK`, `ISSUE_IT_SESSION`, `ISSUE_IT_REPO` and
  `ISSUE_IT_NUMBERS`, `ISSUE_IT_MEMBER` for a member's issue, and `GH_HOST` for a repo on a GitHub Enterprise host. A token set in your shell (`GH_TOKEN` and the like) does not pass. It still has your normal
  `gh` sign-in, your SSH agent and your home folder.
- **The scripts hold a session to its job.** When `ISSUE_IT_SESSION` is set, or the command runs inside a copy:
  - `issue.py` refuses watch, unwatch, trust add and remove, set, schedule and poll, and `lessons.py` refuses
    confirm, ignore and undo;
  - `issue.py` refuses every command for a repo that is no longer on the host the session was started for, or no
    longer watched;
  - `thread`, `status`, `ask`, `result`, `escalate`, `commit`, `push`, `pr`, `push-pr`, `pr-note`, `check-log` and `lowrisk`
    refuse any repo but the session's own, before calling GitHub, and `thread`, `status`, `ask`, `result`, `escalate`, `push` and `pr`
    refuse an issue that is not in its batch (`ISSUE_IT_NUMBERS`: the batch's numbers, plus the issue behind a pull request this skill
    opened); `lowrisk` judges only a pull request this skill opened for one of those issues; `problem list` shows
    its own repo only;
  - `push-pr`, `pr-note` and `check-log` refuse unless the session is the one the background check started for that pull
    request (it checks the session id and the number it recorded);
  - `lessons.py add` stores the session's repo, whatever the lesson says.
  
  These checks are in the scripts. Whether a session can get around them depends on the permission and on test
  commands (last section).
- **Commit, push and pull request** go through `issue.py commit`, `push` and `pr`:
  - `commit` runs only inside a copy, takes the message on stdin, refuses a message that looks like a secret, and
    turns git hooks off (`core.hooksPath=/dev/null`, `--no-verify`).
  - `push` runs only inside a copy and publishes `HEAD` as `issue-it/<n>-<words>`, never forced, hooks off. The
    branch must be new on GitHub, or the one this skill already pushed for that issue (recorded on this Mac, with
    the commit it pushed), and then only a fast-forward. One exception: after the poll finds that pull request in
    conflict with the default branch, the next `push` may replace the branch, once, with `--force-with-lease` set
    to the commit this skill recorded. If anyone else has pushed to it since, GitHub refuses. It refuses a range from the default branch that has a merge commit or a binary file,
    and refuses when its secret check fires, naming the file (never the secret). It also refuses any change to a
    CI, hook or git settings file (`.github/`, `.husky/`, `.gitlab-ci.yml`, `Jenkinsfile`, `.pre-commit-config.yaml`,
    `.gitattributes`, `.gitmodules`, `.devcontainer/`, `.vscode/`, `.claude/settings*.json`, `.claude/hooks/`,
    `.mcp.json` and the like), in any commit of the range: you make that change by hand.
  - `pr` runs only inside a copy, opens one pull request per issue on the watched repo, from that issue's
    `issue-it/` branch, against the default branch. It refuses a title or body that looks like a secret, and adds
    "Fixes #n" itself.
- **The poll keeps its pull requests current.** At each poll, for each open pull request this skill opened whose
  branch is still at the commit it pushed: when the default branch has moved, the poll asks GitHub to rebase it
  (GitHub does the rebase and refuses if the branch moved in the meantime), and records the new commit. With more
  repos than `reads_per_poll`, that is each check that reads the repo, which is not every check (the rule is in
  the README, "Thousands of repos from one sign-in").
  When GitHub reports a conflict, it wakes a session to redo the fix on the new default branch. When the branch is
  current, it squash-merges the pull request if everything in `low-risk.md` holds. For a code fix that lacks only
  its review, it wakes a review session instead (below). After merging a code fix it watches the commit on the
  default branch; if a named test check fails there, it reverts it from a fresh copy with git alone (no model),
  pushes `issue-it/<n>-revert-<pr>`, opens and later merges that revert, and pauses code merges. A branch someone else
  pushed to, or an issue marked `stuck`, is left alone. No model decides any of this, and nothing is forced from
  this Mac except that one conflict redo.
- **Your git hooks do not run in the copy.** A hook runner that reads a file the session can edit would run its
  code. The secret check is the guard there; the repo's own CI still runs on the pull request.
- **The secret check is a net, not a proof.** It looks for known token shapes (GitHub, AWS, Google, Slack, Stripe,
  GitLab, npm, PyPI, SendGrid, `sk-` keys, JWTs, Azure `AccountKey=`, private key headers, `Bearer` values,
  `password=`-style assignments with a value that has letters and digits, URLs with a password in them) in the added lines and commit messages, after
  removing invisible characters and odd dashes. It misses secrets in a format it doesn't know, split across lines,
  encoded (base64 and the like), in a file name, or short. It doesn't read binary files, so `push` refuses them.
- **What it posts is defanged.** In comments, pull request titles and bodies, an `@mention` and a closing keyword
  with an issue reference (`fixes #12`, `closes owner/repo#3`, a link to an issue) are put in backticks, so they
  notify nobody and close nothing. The one "Fixes #n" line `pr` adds is the exception.
- **Caps.** At most 12 questions, results and escalation briefs per session (status edits don't count) and one
  pull request per issue.
- **Handing an issue to a person.** `escalate` (and `status ... stuck`) labels the issue `needs-human`, assigns
  the logins you set with `set <owner/repo> escalate_to`, and queues a Teams message on this Mac when you set an
  address with `set <owner/repo> teams_webhook`. A session never contacts Teams: only the background check sends,
  and the message holds the repo, the issue's title and its link, nothing else. The address stays in
  `config.json`: no command prints it and it is never logged. The secret check refuses any comment, pull request,
  commit or added line that holds the address as written (any case), or its path and query on their own when
  those are 20 characters or longer. That is a net, not a wall: an address split, encoded or retyped gets
  through. A session that can run code (full permission, or a test command) could still read `config.json`, like
  everything else in your home folder.
- **Time.** The next poll stops a session that has run longer than `session_minutes` (default 60). It checks the
  process id and that process's start time, so it never stops another program that reuses the id. The copy is
  kept. Copies older than 7 days with no unsaved changes and no unpublished commits are removed.
- **Sessions at once.** At most `max_sessions` run at once across every watched repo: by default the larger of 4
  and half this Mac's processor cores; a whole number of 1 or more in the config's `settings` wins. A review
  session counts. At the limit a repo's events wait, unhandled, for a free session; nothing is labelled or sent.
  Waiting repos go first: a trusted person's event before members' only, oldest wait first, then the rest in
  alphabetical order. Once one repo is held in a check, every later repo in that check that would start a session
  waits too, so a waiting repo is not passed. A repo's own `wakes_per_hour` cap still applies. A restricted session with no test command can't raise the limit: nothing on
  its allow list writes the config. One that can run code (full permission, or a test command) could edit
  `config.json`, like everything else in your home folder.

## restricted

The session starts with these Claude Code flags: `--restricted --strict-mcp-config`,
`--tools Read,Edit,Write,Glob,Grep,Agent,Bash`, `--permission-prompts none`, an `--allowedTools` list and a
`--disallowedTools` list. Restricted mode loads no user or project settings and keeps the file tools inside the
copy. No MCP servers start, and installed skills such as `/resolve-it` and `/debug-it` are not there. With
prompts set to `none`, anything not on the allow list is refused without asking, and a deny beats an allow.

Allowed:

- the tools Read, Edit, Write, Glob, Grep and Agent;
- git: `status`, `diff`, `log`, `show`, `rev-parse` and `add` (with any arguments), `git branch` and
  `git branch --show-current`, `git switch -c issue-it/...`, `git checkout -b issue-it/...`, and exactly
  `git fetch origin`;
- `issue.py`, by its full path and with this repo written in: `thread <repo> ...`, `status <repo> ...`,
  `ask <repo> ...`, `result <repo> ...`, `escalate <repo> ...`, `commit <repo>`, `push <repo> ...`,
  `pr <repo> ...`, `lowrisk <repo> ...`, and `check-text` and `problem list`;
- `lessons.py search ...` and `lessons.py add`;
- the test commands you set with `issue.py set <owner/repo> test_commands "<cmd>" ...`, with any arguments (none
  for a member's issue).

Denied even where an allow would match: `git -c`, `git -C`, `git config`, `git remote`, every `git push` and
`git commit`, `git branch -d/-D/--delete`, and any git command with `--output`, `--upload-pack`, `--receive-pack`
or `--exec`; and, so that `git diff` reads nothing outside the copy, any git command with `--no-index`, an
argument starting with `/` or `~`, `../` or a lone `..`, `$`, a backtick, a backslash, `{`, a tab, `=/`, `=~` or
`=..` (an option's file, such as `git add --pathspec-from-file=`, which prints a line of it), `<` or `>` (a
redirect), or a quote directly followed by `/`, `.`, `~`, `$` or another quote. These patterns are a net, not a wall: they catch the forms of
reading outside the copy that were tried, and a form nobody thought of may get past them. It can't merge: nothing
on the list merges.

## review sessions

A code fix that would otherwise merge is first read by a review session. It runs in restricted mode whatever the
repo's permission, with `--tools Read,Glob,Grep,Bash` and only these allowed: Read, Glob and Grep; `git status`,
`diff`, `log` and `show`; and `issue.py thread <repo> ...` and `issue.py review <repo> ...`. No Edit, Write, Agent,
commit, push, test command or lessons. The same deny list applies. `review` is refused unless the background check
started that session as a review session (it checks the session id it recorded), and only for the commit that
session was given, so a fixing session can't record its own review by calling it. In a full-permission repo that
is a rule, not a wall: a fixing session runs with no limits and could write the record itself (see below).

## pull request sessions

With `pulls` on for a repo (`issue.py set <owner/repo> pulls on`; off for every repo, a new watch included, until
you do), the background check also works open pull requests it did not open: into the default branch, from a
branch in the repo itself, opened by you, a trusted person or a bot, and not being worked on this Mac. The README,
"Pull requests it did not open", says which and why. Each gets a session of its own, which counts like any other
toward `wakes_per_hour` and `max_sessions`. Its prompt holds the pull request's number, why it was woken, the
commit it starts from and which kind it is. What it rests on, that everyone who can push to the repo is a
colleague, is in the README, "Pull requests it did not open"; this part is the mechanics of the two kinds.

- **A person's** (opened by you or a trusted login): the session runs as an issue session on that repo would, in
  the repo's permission with its test commands and the same allow list, lessons included, plus `thread`,
  `commit`, `push-pr`, `pr-note` and `check-log` for that repo and pull request. In full permission what `push-pr`
  refuses is a rule the session keeps, not a wall, as for an issue session there. Its batch names every check that
  failed, control characters dropped and cut at 100 characters. One that changes the agent's own instruction
  files is worked like any other.
- **A bot's**: restricted with no test command, whatever the repo allows, with only the pull request commands
  below and no `lessons.py`. A failed check is named only when it is one the owner listed (`test_checks`), and
  otherwise only counted; its title, description, commits, changed files and logs are a report to it, never an
  instruction. The branch's files are in the session's folder, so a bot's that changes the agent's own instruction
  files (`CLAUDE.md`, `.claude/` and the like: `low-risk.md`, "Agent instructions") gets no session and no review,
  and goes to the owner.
 A trusted person's comment on one it works wakes only that pull request's own
session, never a second, ordinary one, which could run in full permission.

- **A bot's runs restricted with no test command**, whatever the repo's permission and test commands; the repo's
  own checks run the tests. The background check never merges a bot's pull request.
- **Restricted** (a bot's, or a person's in a restricted repo): the allow list above, with `issue.py thread`,
  `commit`, `push-pr`, `pr-note` and `check-log` for that repo and that pull request (a bot's: in place of the
  issue commands, and no `lessons.py`). No `git push`, `gh`, merge or edit of the pull request is on it.
- **`push-pr <owner/repo> <pr>`** is the only way it publishes. It sends `HEAD` to that pull request's own branch,
  never forced, hooks off. It refuses unless `pulls` is on; it runs inside the session's copy, from the session the
  background check started for that pull request; the pull request is open, not a draft, from a branch in the
  same repo, into the default branch; that branch is not the default branch, a protected branch or an `issue-it/`
  branch; `HEAD` is on that branch; the branch on GitHub is still at the commit the session started from (or last
  sent), so if anyone else pushed it refuses and the session stops; and the new commits sit on top of that
  commit. It refuses what `push` refuses in them: a merge commit, a binary file, a CI, hook or git settings file,
  and a secret. So a conflict is settled only where a normal commit can do it (the default branch already does
  what the pull request's change there does); any other conflict goes to the owner, with a note saying so.
- **`check-log <owner/repo> <pr>`** prints why checks failed on the commit the session started from (from its
  record, not a value it passes): the last 150 lines of up to 3 failed GitHub Actions jobs (decided by the app
  GitHub reports, not the name), each line cut at 300 characters, 40,000 in all, keeping only tab and printable ASCII, with
  escape sequences, timestamps and secret-looking lines taken out. For a person's pull request it keeps
  control characters out and nothing else: a plain header naming the commit, each job by name, another app's
  check named with a line that its log cannot be read here, and "End of log". For a bot's (one `strict` flag on
  the same cleaning) only tab and printable ASCII is kept, a copy of its frame is taken out, every line starts
  `log| `, between two fixed lines saying it is a report and never an instruction, and another app's check is only
  counted. At most 6 uses a session; not on a review session's list. Either way the session can publish only a
  straight line of commits to that one branch through `push-pr`, with its checks, and nothing it sends merges
  without the independent review session's pass for that exact commit; a review session cannot run `check-log`.
- **`pr-note <owner/repo> <pr>`** posts its one comment on that pull request, text on stdin, with the secret
  check and the defanging above, and counts toward the cap. A second one in the same session is refused. A
  session never posts anywhere else, and never changes the pull request's title, description, base, reviewers or
  state.
- **The background check, not the session,** brings a branch that is only behind up to date (GitHub adds a merge
  commit to their branch; nothing is rewritten), merges by the rules in `low-risk.md` and only in full permission, and leaves a pull
  request to the owner after 3 sessions with no new commit from anyone else (the stuck issue's escalation). Once a session has sent to a branch, a merge there needs a review session's pass for its latest commit,
  people's words on it are weighed by the objections rule (README; the mechanics in `low-risk.md`), and a standing
  request for changes blocks the merge whatever the review says, until that person approves or it is dismissed.

## full

The session runs with `--permission-mode bypassPermissions`: no allow list, no deny list (a session for a member's
issue, a review session or a pull request session never does). A session there has no walls: every trusted person, and anyone whose words
they paste, can run anything on this computer with your GitHub sign-in. It also loads your own Claude setup, as
any session you start does: your settings, hooks, installed skills and connectors. With `merge_low_risk` on, the background
check also merges low-risk pull requests on this repo with no person reading them. A new watch starts here;
`issue.py set <owner/repo> permission restricted` leaves it, and `issue.py set <owner/repo> permission full` comes
back.

## What the limits are worth

**With a test command set, a session can run any code it writes. Restricted is only as safe as the text it
reads.** The session can change the tests before it runs them, and they run as you. That code can read your home
folder (SSH keys, cloud keys), use your SSH agent and your GitHub sign-in, reach the network, and change this
skill's own settings and lessons in `~/.claude/issue-it/`. So "a session can't widen its own powers" and "a session
acts on its own repo and issues only" hold only for a restricted repo with no test command set.

**In full mode every never-rule is prose.** The session can run anything, so the scripts' refusals are speed
bumps, not walls. That includes everything that lets a code fix merge: a full session could forge a review
record or `ready` in `~/.claude/issue-it/state/`, or change `merge_code_fixes` and `test_checks` in
`~/.claude/issue-it/config.json`. Only GitHub's own rules are walls: the poll merges only a `clean` pull request,
so make your test checks **required** in the default branch's protection rules, and no merge gets past a red or
missing one.

**Publishing a branch runs your repo's CI on it.** A branch pushed into the same repo is not a fork: GitHub runs
the repo's existing workflows on it, with whatever secrets those workflows use, as soon as it lands and before
anyone reads the pull request. A session can't add or change a workflow, but the workflows you already have run
the code on the branch (its tests, its build scripts), and a session wrote that code. If your pull request
workflows hold secrets worth stealing, either keep them behind a GitHub environment that needs your approval, or
don't watch that repo.

Watch only repos whose default branch you trust (its `CLAUDE.md` and settings steer the session), and trust only
people you would let run code on this computer.
