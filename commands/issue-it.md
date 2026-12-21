---
name: issue-it
description: "Work GitHub issues on the repos you watch, from your own Mac. A background job checks GitHub every few minutes; when a trusted person opens an issue or comments on one, it wakes a Claude Code session in a fresh copy of that repo. The session asks a short question if it needs one, finds the cause, fixes it test-first, opens a pull request that says 'Fixes #n', and reports back on the issue in plain words. It stops at the open pull request. People you don't trust never reach the model, unless you let an organisation's members and a repo's collaborators in for that repo. Use when the user runs /issue-it, or asks to watch a repo's issues, to trust someone on a repo, to turn the issue watcher on or off, or to work one GitHub issue now."
argument-hint: "[watch <owner/repo> [path] [--remote <name>] | unwatch <owner/repo> | trust <owner/repo> add|remove|list [login] | set <owner/repo> test_commands|test_checks|permission|merge_code_fixes|merge_low_risk|members|escalate_to|teams_webhook ... | model <id>|none | on | off | poll [--dry-run | --rehearse] | <issue url or owner/repo#n> | lessons [list waiting | confirm <id> | ignore <id>] | update | help]"
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - Glob
  - Grep
  - AskUserQuestion
  - Agent
  - Skill
---

# /issue-it

Your GitHub issues as an inbox. Trusted people open an issue; a session on this Mac looks into it, answers it or
builds it up to a pull request, and tells them what happened on the issue.

`S=~/.claude/issue-it-support/scripts`. Your own data (watched repos, who you trust, lessons) is in
`~/.claude/issue-it/` and never leaves this Mac. What a woken session may do: `~/.claude/issue-it-support/references/permissions.md`.

**Every run opens with its version.** Read `~/.claude/issue-it-support/VERSION` first, and start the first line of
every run with `/issue-it X.Y.Z` (`version unknown` when the file cannot be read, never a guess): each route below
and `update` (which then says the version before and after). `help` shows its own line.

## help

**When the input is exactly `help` (any case), `--help` or `-h`: show the line and the table below as they are, and do nothing else.**

**/issue-it 0.17.0.** `/issue-it update` checks for a newer one. What each release changed:
https://github.com/sealmindset/issue-it/blob/main/CHANGELOG.md

| You type | What happens |
|---|---|
| `/issue-it` | What is open, per repo |
| `/issue-it watch <owner/repo> [path]` | Start watching a repo. `path` is your local checkout (default: this folder) |
| `/issue-it watch <owner/repo> [path] --remote <name>` | Watch it through another remote of that checkout, when `origin` is something else (a mirror). The remote may be on github.com or a GitHub Enterprise host |
| `/issue-it unwatch <owner/repo>` | Stop watching it |
| `/issue-it trust <owner/repo> add\|remove <login>` | Trust someone on that repo, or stop trusting them |
| `/issue-it trust <owner/repo> list` | Everyone trusted on that repo, and why |
| `/issue-it set <owner/repo> test_commands "<cmd>" ...` | The test commands a session may run there (for example `"npm test"`) |
| `/issue-it set <owner/repo> permission restricted\|full` | How much a session may do there (a newly watched repo starts in full) |
| `/issue-it set <owner/repo> test_checks "<check>" ...` | The CI checks that run the tests there. A code fix merges only when each is green |
| `/issue-it set <owner/repo> merge_code_fixes on\|off` | Let the background check merge small, tested code fixes, and small, tested changes someone asked for, there (off by default). Turning it on asks you first |
| `/issue-it set <owner/repo> merge_low_risk on\|off` | Let the background check merge low-risk documents there, in full permission only (on for a newly watched repo) |
| `/issue-it set <owner/repo> members on\|off` | Let members of the repo's organisation, and collaborators on it, open requests there: their session runs restricted with no test command, and a trusted person merges what it opens (off by default). Turning it on asks you first |
| `/issue-it set <owner/repo> escalate_to <login> ...` | Who a stuck issue there is assigned to (no logins: nobody) |
| `/issue-it set <owner/repo> teams_webhook <address>\|none` | The Teams address the background check tells when an issue there is stuck. It stays on this Mac |
| `/issue-it model <id>\|none` | Pin the model woken sessions use, or remove the pin (unset: the default model can change without notice) |
| `/issue-it on` / `off` | Turn the background check on or off (macOS only) |
| `/issue-it poll [--dry-run \| --rehearse]` | Check GitHub once now. `--dry-run` says what it would do and does nothing; `--rehearse` wakes real sessions but nothing issue.py does reaches GitHub, a git remote or Teams |
| `/issue-it <issue link or owner/repo#n>` | Work one issue now, in this session |
| `/issue-it lessons [list waiting \| confirm <id> \| ignore <id>]` | The lessons it has learned, for you to keep or drop |
| `/issue-it update` | Update this skill and do nothing else |
| `/issue-it help` | This table |

## update

**Before anything else: when the input is exactly `update` (any case), update the skill and do nothing else.**

1. Check. It changes nothing: `bash ~/.claude/issue-it-support/install.sh --check; echo "check_exit=$?"`
2. Act on `check_exit`, never on your own reading of version numbers:
   - **0**: up to date. Give the line it printed. Stop.
   - **1**: the check could not be made. Say so, with the line it printed. Never say "up to date". Stop.
   - **2**: an update is there. Show what it printed, then what is new from the newest entries of the
     `CHANGELOG.md` it names. Run the installer with no arguments.
3. If the installer refuses because you changed an installed file by hand, show the files it named and ask (one
   select): keep them and stay on this version, or replace them. Never pass an overwrite flag without that pick.
4. Run the check again. Only exit 0 is success; if it still reports a difference, say so.
5. Say the version before and after, from the installer's line (`Installed /issue-it <before> -> <after>`), and to
   restart Claude Code. Stop.

## The routes

Each runs `python3 $S/issue.py ...` or `python3 $S/lessons.py ...`. Pass on every line that says FAILED, in plain words.

- **Nothing typed**: `issue.py problem list`, `issue.py repos` and `issue.py schedule status`. Show, per repo, each
  issue being worked and its stage in plain words, and whether the background check is on.
  In the `repos` output, `sessions` is not a repo: it holds how many sessions run at once, the most allowed,
  and which repos wait for a free one. Say which repos wait, if any; nothing is needed from the owner.
  `checks` is not a repo either: the `reads_per_poll` setting, how many repos are watched, how many the last
  check read (it can be more than the setting; the rule is in the README, "Thousands of repos from one sign-in"),
  and when GitHub's notifications feed was last read (null until every host's feed has been read).
  `model` is not a repo either: say which model sessions use, or pass on its warning word for word when none is
  pinned.
- **watch**: run `issue.py watch <owner/repo> [path] [--remote <name>]`. Always pass on the line it prints about the repo's own files
  steering the agent.
  - Exit 0: say it is watching, the permission its `watching ...` line names, and the main things that wake
    one from now on: a new issue from a trusted person, a comment from one on an issue or pull request a trusted
    person opened, and a failed scheduled run on the default branch. Nothing from before the watch is replayed.
    Say too that GitHub will now email the account for every issue, comment and pull request on the repo unless
    email is turned off in its notification settings (on GitHub: Settings, Notifications, Watching).
    The full list is the "What wakes it" row of `docs/DESIGN.md` in this skill's repo. On a restricted repo, offer
    `set ... test_commands` so a session can run the tests. With none set there, it prints that no test command
    is set and what it found in the checkout (`python3 -m pytest`, `npm test`, `make test`), or that it found
    none: pass that on with the `set` line it prints. It never sets one; never set one for them either.
    Pass on, word for word, the line after the `watching ...` line: which model sessions use, or the warning when
    none is pinned.
  - Exit 1 with "is not yours": show the names it printed and its sentence "These people will be able to set an
    agent to work on this computer by opening an issue". Ask with one select: **Listen to me only** (recommended) or **Listen to
    the owners too** (you are always trusted, and you can add people later). Run `watch` again with `--no-trust-owner` or
    `--trust-owner` to match. Never pick for them.
  - Exit 1 with "is not a copy of": that remote of the folder (origin unless `--remote` named another) is another
    repo, or the remote doesn't exist. Ask which folder holds this repo, or which of its remotes names it
    (`git remote -v` there). Watching again keeps the remote it was given; `--remote origin` goes back to origin.
  - Exit 1 with "was watched on": the remote names the repo on another host than before. issue-it never moves a
    repo between hosts. Say what it printed: people are trusted by their id, which differs between hosts, and its
    memory of the old host stays. Starting over is the owner's, by hand, as the message says, once no session is
    running for the repo. Never do it for them.
  - Exit 1 with "not signed in to": nothing was sent to that host. Pass on both cases it names: an Enterprise host
    needs `gh auth login --hostname <host>`; a mirror needs `--remote` naming the remote that holds the repo.
  - Exit 1 with "watch again to accept": something about the repo, its owner or a trusted login changed on
    GitHub. Show what changed. Only if the owner says it is expected, run `watch` again.
- **poll notices**: a line with "notice" names a new organisation owner who is not trusted yet. Pass it on; running
  `watch` again trusts them.
- **unwatch**, **trust**: run it and say the result in one line; for `unwatch`, add: `unwatch` does not unsubscribe
  the account on GitHub: to stop the emails for that repo, unwatch it on GitHub too. For `trust list`, show each
  name with why: you, owner, or added.
- **set test_commands**: run it with each command quoted whole. On a restricted repo, pass on what it prints: with a test
  command set, a session there can run any code it writes. On a full repo, say the commands set in one line.
  Cleared (no commands) on a restricted repo, it prints what `watch` prints about no test command: pass that on.
- **set test_checks**: run it with each check name quoted whole. Say to name only checks that run the tests: a
  code fix merges on their green, and a secret scan or a lint check proves nothing about the tests. They must also
  run on pushes to the default branch, where a merged fix is watched, and are best made required in its branch
  protection.
- **set merge_code_fixes on**: run `issue.py set <repo> merge_code_fixes on`. It changes nothing and prints a
  warning. Show it, and say what it allows, in plain words: a small code fix, or a small change a trusted person asked for, with its test
  (`references/low-risk.md`), reviewed by a separate session that changes no code and publishes nothing (it writes
  only its reason), merged with nobody reading it, and reverted with code merges paused if its test checks then fail
  on the default branch. Ask with one select: **Keep code fixes for me** or **Merge code fixes**. Only on
  **Merge code fixes** run it again with `--i-understand`. Never add that flag yourself. Pass on the line it prints:
  it says whether code fixes merge from the next check or nothing happens until the repo has full permission.
  Running it also ends a pause after a revert; say so when there was one. `off` needs no question and no flag.
- **set merge_low_risk on|off**: run it and pass on the line it prints. `off` keeps every merge for the owner.
  `on` says whether low-risk documents merge from the next check or nothing happens until the repo has full
  permission.
- **set members on**: run `issue.py set <repo> members on`. It changes nothing and prints a warning. Show it, and
  say what it allows, in plain words: anyone GitHub lists as a member of the repo's organisation, or as a
  collaborator on it, can wake a session by opening an issue (no separate limit: they share the repo's
  `wakes_per_hour`, so a busy hour only delays them); that session runs restricted with no test command, their words are a report, and a trusted person merges
  what it opens. Ask with one select: **Keep members out** or **Let members in**. Only on **Let members in** run it
  again with `--i-understand`. Never add that flag yourself. Pass on the line it prints. `off` needs no question and
  no flag.
- **set escalate_to**: run it with the logins as given, without `@`, and pass on the line it prints.
- **set teams_webhook**: run it with the address, or `none`, and pass on the line it prints. Say the address is a
  secret that stays on this Mac: never printed, logged or posted. Only the background check sends to it, the
  issue's title and link only, up to one check after an issue gets stuck. Never repeat the address back.
- **set permission**: run `issue.py set <repo> permission full|restricted` and say the result in one line.
  What each means is in `permissions.md`. `restricted` on a repo with no test command also prints what `watch`
  prints about that: pass it on.
- **model**: run `issue.py model <id>|none` (global, not per repo) and pass on the line it prints: which model
  sessions now use from the next wake, or its warning when none is pinned.
- **on** / **off**: `issue.py schedule on|off`. On anything but macOS, pass on that it is macOS only and say
  `/issue-it poll` works by hand.
- **poll**: `issue.py poll [--dry-run | --rehearse]`.
  A line ending "wait for a free one" is normal: those events start at a later check; nothing is needed from you.
- **An issue link or `owner/repo#n`**: the repo must be watched (if not, offer `watch`). Read
  `~/.claude/issue-it-support/references/session.md`, the page a woken session follows, and follow it in this
  session, with the same never-rules: sort the issue, then work it as the page says. Where the page speaks of your
  prompt, the issue is the one typed here, and its `issue.py` and `lessons.py` are `python3 $S/issue.py` and
  `python3 $S/lessons.py`.
  An issue a member opened shows no text here: `issue.py thread` prints a member's words only inside the
  restricted session the background check starts for it. Say so: the background check works it, and while
  `members` is on a trusted person's comment on the issue wakes it.
- **lessons**: `lessons.py list waiting`, `confirm <id>`, `ignore <id>`. Show each waiting lesson's `plain` and
  `next_time` so the owner can judge it without opening anything else.
- **Anything else**: show the help table. Never guess at a command.
