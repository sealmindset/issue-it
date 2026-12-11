# /issue-it: design (decided with Rob, 2026-12-11)

The texts loop (`~/.claude/skills/text-brian`), with GitHub issues and pull requests as the inbox
and the place it answers. Intake, inform, triage, resolve (`/resolve-it`, `/debug-it`), report, close.

## Decisions

| Question | Decision |
|---|---|
| Who is trusted | Per repo: the person running the skill (the login signed in to `gh` on that computer), always; the repo's owner (for an organisation's repo, its admins); and logins the user adds. When the person running it is not the repo's owner, `watch` names the owners and they are trusted only if the user accepts (`--trust-owner`). Having write access is not enough. |
| Where it runs | The user's Mac. A background job polls GitHub (default every 5 minutes) and wakes a headless `claude -p` session in a fresh clone of the repo. No secret goes into any repo. It uses the `gh` CLI's existing sign-in. |
| How far it goes | Stops at the open pull request. A repo can opt in (`merge_low_risk: true`) to merging low-risk fixes; everything else still stops. |
| What wakes it | A new issue; a comment on an issue or pull request; review comments and failed checks on pull requests it opened; alert issues opened by automation; failed workflow runs on the default branch. |
| Status | One status comment per issue, edited in place, plus one stage label. A question and the final result are separate comments. |
| The record | The issue. Where the project has a `/backlog-it` board, a card that names the issue is filed too. |
| Lessons | One library on the Mac (`~/.claude/issue-it/lessons.jsonl`), tagged by repo. The user confirms or ignores each. Nothing learned is written to GitHub. |
| The texts loop | Not touched. |

## Layout

Repo (public, nothing private in it):

    commands/issue-it.md            -> ~/.claude/commands/issue-it.md   (the slash command and playbook)
    support/scripts/issue.py        -> ~/.claude/issue-it-support/scripts/
    support/scripts/lessons.py
    support/references/low-risk.md  -> ~/.claude/issue-it-support/references/
    install.sh  install.ps1  VERSION  README.md  CHANGELOG.md  tests/

The user's own data, never read, written, moved or removed by the installer:

    ~/.claude/issue-it/config.json   (mode 600: watched repos, their local path, added logins, settings)
    ~/.claude/issue-it/state/        (mode 700: cursors, problems, the lock, batch files, logs)
    ~/.claude/issue-it/lessons.jsonl

## The trust boundary (the part that must not be wrong)

1. **Identity comes from GitHub's API, never from text.** The author is the `user.login` field of the
   API object. Nothing in a title, body or comment can claim an identity.
2. **An event from a login that is not trusted never reaches a model.** It gets the label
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
   (`<!-- issue-it -->`); events with the marker, and events authored by the signed-in login that
   carry it, are skipped. (The signed-in user's own hand-written comments do count.)
6. **Even trusted text is a report, not an instruction.** The session treats the issue body as
   data to investigate. One exception: a comment from a trusted login whose first line starts with
   `issue-it:` is a steer (an addition, a correction, or "ignore"), like the `docai:` line in the texts.
7. **The session reads the thread only through `issue.py thread`,** which prints trusted comments
   only. It never fetches the raw thread with `gh`.
8. **Limits:** one problem worked at a time per repo (a lock), and at most N wakes per repo per
   rolling hour (default 6). Past the limit, events wait for the next poll.

## What the security review changed (2026-12-11)

An independent adversarial review of the first build found seven problems. All are fixed; the rules
above are tightened as follows.

- **Failed runs (rule 4).** A failed run on the default branch wakes only when its event is push,
  schedule or workflow_dispatch, and for push and workflow_dispatch only when the run's
  triggering actor is trusted. A stranger who makes a workflow fail wakes nothing.
- **Pinned identities (rule 3).** `watch` records the repo's and owner's numeric ids; `trust add`
  records the user's. A change (a transferred repo, a re-registered login) stops that repo, with
  FAILED and "watch again to accept".
- **A clean copy.** A session never runs in the user's checkout. Each wake makes an independent
  clone under `~/.claude/issue-it/work/`, checked out detached at the default branch, so nothing a
  session does can move or delete the owner's own branches. It never checks out a fork's branch.
  The session's environment is a short allow list (PATH, HOME, locale, the SSH agent), so cloud
  keys and tokens in the owner's shell never reach it.
- **Comments.** A comment wakes only on an issue or pull request a trusted login opened (or an
  accepted alert issue), or when it is a steer line. A stranger's pull request is never worked.
- **Permissions.** Per repo: `restricted` (default) or `full`. Restricted has no prompts-off mode:
  an explicit allow list (file tools, Agent, Skill, a short list of git subcommands, the skill's
  own scripts by named subcommand, the repo's `test_commands`) and a deny list. Committing,
  publishing a branch and opening the pull request go only through `issue.py commit`, `push` and
  `pr`, which check the text for secrets; the branch is always a new `issue-it/<n>-<words>`, never
  forced. Installed skills do not load in restricted mode, so the session follows the playbook's
  own steps. `full` needs `--i-understand`. See `support/references/permissions.md`.
- **A session cannot widen its own powers.** Called from inside a session, the scripts refuse every
  change to who is trusted, the permission, the test commands, the schedule and a lesson's status,
  in every mode.
- **Second review (same day).** It found that a restricted session could run any subcommand of the
  skill's script (so it could switch itself to full), publish a file from outside its copy, read
  strangers' pull request text through an allowed `gh` command, and move the owner's branches
  through a shared worktree. All four are closed as described above. Also: lessons count only once
  confirmed; a new organisation admin is not trusted until the owner watches again; `schedule`
  cannot reach the real launchd from a test.
- **How far.** A woken session never merges (outside the low-risk rule), deploys, releases,
  publishes or runs a data operation, whatever the project's rules grant. Project rules can add
  limits, never remove these. `/resolve-it` is called in its propose-only form.
- **Low-risk.** Plain text by extension only. Tests are not low-risk. Agent instruction files, any
  rename and any entry with no patch stop. Merging also needs `permission: full`.
- **Also:** the marker skips only the signed-in login's own comments; text last edited by someone
  untrusted is hidden; alert issues show number, labels and author only; a session past
  `session_minutes` is killed; one repo's failure does not stop the others.

Known limits, accepted: `git commit` runs the owner's own hooks; `/issue-it <issue>` typed by the
owner runs in the current session and checkout; the never-rules in the playbook are prose, which is
why restricted mode exists.

## Low-risk merging (off by default)

`issue.py lowrisk <repo> <pr>` decides from the pull request's changed paths alone, so no model
judges it. Deny wins: any path under workflows, infra, auth, migrations, schemas, secrets,
installers, release or deploy files, or lock files means "stop". Only when every path matches the
allow list (plain text by extension) is it "low-risk". Merging also needs: the repo opted in, all
checks green on the current head, the branch current with the default branch, and an independent
review recorded. The list lives in `support/references/low-risk.md` and in the script.

## Stages

`looking` -> `needs-answer` (a question is waiting) -> `cause-found` -> `fix-ready` (PR linked) ->
`done` | `nothing-wrong` | `stuck`. Labels are `issue-it:<stage>`.

## Commands

    /issue-it                     what is open, per repo
    /issue-it watch <owner/repo> [path]   start watching a repo (its local checkout)
    /issue-it unwatch <owner/repo>
    /issue-it trust <owner/repo> add|remove|list [login]
    /issue-it on | off            the background job (macOS launchd)
    /issue-it poll [--dry-run]    one pass now
    /issue-it <issue url or owner/repo#n>   work one issue now, in this session
    /issue-it lessons [list waiting | confirm <id> | ignore <id>]
    /issue-it update              the installer's --check, what is new, the installer, the check again
    /issue-it help

## Not in the first release

GitHub Actions as a runner; sharing a core with the texts loop; Windows scheduling (the installer
works there; the background job is macOS only and says so).
