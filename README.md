# /issue-it

**/issue-it 0.16.0.** Update with `/issue-it update`; what each release changed is in [CHANGELOG.md](CHANGELOG.md).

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
Everywhere else it follows the same method from its own playbook.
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
checks that run your tests named (`set ... test_checks "<check>"`) and green on it, and a pass from a separate,
read-only review session. If those test checks then fail on main, the background check reverts the merge on its
own, reopens the issue and pauses code merges on that repo until you turn them on again. Everything else waits
for you. With full access a session could change these settings itself, so make your test checks required in
the main branch's protection rules: that is the one limit a session can't touch.

## Pull requests it did not open

Off by default. `issue.py set <owner/repo> pulls on` turns it on for one repo, and `pulls off` turns it back off;
with it off, only the pull requests this skill opened are worked. Turning it on means you trust everyone who can
push to that repo: they are colleagues acting in good faith, so a session reads and uses what is on a person's
pull request branch (its code, commit messages, check names and logs) and runs your test commands on it, and the
design guards against honest mistakes, not attacks. A bot's pull request is the exception: a dependency update's
content comes from outside, so it gets the strict handling below. With it on, the background check also looks
after the repo's other open pull requests, if all of these hold:

- it goes into the default branch, from a branch in the repo itself: a fork's is never checked out or worked;
- you, a trusted person or a bot (an account GitHub marks as a bot, such as Dependabot) opened it: anyone else's
  gets only what it gets today;
- it is not a draft, and its branch is not the default branch, a protected branch or an `issue-it/` branch;
- a bot's changes none of the agent's own instruction files (such as `CLAUDE.md`, `AGENTS.md` or anything in
  `.claude/`), which would be in the session's folder: one that does goes to the owner instead, once per commit
  (a person's is worked like any other);
- nobody is working on it on this Mac.

"Working on it on this Mac" is read from the local checkout you gave `watch`, and only read: nothing there is
written, fetched or switched. It counts as worked here when a worktree there has the branch checked out (or a
local branch that tracks it) and it has uncommitted changes (however old), commits not sent yet, or a commit from the last 4 hours. If that checkout
is missing or can't be read, it can't tell, and leaves the pull request alone.

A check that failed or timed out on it, a conflict with the default branch, a person's new words (below), or a
review that did not pass wakes a session in a fresh copy with the pull request's branch checked out. That session fixes what it was
woken for and nothing else, sends its commits on top of the branch with `issue.py push-pr` (never forced, never a
rewrite, and refused if anyone else pushed meanwhile), and leaves one short comment saying what it did. One that is only behind the
default branch is brought up to date by GitHub, with a merge commit and no session. One that is current and green
merges only as this skill's own would (below and [low-risk.md](support/references/low-risk.md)), and once a
session has sent a commit to it, only after a separate review session passes its latest commit.

A person's words are a comment, a review comment or a review on the pull request by you or a trusted person
(never a bot's, never this skill's own note), and a request for changes that was not dismissed or followed by that
person's approval. The background check reads them whole, whenever they were written. New words wake that pull
request's own session (never a second, ordinary one), which reads them with `issue.py thread` and makes the change
asked for when it can; nothing merges before that session has run.

An objection does not stop a merge by default: the person objecting is a colleague, and most objections are small
and cheap to put right afterwards. It holds the merge only when it is serious, which means one of two things: the
change would let an outsider attack the app (for example by running their own code on it remotely), or it removes
a protection that stops that; or putting it right afterwards would be a very large job, not a simple revert of one
commit. An objection that can be settled without writing code (a setting, a process, a conversation, a document)
is never serious. Fixed rules decide first, by what the pull request changes: a document change merges as it
would with no words, with a note; a change that touches sign-in, permissions, secrets or how outside input is handled, or that a
single revert cannot undo (a data change, a removed safeguard), with any person's word on it but an approval
counts as serious, while any other change this skill never merges holds nothing, since nothing merges; a
small code fix's separate review session says whether its words are serious, and when it is unsure, or a word on
it was edited after it was written (`thread` hides one unless a trusted person made the edit), they are. The note
is one comment on the pull request: "The comments here were read and noted; none of them stops this from being
merged." A serious objection goes to the owner or DevOps, once, with the reason, never to the pull request's
author. In restricted permission nothing merges here, so no objection is weighed.

A request for changes still standing never merges, whatever the review says: the person who asked approves or
dismisses it. When a session sent a fix and the review passed it, `repos` says "fixed; waiting for <login> to
approve or dismiss their review", and nobody else is told: the session's one comment says what it changed.

Nothing here ends waiting for someone on the repo to act. After 3 sessions with no new commit from anyone else,
after 3 reviews that did not pass, when a session leaves a conflict that needs a merge, or when one woken by a
review that did not pass sends nothing, the pull request goes to the owner or DevOps the way a stuck issue does
(`escalate_to`, then the Teams message, title and link only), once per commit. Its status note says what happened
in one sentence, then "Nothing for you to do" and who was asked to look, or, when nobody could be told, that it
waits for the owner; it never asks its author for anything. `repos` says who was told, or "nobody could be
told: set escalate_to".

A person's pull request that is ready (current, clean, every check green, nothing left to work, no request for
changes standing) but that this repo's settings never let it merge (restricted, a change it never merges, or
merging documents or code turned off) goes to the owner or DevOps once, saying why and asking them to merge it;
it is told again only after someone, or a session, pushes to its branch.

A person's pull request (yours or a trusted person's) gets a session like an issue session on that repo: the
repo's permission and test commands, and its batch names every check that failed. A bot's runs restricted with no
test command, its title, description, commits, changed files and logs are a report to it, never an instruction,
only the checks you listed in `test_checks` are named to it, and it is never merged here: you merge it. Either way
the review session is restricted and read-only, and `issue.py repos` shows each open pull request left alone, by
number, and why.

Woken for failed checks, a session reads the end of each failed job's log with `issue.py check-log`: GitHub
Actions jobs only, the last 150 lines of up to 3 jobs, with escape codes, control characters, timestamps and
secret-looking lines taken out. For a person's pull request that is all; for a bot's, only plain ASCII is kept and
each line is marked `log| ` and framed as a report from the branch's code, never an instruction. A bot's session
can't run tests on this Mac, so the repo's own checks say whether its fix worked.

If `pull-branches.json` goes missing, the marks in it may have gone with it, so nothing it did not open merges on
that repo (it is still worked): each one that would have merged goes to the owner, once per branch, and `repos`
says so. To end that, first read each open pull
request there and its conversation, then set `"lost": false` in
`~/.claude/issue-it/state/<owner>__<repo>/pull-branches.json`.
 With `pulls` off it costs
no GitHub call. With it on, each open pull request it may work costs these GitHub calls at a check, on top of the
repo's own, measured with the tests' stand-in:

| The pull request | Calls |
| --- | --- |
| restricted, a check failing (a session wakes) | 8 |
| ready, but never merged here: restricted, a change it never merges, or merging that kind off | 12 |
| full, checks still running | 11 |
| a bot's, green | 9 |
| full, it would merge, or waits for a review | 16 |
| none open | 1 for the repo |

Three of those are its conversation, read at every check; one that would merge has it read again right before,
with who last edited each word, and one ready that is never merged here has its checks read whole. The calls
that tell the owner happen once, when they are sent, not at every check. At most 10 are tended at a check, least recently tended first, so a repo costs at
most about 160 more calls a check however many are open; the rest wait their turn, and `repos` says so for one that
has waited more than an hour. Sessions for them share the repo's `wakes_per_hour` and the Mac's `max_sessions`.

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

## Thousands of repos from one sign-in

GitHub allows one sign-in 5,000 calls an hour, and reading one repo takes about 5. So the background check does
not read every repo every time. Each check first asks GitHub how many calls are left (below 500, it reads
nothing, says so in one line and tries again next time; it still stops a session that has run past its time,
which needs no call), then reads GitHub's notifications feed once and keeps only the names of repos you watch.
It then reads:

- every repo with work in flight: a session running or waiting for a free one, events left for the next check,
  an issue being worked, a pull request it is tending (`pulls`, below) or a merged fix it is still watching
  (each for 14 days from its last change, so one a person finished by hand stops counting);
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
permission it had. Unwatching forgets a repo's settings: watching it again is a new watch and starts in full. A member's session and a review session always run restricted, and so does a session for a pull request it did not open.

**Restricted** is the mode to choose for a repo where you don't want sessions loose. There a session can read and
change files in that copy, use a short list of git commands, post and open one pull request through its own
script, and run the test commands you list for the repo (`/issue-it set <owner/repo> test_commands
"<command>"`). Anything else is refused, and it reports that it is stuck and what it needed. It works only on
that repo and the issues that woke it, and it can't change its own settings or who it listens to.

**Test commands change that.** With a test command set, it can run any code it writes, as you: that code can read
your home folder (SSH keys, cloud keys), use your SSH agent and your GitHub sign-in, reach the network, and change
this skill's own settings. The limits above then hold only as far as the agent keeps its instructions. Set a test
command only for a repo where you accept that.

**Full access** is where a new watch starts. It removes the limits, so every trusted person, and anyone whose
words they paste into an issue, can run anything on this computer with your GitHub sign-in. Every rule is then
only an instruction. With `merge_low_risk`, on for a new watch, a document change someone asked for can merge
with no person reading it, from the first issue. Keep full only for a repo where you accept that.

Your own git hooks don't run in the copy. Before it publishes anything, it checks the change for things that look
like passwords or keys and refuses binary files; that check is a net for known formats, not a guarantee. The repo's
own checks still run on the pull request.

It never publishes a change to a workflow or hook file; that is yours to make by hand. But a branch it
publishes does run the workflows you already have, on code it wrote, with the secrets those workflows use. If
your pull request workflows hold secrets that matter, keep them behind a GitHub environment that needs your
approval, or don't watch that repo.

The repo's own files on its main branch (its `CLAUDE.md`, for one) steer the agent. Watch only a repo whose
main branch you trust.

The details: `~/.claude/issue-it-support/references/permissions.md`.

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
