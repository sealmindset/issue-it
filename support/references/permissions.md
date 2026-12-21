# What a woken session may do

Each watched repo has a `permission` setting: `full` or `restricted`. A newly watched repo starts in full
permission. Setting it either way is one command with no extra step: `issue.py set <owner/repo> permission
restricted`, or `full`. A repo watched before 0.13.0 keeps the permission it had, and upgrading changes no repo's
permission. Unwatching forgets a repo's settings: watching it again is a new watch and starts in full. A member's session and a review session always run restricted, whatever the repo's permission.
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
  The work folder itself is kept outside `~/.claude`, because Claude Code refuses a session's edits there when
  nobody can approve; a wake refuses a work folder inside `~/.claude` instead of starting a session that could
  change nothing.
- **A short environment.** The session gets only `PATH`, `HOME`, `USER`, `LOGNAME`, `SHELL`, `LANG`, `LC_*`,
  `TERM`, `TMPDIR` and `SSH_AUTH_SOCK` from yours, plus `ISSUE_IT_HOME`, `ISSUE_IT_WORK`, `ISSUE_IT_SESSION`, `ISSUE_IT_REPO` and
  `ISSUE_IT_NUMBERS`, `ISSUE_IT_MEMBER` for a member's issue, `ISSUE_IT_REHEARSE` for a rehearsal, `ISSUE_IT_REVIEW`
  for a review session, `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_0` and `GIT_CONFIG_VALUE_0` (git's
  `safe.bareRepository=explicit`, below) for a restricted or review session, and `GH_HOST` for a repo on a GitHub
  Enterprise host. A token set in your shell (`GH_TOKEN` and the like) does not pass. It still has your normal
  `gh` sign-in, your SSH agent and your home folder.
- **What it is told.** A woken session's system prompt gets `session.md`, the one page beside this file that it
  follows, or `review.md` for a review session. The slash command's own file is the owner's and is not given to it.
- **The scripts hold a session to its job.** When `ISSUE_IT_SESSION` is set, or the command runs inside a copy:
  - `issue.py` refuses watch, unwatch, trust add and remove, set, model, schedule and poll, and `lessons.py` refuses
    confirm, ignore and undo;
  - `issue.py` refuses every command for a repo that is no longer on the host the session was started for, or no
    longer watched;
  - `thread`, `status`, `ask`, `result`, `escalate`, `add`, `commit`, `diff`, `test`, `push`, `pr` and `lowrisk` refuse
    any repo but the session's own, before calling GitHub, and `thread`, `status`, `ask`, `result`, `escalate`, `test`,
    `push` and `pr` refuse an issue that is not in its batch (`ISSUE_IT_NUMBERS`: the batch's numbers, plus the issue behind a pull request this skill
    opened); `lowrisk` judges only a pull request this skill opened for one of those issues; `problem list` shows
    its own repo only;
  - `lessons.py add` stores the session's repo, whatever the lesson says.

  Only when `ISSUE_IT_SESSION` is set (a command merely run inside a copy has no such limit), a second question from
  that session on a member's issue (one `members.json` records) is refused, asked through `ask` or through
  `status <owner/repo> <n> needs-answer` with the question as its note. A question on the pull request this skill
  opened for that issue counts as one on the issue, in either order. If this Mac's record of those pull requests
  (`prs.json`) can't be read in a repo with a member's issue, the question is refused rather than guessed.

  Also only when `ISSUE_IT_SESSION` is set: the `issue.py` commands that take text (`ask`, `result`, `escalate`,
  `commit`, `pr`, `review` and `check-text`) and `lessons.py add` read it only from the file named last on the line,
  never from stdin, whatever stdin is (a pipe, a here-document or a redirect). The file must be a plain file inside the
  session's copy (the command runs in a copy of the session's own repo), named by a relative path with no `..` part and
  not starting with `~` or `-`. The script opens it itself, the file and each folder on the way without following a
  link, and refuses a link (even to a file inside), a file with a second name (a hard link: its other name may be
  outside the copy), a folder, a fifo, anything but a regular file, and a file swapped between its check and its open.
  Anything else is refused in one line, before anything is read, posted or written. Why stdin is not read at all: under
  zsh, the session's shell, `issue.py result <repo> <n> < README.md < <file>` or `printf '' | issue.py result <repo> <n>
  < <file>` hands the command one pipe that zsh fills from every source, so `~/.claude/issue-it/config.json` would have
  been posted, and nothing that reads stdin can tell that pipe from the session's own text. A review session writes its
  reason to `review.issue-it.tmp`, the one file it may write (below), and names it: a reason given as words let the
  shell fill in `"$(< <file>)"` from a file outside the copy before `issue.py` ran. Your own shell keeps stdin, and
  takes a named file at any path.

  These checks are in the scripts. Whether a session can get around them depends on the permission and on test
  commands (last section).
- **Commit, push and pull request** go through `issue.py commit`, `push` and `pr`:
  - `commit` runs only inside a copy, from its top folder, takes the message from the file named last (above),
    refuses a message that looks like a secret, and turns git hooks off (`core.hooksPath=/dev/null`, `--no-verify`).
  - `push` runs only inside a copy, from its top folder, and publishes `HEAD` as `issue-it/<n>-<words>`, never forced,
    hooks off. The branch must be new on GitHub, or the one this skill already pushed for that issue (recorded on this
    Mac, with the commit it pushed), and then only a fast-forward. One exception: after the poll finds that pull request
    in conflict with the default branch, the next `push` may replace the branch, once, with `--force-with-lease` set to
    the commit this skill recorded. If anyone else has pushed to it since, GitHub refuses. It refuses a range from the
    default branch that has a merge commit or a binary file, and refuses when its secret check fires, naming the file
    (never the secret). It also refuses any change to a file named `CODEOWNERS` (anywhere, in any case) or to a CI, hook
    or git settings file (`.github/`, `.husky/`, `.gitlab-ci.yml`, `Jenkinsfile`, `.pre-commit-config.yaml`,
    `.gitattributes`, `.gitmodules`, `.devcontainer/`, `.vscode/`, `.claude/settings*.json`, `.claude/hooks/`,
    `.mcp.json` and the like), in any commit of the range, renaming one away included: you make that change by hand.
    And it refuses a commit in the range that adds or changes a file whose name ends in `.issue-it.tmp`, in any
    letter case and folder, naming it: a session's text files (a question, a message, a lesson) never reach GitHub,
    whatever staged them.
  - `pr` runs only inside a copy, from its top folder, opens one pull request per issue on the watched repo, from that
    issue's `issue-it/` branch, against the default branch. It refuses a title or body that looks like a secret, and
    adds "Fixes #n" itself. Then it sets the issue's stage to `fix-ready` itself, with the link as the note, as `status`
    would, unless the issue is stuck (then the stage is left as it is).
  - `test` runs only inside a copy, from its top folder, and runs only the test commands you set for the repo, exactly
    as you set them, one after another with the shell, at the top of the copy. Each may run 30 minutes; past that it is
    stopped and counts as failed. When a command ends, or is stopped, everything still in its process group is stopped
    too (a test server it left running, say), before its result is printed. Out of reach: a process that leaves the
    group (`setsid`, or a tool that moves to a group of its own, such as GNU `timeout` without `--foreground` or a shell
    with `set -m`), and whatever is left by a command that kills the small process running it (`kill -9`, say). It is
    refused when no test command is set, for a member's issue, and while the copy has a change not committed (a file git
    does not ignore counts; a `*.issue-it.tmp` file, in any letter case and folder, never does, before or after the
    run). It records each run for that issue on this Mac (the commit, passed or not, the commands,
    the time; the newest 20 are kept), and a passing run names the newest failing run at an earlier commit. A later
    failing run at the pushed head withdraws the pass; a later passing run there does not. A pass at an older head of
    the line does not count once a run has failed at a newer one. A run during which a file of the copy changed, even
    one put back before it ended, records nothing; so does a run whose test command itself changes, touches or leaves a
    file git does not ignore. `ready` and the merge of a code fix read those records (`low-risk.md`). It adds nothing a
    session could not already run: the same commands are on its allow list. The check for a change during a run does not
    look at files inside a submodule.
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
  `password=`-style assignments with a value that has letters and digits, URLs with a password in them) in the added
  lines, commit messages and file names of every commit, after removing invisible characters and odd dashes. `push`
  refuses a file name that looks like one without printing it. It misses secrets in a format it doesn't know, split
  across lines, encoded (base64 and the like), or short. It doesn't read binary files, so `push` refuses them in any
  commit of the range. Nor can it read UTF-16 text, which has a NUL byte between its letters, so `push` refuses an
  added line holding a NUL byte: an edit to a UTF-16 file is yours to make by hand.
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
  everything else in your home folder. Until 0.17.0 a restricted session with no test command could read it too:
  through git (`git diff --no-index`, `git diff /dev/null <file>`, `git add --pathspec-from-file=<file>` or git's
  own abbreviation of it, `--pathspec-fr=<file>`, and `git add -p` or `git add -i` with the file redirected into
  it, in any spelling: `--patc`, `--intera`, `-Ap`), or by redirecting it into an `issue.py` command that posts its
  stdin (under zsh, two redirects or a pipe and a redirect too). 0.17.0 refuses each of these routes (the restricted
  allow and deny lists, `issue.py diff` and `issue.py add`, below, and the named-file rule above: in a session no
  text comes from stdin).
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
- git: `status`, `log`, `show` and `rev-parse` (with any arguments), `git branch` and
  `git branch --show-current`, `git switch -c issue-it/...`, `git checkout -b issue-it/...`, and exactly
  `git fetch origin`;
- `issue.py`, by its full path and with this repo written in: `thread <repo> ...`, `status <repo> ...`,
  `ask <repo> ...`, `result <repo> ...`, `escalate <repo> ...`, `commit <repo> ...`, `test <repo> ...`,
  `push <repo> ...`, `pr <repo> ...`, `lowrisk <repo> ...`, `diff <repo>` and `diff <repo> ...`, `add <repo>` and
  `add <repo> ...`, and `check-text ...` and `problem list` (`test` runs only the test commands below, and is refused
  with none set);
- `lessons.py search ...` and `lessons.py add ...` (each text command's ` ...` is the file its text is in);
- the test commands you set with `issue.py set <owner/repo> test_commands "<cmd>" ...`, with any arguments (none
  for a member's issue).

A diff goes through `issue.py diff <repo> [<git diff arguments>]`, not git itself: raw `git diff` printed any file
you can read (`git diff --no-index /dev/null <file>`, or `git diff /dev/null <file>` with no flag at all, since git
turns to that by itself when one of exactly two paths is outside the copy). `issue.py diff` runs only from the copy's
top folder, and runs `git diff --no-ext-diff --no-textconv` with the arguments it is given, its stdin closed. It
takes only these options, each written exactly so: `--cached`, `--staged`, `--stat`, `--numstat`, `--shortstat`,
`--name-only`, `--name-status`, `--summary`, `-p`, `--patch`, `-u`, `-U<digits>`, `--unified=<digits>`, `-w`,
`--ignore-all-space`, `-b`, `--ignore-space-change`, `--ignore-blank-lines`, `--word-diff` (alone, or `=plain`,
`=color`, `=porcelain` or `=none`), `--color=never`, `=always` or `=auto`, `--no-color`, `-R`, `-a`, `--text`,
`--check`, `-M`, `--find-renames`, `--diff-filter=<letters>`, `--merge-base`, `--minimal`, `--patience`,
`--histogram`, `-W`, `--function-context`, `--exit-code` and the separator `--`. Before git starts, it refuses
anything else that starts with `-`, wherever it stands: `--no-index`, `--output`, `-O` and `--orderfile` (they read
or write a file), `--ext-diff` and `--textconv` (they start a program), git's abbreviation of a long option
(`--no-ind`), a bundle of short options (`-Rw`, `-RO<file>`), and `--end-of-options` (after it, git's no-index
reader opens a path that starts with `-` as a file). It also refuses any other argument, before or after `--`, that
is absolute, starts with `~`, has a `..` part (`src/../x`, `./..`; `main...HEAD` and `HEAD~1..` have none), or
leads outside the copy, links followed: `/dev/null`, `../x`, a link in the copy pointing outside. With no `..` part
and nothing absolute, no name reaches outside the copy, so git never turns to no-index by itself. A revision
(`origin/<default branch>...<commit>`, `HEAD~1`) and a path inside the copy are passed to git. Write a path inside
the copy that starts with `-` as `./<path>` (the refusal says so).

Staging goes through `issue.py add <repo> <paths or -A>`, not git itself: raw `git add` reads its answers from stdin in
its interactive modes, so `git add -p < <file>` printed each line longer than one character of a file you can read
(given one unsaved edit in the copy) and `git add -i < <file>` the first word of each line (no edit needed), in every
spelling: `--patch`, `--patc`, `--intera`, and bundles such as `-Ap`, `-vp` and `-fp`. `issue.py add` runs only from the
copy's top folder, and runs `git add` with the arguments it is given, its stdin closed and `GIT_EDITOR=true`. It takes
only `-A`, `--all`, `-u`, `--update` and the separator `--`, each written exactly so. Before git starts, it refuses
anything else that starts with `-`, wherever it stands: `-p` and `-i` (they read stdin), `-e` (it opens an editor),
`-f`, `-N`, `--chmod=...`, git's abbreviation of a long option (`--al`), a bundle of short options (`-Au`) and
`--end-of-options`. It refuses any other argument, before or after `--`, by the same path check as `issue.py diff`:
absolute, starting with `~`, with a `..` part, or leading outside the copy, links followed. With no arguments (or only
`--`) it stages nothing and says to name the paths, or `-A`. It never stages a `*.issue-it.tmp` file, in any letter case
and folder: it gives git the pathspec `:(exclude,glob,icase)**/*.issue-it.tmp` after the arguments, and refuses one
named. The copy's `info/exclude` alone is not enough: a repo's own `.gitignore` outranks it, and one that re-includes
every name with a dot (`*`, `!*.*`, `!*/`) let `git add -A` stage them. It reads no stdin itself.

Denied even where an allow would match: `git -c`, `git -C`, `git config`, `git remote`, every `git push` and
`git commit`, `git branch -d/-D/--delete`, `git diff` and `git add` themselves, and any git command with `--output`,
`--upload-pack`, `--receive-pack`, `--exec`, `--no-index`, anything starting `--pathspec` (`git add` prints a
`--pathspec-from-file`'s lines in its errors, and takes it in any spelling, its abbreviations such as `--pathspec-fr=`
included), `--parseopt` (`git rev-parse --parseopt -- -h` prints stdin's lines up to one that is exactly `--`) or
`--stdin` (`git log` reads revisions from it, and a redirect would print a file's first line). It can't merge:
nothing on the list merges.

Its file tools (Edit and Write) can't write inside `.git`, in any letter case, the copy's own or one in any folder
below it: a Mac's disk usually ignores case, so `.GIT/config` is the same file as `.git/config`. It starts with
`Edit(/.git)`, `Edit(/.git/**)`, `Edit(**/.git)` and `Edit(**/.git/**)` denied, and the same four written for any
letter case (`Edit(/.[gG][iI][tT])`, `Edit(/.[gG][iI][tT]/**)`, `Edit(**/.[gG][iI][tT])` and
`Edit(**/.[gG][iI][tT]/**)`); one Edit rule covers Write too. That is Claude Code's rule for its file tools only: a
command the session may run, a test command for example, can still write files there itself.

Its git runs with `safe.bareRepository=explicit` (set in its environment with `GIT_CONFIG_COUNT`,
`GIT_CONFIG_KEY_0` and `GIT_CONFIG_VALUE_0`): git then refuses a bare repo it finds by looking around, and works
only with one named by `--git-dir` or `GIT_DIR`, so a folder the session makes look like a bare repo, from plain
files, can't start a command. git still opens a bare repo nobody named in a folder named exactly `.git`, or under
`.git/worktrees/` or `.git/modules/`, but a restricted session's file tools can't write there (the `.git` rules
above). The side effect: a test command that runs git inside a bare repo without naming it (`--git-dir` or
`GIT_DIR`) fails in a restricted session. In every permission, `issue.py`'s `add`, `commit`, `diff`, `test`, `push`
and `pr` run only from the copy's top folder, never from a folder below it (the refusal names the folder to `cd` to),
and every git command `issue.py` runs itself carries the same setting, except the one that reads your checkout's
remote URL. Older git (before 2.38) ignores the setting; the top-folder rule for `issue.py` still holds there.

## review sessions

A code fix that would otherwise merge is first read by a review session. It runs in restricted mode whatever the repo's
permission, with `--tools Read,Glob,Grep,Write,Bash` and only these allowed: Read, Glob and Grep; Write to one file,
`review.issue-it.tmp` at the copy's top (`Edit(/review.issue-it.tmp)`: no bare Edit or Write is allowed), where it
writes its verdict's reason; `git status`, `log` and `show`; and `issue.py thread <repo> ...`, `issue.py review <repo>
...` (its reason from `review.issue-it.tmp`, by the named-file rule above) and `issue.py diff <repo> ...` (it reads the
change with `issue.py diff`, as above, not raw `git diff`). No other file written, no Agent, commit, push, test command
or lessons. The same git deny list applies, and the same `.git` rules for its file tools. Its deny list also holds
`Edit(/review.issue-it.tmp/**)`: Claude Code's docs say a rule that matches a folder covers the files under it, so the
allow alone could reach a file under a folder of that name; a deny beats an allow, and `/**` does not match the file
itself. Its git runs with `safe.bareRepository=explicit` too, as in a restricted session, so a folder made to look like
a bare repo can't start a command (outside a folder named `.git`, as above). `review` is refused unless the background
check started that session as a review session (it checks the session id it recorded), and only for the commit that
session was given, so a fixing session can't record its own review by calling it. In a full-permission repo that is a
rule, not a wall: a fixing session runs with no limits and could write the record itself (see below).

## full

The session runs with `--permission-mode bypassPermissions`: no allow list, no deny list (a session for a member's
issue or a review session never does). A session there has no walls: every trusted person, and anyone whose words
they paste, can run anything on this computer with your GitHub sign-in. It also loads your own Claude setup, as
any session you start does: your settings, hooks, installed skills and connectors. With `merge_low_risk` on, the background
check also merges low-risk pull requests on this repo with no person reading them. A new watch starts here;
`issue.py set <owner/repo> permission restricted` leaves it, and `issue.py set <owner/repo> permission full` comes
back.

## What the limits are worth

**With a test command set, a session can run any code it writes. Restricted is only as safe as the text it
reads.** The session can change the tests before it runs them, and they run as you. That code can read your home
folder (SSH keys, cloud keys), use your SSH agent and your GitHub sign-in, reach the network, and change this
skill's own settings, lessons and records (a recorded test run too) in `~/.claude/issue-it/`. So "a session can't
widen its own powers" and "a session acts on its own repo and issues only" hold only for a restricted repo with no
test command set, and only while Claude Code refuses an environment prefix such as `ISSUE_IT_HOME=` on an allowed
command, which would point the scripts at settings the session wrote, test command and all (to be checked live).

**In full mode every never-rule is prose.** The session can run anything, so the scripts' refusals are speed
bumps, not walls. That includes everything that lets a code fix merge: a full session could forge a review
record, a test run record or `ready` in `~/.claude/issue-it/state/`, or change `merge_code_fixes` and `test_checks` in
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
