# Changelog

## 0.17.0 -- 2026-12-18

Every woken session now follows one short page instead of the whole command file, and more of the rules a session
must keep are held in code, not only in its instructions.

- A woken session is given one page as its system prompt: `support/references/session.md`, 141 lines at most. A
  review session gets `support/references/review.md` instead. Neither session is given the command file. The prompt names the running
  version (`Version line: /issue-it X.Y.Z`) and says "Follow the page in your system prompt". The command file,
  `commands/issue-it.md`, keeps the owner's routes, help, update steps and set dialogues; its "An issue link" route
  works the issue in that session from the installed `session.md`.
- Nothing the old file enforced is lost. Each of the 61 rules mapped from it has a home, on the page, on
  `review.md` or in code, and a test checks that. The rules the page no longer spells out are held by code: a
  member's words are a report, never a steer (`thread` marks them); a member's session runs restricted with no test
  command; `ready` is refused for a member's issue; the branch is named `issue-it/<n>-<words>` (`push` names it); a
  pull request goes through a file and gets "Fixes #n" (`pr` adds it); one pull request per issue; a stranger's
  issue or comment never reaches a session; the Teams address is never printed; the version line on what it posts
  is added by `issue.py`; `ready` needs the recorded test runs, and `done` is refused while the pull request is
  open (both since 0.16.0). New in code in this version: one question on a member's issue, `pr` setting
  `fix-ready`, and `push` refusing `CODEOWNERS` (below).
- The page keeps two steps of the old file and spells them out: after a follow-up or a redo, with the pull request
  still open and the issue not stuck, set `fix-ready` again with `status`, not `pr` (it refuses a second pull
  request); and once a person decides a stuck issue, set `looking` first, then carry on.
- `pr` now sets the issue's stage to `fix-ready` itself, with the link as the note, exactly as
  `status <owner/repo> <n> fix-ready "<link>"` would, unless the issue is stuck (then the stage is left as it is).
  If it can't (the label can't be set, or `problems.json` can't be read), the pull request stays opened and
  recorded, and `pr` prints one line, `<owner/repo>#<n>: FAILED to set the stage fix-ready: <why>`. A rehearsal
  says in one line that it would open the pull request and set the stage (or leave a stuck one as it is).
- `push`'s binary check now reads the session's own commits (`origin/<default branch>..HEAD`) one by one, so a
  binary file that the default branch itself added or removed after the session started is no longer refused by
  mistake. Every commit the session made is still checked.
- `push` no longer fails on a commit holding text that is not UTF-8: the checks read such a line as Latin-1 too, and
  publish it when no secret is found (it used to be refused by accident).
- New `issue.py diff <owner/repo> [<git diff arguments>]`: git's diff of the session's copy, run from its top folder,
  with the options on a short list (below), printing git's output and exiting with git's code. A restricted or review
  session reads a change with it in place of raw `git diff` (below); `session.md`'s conflict step, `review.md`'s first
  step and the review session's prompt name it.
- New `issue.py add <owner/repo> <paths or -A>`: git's staging in the session's copy, run from its top folder, with only
  `-A`, `--all`, `-u`, `--update`, `--` and paths inside the copy, git's stdin closed and `GIT_EDITOR=true`, printing
  git's output and exiting with git's code. With no arguments (or only `--`) it stages nothing and says to name paths or
  `-A`. It never stages a `*.issue-it.tmp` file, in any letter case and folder: it gives git the pathspec
  `:(exclude,glob,icase)**/*.issue-it.tmp` after the arguments, since a repo's own `.gitignore` outranks the copy's
  `info/exclude` (`*`, `!*.*`, `!*/` re-includes every name with a dot). A restricted session stages with it in place of
  raw `git add` (below); `session.md`'s fix step names it.
- `issue.py`'s `ask`, `result`, `escalate`, `commit`, `pr`, `review` and `check-text`, and `lessons.py add`, take the
  file their text is in as their last argument (`issue.py result <owner/repo> <n> result.issue-it.tmp`, `issue.py review
  <owner/repo> <n> pass review.issue-it.tmp`), and take no flags: a name starting with `-` is a file name. In a session
  that is the only way (below). In your own shell the file is any path, or leave it out and give the text on stdin as
  before. A restricted session's allow list takes words after `commit <repo>`, `check-text` and `lessons.py add` for it,
  and nothing else widens. `session.md`'s and `review.md`'s steps give these forms.
- A review session may write one file, `review.issue-it.tmp`, its verdict's reason: Write joins its tools, its allow
  list holds `Edit(/review.issue-it.tmp)` and no bare Edit or Write, and its deny list gains the restricted session's
  `.git` rules and `Edit(/review.issue-it.tmp/**)`, since Claude Code's docs say a rule that matches a folder covers
  the files under it (the file itself stays allowed). `review.md`'s step says to write the reason there and name it.
- `issue.py test` counts the copy as committed with `*.issue-it.tmp` files in it, in any letter case and folder, before
  the run and after it, even where the repo's own `.gitignore` re-includes them: a session's text files are never
  committed. Before, there, the run after the test-only commit was refused "commit first" (the message file looked
  uncommitted).
- git 2.28 or newer is needed to publish: the push checks use an option older git does not know, so with an older
  git `push` prints FAILED and publishes nothing. git 2.38 or newer is needed for the bare-repo refusal below: older
  git ignores that setting, and the rule that `issue.py`'s `commit`, `test`, `push` and `pr` run only from the
  copy's top folder still holds. The README says so under "Install".

Now refused. Each is new in this version, and each is an exception to the rule that a new behaviour's default keeps
today's behaviour:

- A second question from one session on a member's issue (one `members.json` records), asked through `ask` or
  through `status <owner/repo> <n> needs-answer` with the question as its note. A question on the pull request this
  skill opened for that issue counts as one on the issue, in either order. Either also refuses, in one line, when it
  can't read what it counts with: this Mac's record of the pull requests (`prs.json`) in a repo with a member's
  issue, or the session's own question record. The owner's own shell has no such limit.
- `push` of a range that touches a file named `CODEOWNERS`, anywhere, in any case, renaming one away included: the
  owner makes that change by hand.
- `push` of a range with a binary file in any of its commits (before, only the range's net change was read), a
  text file that the copy's or the owner's attributes mark `-diff` or `binary` included.
- `push` of a range with a file name that looks like a secret. The refusal does not print the name.
- `push` of an added line holding a NUL byte. UTF-16 text has one between its letters, so the secret check can't
  read it: an edit to a UTF-16 file is the owner's to make by hand.
- `push` of a range whose secret, binary file, CI file or `CODEOWNERS` the owner's git display settings or the
  copy's attributes used to hide from the checks. The checks now read the names and lines git stores, whatever
  `diff.relative`, `log.showSignature`, a textconv or external diff, colour, diff prefixes, `log.showRoot`,
  `i18n.logOutputEncoding`, `diff.submodule`, `diff.ignoreSubmodules` or `core.quotePath` say. A line that is not
  UTF-8 is also read as Latin-1, as an editor shows it.
- `push` of a range in which any commit adds or changes a file whose name ends in `.issue-it.tmp`, in any letter case
  and folder (`x/LESSON.ISSUE-IT.TMP` too); the refusal names it. A session's text files (a question, a commit message,
  a lesson) never reach GitHub. Before, in a repo whose own `.gitignore` re-includes every name with a dot (`*`, `!*.*`,
  `!*/`), which outranks the copy's `info/exclude`, raw `git add -A` or `issue.py add -A` staged them and `push`
  published a lesson.
- A restricted session's file tools (Edit and Write) writing inside `.git`, in any letter case, the copy's own or
  one in any folder below it. A command the session may run, a test command for example, can still write there.
- A bare repo git finds by looking around. Restricted and review sessions run git with
  `safe.bareRepository=explicit`, and so does every git command `issue.py` runs itself, except the one that reads
  your checkout's remote URL: git then works only with a bare repo named by `--git-dir` or `GIT_DIR`, so a folder
  made to look like one can't start a command (git still opens one inside a `.git` folder, where a restricted
  session's file tools can't write). The side effect: a test command that runs git inside a bare repo without
  naming it fails in a restricted session.
- `issue.py commit`, `test`, `push` and `pr` from a folder below the copy's top folder (the refusal names the folder
  to `cd` to), from a top folder with no real `.git` folder (a `.git` file or a link), and from the repo's own
  folder in the work folder (`<work folder>/<owner>__<repo>`) itself.
- Raw `git diff` in a restricted or review session, a member's included: use `issue.py diff`. Through
  `git diff --no-index /dev/null <file>`, or `git diff /dev/null <file>` with no flag at all (git turns to that by
  itself when one of exactly two paths is outside the copy), such a session could print any file you can read: your
  SSH keys, `gh`'s sign-in, `~/.claude/issue-it/config.json`.
- git's `--no-index`, `--pathspec-from-file` in any spelling (every option starting `--pathspec`, so git's own
  abbreviations such as `--pathspec-from=` and `--pathspec-fr=` too), `--parseopt` and `--stdin` in a restricted or
  review session, on any git command: `git add --pathspec-from-file=<file>` printed the file's lines in its errors,
  `git rev-parse --parseopt -- -h` fed by a redirect printed its lines up to one that is exactly `--`, and
  `git log --stdin` fed by a redirect printed its first line.
- `issue.py diff` with any option off its list. It takes only `--cached`, `--staged`, `--stat`, `--numstat`,
  `--shortstat`, `--name-only`, `--name-status`, `--summary`, `-p`, `--patch`, `-u`, `-U<digits>`, `--unified=<digits>`,
  `-w`, `--ignore-all-space`, `-b`, `--ignore-space-change`, `--ignore-blank-lines`, `--word-diff` (alone, or `=plain`,
  `=color`, `=porcelain` or `=none`), `--color=never`, `=always` or `=auto`, `--no-color`, `-R`, `-a`, `--text`,
  `--check`, `-M`, `--find-renames`, `--diff-filter=<letters>`, `--merge-base`, `--minimal`, `--patience`,
  `--histogram`, `-W`, `--function-context`, `--exit-code` and `--`, each written exactly so. Anything else that starts
  with `-` is refused: `--no-index`, an option that reads or writes a file (`--output`, `-O`, `--orderfile`) or starts a
  program (`--ext-diff`, `--textconv`), git's abbreviation of a long option (`--no-ind`), a bundle of short options
  (`-Rw`), and `--end-of-options` (a path inside the copy that starts with `-` is written `./<path>`, as the refusal
  says). Also refused: any other argument, before or after `--`, that is absolute, starts with `~`, has a `..` part
  (`src/../x`; `main...HEAD` has none), or leads outside the copy, links followed. The side effect: a session can no
  longer diff against `/dev/null` or a file outside its copy, nor use an option off the list (`--relative`, `-S`,
  `--color-words`, `--stat=<width>`).
- Raw `git add` in a restricted session, a member's included: use `issue.py add`. Fed by a redirect, `git add -p`
  printed each line of a file outside the copy longer than one character, as answers it did not understand (given
  one unsaved edit in the copy), and `git add -i` the first word of each line (no edit needed), in every spelling:
  `--patch`, `--patc`, `--intera`, and bundles such as `-Ap`, `-vp` and `-fp`. A review session never had `git add`.
- `issue.py add` with any option but `-A`, `--all`, `-u`, `--update` and `--`, each written exactly so: interactive
  (`-p`, `-i`), editing (`-e`) and forcing (`-f`) options, `-N`, `--chmod=...`, `--pathspec-from-file`, a bundle
  (`-Au`), git's abbreviation of a long option (`--al`) and `--end-of-options` are refused, before git starts. So is any
  path that is absolute, starts with `~`, has a `..` part or leads outside the copy, links followed (the same check as
  `issue.py diff`), and any `*.issue-it.tmp` file named, in any letter case and folder: a scratch file, never staged.
  The side effect: a restricted session can no longer stage part of a file, add a file git ignores, mark a file as
  intended to be added, or change a file's mode.
- In a session (`ISSUE_IT_SESSION` set), text from anything but a file named last on the line, for `issue.py`'s `ask`,
  `result`, `escalate`, `commit`, `pr`, `review` and `check-text` and for `lessons.py add`. The file must be a plain
  file inside the session's copy (a copy of the session's own repo), named by a relative path with no `..` part (not
  starting with `~` or `-`); the script opens it itself, the file and each folder on the way without following a link. A
  file outside the copy, a link (even to a file inside), a file with a second name (a hard link: its other name may be
  outside the copy), a folder, a fifo and a missing file are refused in one line, before anything is posted or written.
  stdin is never read there: `issue.py result <owner/repo> <n> < ~/.claude/issue-it/config.json` would have posted that
  file, and no check of stdin holds it. Under zsh, the session's shell, `< README.md < <file>` and `printf '' | ... <
  <file>` hand the command one pipe that zsh fills from every source, and `printf ... | lessons.py add | issue.py result
  ... < lessons.jsonl` posted every repo's lessons (the file `add` replaced passed as a here-document). `review` too: a
  review session writes its reason to `review.issue-it.tmp` and names it, since a reason given as words (`issue.py
  review <owner/repo> <n> fail "$(< <file>)"`) let the shell fill in a file from outside the copy before `issue.py` ran.
  Your own shell keeps stdin. The side effect: in a session, pipes, here-documents and redirects into these commands no
  longer work; the text goes in a `<name>.issue-it.tmp` file the session writes in its copy (`issue.py add` never stages
  one, and `push` refuses one), named last.
- A change to `support/references/review.md`, the review session's instructions, in any folder, merging as low-risk:
  the low-risk check now always stops for a person there, as it does for `support/references/session.md` and for
  `commands/issue-it.md`, which held both pages' rules before. Without that it counted as a plain document.

## 0.16.0 -- 2026-12-16

A stage now says what is true, a code fix merges only with a recorded test run that failed before the fix and
passes with it, the model sessions use can be pinned, a rehearsal shows what a check would do, and a work folder
inside `~/.claude` is refused.

- New `issue.py poll --rehearse` wakes real sessions, tells each one it is rehearsing, and gives it
  `ISSUE_IT_REHEARSE=1` (any `issue.py` command run with that set rehearses too). Nothing `issue.py` does then
  reaches GitHub, a git remote or Teams: every comment, label, assignment, push, pull request, rebase, merge,
  revert, Teams message and subscribe prints a line starting `REHEARSAL:` instead. A commit is still a real local
  commit, and `issue.py test` runs the tests but records nothing. `lessons.py` saves no lesson either: with
  `ISSUE_IT_REHEARSE=1`, `add`, `confirm`, `ignore` and `undo` still refuse what they refuse, then print one line
  starting `REHEARSAL:` that says what they would save, and save nothing.
- A rehearsal handles nothing. It saves no change to what the check has handled, to the members record, to a
  repo's place in line for a free session, to anything recorded about GitHub's side (stages, pull requests,
  test runs, review verdicts, merges, the Teams queue), or to the lessons, so the next real check works the same
  events for real. It still writes the session's own record and output, and its sessions count toward
  `wakes_per_hour`. A repo whose last real session's record is still there is not touched at all: the rehearsal
  prints `REHEARSAL: <owner>/<repo>: a real session's record is left for the real check` for it. `--rehearse` goes
  only with `poll`, not with `--dry-run`, and is refused inside a session, like `poll`. The steps are in the
  README, "Rehearse before you turn something on".
- A rehearsal's limits. It holds only for `issue.py` and `lessons.py`: in full permission a session could still
  call `gh` or `git push` itself, and its prompt tells it not to. A rehearsal session can't take a new fix past
  `ready`, because `push` and `pr` record nothing, so only pull requests already open get a merge rehearsed. A
  session woken for a member's issue that no real poll has recorded yet is told its text is hidden. With two ready
  low-risk pull requests in one repo, a rehearsal says both would merge, while the real check merges one and the
  other waits for a later check, because the default branch moved.
- New `issue.py model <id>|none` pins the model every woken session is started with, a review session too
  (`settings.model`, passed to Claude Code as `--model`), or removes the pin. Nothing is pinned unless you set it,
  as before. An id is 1-100 letters, digits and `. _ - : [ ]`, starting with a letter or digit. `watch` (on the
  line after its `watching ...` line) and `repos` (a new `model` key) say which model sessions use, or warn: "No
  model is set: sessions use Claude Code's default model, which can change without notice. To pin one: issue.py
  model <model id>".
- A stage now ends from GitHub's own facts, at each visit. An issue at an open stage whose recorded pull request
  was merged after the stage was set ends `done`. One that was closed on GitHub, with no recorded pull request
  merged and none this skill opened for it still open, ends at the new closed stage `closed-by-person` (label
  `issue-it:closed-by-person`). A closed issue whose pull request from this skill is still open is being worked
  again: it keeps its stage, and once that pull request merges it ends `done`; if that pull request is closed
  without being merged instead, the issue ends `closed-by-person` once a check reads it still closed. A stage set
  at or after the merge, and an issue whose merged fix the check reverted or tried to revert, are left as they are.
  This adds at most one GitHub read per such pull request, and none for one the visit already lists as open; when
  that read says it is closed and not merged and the visit's list of issues does not hold the issue, one read of
  the issue too. A failure in this step never stops a visit; `docs/DESIGN.md` ("Stages") says what such a failure
  skips.
- New `issue.py test <owner/repo> <n>`, on a restricted session's allow list: it runs the repo's set test
  commands, exactly, in the session's copy, and records for that issue whether they passed at the commit it ran
  on (the newest 20 runs are kept). Each command may run 30 minutes; past that it is stopped and counts as
  failed. When a command ends, whatever it left running in its process group is stopped too.
- The proof rule. `ready` for a change with any file that is not a document (`.md`, `.markdown`, `.rst`) needs a
  recorded failing run at an earlier commit, and a passing run that names it at the head the session pushed (or
  GitHub's rebase of that head). The background check merges no code fix without the same proof, and wakes no
  review session for one that lacks it. A later failing run at that head withdraws an earlier pass; a later
  passing run there does not. A pass at an older head of the line does not count once a run has failed at a newer
  one.
- On a restricted repo with no test command, `watch`, `set <owner/repo> permission restricted` and
  `set <owner/repo> test_commands` with no commands now say so, name what they find in your checkout
  (`python3 -m pytest`, `npm test` or `make test`), and print the `set` line that would allow one. Nothing is set
  for you.
- Before it makes a copy, the poll checks the work folder (where each wake makes its copy; `ISSUE_IT_WORK` sets
  it) and the repo's folder in it. When either is `~/.claude` or inside it, however the path is written (a link,
  another letter case or Unicode form, macOS's `/System/Volumes/Data` path, a `~/.claude` not made yet), it wakes
  nothing, prints one FAILED line, and the events wait for the next check; `poll --dry-run` prints the same line.
  A check that can't tell counts as inside. Claude Code refuses a session's edits inside `~/.claude` when nobody
  can approve, so a session there could change nothing. The default work folder, `~/.local/share/issue-it/work`,
  is outside it.

Now refused (each is new in this version):

- `issue.py model` inside a session, like `set`.
- `status <owner/repo> <n> done` or `nothing-wrong` while the pull request this skill opened for the issue is
  still open, or when GitHub can't say whether it is: leave it at `fix-ready`.
- `status <owner/repo> <n> closed-by-person`, from anyone: only the check sets it.
- `issue.py test` when no test command is set, for a member's issue (also when the members record can't be
  read), and while the copy has a change not committed (a new file git does not ignore counts).
- A test run during which the copy changed, even by a change put back before it ended, or its HEAD moved: it
  records nothing, and exits 1. Files git ignores, and files inside a submodule, are not watched.
- `ready` without the recorded runs, for a change with any file that is not a document, or when it can't read
  the change in the copy (that counts as code); and `ready` when the branch moved while it ran.
- The merge of a code fix without the recorded runs: it waits for a person.
- A wake whose work folder is inside `~/.claude`.

## 0.15.0 -- 2026-12-13

The background check stays inside GitHub's hourly limit with thousands of repos.

- Each check reads GitHub's notifications feed once and keeps only the names of watched repos. Only a
  notification's repo name is read: never its title, and nothing is marked read.
- It then reads every repo with work in flight, every repo the feed named, and the rest in turn, least recently
  read first, until `reads_per_poll` repos have been read (default 40, a whole number in `settings` in
  `config.json`; anything else is ignored, with one line at each check). With 40 or fewer repos every repo is
  read at every check, as before.
- The turn always gets at least 5 quiet repos a check. An issue still open on this Mac, or a merged fix still
  watched, counts as work in flight for 14 days, so one finished by hand stops holding a place. When the repos
  with news or work in flight alone pass `reads_per_poll`, the check says so in one line: quiet repos are then
  read more slowly, at worst about every 33 hours at 2,000 repos.
- Below 500 GitHub calls left this hour, a check reads nothing on that host and says so in one line; it still
  stops a session that has run past its time, which needs no GitHub call. A failed
  read of the feed is one FAILED line; that check reads work in flight and the round, and the next read covers
  what was missed.
- `watch` now makes your sign-in watch the repo on GitHub, so the feed names it; a repo watched before this version
  is subscribed once, at its next check; a failed subscribe is tried again a day later. So the first checks after
  updating subscribe the sign-in to every repo already watched, which replaces an "Ignore" or custom watch setting
  on those repos. Watching a repo subscribes your GitHub account to it, so GitHub emails that account for every
  issue, comment and pull request there unless email is turned off in its notification settings (on GitHub:
  Settings, Notifications, Watching). `unwatch` does not unsubscribe the account on GitHub: to stop the emails for
  that repo, unwatch it on GitHub too.
- `issue.py repos` shows `checks`: the setting, how many repos are watched, how many the last check read, and
  when the feed was last read.

## 0.14.0 -- 2026-12-13

A limit on sessions running at once across all repos.

- New setting `max_sessions`: the most sessions running at once across every watched repo. Its default is worked
  out: the larger of 4 and half this Mac's processor cores. A whole number of 1 or more in `settings` in
  `config.json` wins; anything else is ignored, with one line at each check saying so. There is no command for
  it, as there is none for `wakes_per_hour`.
- It only delays. At the limit a repo's new events wait, unhandled, for a free session: nothing is labelled,
  dropped or handed to a person, and the check prints a line ending "wait for a free one".
- Repos that wait go first at the next check: those holding a trusted person's event, oldest wait first, then
  those holding only members' events, then the rest in alphabetical order.
- A review session counts, and so do sessions woken earlier in the same check. A session that has ended does
  not.
- `wakes_per_hour` stays as it was: it keeps one repo from starting session after session, while `max_sessions`
  keeps one Mac from running too many at once.
- `issue.py repos` shows the limit in force, how many sessions are running, and which repos wait and since when.

## 0.13.0 -- 2026-12-13

A newly watched repo starts in full permission.

- This changes the default for new watches only. Full means a session there has no walls: every trusted person,
  and anyone whose words they paste, can run anything on this computer with your GitHub sign-in.
- Setting the permission either way is one command with no extra step: `issue.py set <owner/repo> permission
  restricted`, or `full`. Each prints one plain line, and `watch` prints what it always did (its last line names
  the permission).
- With the default `merge_low_risk`, a document change someone asked for can merge with no person reading it,
  from the first issue.
- Repos you already watch are untouched, and watching one again keeps the permission it has. Upgrading changes
  no repo's permission. Unwatching forgets a repo's settings: watching it again is a new watch and starts in full. A repo with no permission recorded is still read as restricted.
- A member's session and a review session still always run restricted.

## 0.12.0 -- 2026-12-12

Members of a repo's organisation, and collaborators on the repo, can open a request, where the owner turns it on.

- New: `issue.py set <owner/repo> members on --i-understand`. Off for every repo until you run it. Without the flag
  it prints its warning and changes nothing. A session can't change it. `repos` shows it, as `false` for a repo
  watched before this version.
- With it on, an issue opened by anyone GitHub lists as a member of the repo's organisation, or as a collaborator
  on the repo, wakes a session. So does each of their own later comments on that issue, at any stage: a
  follow-up such as "still broken" reaches the session, not the owners. Nothing else of theirs does: a comment on
  someone else's issue, a pull request or a review comment gets `issue-it:needs-owner` as before.
- Membership is asked on GitHub at every poll for the event that would wake a session, and again whenever a
  session reads the thread, and never remembered. When GitHub's answer is neither a clear yes nor a clear no, the
  event waits for the next poll and the poll says FAILED, and `thread` hides the member's words for now. `thread`
  shows a member's words only inside the restricted session started for it.
- A trusted person's plain comment on a member's issue wakes its session, as it does on a trusted person's issue,
  not only a steer line.
- Their session runs restricted with no test command, whatever the repo's permission and test commands. It runs
  alone: other events in the same poll go first. Their text is a report; a line of theirs that starts `issue-it:`
  is not a steer. `ready` is refused for their issue and the poll never merges its pull request on a session's
  word: a trusted person merges it.
- The issue is recorded on this Mac by its author's id when it first wakes a session. If the author's id later
  differs, it is treated as a stranger's. If GitHub says no, for their later comment or when a session reads the
  thread, the record is marked `left` and `thread` hides their words for good; the record stays, so a trusted
  person still merges it.
- There is no separate limit for members. They share the repo's `wakes_per_hour`, and a busy hour only delays
  their issues: nothing is labelled for volume. To stop them: `issue.py set <owner/repo> members off`.
- With it off, nothing changes: a member is a stranger, as before.
- A session with several issues finds their causes side by side and changes files one issue at a time, using
  `/dispatch-it` and `/subagent-it` in full permission where they are installed. No new command, setting or
  permission.

## 0.11.0 -- 2026-12-12

A change request now merges under the rules a bug fix has. This reverses the 0.10.0 rule that a person always
merges one.

- In full permission, a session marks a change request ready (`issue.py ready`) after its review passes, as it
  does a bug fix. The background check then merges it with no person reading it when the same rules hold.
- What can now merge with no person reading it: a document change someone asked for, where low-risk merges are
  on (`merge_low_risk`, on for a newly watched repo), checked only by the session's own reviewer, with no
  separate review session; and a small, tested code change someone asked for, where
  code merges are on (`merge_code_fixes`), its named test checks are green and a separate review session passes
  it.
- A repo that already had `merge_code_fixes` on now merges those changes too. No new question is asked. The
  warning `set <repo> merge_code_fixes on` prints now names them.
- Still always waits for a person: anything larger, anything touching a guarded path, everything in restricted
  permission, and any pull request on a stuck issue (one with a part left for a person to decide included).
  Still never: an admin change, or a guard taken out or weakened.
- The review session now has a rule for each kind: a bug fix fixes the cause and nothing else; a change request
  does what a trusted person asked for in the thread, as the smallest change, and nothing else. It fails one when
  it can't find the request.
- To keep every merge for yourself: `issue.py set <owner/repo> merge_low_risk off` and
  `issue.py set <owner/repo> merge_code_fixes off`.
- No new command, setting or permission.

## 0.10.0 -- 2026-12-12

A session now looks into more than bugs.

- A question, or a request for plain information, gets a short answer from what the repo's copy holds, saying
  where it comes from. If the copy doesn't hold it, the answer says so and who would know. It never guesses, and
  never gives a secret, a token, a password, an internal address or log contents. No code change; the issue ends
  at `done`.
- A change request (something new, a change in how something behaves, a change to a document) is built
  test-first up to a pull request. No steer line is needed and there is no size limit. An unclear request gets one
  question. What can't be built (a guard taken out, a CI, hook or settings file, an admin change) is left out and
  named; taking out a guard is the owner's call and goes to a person. If none of it can be built, the session
  answers saying why not.
- A change request always waits for a person to merge it, whatever the permission and however small, a
  document-only change included: a session never runs `ready` for one. In restricted permission `ready` is refused
  anyway; in full permission this is a rule the session keeps.
- An admin request (who has access, a role or a permission, a repo, a secret or a variable, a branch rule, a
  webhook, an app, a repo setting, or this skill's own settings) changes nothing, and nothing is prepared as a file
  or a pull request. The session checks what it can, read-only, and escalates with a brief: who asks and exactly
  what would change, the reason, what it checked, anything unusual, and the choices. It repeats no secret and
  promises nothing. A new never-rule says the same.
- Not sure which kind an issue is: the session treats it as the kind that lets it do less.
- Reworded: a pull request waiting for review now says "A change is ready and waiting for review." (it said "A fix
  is ready", which a change request is not), and a stuck issue's status starts "This needs a person." instead of
  "Stuck.".
- No new command and nothing new on a session's allow list.

## 0.9.0 -- 2026-12-12

A stuck issue now reaches a person, on GitHub and in Teams.

- New: `issue.py escalate <owner/repo> <n>`, with a short brief on stdin (what was found, what it would do, why it
  stopped, the choices). It posts the brief as its own comment, labels the issue `needs-human`, assigns the
  people you name, sets the stage to `stuck`, and queues a Teams message when the repo has a Teams address.
  `status ... stuck` does the same with no extra comment: its note goes in the status comment. The background
  check's own stuck path, after it reverts a code fix, does the same and posts its note about the revert as that
  comment.
- One Teams message each time an issue gets stuck: marking it stuck again once its message was sent, or while
  it still waits, queues nothing new. A stuck issue whose message never went (it was stuck before an address
  was set, or its 12 tries ran out) gets one when it is marked stuck again. The message is queued only once
  the stage is recorded as stuck, and when the issue leaves stuck its message leaves the queue with it, so the
  next time it is stuck it gets a new one.
- Only the people GitHub really assigned are named; a login it could not assign is named as such, and if
  assigning fails the issue is still marked stuck and the message still queued.
- New settings, yours only: `issue.py set <owner/repo> escalate_to <login> ...` (no logins: nobody) and
  `issue.py set <owner/repo> teams_webhook <address>|none`. The address must be `https://` (`http://` only for
  `127.0.0.1` or `localhost`). A woken session can't change either.
- Fixed: the status of a stuck issue said "Stuck. The owner has been told.", which was untrue: nothing told
  anyone. It now names who was assigned, says when a Teams message is on its way, or says it waits for you.
- `needs-human` comes off when the issue moves to any other stage. Assignees are left as they are.
- The background check sends the Teams message, never the session, up to one check interval later and not while
  the background check is off. It holds the repo, the issue's title and its link, nothing from the issue's text,
  the brief or any log. The title loses `[ ] ( ) < >`, so it can't carry a markdown link. An address ending
  `webhook.office.com` gets the older MessageCard; any other gets the Workflows card. A failed send stays queued
  and says FAILED with the HTTP status or the kind of error only; it is given up after 12 tries. A redirect is a
  failed send, and so is an older-format reply other than `1`. A GitHub failure while reading the title uses up no
  try, and a damaged queue file fails only the sending, not the rest of the check or the handover on GitHub; the line
  names the file to delete. An issue that is gone uses up a try, so its message is given up in the end. `--dry-run` sends nothing. A
  message for an issue no longer stuck, or with the address cleared, is dropped.
- The Teams address never leaves this Mac: `issue.py repos` shows it as `"set"`, no command prints it, and it is
  never logged. The secret check refuses a comment, pull request, commit or published line that holds the address
  as written, or its path and query alone when 20 characters or longer. That is a net, not a wall: an address
  split, encoded or retyped gets through.
- A session's allow list gains `escalate <repo> ...`, and nothing else. An escalation brief counts toward the 12
  questions and results a session may post.

## 0.8.0 -- 2026-12-12

Every session now follows the full fix method, not a short version of it.

- The playbook's working steps carry the method of `/resolve-it` and `/debug-it`: the outcome in one sentence,
  evidence gathered read-only, a cause proven before any change (both kinds: something missing, something doing
  too much), a walk forward to the outcome for causes hiding behind the first, the variations of the problem, one
  failing test for each, and up to three review rounds by a separate reviewer.
- A stop rule: after 2 failed attempts the session changes its angle; after 3 it stops and reports `stuck`.
- "Nothing failed" is a real answer: when the evidence shows it works, it says what it checked.
- In full permission with `/resolve-it` installed, the whole `/resolve-it` runs (it was `--propose` only). It
  works inside the playbook, which wins wherever the two differ: it ends at the open pull request, sends none of
  its drafts, asks nobody who isn't there, writes none of its records to GitHub, does not wait for the merge, and
  never deploys, releases or merges. A restricted session loads no skills, so it follows the steps itself.
- A session no longer files a card on a board kept inside the watched repo: the board's script stages the card,
  which then went into the fix's pull request. A board set by hand in `$BACKLOG_DIR` outside the copy is still used.
- Where a skill would stop to ask, the session takes the option the skill recommends, if the playbook allows it,
  and says so in the pull request.
- No new command and no new permission for any session.

## 0.7.0 -- 2026-12-12

The merge settings do what the text says, and both have a command.

- `issue.py set <owner/repo> merge_code_fixes on` now changes nothing by itself: it prints what that allows and
  the command to accept it, `... merge_code_fixes on --i-understand`, as `permission full` does. With the flag it
  works as before, ending a pause and letting a stalled fix go, and says which case the repo is in: merges from
  the next check in full permission, does nothing until the repo has it otherwise. `off` needs no flag.
- The code-merge warning now reads true before and after: "With this on, a small, tested code fix can reach the
  default branch with no person reading it." It said "can now reach", even when nothing had changed.
- New: `issue.py set <owner/repo> merge_low_risk on|off`, with one line saying what it means for that repo: `on`
  merges from the next check in full permission, and does nothing until the repo has it otherwise. Before, the
  only way was to edit the config by hand. No flag for `on`: it merges only in full permission, whose own
  warning already says so, and it is on for every newly watched repo.
- `--i-understand` is refused where it means nothing, with one line saying why: it goes only with
  `set ... permission full` and `set ... merge_code_fixes on`.
- The revert pull request and the FAILED line about a fix with no result now say to run `merge_code_fixes on`
  and accept its warning.
- A woken session can't change either setting, as with every other one.
- Fixed: `lessons.py` looked for session copies in the old folder, from before 0.2.0. Run from inside a copy,
  it now refuses `confirm`, `ignore` and `undo` and stores the copy's repo with `add`, as `issue.py` always has.
  A woken session was already caught by `ISSUE_IT_SESSION`; this is the second check, for a copy without it.
- `permissions.md` quotes the whole warning `set ... permission full` prints, the low-risk merge sentence
  included, and names the revert branch `issue-it/<n>-revert-<pr>`, as the script makes it. A test now fails when
  the quoted warning and the script's differ.
- `/issue-it watch` now names the main things that wake a session, a trusted comment on an older issue and a
  failed scheduled run included, and points to the full list in `docs/DESIGN.md`. It said only issues opened from
  now on.
- Fixed: watching a repo again after `unwatch` replayed everything since its last check before the unwatch. It
  now starts from the new watch. Watching a repo that is still watched keeps its place, as before.
- Fixed: `lessons.py` printed a traceback when run from a folder that had been deleted. Like `issue.py`, it now
  treats that as a session and refuses.

## 0.6.0 -- 2026-12-12

Watch a repo through any remote of your checkout, on github.com or a GitHub Enterprise host.

- `issue.py watch <owner/repo> [path] --remote <name>` reads that remote instead of `origin`. For a checkout whose
  `origin` is a mirror you keep yourself: nothing syncs or changes `origin`. Watching again keeps the remote;
  `--remote origin` goes back. An unknown remote, or one that names another repo, is refused and changes nothing.
- The remote's host is pinned at watch. Every wake checks the remote's URL against that repo on that host and fails
  closed if it changed, as it always has for `origin`.
- A GitHub Enterprise host: every `gh` call for that repo goes to it (`--hostname`), the session's own calls
  included (`GH_HOST`); repos on github.com call `gh` exactly as before, and one repo's host never carries into
  the next. Who you are is read per host. Sign `gh` in to the host first.
- A repo is never moved to another host, even after `unwatch`: people are trusted by their id, a login on one host
  may be someone else on another, and what it remembers belongs to the old host. `watch` refuses, changes nothing,
  and names the state to remove by hand to start over.
- At watch, no call goes to a host other than github.com unless the remote's URL names the repo there and `gh` is
  signed in to it (`gh auth status`, asked with every token variable removed): a mirror on another forge gets no call and
  no token. A `GH_HOST` set in your shell no longer redirects a github.com repo. A session refuses every command once its
  repo is watched on another host than the one it was started for.
- Fixed: the URL check accepted a lookalike letter (`gıthub.com`, a dotless i) as `github.com`.
- Repos watched before keep working unchanged: no remote or host stored means `origin` on github.com.
- `issue.py problem list` now says "Nothing is being worked right now." when there is nothing to show, instead
  of printing nothing.

## 0.5.0 -- 2026-12-12

Small, tested code fixes can merge without you, on a repo where you turn that on. Off by default.

- `issue.py set <owner/repo> merge_code_fixes on|off`. Off for every repo, new watches included. `issue.py set`
  refuses it inside a session; a full-permission session could still edit the config file, so in full
  permission it is a rule, not a wall (see `permissions.md`). Make your test checks required in branch
  protection for a wall.
- `lowrisk` answers `code-fix` for a change in `.py`, `.js`, `.mjs`, `.cjs`, `.ts`, `.tsx`, `.jsx` or `.go` that
  changes existing source only (5 files, 100 lines at most), adds or changes a test file, known by its name
  (300 lines at most), removes none, and has no added line that starts a process, runs text as code, reaches the
  network, deserializes, calls native code or deletes files. A change with only tests, a shell script, Ruby, or
  a diff GitHub cut short stops.
- New denials, for documents and code alike: payments (`payment`, `billing`, `checkout`, `invoice`, `stripe`,
  `paypal`), `admin`, `middleware`, `sandbox`, `sql`, and dependency manifests (`package.json`,
  `requirements*.txt`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Gemfile`, `pom.xml`, `build.gradle` and others).
- A code fix merges only when the repo has test commands and names its test checks (`issue.py set <owner/repo>
  test_checks "<check>" ...`), each of those succeeded on the exact head (skipped doesn't count, and no other
  check stands in), and one code fix at a time.
- Before merging one, the poll wakes a separate review session: restricted and read-only whatever the repo's
  permission. It records `issue.py review <repo> <n> pass|fail` for the head it was given and posts why on the
  pull request. A push or a fixing wake clears it and a later round asks again; GitHub's rebase carries it over.
  A review session that ends without a verdict leaves the pull request for you.
- After a code fix merges, the poll watches its commit on the default branch (your test checks must run on
  pushes there). If a named test check fails there, it reverts it with git alone, opens the revert and merges it
  once green, reopens the issue, marks it stuck and pauses code merges until you run `merge_code_fixes on` again.
  Nothing else merges while the revert is pending, and a failed run on that commit wakes no session. No result
  for 6 hours is reported at every poll.
- A woken session's pull request for a code fix says how its test failed first and then passed.

## 0.4.0 -- 2026-12-12

Pull requests it opened no longer wait on you for the routine parts: they stay current, and low-risk ones merge.

- At each poll, when the default branch has moved past one of its open pull requests, GitHub rebases that pull
  request. Only a branch still at the commit this skill pushed: one anyone else pushed to is left alone.
- When GitHub reports a conflict, a session wakes to redo the fix on the new default branch. That redo is the one
  time `push` may replace a branch, with a lease on the commit it recorded.
- A woken session now gets its pull request's commit in its copy, so a follow-up (a review comment, a failed
  check) builds on it and `push` moves the branch forward. Before, a follow-up push from a fresh copy was refused.
- The poll merges, not a session. In full permission a session runs `issue.py ready` once its independent review
  passed; the poll squash-merges when the pull request is low-risk, ready, current, against the default branch,
  green (at least one check, every workflow run finished) and `clean` on GitHub (every branch protection rule
  met), and no unread event names it. Then it deletes the branch and marks the issue done. Publishing new commits,
  or waking a session for the issue, clears `ready`.
- Low-risk is narrower: `.txt` no longer counts (`requirements.txt` and `CMakeLists.txt` are not documents), and
  `GEMINI.md`, `CONVENTIONS.md`, `copilot-instructions.md`, `.windsurf/` and `.clinerules/` count as agent
  instructions.
- `merge_low_risk` is on for a newly watched repo. Repos already watched keep their setting.
- A pull request opened before this version has no recorded commit, so it is neither kept current nor merged by
  the poll, and a follow-up on it still can't publish. Rebase and merge those by hand.

## 0.3.0 -- 2026-12-12

What /issue-it writes now records the version that wrote it, so whoever reads it can tell which rules it was held to.

- Every comment it posts on an issue (status, question, result) and every pull request it opens ends with a small
  `Written by /issue-it 0.3.0` line, just above the hidden marker. `issue.py` adds it, from the installed `VERSION`;
  when that cannot be read, or is not a version number, the line says `version unknown`, never a guess.
- The hidden marker is unchanged, so comments posted by earlier versions are still recognised as its own.
- A status comment edited in place shows the version that last edited it.
- Commit messages and lessons are not stamped: commits belong to a pull request that carries the line, and lessons
  never leave your computer.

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
