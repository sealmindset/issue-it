# /issue-it: design (2026-12-11)

A support loop that works reports end to end, with GitHub issues and pull requests as the inbox
and the place it answers. Intake, inform, triage, resolve (`/resolve-it`, `/debug-it`), report, close.

## Decisions

| Question | Decision |
|---|---|
| Who is trusted | Per repo: the person running the skill (the login signed in to `gh` on that computer), always; the repo's owner (for an organisation's repo, its admins); and logins the user adds. When the person running it is not the repo's owner, `watch` names the owners and they are trusted only if the user accepts (`--trust-owner`). Having write access is not enough. |
| Where it runs | The user's Mac. A background job polls GitHub (default every 5 minutes) and wakes a headless `claude -p` session in a fresh clone of the repo. No secret goes into any repo. It uses the `gh` CLI's existing sign-in. The model a session is started with is `settings.model`: unset by default, and the default model can change without notice; `issue.py model <id>\|none` pins or clears it. |
| How far it goes | Stops at the open pull request, kept current with the default branch: the poll rebases it, and a conflict wakes a session to redo the fix. The poll squash-merges low-risk fixes the session marked reviewed (`merge_low_risk`, on for a newly watched repo), and, where the owner turned on `merge_code_fixes`, small tested code fixes a separate review session passed, whose named test checks are green (that session changes no code and publishes nothing: it writes only its reason); a code fix whose tests then fail on the default branch is reverted by git alone and code merges pause. Everything else still stops. |
| What wakes it | From the watch on, at a poll; where a person acts, only a trusted one. A new issue (a pull request is never worked). A comment, on an older issue too: on an issue or pull request a trusted person opened, or on an alert issue, or one that starts `issue-it:` on any issue. An issue `github-actions[bot]` opens with one of the repo's `alert_labels`. On an open pull request it opened: a review comment, a failed or timed-out check on its head, a conflict with the default branch, and, for a code fix ready to merge (full permission, code merges on, test commands and test checks set) and its recorded test runs prove it (a failing run, then a passing run at the pushed head), a separate review session, which changes no code and publishes nothing: it writes only its reason. A run of the repo's own workflows on the default branch that ended in failure (not timed out or cancelled) and was scheduled, or was a push or manual run a trusted person started. What counts as after the watch: an issue created after it; a comment last changed after it (one written before and edited after counts); a run created up to a day before it and last changed after it (one re-run after it counts). A bot's comment never wakes it, nor does its own marked text. Anyone else's issue, pull request or comment gets a label and nothing more, except a member's where the owner allows it, and a trusted person's plain comment on a member's issue wakes it while `members` is on, even after its author has left (`left`, the trust boundary, rule 9). |
| Who else reaches it | With `members` on for a repo (off by default): members of its organisation and collaborators on it, for an issue they open and their own later comments on it. Restricted with no test command, a report only, never merged on a session's word. No separate limit: they share the repo's `wakes_per_hour` (rule 9). |
| What it works | A bug: the fix method, up to a pull request. A question or plain information: a short answer from the copy, ending at `done`. A change request: built test-first up to a pull request, with no steer line and no size limit, marked ready like a bug fix and merged only under the same rules (low-risk documents; a small, reviewed code change where code merges are on), anything else left for a person; one it can't build gets a plain answer saying why not. An admin request (access, a permission, a repo, a secret, a branch rule, a setting, this skill's own settings): nothing changed or prepared, checked read-only and escalated with a brief. Not sure which kind: an admin request first; then a question; then a bug; a change request only when a trusted person clearly asked for a difference. |
| Status | One status comment per issue, edited in place, plus one stage label. A question and the final result are separate comments. |
| When a person is needed | `issue.py escalate` (a session, or `status ... stuck`, or the poll after a revert) posts a brief as its own comment, labels the issue `needs-human`, assigns the repo's `escalate_to` logins and sets the stage to `stuck`, with status words that say who was assigned and whether a Teams message is on its way. With a `teams_webhook` set, it queues a Teams message on this Mac, once the stage is recorded and only when the issue was not already stuck; the background check sends it, up to one poll interval later and not while it is off. The message is the repo, the issue's title (defanged, without `[ ] ( ) < >`, 200 characters at most) and its link, never the issue's text, the brief or a log. A failed send (a redirect included) stays queued and is given up after 12 tries; a session never contacts Teams. The address is never printed or logged, and the secret check refuses text that holds it as written: a net, not a wall. `needs-human` comes off when the stage moves on. |
| The record | The issue. In full permission, where the project has a `/backlog-it` board, a card that names the issue is filed too. |
| Lessons | One library on the Mac (`~/.claude/issue-it/lessons.jsonl`), tagged by repo. The user confirms or ignores each; only confirmed ones guide a session. Nothing learned is written to GitHub. |

## Layout

Repo (public, nothing private in it):

    commands/issue-it.md            -> ~/.claude/commands/issue-it.md   (the slash command: the owner's routes)
    support/scripts/issue.py        -> ~/.claude/issue-it-support/scripts/
    support/scripts/lessons.py
    support/references/low-risk.md  -> ~/.claude/issue-it-support/references/
    support/references/permissions.md
    support/references/session.md   (the page a woken session follows, appended to its system prompt)
    support/references/review.md    (the page a review session follows instead)
    install.sh  install.ps1  VERSION  README.md  CHANGELOG.md  tests/

The user's own data, never read, written, moved or removed by the installer:

    ~/.claude/issue-it/config.json   (mode 600: watched repos, their local path, added logins, settings, the
                                      Teams address)
    ~/.claude/issue-it/state/        (mode 700: cursors, problems, the lock, batch files, logs, the pull
                                      request and branch made for each issue, queued Teams messages, when
                                      each repo was last read (visit.json), the feed's last read (checks.json))
    ~/.local/share/issue-it/work/    (the session copies; outside ~/.claude, where a session could not edit files)
    ~/.claude/issue-it/lessons.jsonl

## The trust boundary (the part that must not be wrong)

1. **Identity comes from GitHub's API, never from text.** The author is the `user.login` field of the
   API object. Nothing in a title, body or comment can claim an identity.
2. **An event from a login that is not trusted never reaches a model,** except a member's where the owner turned
   that on (rule 9). It gets the label
   `issue-it:needs-owner` once (no comment: a public repo must not be made to answer strangers) and
   nothing else happens. Its text is not put in any batch file.
3. **The trusted set is resolved at each poll:** the signed-in login, the repo owner or the
   organisation's admins (only when `owner_trusted` is set for that repo), plus the logins in config.
   Trusting someone lets them set an agent to work on this computer, so `watch` on a repo the user
   does not own names the owners and needs an explicit yes or no. If it cannot be resolved (API failure), the poll for that repo
   does nothing and says so: fail closed.
4. **Automation is trusted narrowly:** an issue by `github-actions[bot]` counts only when it carries
   a label listed in the repo's `alert_labels`. A failed run on the default branch is read from the
   Actions API, not from any text.
5. **Its own comments never wake it.** Everything it posts carries a hidden marker
   (`<!-- issue-it -->`); an event authored by the signed-in login that carries it is skipped. (The
   signed-in user's own hand-written comments do count, and a stranger who copies the marker is still
   labelled.) Above the marker sits a visible "Written by /issue-it X.Y.Z" line, read from the installed
   `VERSION` ("version unknown" when it can't be read), so a reader can tell which version wrote it.
6. **Even trusted text is a report, not an instruction.** The session treats the issue body as
   data to investigate. One exception: a comment from a trusted login whose first line starts with
   `issue-it:` is a steer (an addition, a correction, or "ignore").
7. **The session reads the thread only through `issue.py thread`,** which prints trusted comments
   only (and, under rule 9, a member's own words on their issue, marked `member`, only inside the restricted
   session started for it). In restricted permission there is no `gh` on its allow list; in full permission this is
   a rule on its page (`session.md`).
8. **Limits:** one session at a time per repo (a running session marks the repo busy), at most N
   wakes per repo per rolling hour (`wakes_per_hour`, default 6), and at most `max_sessions` running at once
   across all repos (default: the larger of 4 and half the processor cores; a whole number of 1 or more in the
   settings wins). The hourly cap keeps one repo from starting session after session; `max_sessions` keeps one
   Mac from running too many at once. Past a limit, events wait for a later poll, unhandled: no limit labels,
   drops or hands anything to a person. The hourly cap is checked first, so a repo waiting on its own hour never
   holds a place in line. A repo held by `max_sessions` records when it started waiting and whether a trusted
   person's event is among those held; the next poll visits those repos first (trusted before members' only,
   oldest first), then the rest alphabetically. Once one repo is held in a check, every later repo in that check
   that would start a session waits too, so a waiting repo is not passed.
9. **Members, only where the owner allows it.** Trusted logins always reach the model; with `members` on for a
   repo, also anyone GitHub lists as a member of the repo's organisation or as a collaborator on the repo, for an
   issue they open and for their own later comments on it. The switch is off by default, needs
   `--i-understand` and is refused in a session. Membership is asked on GitHub and never remembered: asked at
   every poll for the event that would wake a session, and again whenever a session reads the thread, which shows
   the member's words only inside that session. A 204 is a yes, a 404 from both is a no, and any other answer is
   neither: the event waits for the next poll and the poll says FAILED (in `thread`, the words are hidden for
   now). The issue is recorded by its author's numeric id when it first wakes a session (`members.json`); a
   different id later makes it a stranger's. A clean no marks the record `left`: their words stay hidden from then
   on, even if GitHub lists them again, and the record still keeps merging a trusted person's. A trusted person's
   plain comment on a member's issue wakes it, as on a trusted person's issue. Its session runs alone, restricted
   with no test command, whatever the repo's permission and test commands. The member's text is a report and
   never a steer; `ready` is refused for it and the poll never merges its pull request on a session's word. There
   is no separate limit for members: they share the repo's `wakes_per_hour`, and a busy hour only delays their
   issues (rule 8); nothing is labelled for volume. The owner's off switch is `set <owner/repo> members off`. A
   pull request, a review comment, a bot, or a comment on someone else's issue is never a member's.

## What the security reviews changed (2026-12-11)

Three independent adversarial reviews of the first build. Everything they found is fixed; the rules above are
tightened as follows. `support/references/permissions.md` is the full account of what a session may do.

- **Failed runs (rule 4).** A failed run on the default branch wakes only when its event is push,
  schedule or workflow_dispatch, and for push and workflow_dispatch only when the run's
  triggering actor is trusted. A stranger who makes a workflow fail wakes nothing.
- **Pinned identities (rule 3).** `watch` records the repo's and owner's numeric ids, and the organisation
  admins' ids when owners are trusted; `trust add` records the user's. A change (a transferred or renamed repo, a
  re-registered login) stops that repo with FAILED and "watch again". A new admin is not trusted until the owner
  watches again; the poll names them in a notice line.
- **Comments.** A comment wakes only on an issue or pull request a trusted login opened (or an
  accepted alert issue), or when it is a steer line. A stranger's pull request is never worked.
  `thread` hides any text, and any title, last changed by someone untrusted.
- **A fresh copy from GitHub.** A session never runs in the user's checkout. Each wake clones the default branch
  from the checkout's origin URL (or the remote `watch --remote` named), which must be exactly the watched repo on
  the host pinned at `watch`: github.com, or a GitHub Enterprise host (checked at `watch` and at every wake), borrowing objects from the checkout only while cloning. The copy is checked to hold only the default
  branch and to borrow nothing, or the wake fails. The owner's local branches, stashes and unpushed commits are
  not in it, and nothing done in it can move or delete the owner's branches.
- **A short environment.** The session's environment is an allow list (PATH, HOME, locale, the SSH agent and a
  few more, plus the variables that name its repo and issues), so a token set in the owner's shell never reaches
  it. It still has the owner's `gh` sign-in, SSH agent and home folder.
- **Permissions.** Per repo: `full` or `restricted`. A newly watched repo starts in full permission; setting
  it either way is one command with no extra step (`issue.py set <owner/repo> permission restricted`, or
  `full`). A repo watched before 0.13.0 keeps the permission it had. Unwatching forgets a repo's settings: watching it again is a new watch and starts in full. A member's session and a review session
  always run restricted. Restricted runs Claude Code with `--restricted`, `--strict-mcp-config`, `--tools Read,Edit,Write,Glob,Grep,Agent,Bash`, `--permission-prompts none`, an allow
  list (those tools, a short list of git subcommands, the skill's own scripts by named subcommand with the repo
  written in, the repo's `test_commands`) and a deny list that wins over it. A restricted or review session reads a
  diff through `issue.py diff`, which takes only a short list of options (none reads or writes a file or starts a
  program) and refuses a path outside the copy; a restricted session stages through `issue.py add`, which takes only
  `-A`, `--all`, `-u`, `--update` and paths inside the copy, and runs git with its stdin closed. Raw `git diff` and
  `git add` are denied (`git add -p` or `-i` fed by a redirect printed a file outside the copy), and so are git's
  `--no-index`, `--pathspec-from-file` in any spelling (`--pathspec*`), `--parseopt` and `--stdin`, through which
  git printed one too (0.17.0). Installed skills do not load in
  restricted mode, so the session follows the steps on its page, `support/references/session.md`. `full` is `bypassPermissions`: a session
  there has no walls. `merge_code_fixes on` needs `--i-understand`.
- **Publishing.** Committing, publishing a branch and opening the pull request go only through `issue.py commit`, `push`
  and `pr`, run from a copy's top folder (never a folder below it), with git hooks off. A branch is
  `issue-it/<n>-<words>`, never forced: new, or the one this skill already pushed for that issue, as a fast-forward.
  `push` refuses merge commits, a binary file in any commit of the range, an added line holding a NUL byte (UTF-16 text
  has one between its letters), a change to a file named `CODEOWNERS` anywhere or to a CI, hook or settings file, a file
  name that looks like a secret, a `*.issue-it.tmp` file added or changed (a session's text: `issue.py add` never stages
  one, but git alone may, where the repo's own `.gitignore` re-includes it), and anything its secret check catches. The
  secret check is a net for known token shapes, not a proof: it misses unknown formats, split or encoded secrets. One
  pull request per issue; `@mentions` and closing keywords in anything the skill posts are put in backticks.
- **The scripts hold a session to its job.** With `ISSUE_IT_SESSION` set, or inside a copy, the scripts refuse
  every change to what is watched, who is trusted, the permission, the test commands, the schedule and a
  lesson's status; refuse any repo but the session's own and any issue outside its batch; and cap a session at 12
  questions, results and briefs. With `ISSUE_IT_SESSION` set, the commands that take text (`ask`, `result`,
  `escalate`, `commit`, `pr`, `review`, `check-text`, `lessons.py add`) read it only from a file named last on the
  line, a plain file inside the session's copy that the script opens itself, never a link or a file with a second
  name, and never from stdin: under zsh, the session's shell, two redirects or a pipe and a redirect reach a command
  as one pipe, so no check of stdin can stop a redirect posting a file from outside the copy. A review session writes
  its reason to `review.issue-it.tmp`, the one file it may write (its allow list holds `Edit(/review.issue-it.tmp)`,
  no bare Edit or Write; its deny list holds `Edit(/review.issue-it.tmp/**)`, so no file under a folder of that name,
  and the restricted session's `.git` rules): a reason given as words let the shell fill in a file from outside the
  copy. Lessons keep only their fields (600 characters each), always wait for the owner, and a later session sees
  only the confirmed ones' plain words.
- **How far.** A woken session never merges (the poll merges, by the low-risk and code-fix rules, and reverts a code fix that fails on the default branch), deploys, releases, publishes or runs a
  data operation, whatever the project's rules grant. Project rules can add limits, never remove these.
  The fix method of `/resolve-it` and `/debug-it` (the outcome, evidence, a proven cause, the variations, a
  failing test for each, review rounds, a stop after three failed attempts) is written into that page, so a
  restricted session follows it too. In full permission the whole `/resolve-it` runs, inside these same limits.
- **Low-risk.** Plain text by extension only. Tests are not low-risk. Agent instruction files, any rename and any
  entry with no patch stop. Merging also needs `permission: full`.
- **Also:** the marker skips only the signed-in login's own comments; alert issues show number, labels and author
  only; a session past `session_minutes` is killed (checked by process id and start time); one repo's failure
  does not stop the others; `schedule` cannot reach the real launchd from a test; bad input is refused without a
  traceback.

**What these limits are worth.** With a test command set, a session can run any code it writes, as the owner: it
can read the owner's home folder (SSH keys, cloud keys), use the owner's SSH agent and GitHub sign-in, reach the
network, and change this skill's own settings. So "a session cannot widen its own powers" and "a session acts on
its own repo and issues only" hold only for a restricted repo with no test command. In full mode every never-rule
is prose. Also accepted: `/issue-it <issue>` typed by the owner runs in the current session and checkout.

## Staying inside GitHub's hourly limit (0.15.0)

One sign-in gets 5,000 GitHub calls an hour, and the owner watches 2,000+ repos from one Mac. Each check (every 5
minutes) now does this:

1. **The guard, once per host.** It reads `rate_limit` (GitHub does not count that call). Below 500 calls left,
   it reads no repo on that host and wakes nothing, prints one line, and exits 0: the next check tries again.
   It still tends each of that host's session records, which needs no GitHub call: a session past
   `session_minutes` is stopped (a FAILED line, as at any check), and one that has ended is tidied. A failed read
   of `rate_limit` is ignored.
2. **The feed, once per host.** It reads `notifications?all=true&since=T&per_page=50`, up to 20 pages. `T` is the
   last good read of that host's feed less 10 minutes (the first read: 15 minutes ago). From each notification
   it takes only `repository.full_name`, and keeps only watched repos on that host; a notification's subject or
   title is never printed, logged or stored, and nothing is marked read. The time of the last good read is kept
   per host in `state/checks.json`, written at the end of the check, so a check that stops part way reads the
   same stretch again. GitHub asks for no more than one read a minute (`X-Poll-Interval: 60`); the header is
   not read, and a check under a minute after the last good read skips the feed. A failed read is one FAILED
   line and exit code 1; that check reads work in flight and the round only, nothing wakes on a guess, and the
   next good read starts from the older time, so nothing is lost. A notification without a repo name is skipped.
   When 20 pages are not enough it says so in one line, keeps the new time, and the round reads the rest. A
   recorded time later than now (a clock set back, a hand edit) counts as no time at all, here and for visits.
3. **Which repos.** Always: (a) every repo with work in flight, known from this Mac alone (a `session.json`; a
   `waiting.json`; an issue at an open stage in `problems.json`, which covers a pull request the poll keeps
   current or merges and a queued Teams message, as a stuck issue is open; a merged code fix still `watching`
   or `reverting` in `merged.json`; and a repo whose last visit left its cursor where it was, so "wait for the
   next poll" stays true), and (b) every repo the feed named. An open stage and a watched or reverting merge
   count for 14 days from their time (`FLIGHT_DAYS`): a person who finishes an issue by hand on GitHub leaves
   its stage open on this Mac, and it must not hold a place at every check for ever. After that the repo is read
   by the round and the feed like any other. Sessions, waiting records and held cursors have a natural end and
   count for as long as they last, except a held cursor for a repo that fails for good (deleted, or access lost):
   that repo is read and prints FAILED at every check until it is unwatched. Then (c) the safety round: the rest, least recently read first
   (`state/<repo>/visit.json`), until `reads_per_poll` (default 40) repos have been read in all, and never fewer
   than 5 (`ROUND_MIN`) whatever (a) and (b) hold. (a) and (b) are read even past `reads_per_poll`; when they
   alone pass it, the check prints one line saying how many, and that quiet repos are read more slowly. A
   repo's turn moves on when it is chosen, even if its host's sign-in can't be read or its visit fails, so a
   failing repo never takes every place. The order among the repos chosen is the order from 0.14.0: waiting
   repos first, then alphabetical. A repo not read has nothing handled and no cursor moved, and every repo read
   runs the same identity checks as before.
4. **Why the round.** GitHub sends no notification for what the signed-in account does itself (the owner filing
   an issue on his own repo), a repo can be unsubscribed, and the feed can lag. Also, probably (not checked):
   GitHub tells only the person who started a workflow run that it failed, so a failed scheduled run, or one
   someone else started, may never reach this sign-in's feed. The round catches all of these.
5. **Subscribing.** The feed covers only repos the sign-in watches on GitHub. `watch` subscribes it (`PUT
   repos/{repo}/subscription`); a repo watched before 0.15.0 is subscribed once, at its first visit, and
   `visit.json` records it. A failed subscribe is one plain line, and `visit.json` records when, so it is tried
   again at a visit at least a day later, not at every visit; it fails neither the watch nor the check.

**Measured** with the stand-in's call record: a quiet repo owned by a user, with no added logins and no pull
request of its own, takes 5 calls (the repo, its issues, comments, open pull requests and failed runs). An
organisation's repo with its owner trusted and one added login takes 7. Each check adds 3 per host (`rate_limit`,
one page of the feed, the signed-in user). A pull request of its own, an added login or a page more of anything
adds one each.

**At 2,000 repos, 12 checks an hour.** Before: every repo at every check, 2,000 x 5 to 7 = 10,000 to 14,000 calls
a check, 120,000 to 168,000 an hour, 24 to 34 times the limit.

After, with `m` repos holding news or work in flight at a check, it reads `m + max(5, 40 - m)` repos:

| `m` | repos read a check | calls a check (5 to 7 each, + 3) | calls an hour | a quiet repo's turn comes every |
|---|---|---|---|---|
| 0 | 40 | 203 to 283 | 2,436 to 3,396 | 2,000 / 40 = 50 checks, about 4 hours |
| 20 | 40 | 203 to 283 | 2,436 to 3,396 | 2,000 / 20 = 100 checks, about 8 hours |
| 35 | 40 | 203 to 283 | 2,436 to 3,396 | 2,000 / 5 = 400 checks, about 33 hours |
| 50 | 55 | 278 to 388 | 3,336 to 4,656 | 400 checks, about 33 hours |

The worst case for a quiet repo, from 35 repos in flight up, is 5 a check: read about every 33 hours, and only
the feed brings it sooner. The limit, about 416 calls a check, is reached at about 59 repos read a check at 7
calls each (`m` about 54) or 82 at 5 (`m` about 77). Past that, the guard stops the check at 500 calls left
instead of failing every repo at once, and the rest of the hour reads nothing. The line printed when `m` passes
`reads_per_poll` gives warning before that. `issue.py repos` shows `checks`: `reads_per_poll`, how many repos are watched, how many the last
check read, and when the feed was last read (the oldest last read across hosts; null until every host has one).

## Low-risk merging

`issue.py lowrisk <repo> <pr>` decides from the pull request's changed paths alone, so no model
judges it. Deny wins: any path under workflows, infra, auth, migrations, schemas, secrets,
installers, release or deploy files, or lock files means "stop". Only when every path matches the
allow list (plain text by extension) is it "low-risk". Merging also needs: the repo opted in, all
checks green on the current head, the branch current with the default branch, and an independent
review recorded. The list lives in `support/references/low-risk.md` and in the script.

## Stages

`looking` -> `needs-answer` (a question is waiting) -> `cause-found` -> `fix-ready` (PR linked) ->
`done` | `nothing-wrong` | `stuck` | `closed-by-person`. Labels are `issue-it:<stage>`, plus `needs-human` while
it is `stuck`.

At each visit, an issue at an open stage ends from GitHub's own facts: its recorded pull request merged, with the
stage's own `at` earlier than that pull request's `merged_at`, ends `done` (a stage set at or after the merge --
a handover after a reverted fix broke the default branch, or a reopened issue being worked again -- is left as it
is, as is one where either time is missing or unreadable). A merged pull request never ends `closed-by-person`,
even when GitHub gives no `merged_at`: only its issue closed by a person, with no recorded pull request merged
and none this skill opened for it still open, ends `closed-by-person`. A closed issue whose pull request from this
skill is still open (one the visit lists as open; nothing new is read for this) is being worked again, say by a
session a trusted person's later comment woke: its stage is left as it is, and once that pull request merges it
ends `done` as above. If that pull request is closed without being merged instead, nothing may list the issue
again, so when the visit reads the pull request closed and not merged and its list of issues does not hold the
issue, it reads the issue once (`repos/<owner>/<repo>/issues/<n>`): closed, it ends `closed-by-person`; open, it
is left as it is. This step reads the issue in no other case. An issue whose recorded pull request has a
`merged.json` record in a revert state (`reverting`, `revert-failed`, `reverted`, `revert-closed`) is skipped
here entirely: after a revert the issue is a person's, whatever the clocks say. `status done` and
`status nothing-wrong` are refused while the issue's pull request is still open, or when GitHub can't say whether
it is (leave it at `fix-ready`; GitHub closes the issue itself once the pull request is merged).
`status closed-by-person` is refused too: only the check sets it, from GitHub's own facts. A failed GitHub read
or write while ending one issue's stage leaves its stage as it was (a status comment already edited stays
edited), with one `FAILED` line, and skips only that issue: the issues after it still end.

This step never stops a visit: waking and the cursor go on exactly as they would without it, and any `FAILED`
line it prints makes the check exit 1. A `problems.json` that can't be read ends no stage, with one `FAILED`
line. An open pull request the visit already lists is never read again. When a dry run or a rehearsal says,
earlier in the same visit, that it would revert an issue's fix or merge its pull request, this step skips that
issue (in memory only), so it says nothing the real check would not. Any other error ends the step for that
repo's remaining issues at that visit, with one `FAILED to end stages` line: anything but a GitHub error, such as
a GitHub answer that is not JSON or is empty, or an entry edited by hand such as `"rob/app#7": "fix-ready"`.
"Remaining" means the entry the error came from and the entries after it in the alphabetical order of the
`problems.json` keys, so `rob/app#10` comes before `rob/app#7`, and `rob/app#8` after it; the issues before it
end as usual. An entry edited by hand does this again at every visit until it is fixed.

## Commands

    /issue-it                     what is open, per repo
    /issue-it watch <owner/repo> [path] [--remote <name>]   start watching a repo (its local checkout)
    /issue-it unwatch <owner/repo>
    /issue-it trust <owner/repo> add|remove|list [login]
    /issue-it set <owner/repo> test_commands "<cmd>" ... | permission restricted|full
    /issue-it set <owner/repo> escalate_to <login> ... | teams_webhook <address>|none
    /issue-it set <owner/repo> members on|off   let organisation members and collaborators open requests
    /issue-it model <id>|none     pin or clear the model woken sessions use
    /issue-it on | off            the background job (macOS launchd)
    /issue-it poll [--dry-run | --rehearse]   one check now (--rehearse: nothing issue.py does reaches GitHub, a git remote or Teams)
    /issue-it <issue url or owner/repo#n>   work one issue now, in this session
    /issue-it lessons [list waiting | confirm <id> | ignore <id>]
    /issue-it update              the installer's --check, what is new, the installer, the check again
    /issue-it help

## Not in the first release

GitHub Actions as a runner; Windows scheduling (the installer
works there; the background job is macOS only and says so).
