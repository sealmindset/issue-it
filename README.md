# /issue-it

**/issue-it 0.17.0.** Update with `/issue-it update`; what each release changed is in [CHANGELOG.md](CHANGELOG.md).

A Claude Code skill that looks after the issues on your GitHub repos, up to the point where you decide.

## What it does

For each new problem reported on a repo you watch, it:

1. Reads the issue.
2. Finds the cause, and proves it before changing anything.
3. Lists the other forms the same problem can take.
4. Writes a fix on a new branch, with a test that fails first for each form.
5. Has a separate reviewer try to break the fix, up to three rounds.
6. Opens a pull request that links the issue.
7. Tells you, and stops. After three failed attempts it stops and says it is stuck.

Where `/resolve-it` is installed and the repo has full permission, it runs it (and `/debug-it` through it).
Everywhere else it follows the same method from the one page every woken session is given,
[session.md](support/references/session.md); a review session gets [review.md](support/references/review.md).
With several issues at once, it finds their causes side by side and changes files one issue at a time.

Not every issue is a bug. A question, or a request for plain information, gets a short answer from what the repo
holds: never a guess, never a secret. A change request (something new, or a change to how something works or to a
document) is built the same way, test-first, up to a pull request. It merges by itself only under the rules a fix
has (below); anything else waits for you. An admin
request (who has access, a permission, a repo, a secret, a branch rule, a setting, or this skill's own settings)
changes nothing: it checks what it can and hands the issue to you with a brief (who asks, exactly what would
change, the reason, what it checked, anything unusual, your choices).

It learns from what you accept and reject, and keeps those lessons on your computer.

Every comment and pull request it writes ends with a small "Written by /issue-it X.Y.Z" line, so whoever reads it
can tell which version, and so which rules, wrote it.

## Install

macOS or Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/sealmindset/issue-it/main/install.sh | bash
```

Or from a clone: `bash install.sh`. Windows (PowerShell): `.\install.ps1`.

It puts the command in `~/.claude/commands/issue-it.md` and its support files in `~/.claude/issue-it-support/`.
It does not turn anything on. Restart Claude Code afterwards.

It needs git 2.28 or newer to publish a fix: with an older git, `push` prints a FAILED line and publishes
nothing. Git 2.38 or newer is needed for git to refuse a folder made to look like a bare repo; an older git
ignores that setting, and `issue.py`'s `commit`, `test`, `push` and `pr` still run only from a copy's top folder.

## First use

In Claude Code:

```
/issue-it watch <owner/repo>
/issue-it on
```

The first says which repo to watch. If your checkout's `origin` is a mirror and the repo itself is on another
remote, add `--remote <name>`; that remote can be on github.com or a GitHub Enterprise host (sign `gh` in to it
first: `gh auth login --hostname <host>`). Nothing syncs or changes your `origin`. The second starts the background check. Until you run it, nothing runs on
its own. The background job works on macOS only for now.

## Who it listens to

You (whoever is signed in to GitHub on the computer it runs on), plus any people you add. On a repo you
don't own, it names the owners and asks whether to listen to them too: saying yes lets them set an agent to
work on your computer by opening an issue. Everyone else gets a label,
`issue-it:needs-owner`, and nothing more: no comment, and their text is never read by the model. If it can't
work out who is trusted, it does nothing and says so.

One exception, off until you turn it on per repo: `issue.py set <owner/repo> members on --i-understand` lets
anyone GitHub lists as a member of the repo's organisation, or as a collaborator on it, open a request, and
their own later comments on it reach the session too. Their session runs restricted with no test command, whatever the repo allows; their words are a report, never an
instruction; and a trusted person merges what it opens. Membership is asked on GitHub at every check for the
event that would wake a session, and again whenever a session reads the thread; when GitHub's answer is unclear
the event waits and their words stay hidden.
Their text is shown only inside the restricted session started for it. There is no separate limit for members:
they share the repo's hourly wakes with everyone else, and a busy hour only delays their issues. Without the flag
it prints the warning and changes nothing; `issue.py set <owner/repo> members off` turns it off again.

## How far it goes

It opens one pull request per issue. Unless you let small code fixes merge (below), a code change stops there,
for you. While the pull request waits, it keeps
it current: when the
default branch moves, GitHub rebases it, and if the two conflict, a session redoes the fix on the new default
branch. Its instructions say never to deploy, release or run a data
operation, whatever a project's own rules allow. In restricted mode (below) it also has no command that could;
with full access, those instructions are all that stops it.

The background check merges low-risk fixes by itself (a document change someone asked for too): a newly watched repo allows it
(`merge_low_risk`; `issue.py set <owner/repo> merge_low_risk off` keeps every merge for yourself). Low-risk means documents only (`.md`,
`.markdown`, `.rst`), and never a file that instructs an agent, such as `CLAUDE.md`. It also needs the repo
in full access (below; a new watch starts there), a passed independent review, the branch current with main,
every check green, and every branch protection rule met; see [low-risk.md](support/references/low-risk.md).

A small code fix, or a small code change someone asked for, can merge on its own too, on a repo where you turn it on:
`issue.py set <owner/repo> merge_code_fixes on --i-understand`. Without the flag it says what that allows and
changes nothing. It's off for every repo until you do. A code fix here means:
at most 5 source files and 100 changed lines, in Python, JavaScript, TypeScript or Go, with a test added
or changed, no new source file, no dependency file, no payment, admin, auth or SQL path, and no added line that
starts a process, reaches the network, runs text as code, deserializes or deletes files. It also needs the CI
checks that run your tests named (`set ... test_checks "<check>"`) and green on it, and a pass from a separate
review session, which changes no code and publishes nothing: it writes only its reason. If those test checks then
fail on main, the background check reverts the merge on its own, reopens the issue and pauses code merges on that
repo until you turn them on again. Everything else waits for you. With full access a session could change these
settings itself, so make your test checks required in the main branch's protection rules: that is the one limit a
session can't touch.

## How many run at once

One Mac serves every repo you watch, so the background check counts the sessions running across all of them.
The most at once is `max_sessions`: by default the larger of 4 and half this Mac's processor cores. To set it,
put a whole number in `settings` in `~/.claude/issue-it/config.json`, as for `wakes_per_hour`; there is no
command for either. At the limit a repo's new events wait, unhandled, for a free session: nothing is labelled,
dropped or handed to a person, and the check prints a line ending "wait for a free one". The limit only delays.

Repos that wait go first at the next check: those holding a trusted person's event, oldest wait first, then
those holding only members' events, then the rest in alphabetical order. Each repo also keeps its own cap,
`wakes_per_hour` (default 6): that one stops a single repo from starting session after session, and
`max_sessions` stops the Mac from running too many at once. `issue.py repos` shows the limit in force, how many
sessions are running, and which repos wait and since when.

A woken session's model is `settings.model`, unset by default: the default model can change without notice.
Pin or clear it with `issue.py model <id>|none`; `watch` and `repos` show which model is pinned, or the
warning when none is.

## Thousands of repos from one sign-in

GitHub allows one sign-in 5,000 calls an hour, and reading one repo takes about 5. So the background check does
not read every repo every time. Each check first asks GitHub how many calls are left (below 500, it reads
nothing, says so in one line and tries again next time; it still stops a session that has run past its time,
which needs no call), then reads GitHub's notifications feed once and keeps only the names of repos you watch.
It then reads:

- every repo with work in flight: a session running or waiting for a free one, events left for the next check,
  an issue being worked or a merged fix it is still watching (each for 14 days from its last change, so one a
  person finished by hand stops counting);
- every repo the feed named;
- the rest in turn, least recently read first, until `reads_per_poll` repos (default 40) have been read in all,
  and never fewer than 5 of them, however many repos have news or work in flight. When those alone pass
  `reads_per_poll`, the check says so in one line.

With 40 or fewer repos, every repo is still read at every check, as before. With 2,000, a quiet repo is read in
turn about every 4 hours when nothing else is in flight, and more slowly as more repos have news or work in
flight: about every 8 hours with 20 of them, and at worst, with 35 or more, 5 a check, so about every 33 hours.
A repo with news is usually read at the next check. The turn is there because GitHub sends no notification for
what your own sign-in does, a repo can be unsubscribed, and the feed can be late. To change the number, put a
whole number in `settings` in `config.json`, as for `max_sessions`.

The feed only covers repos your sign-in watches on GitHub. `watch` makes it watch the repo, and the check does it
once for a repo watched before 0.15.0 (after a failure, it tries again a day later). Watching a repo subscribes
your GitHub account to it, so GitHub emails that account for every issue, comment and pull request there unless
email is turned off in its notification settings (on GitHub: Settings, Notifications, Watching). `unwatch` does not
unsubscribe the account on GitHub: to stop the emails for that repo, unwatch it on GitHub too. The check reads only
each notification's repo name, never its title, and marks nothing read. `issue.py repos` shows `checks`: the
setting, how many repos are watched, how many the last check read, and when the feed was last read.

## When it needs you

When a session is stuck, or a choice is yours, it hands the issue to a person. It posts a short brief (what it
found, what it would do, why it stopped, the choices), labels the issue `needs-human`, assigns the people you
named and marks it stuck. Name them with `issue.py set <owner/repo> escalate_to <login> ...`; with nobody named it
assigns nobody, and the issue says it waits for you. The `needs-human` label comes off when the issue moves on.

It can also tell a Teams channel: `issue.py set <owner/repo> teams_webhook <address>` (an older connector address
ending `webhook.office.com`, or a Workflows address). The address is a secret and stays in your settings on this
computer: nothing prints or logs it, and it refuses to post text that holds it as written (a net, not a wall). The message holds the repo, the issue's title and its link, never the
issue's text. The background check sends it, not the session, up to one check interval after the issue gets
stuck, and not at all while the background check is off (`/issue-it poll` sends it by hand). A failed send is
tried again at each check, up to 12 times.

## What it can do on your computer

Each job runs in a fresh copy of the repo's main branch, cloned from GitHub, never in your own working folder.
Your local branches, stashes and unpushed work are not in the copy, and nothing done there can change your
branches.

A newly watched repo starts in full permission (below). Setting it either way is one command with no extra
step: `issue.py set <owner/repo> permission restricted`, or `full`. A repo watched before 0.13.0 keeps the
permission it had. Unwatching forgets a repo's settings: watching it again is a new watch and starts in full. A member's session and a review session always run restricted.

**Restricted** is the mode to choose for a repo where you don't want sessions loose. There a session can read and change
files in that copy, use a short list of git commands (a diff and staging go through its own script, which takes only a
short list of options and refuses any path outside the copy), post and open one pull request through its own script (the
text from a file it writes in its copy, never from a redirect), and run the test commands you list for the repo
(`/issue-it set <owner/repo> test_commands "<command>"`). Anything else is refused, and it reports that it is stuck and
what it needed. It works only on that repo and the issues that woke it, and it can't change its own settings or who it
listens to.

**Test commands change that.** With a test command set, it can run any code it writes, as you: that code can read
your home folder (SSH keys, cloud keys), use your SSH agent and your GitHub sign-in, reach the network, and change
this skill's own settings. The limits above then hold only as far as the agent keeps its instructions. Set a test
command only for a repo where you accept that.

**Full access** is where a new watch starts. It removes the limits, so every trusted person, and anyone whose
words they paste into an issue, can run anything on this computer with your GitHub sign-in. Every rule is then
only an instruction. With `merge_low_risk`, on for a new watch, a document change someone asked for can merge
with no person reading it, from the first issue. Keep full only for a repo where you accept that.

Your own git hooks don't run in the copy. Before it publishes anything, it checks the change for things that look
like passwords or keys and refuses binary files and UTF-16 text (an edit to a UTF-16 file is yours to make by
hand); that check is a net for known formats, not a guarantee. The repo's own checks still run on the pull request.

It never publishes a change to a workflow or hook file; that is yours to make by hand. But a branch it
publishes does run the workflows you already have, on code it wrote, with the secrets those workflows use. If
your pull request workflows hold secrets that matter, keep them behind a GitHub environment that needs your
approval, or don't watch that repo.

The repo's own files on its main branch (its `CLAUDE.md`, for one) steer the agent. Watch only a repo whose
main branch you trust.

The details: `~/.claude/issue-it-support/references/permissions.md`.

## Rehearse before you turn something on

`issue.py poll --rehearse` wakes real sessions the same way the next real check would, except a repo whose last
real session's record is still there: that repo is not touched at all, and the poll prints
`REHEARSAL: <owner>/<repo>: a real session's record is left for the real check` for it instead. For the rest,
nothing it does reaches GitHub, a git remote or Teams: every comment, label, push, pull request, merge,
revert, Teams message and subscribe prints a line starting `REHEARSAL:` that says what it would do
(`REHEARSAL: would ...`, or, for most of the poll's lines, `REHEARSAL: <owner>/<repo>: would ...`) instead of
happening. A rehearsal handles nothing: it reads and works through the same events a real check would, but it
saves no change to what has been handled, so the next real check sees and works the same events over again, for
real. A rehearsal's sessions still count toward `wakes_per_hour`, the same as a real session's would.

To see what a setting change would do (`merge_code_fixes on`, `merge_low_risk on`, a newly watched repo) before
it can touch anything: first turn the background check off (`/issue-it off`). (`watch` itself already subscribes
this GitHub sign-in to the repo on GitHub before any rehearsal runs; nothing else about a newly watched repo is
touched yet.) Wait for any running session to end, then run one real `/issue-it poll` with the setting still as
it was. If that poll wakes a session, wait for it to end and run `/issue-it poll` again, still with the setting
unchanged, until a poll wakes nothing (this clears any session record left from before, for real). Then turn the
setting on, run `/issue-it poll --rehearse`, and read the newest
`~/.claude/issue-it/state/<owner>__<repo>/session-*.out`: the real polls just above also write one of these, so
an older file there is not the rehearsal's. If a rehearsal prints
`REHEARSAL: <owner>/<repo>: a real session's record is left for the real check`, set the setting back before you
run any real poll. Then go back to the wait for a running session to end, and run a real poll again before you
turn the setting on. Once you have seen enough, set the setting back to what you want and turn the background
check back on (`/issue-it on`).

A session woken this way is told it is rehearsing, and that the rule holds only for `issue.py` and `lessons.py`: it
must not call `gh` or `git push` itself.

A rehearsal session cannot take a new fix past `ready`: `push` and `pr` record nothing under rehearsal, so the
merge rehearsal above covers only pull requests already open on GitHub, not a fix the rehearsal session makes.
With two ready low-risk pull requests in one repo, a rehearsal (like a dry run) says both would merge, while the
real check merges one and the other waits for a later check, because the default branch moved.

A rehearsal saves no members record, so a rehearsal session woken for a member's issue that no real poll has
recorded yet is told its text is hidden (as for someone not trusted); a rehearsal shows that a member's event
wakes a session, not what that session does with the text. A record a real poll wrote earlier stays, and a
rehearsal session for that issue does read the member's text.

## Where your data lives

On your computer, in `~/.claude/issue-it/`: your settings, its notes on what it is working on, and its lessons.
None of it goes in a repo. The installer never reads, changes or removes that folder.

## Update

Type `/issue-it update` in Claude Code. It checks, shows what is new, installs, and checks again. Or run the
installer again. If you edited an installed file, the installer names it and leaves it alone; `--overwrite`
replaces it.

## Uninstall

By hand:

```bash
rm ~/.claude/commands/issue-it.md
rm -r ~/.claude/issue-it-support
```

If you turned the background job on, run `/issue-it off` first. Your data in `~/.claude/issue-it/` stays until
you delete it yourself.

## Tests

`bash tests/test-install.sh` and `bash tests/test-version.sh`
