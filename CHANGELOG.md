# Changelog

## 0.16.0 -- 2026-12-13

Pull requests nobody is working on on this Mac are picked up and worked, on repos where you turn it on.

- `issue.py set <owner/repo> pulls on` (off by default, and for a new watch; `off` turns it back off). With it
  off, nothing changes. Turning it on says, in one sentence, that you trust everyone who can push to the repo (the
  README, "Pull requests it did not open").
- Every restricted session, issue sessions too, has a wider net against reading a file outside its copy with git:
  `--no-index`, an absolute, parent, home or shell-built path, a tab, an option's file (`=/`, `=~`, `=..`) and
  redirects are denied. A net, not a wall: a form nobody thought of may still get past it.
- With it on, the background check also tends open pull requests it did not open: into the default branch, from a
  branch in the repo itself, opened by you, a trusted person or a bot. Never a fork's, a stranger's (labelled as
  before), a draft, or one whose branch is the default, protected or `issue-it/`. A bot's that changes the agent's
  own instruction files (`CLAUDE.md`, `.claude/` and the like) is neither worked nor merged: it goes to the owner. At
  most 10 are tended at a check, least recently tended first.
- One being worked on this Mac is left alone: a worktree in your local checkout has its branch checked out with
  uncommitted changes, commits not sent, or a commit from the last 4 hours. Your checkout is only read. A missing
  or unreadable checkout counts as "can't tell" and is left alone too.
- A failed or timed-out check, a conflict, a person's new words, or a review that did not pass wakes a session on
  the pull request's own branch. It sends commits on top with the new `issue.py push-pr` (never forced, refused if anyone
  else pushed meanwhile, and refused for what `push` refuses) and posts one comment with `issue.py pr-note`.
  Woken for failed checks, it reads why with the new `issue.py check-log`: the last 150 lines of up to 3 failed
  GitHub Actions jobs on the commit it started from, cleaned, at most 6 times a session. A person's pull request
  gets a session like an issue session on the repo (its permission and test commands), with every failed check
  named. A bot's runs restricted with no test command, is named only the checks you listed, gets its logs in plain
  ASCII framed as a report, and never merges here.
- One only behind is brought up to date by GitHub, with a merge commit. One current and green merges only by the
  rules for this skill's own, in full permission; once a session has sent a commit to its branch, a document
  change too needs a review session's pass for its latest commit. People's words on it (read whole, whenever
  written) wake its session first; then an objection holds the merge only when it is serious (it would open the
  app to attack or remove a protection, or putting it right afterwards would be a very large job), as the README
  says. A document change is noted and merged; a change touching sign-in, secrets, input handling, data, workflows
  or infrastructure with a person's word on it goes to the
  owner; a code fix's review says whether its words are serious, and unsure counts as serious. A standing request
  for changes never merges, whatever the review says, until that person approves or it is dismissed. A trusted person's comment on one it works wakes only that
  pull request's own session. If the branch record goes missing, nothing it did not open merges on that repo
  until you end that by hand. Failed checks are named to the session only when they are ones you listed.
- A person's pull request that is ready but that the repo's settings never let it merge (restricted, a change it
  never merges, or merges of code or documents off) is sent to the owner once a branch, asking them to merge it.
  `problem list` shows a pull request's reason beside "stuck".
- Nothing ends waiting for someone on the repo: after 3 sessions, 3 reviews that did not pass, a conflict that
  needs a merge, a failed review a session left as it was, or a serious objection, the pull request goes to
  `escalate_to` (and Teams, title and
  link only) as a stuck issue does, once per commit, with a note that asks nothing of its author and says who was
  asked to look, or that it waits for the owner when nobody could be told.
- `issue.py thread` on a pull request also shows its review comments (path and line, no diff) and reviews (state
  and body), by the same trust and edit rules. An issue's thread is unchanged.
- `issue.py repos` shows `pulls` per repo: whether it is on, and each pull request left alone, by number, and why.
- `watch`: when subscribing on GitHub fails, its line now comes before the `watching ... permission:` line, so
  that line is always the last one `watch` prints.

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
