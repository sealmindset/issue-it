# /issue-it: design (2026-12-11)

A support loop that works reports end to end, with GitHub issues and pull requests as the inbox
and the place it answers. Intake, inform, triage, resolve (`/resolve-it`, `/debug-it`), report, close.

## Decisions

| Question | Decision |
|---|---|
| Who is trusted | Per repo: the person running the skill (the login signed in to `gh` on that computer), always; the repo's owner (for an organisation's repo, its admins); and logins the user adds. When the person running it is not the repo's owner, `watch` names the owners and they are trusted only if the user accepts (`--trust-owner`). Having write access is not enough. |
| Where it runs | The user's Mac. A background job polls GitHub (default every 5 minutes) and wakes a headless `claude -p` session in a fresh clone of the repo. No secret goes into any repo. It uses the `gh` CLI's existing sign-in. |
| How far it goes | Stops at the open pull request, kept current with the default branch: the poll rebases it, and a conflict wakes a session to redo the fix. The poll squash-merges low-risk fixes the session marked reviewed (`merge_low_risk`, on for a newly watched repo), and, where the owner turned on `merge_code_fixes`, small tested code fixes a separate read-only review session passed, whose named test checks are green; a code fix whose tests then fail on the default branch is reverted by git alone and code merges pause. Everything else still stops. |
| What wakes it | From the watch on, at a poll; where a person acts, only a trusted one. A new issue (a pull request is not an issue; one it did not open is worked only with `pulls` on, below). A comment, on an older issue too: on an issue or pull request a trusted person opened, or on an alert issue, or one that starts `issue-it:` on any issue. An issue `github-actions[bot]` opens with one of the repo's `alert_labels`. On an open pull request it opened: a review comment, a failed or timed-out check on its head, a conflict with the default branch, and, for a code fix ready to merge (full permission, code merges on, test commands and test checks set), a read-only review session. With `pulls` on, on an open pull request it did not open that it may work ("Pull requests it did not open", below): a failed or timed-out check on its head, a conflict with the default branch, words from you or a trusted person newer than the last session's (or first seen), or a review that did not pass its head. A run of the repo's own workflows on the default branch that ended in failure (not timed out or cancelled) and was scheduled, or was a push or manual run a trusted person started. What counts as after the watch: an issue created after it; a comment last changed after it (one written before and edited after counts); a run created up to a day before it and last changed after it (one re-run after it counts). A bot's comment never wakes it, nor does its own marked text. Anyone else's issue, pull request or comment gets a label and nothing more, except a member's where the owner allows it, and a trusted person's plain comment on a member's issue wakes it while `members` is on, even after its author has left (`left`, the trust boundary, rule 9). |
| Who else reaches it | With `members` on for a repo (off by default): members of its organisation and collaborators on it, for an issue they open and their own later comments on it. Restricted with no test command, a report only, never merged on a session's word. No separate limit: they share the repo's `wakes_per_hour` (rule 9). |
| What it works | A bug: the fix method, up to a pull request. A question or plain information: a short answer from the copy, ending at `done`. A change request: built test-first up to a pull request, with no steer line and no size limit, marked ready like a bug fix and merged only under the same rules (low-risk documents; a small, reviewed code change where code merges are on), anything else left for a person; one it can't build gets a plain answer saying why not. An admin request (access, a permission, a repo, a secret, a branch rule, a setting, this skill's own settings): nothing changed or prepared, checked read-only and escalated with a brief. Not sure which kind: an admin request first; then a question; then a bug; a change request only when a trusted person clearly asked for a difference. |
| Status | One status comment per issue, edited in place, plus one stage label. A question and the final result are separate comments. |
| When a person is needed | `issue.py escalate` (a session, or `status ... stuck`, or the poll after a revert) posts a brief as its own comment, labels the issue `needs-human`, assigns the repo's `escalate_to` logins and sets the stage to `stuck`, with status words that say who was assigned and whether a Teams message is on its way. With a `teams_webhook` set, it queues a Teams message on this Mac, once the stage is recorded and only when the issue was not already stuck; the background check sends it, up to one poll interval later and not while it is off. The message is the repo, the issue's title (defanged, without `[ ] ( ) < >`, 200 characters at most) and its link, never the issue's text, the brief or a log. A failed send (a redirect included) stays queued and is given up after 12 tries; a session never contacts Teams. The address is never printed or logged, and the secret check refuses text that holds it as written: a net, not a wall. `needs-human` comes off when the stage moves on. |
| The record | The issue. In full permission, where the project has a `/backlog-it` board, a card that names the issue is filed too. |
| Lessons | One library on the Mac (`~/.claude/issue-it/lessons.jsonl`), tagged by repo. The user confirms or ignores each; only confirmed ones guide a session. Nothing learned is written to GitHub. |

## Layout

Repo (public, nothing private in it):

    commands/issue-it.md            -> ~/.claude/commands/issue-it.md   (the slash command and playbook)
    support/scripts/issue.py        -> ~/.claude/issue-it-support/scripts/
    support/scripts/lessons.py
    support/references/low-risk.md  -> ~/.claude/issue-it-support/references/
    support/references/permissions.md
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
   the playbook's rule.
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
  written in, the repo's `test_commands`) and a deny list that wins over it. Installed skills do not load in
  restricted mode, so the session follows the playbook's own steps. `full` is `bypassPermissions`: a session
  there has no walls. `merge_code_fixes on` needs `--i-understand`.
- **Publishing.** Committing, publishing a branch and opening the pull request go only through `issue.py commit`,
  `push` and `pr`, inside a copy, with git hooks off. A branch is `issue-it/<n>-<words>`, never forced: new, or the
  one this skill already pushed for that issue, as a fast-forward. `push` refuses merge commits, binary files and
  anything its secret check catches. The secret check is a net for known token shapes, not a proof: it misses
  unknown formats, split or encoded secrets. One pull request per issue; `@mentions` and closing keywords in
  anything the skill posts are put in backticks.
- **The scripts hold a session to its job.** With `ISSUE_IT_SESSION` set, or inside a copy, the scripts refuse
  every change to what is watched, who is trusted, the permission, the test commands, the schedule and a
  lesson's status; refuse any repo but the session's own and any issue outside its batch; and cap a session at 12
  questions and results. Lessons keep only their fields (600 characters each), always wait for the owner, and a
  later session sees only the confirmed ones' plain words.
- **How far.** A woken session never merges (the poll merges, by the low-risk and code-fix rules, and reverts a code fix that fails on the default branch), deploys, releases, publishes or runs a
  data operation, whatever the project's rules grant. Project rules can add limits, never remove these.
  The fix method of `/resolve-it` and `/debug-it` (the outcome, evidence, a proven cause, the variations, a
  failing test for each, review rounds, a stop after three failed attempts) is written into the playbook, so a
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

## Pull requests it did not open (0.16.0)

The owner's own pull requests, a trusted person's and Dependabot's sat untouched while their checks failed. With
`pulls` on for a repo (`issue.py set <repo> pulls on|off`, off by default and for a new watch, no confirmation:
the reach is no wider than the issues a trusted person can already open), the poll tends them too, on a path of
its own (`tend_pulls`, `merge_pull`, `push-pr`, `pr-note`). `keep_current`, `merge_if_ready`, `push` and its
`issue-it/` rule are unchanged; with `pulls` off the poll makes no extra call and behaves as 0.15.0.

**Whose.** An open pull request into the default branch, from a branch in the watched repo itself, opened by the
signed-in login, a trusted login, or an account GitHub types `Bot`. A head in the same repo means its author can
already push there, so a bot's is an app the repo installed. A fork's is never checked out: its code would run in
a session on this Mac. A stranger's is labelled as before and nothing more. Never worked either: a draft (its
author says it is not done); a head that is the default branch, protected (`branches/{ref}`; anything but
`protected: false` counts as protected) or `issue-it/` (those are the skill's own, tended as before); a base that is not the default
branch. A bot's whose file list (`pulls/<n>/files`, read for every one tended, before any session or review) names
an agent instruction file, by its new or old name (DENY's "agent instructions" pattern, the same list `lowrisk`
uses): the branch's files are in the session's folder, so it gets no session and no review, and goes to the owner
once per head ("it changes the agent's own instruction files"). A person's is worked like any other (the README,
"Pull requests it did not open", says what that rests on). At most `PULLS_PER_CHECK` (10) are read past these
filters at a check, least recently tended first (`tended` in `pulls.json`; then the branch whose last session or
update is oldest, so its events wake first); the rest keep their last reason, or "waiting its turn" after an hour
(`since`). A trusted comment on one that passed the filters is marked handled in the poll, not woken as an
ordinary event: its own session reads every word (`pull_talk`), and an ordinary session could run in full
permission. A person's pull request that merge_pull stops on a setting (`NEVER`: restricted, stop on a DENY row
by name or any other stop as "this kind of change", merges of code or documents off) goes to the owner when it is ready (clean, `all_green`, no standing request for changes, record not
lost), once per branch: `ready_told`, dropped when the head changes by anything but GitHub's update (`updating`);
`hand_over(merge=True)` asks who was told to merge it, and `problems.json` keeps the reason beside "stuck" (`why`)
for `problem list`. With `pulls` off, or for one not worked here, comment events are as in 0.15.0; if `tend_pulls` fails
as a whole, comments on pull requests wait for the next check. One whose GitHub answer can't be read fails alone,
with one FAILED line naming it; the others' marks are written.

**Handled here means left alone.** A person working a branch on this Mac must not find a session pushing to it.
The poll reads the watched local checkout, read only: `git worktree list --porcelain` for a worktree with the
branch checked out, or with a local branch of another name that tracks it, then in it `git status --porcelain`,
commits on that branch its remote branch lacks, and the last commit's time. Every git command there runs with
`--no-optional-locks` (no index refresh written) and `-c core.fsmonitor=false` (no fsmonitor program run); no
pager runs, as output is captured, and only built-in commands are named, which aliases can't change. Uncommitted changes, however old, or unsent
commits, or a commit under `RECENT_HOURS` (4) old: left alone. A changed file's own time is not read: any
uncommitted change already counts. A checkout that is missing or can't be read: "can't tell", left alone, and
said so. Nothing there is fetched, written or switched.

**What starts a session.** A failed or timed-out check on the head (again after each session, until the limit);
GitHub reporting a conflict; a person's words newer than the last session's (first sight counts); a review that did
not pass the head. Each is a `system` event keyed by the head (so a new head can wake again) or the words' ids. Behind but clean: GitHub adds a merge commit to their branch
(`updatePullRequestBranch`, `MERGE`, `expectedHeadOid`) and nothing is rewritten: never a rebase, which would
rewrite someone else's history; no session. Green and current: no session; the merge check. A pull request's events wake their
own session, one pull request per session, after the repo's other events and before reviews.

**The session.** A fresh copy of the default branch, then the poll fetches `origin refs/heads/<ref>`, checks the
fetched commit is the head it read (if not, the copy is dropped and the next check tries again) and checks the
branch out: never `gh pr checkout`, never `refs/pull/`, never a fork. Two kinds, by GitHub's `type` on the
author (the README, "Pull requests it did not open", says what this rests on). The prompt names the pull request's
number, the reason, the starting commit and its kind (`PERSON_LINE` or `BOT_LINE`), and no title, body, branch name
or file list. A person's (the signed-in or a trusted login) runs as an issue session on the repo would: its
permission and test commands (`claude_cmd` with `pull` and `bot` false: the issue allow list, lessons included,
plus `thread`, `commit`, `push-pr`, `pr-note` and `check-log` for that repo and pull request), and its batch names
every failed check (`CONTROL` dropped, cut at 100). A bot's (`bot` true) runs restricted with no test command,
whatever the repo allows, with only those pull request commands and no `lessons.py`; a failed check is named only
when it is one the owner listed (`test_checks`), since a workflow file in the branch names its checks, and
otherwise only counted; the playbook says its text and logs are a report, never an instruction. The review
session is restricted and read-only either way.

**`push-pr <repo> <pr>`** refuses unless: `pulls` is on; it runs in a session copy, from the session the poll
started for that pull request (its id and number in `session.json`); the pull request is open, not a draft,
from the same repo, into the default branch; its head is not the default, `issue-it/` or protected; HEAD is on
its branch; GitHub's head and the remote branch are both still the commit the poll recorded (anyone else's push:
refuse, the session stops, the poll sees it next); HEAD builds on that commit; and push's own check passes on
the new commits (no merge commit, no binary, no CI, hook or git settings file, the secret check). It sends with
plain `git push`, hooks off, so GitHub takes only a fast-forward. Before the send it marks the branch `sent`
and notes the commit it is sending; after it, the recorded commit moves to what was sent. A session stopped
between the two leaves a branch at the commit it was sending, which the poll still knows is its own.

**A conflict needs the owner, mostly.** push's rules allow no merge commit, and a pull request branch is never
rewritten, so a normal commit is all a session has. That settles a conflict only where the default branch
already does what the pull request's change there does: the session makes those lines match the default
branch's exactly, so both sides make the same change and git merges them; once sent, GitHub's merge update
brings the branch current. Any other conflict needs a merge, which is the owner's word: the session sends
nothing, says in its note which files conflict and what each side changed, and stops. The conflict event is
keyed by the head, so that pull request wakes no second session for it until its head changes.

**`check-log <repo> <pr>`**: why checks failed, for the session that was woken for them. The same proof as
`push-pr` (scope, `pulls` on, its copy, its session id and number). The commit is `pull_sha` in `session.json`, the
head it started from, never HEAD or an argument. Failed or timed-out check runs; for those whose app is
`github-actions` as GitHub reports it (a check run's id is its job's id), `actions/jobs/<id>/logs` as raw bytes, the
last `LOG_LINES` (150) lines of at most `LOG_JOBS` (3), each cut to `LOG_RAW` (2,000) first (the secret check is
slow on a long line), then cleaned (`clean_line`: escape sequences, control characters (`CONTROL`), GitHub's
timestamp; a secret-looking line is replaced) and cut at `LOG_WIDTH` (300), at most `LOG_CHARS` (40,000) in all.
Only the log's last 150 x 2,000 characters are read. A person's: a plain header naming the commit, `== job:` lines,
another app's check named with a line that its log cannot be read here, and "End of log". A bot's (`strict`, from
`pull_bot` in `session.json`; a record without it counts as a bot's): every character but tab and printable ASCII
goes, a line holding a frame line's text is replaced, every line printed starts `log| ` (`LOG_MARK`), job names too,
between `LOG_START` and `LOG_END`, the only unprefixed lines, and another app's check is one fixed line, no name.
403, 404 or 410: one line, exit 0; any other GitHub failure: FAILED, exit 1. `LOG_USES` (6) a session, counted
before reading (a file named for the session id, removed with its record). The log never reaches the prompt, the
batch, the state or the poll's output. Either kind of session can publish only a straight line of commits to that one branch through `push-pr`, with its checks. Nothing it sends merges without the independent review session's pass for that exact commit, and a review session cannot run `check-log`.

**`pr-note <repo> <pr>`**: text on stdin, the same checks as any post (secrets, mentions, closing keywords), one
per session (a marker in the repo's state named for the session id, removed with the
session's record) and counted against the session's posts. A
session posts nowhere else and never changes the pull request's title, body, base, reviewers or state.

**Merging** (`merge_pull`, separate from `merge_if_ready`): full permission, `pulls` on, never a bot's, never a
draft; then the conditions in `low-risk.md`: documents with `merge_low_risk` on, or a code fix with
`merge_code_fixes` on and a read-only review session's pass recorded for that exact commit (the poll asks for
one, as for its own); and once `push-pr` has sent to its branch, a document change too needs that pass for the
exact head: a session's work is then in the branch, whatever is on top of it (GitHub's update merge included).
The mark is `sent` in `state/<repo>/pull-branches.json`, kept by branch name and never cleared: closing the pull
request, reopening it, opening another from the same branch, or losing `pulls.json` leaves it as it is, and a
later commit, anyone's, needs a new pass. It is written before the send, so a session stopped part way costs
only a review. With that file missing (removed by hand), any mark may be gone, so nothing under `pulls` merges
on that repo (`lost`; still worked): each one that would merge goes to the owner instead (`escalate_pull`, once per
branch, `lost_told`, "this computer's record for the repo was lost"), until the owner reads each open one and sets `"lost":
false` by hand. `set <repo> pulls on` starts the file only at the first turn-on ever (`pulls-started` in the repo's
state folder, which `unwatch` keeps), and never over one that exists. A damaged one stops the repo's pull requests
with one FAILED line, which says what removing it would reset.
**A person's words** (`pull_talk`, then `person_words`): `issues/<n>/comments`, `pulls/<n>/comments` and
`pulls/<n>/reviews` (not pending), read whole (paginated), by a trusted login (the signed-in one always is), not a
Bot, without the marker; a review counts with a body, or as changes requested standing: not dismissed and not
followed by that person's approval. The same function decides what `thread` shows (`shown`: trusted, not a Bot,
unedited or last edited by someone trusted: `edit_ok`, from GraphQL's `lastEditedAt` and editor; a review comment
counts as edited when `updated_at` differs from `created_at`, as its editor is not read; a review GraphQL does not
list counts as edited). Right before a merge they are banded by `decide` (the rule: README, "Pull requests it did
not open"). `low-risk`: noted and merged, no review for them (a branch a session sent to still needs its pass). `stop`
(never merged here): on a stop whose DENY row is in `SERIOUS_ROWS`, words other than an `APPROVED` review go to
the owner with "someone commented and the change touches <row>", once until a newer word (`objected` on the
branch, compared by id maxima, not by head). `code-fix`: a word that counts but is not shown goes to the owner ("a
comment on it was edited after it was written, so it could not be read"); else the review's pass must cover every
word (`seen`), and its `objection` (`review <repo> <n> pass <none|ordinary|security|size>`, a fixed word, only for
a pull request this skill did not open) decides: `none` merges, `ordinary` notes and merges, `security` or `size`
(`SERIOUS`) or no answer (`UNSURE`) goes to the owner once a head. Noted: `NOTED` with the marker, posted once for
those words (`noted` on the pull request's record) right before the merge; a failed post is one FAILED line and no
merge at that check. A standing request for changes is a floor under the review: it never merges, whatever the review says, until that
person approves or it is dismissed; it is still worked, and once a session's fix passed review `repos` says
"fixed; waiting for <login> to approve or dismiss their review", with no escalation (the reviewer asked, and the
session's note says what changed). Nothing about them
is kept between checks but ids: the newest of each kind. They are read at every check for each pull request that
may be worked, to decide a wake (`seen` on the branch, recorded when a session starts: newer ids, or first sight
with any, wake one), and again right before a merge that would otherwise go ahead, as above; a code fix's review
pass stores the `seen` it was asked with. The review session reads them through `thread`, is told the owner's
definitions (`OBJECTION_LINE`) and answers with one word after its verdict; pass or fail is about the commit
alone. A review that ends with no verdict did not pass, and one that did not pass wakes a working session once per
head (`after_fail`). Every check green, current, `mergeable_state` clean (branch protection met), squash by
sha. Lock files and dependency manifests stay "stop". Its branch is left as it is. A merged code fix is watched
on the default branch like any other and reverted if its tests fail there.

**The limit, and where it ends.** At most `PULL_TRIES` (3) sessions on one branch with no commit from anyone else
in between, counted in `pull-branches.json`, so closing and reopening, a new number or losing `pulls.json` doesn't
reset it; a new commit from anyone else starts the count again (GitHub's own update and the session's own send
are not someone else's). A failed check wakes a session again until those are spent. Nothing waits for someone on
the repo: at the limit, after `REVIEW_TRIES` (3) reviews that did not pass, when a session left a conflict (its
head still conflicts), or when one woken by a review that did not pass sent nothing, `escalate_pull` sends it to
the owner through `hand_over`, what `escalate` does for a stuck issue (labels, `escalate_to`, the Teams message
with title and link only, the same fallback with none set), once per head (`escalated`, and `told`, who it
reached; a new head drops the old Teams entry first). Its status note is one fixed sentence ("its checks still
fail after 3 tries", "it was worked 3 times and is still not ready", "a conflict needs a merge", "a review did
not pass it, and the session woken for that changed nothing", the edited word, a serious objection, the instruction
files, or the lost record), then, from what was
done: "Nothing for you to do: <logins> has (have) been asked to look." when someone was assigned, "Nothing for you
to do: the owner of this watcher has been told." when only a Teams message is on its way, else the stuck issue's
"This waits for the owner to look at it." `repos` says "told <who>", or "nobody could be told: set
escalate_to". Two open pull requests from one branch share its one record (`changed.setdefault`).

**Shared limits and records.** Its sessions share `wakes_per_hour`, `max_sessions` and the waiting order, and a
pull request it is tending counts as work in flight for 14 days (`FLIGHT_DAYS`) from its last session or update.
`state/<repo>/pulls.json` records each open one not merged and why (worked here, and which reason; a draft; from
a fork; not trusted; protected; can't tell; who was told, and why; and each merge rule not met), which `repos` shows under the repo as `pulls`, number and reason only,
and the review asked for each. It is rebuilt at every check, so removing it only asks a review again. A dry run
says what it would do and writes nothing.

## Low-risk merging

`issue.py lowrisk <repo> <pr>` decides from the pull request's changed paths alone, so no model
judges it. Deny wins: any path under workflows, infra, auth, migrations, schemas, secrets,
installers, release or deploy files, or lock files means "stop". Only when every path matches the
allow list (plain text by extension) is it "low-risk". Merging also needs: the repo opted in, all
checks green on the current head, the branch current with the default branch, and an independent
review recorded. The list lives in `support/references/low-risk.md` and in the script.

## Stages

`looking` -> `needs-answer` (a question is waiting) -> `cause-found` -> `fix-ready` (PR linked) ->
`done` | `nothing-wrong` | `stuck`. Labels are `issue-it:<stage>`, plus `needs-human` while it is `stuck`.

## Commands

    /issue-it                     what is open, per repo
    /issue-it watch <owner/repo> [path] [--remote <name>]   start watching a repo (its local checkout)
    /issue-it unwatch <owner/repo>
    /issue-it trust <owner/repo> add|remove|list [login]
    /issue-it set <owner/repo> test_commands "<cmd>" ... | permission restricted|full
    /issue-it set <owner/repo> escalate_to <login> ... | teams_webhook <address>|none
    /issue-it set <owner/repo> members on|off   let organisation members and collaborators open requests
    /issue-it set <owner/repo> pulls on|off     work open pull requests it did not open, nobody here is working on
    /issue-it on | off            the background job (macOS launchd)
    /issue-it poll [--dry-run]    one check now
    /issue-it <issue url or owner/repo#n>   work one issue now, in this session
    /issue-it lessons [list waiting | confirm <id> | ignore <id>]
    /issue-it update              the installer's --check, what is new, the installer, the check again
    /issue-it help

## Not in the first release

GitHub Actions as a runner; Windows scheduling (the installer
works there; the background job is macOS only and says so).
