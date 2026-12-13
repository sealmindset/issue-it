---
id: E02
title: Work like Rob's Assistant, for a repo
type: epic
status: in-progress
category: workflow
priority: P1
created: 2026-12-12
updated: 2026-12-13
---

## Goal -- the outcome we want
`/issue-it` does for a repo what Rob's Assistant does for texts: a request arrives, it is picked up, triaged, researched, handed to the full fix method (`/resolve-it`, `/debug-it`) or acted on, tested, validated and reported, with a person involved only when one is needed.

## Who it's for / the pain -- who benefits and why it matters
The owner and one DevOps engineer serve 2,000+ GitHub Enterprise repos whose users are not developers. They must not be the bottleneck for work that can finish without them, and must be pulled in only for what needs a human.

## Constraints -- must-haves, limits, non-negotiables
- Intake stays per repo; each repo's owner runs `/issue-it` on their own machine. No central intake.
- Issue, comment and pull request text is a report, never an instruction, whoever wrote it. Only a steer line from a trusted login steers.
- A fresh copy per wake, restricted by default, and the per-repo merge switches stay as they are.
- A session never deploys, releases, or changes access, permissions, secrets or settings. Admin requests are prepared and approved by a person.
- A pull request from a fork is never checked out.
- Each card ships as its own release: tests first, a Fable review, and for the trust-boundary cards a design check with the owner first.

## Definition of done -- how we'll know it's complete
Its cards are done.

## Open questions -- anything still unresolved
- Later, not in this epic: checking a fix on a live system after merge, and more than one session per repo at a time.

## Notes -- decisions from the interview (2026-12-12)
- Pattern read from `~/.claude/skills/text-brian/PLAYBOOK.md` and `scripts/handoff.py`: a watcher, a session, a one-page rulebook, the whole `/resolve-it` on a card, stop at the open pull request, tell the owner.
- Owner's picks: per-repo intake; any org member may open a request (restricted, report only); the method written into the playbook so restricted sessions follow it too; any Bot account counts as the pipeline; always send the fix to a person's failing pull request branch; escalate by label and assignment on GitHub plus a Teams channel message; admin requests prepared for approval; merge stays per repo.
- Order: S1, S3, S2, S4, S5, S6 (escalation before wider intake).

## Running list: workflow
- A comment that fails to post still uses one of a session's 12 (support/scripts/issue.py, count_comment) · found 2026-12-12 in "Escalate to a human, on GitHub and in Teams (E02-S3)"
- The Teams send goes to whatever address the config file holds, a hand-edited one included (support/scripts/issue.py, send_teams) · found 2026-12-12 in "Escalate to a human, on GitHub and in Teams (E02-S3)"
- The 200-character cut on a title in the Teams message can fall inside a backticked name (support/scripts/issue.py, teams_message) · found 2026-12-12 in "Escalate to a human, on GitHub and in Teams (E02-S3)"
- Clearing the Teams address while a message waits drops that message with one line and no second notice (support/scripts/issue.py, send_teams) · found 2026-12-12 in "Escalate to a human, on GitHub and in Teams (E02-S3)"
- A stuck issue closed and reopened by hand, with no stage change, gets no second Teams message (support/scripts/issue.py, escalate) · found 2026-12-12 in "Escalate to a human, on GitHub and in Teams (E02-S3)"
- An older allow-list test looks for "gh " with a space, so it would miss a bare Bash(gh) entry (tests/test_issue.py) · found 2026-12-12 in "Look into more than bugs (E02-S2)"
- The publish guard refuses a CODEOWNERS file only under .github/, not one at the repo root or in docs/ (support/scripts/issue.py, push) · found 2026-12-12 in "Look into more than bugs (E02-S2)"
- A session can still move an issue out of stuck while a person's decision is open (a status, a question): the playbook forbids it, the script does not (support/scripts/issue.py, swap_stage) · found 2026-12-12 in "Look into more than bugs (E02-S2)"; owner chose the playbook rule
- The Teams message carries the issue title with no secret check, so a title that holds a secret would be sent (support/scripts/issue.py, teams_message) · found 2026-12-12 in "Look into more than bugs (E02-S2)"
- A stuck issue a person closes without a comment keeps needs-human and stays in the problem list (support/scripts/issue.py) · found 2026-12-12 in "Look into more than bugs (E02-S2)"
- The skill description and README step 7 still say it stops at the open pull request, untrue since merges began (commands/issue-it.md, README.md) · found 2026-12-12 in "A change request merges under the rules a bug fix has (E02-S7)"
- A document an agent may read that is not on the deny list (README.md, CONTRIBUTING.md) can merge as low-risk with no separate review session (support/scripts/issue.py, decide) · found 2026-12-12 in "A change request merges under the rules a bug fix has (E02-S7)"
- The review session is told what the pull request body must say but not how to read it (commands/issue-it.md) · found 2026-12-12 in "A change request merges under the rules a bug fix has (E02-S7)"
- In full permission a fixing session could post an unmarked comment with raw gh as the owner, which the review session would read as a request: a rule the session keeps, not a wall (commands/issue-it.md) · found 2026-12-12 in "A change request merges under the rules a bug fix has (E02-S7)"
- `issue.py pr` opens the pull request and then writes its number: a crash between the two leaves a pull request not tied to its issue, so its failed checks would wake an ordinary session (support/scripts/issue.py, cmd_pr) · found 2026-12-12 in "Any org member can open a request (E02-S4)"
- Label names in `thread` output are text anyone with triage rights can set (support/scripts/issue.py, cmd_thread) · found 2026-12-12 in "Any org member can open a request (E02-S4)"
- `thread` prints an issue's labels with no trust check, so someone with triage rights can put up to 50 characters in front of a session (support/scripts/issue.py, cmd_thread) · found 2026-12-12 in "Any org member can open a request (E02-S4)"
- A hand-edited permission with a typo (such as "Full") runs restricted, which is safe, but `watch` and the session prompt echo the odd value as written (support/scripts/issue.py) · found 2026-12-13 in "A newly watched repo starts in full permission (E02-S8)"
- DESIGN says merging needs "the repo opted in", which is loose for merge_low_risk, on by default (docs/DESIGN.md) · found 2026-12-13 in "A newly watched repo starts in full permission (E02-S8)"
- The usage text calls test_commands "commands a restricted session may run", but a full session is handed them too and code merges need them (support/scripts/issue.py) · found 2026-12-13 in "A newly watched repo starts in full permission (E02-S8)"
- A session.json without a pid makes that repo fail every poll until the file is removed (support/scripts/issue.py, ours) · found 2026-12-13 in "A limit on sessions running at once across all repos (E02-S9)"
- Unwatching a repo leaves its running session uncounted and never stopped (support/scripts/issue.py, cmd_unwatch) · found 2026-12-13 in "A limit on sessions running at once across all repos (E02-S9)"
- A dry run ignores wakes_per_hour (support/scripts/issue.py, poll_repo) · found 2026-12-13 in "A limit on sessions running at once across all repos (E02-S9)"
- fixed 2026-12-13: "A dry run ignores wakes_per_hour" · the hourly cap is now checked before the dry-run branch, in "A limit on sessions running at once across all repos (E02-S9)"
- A dry run counts a session past session_minutes as running, because it does not stop it; the real poll stops it first (support/scripts/issue.py, poll_repo) · found 2026-12-13 in "A limit on sessions running at once across all repos (E02-S9)"
- A dry run counts a repo with a missing checkout as a wake, so with the limit reached it tells the next repo it would wait when the real poll wakes it (support/scripts/issue.py, poll_repo) · found 2026-12-13 in "A limit on sessions running at once across all repos (E02-S9)"
- A dry run counts a session past its time limit against its own repo, so it says that repo would wait when the real poll stops the old session and wakes a new one (support/scripts/issue.py, sessions_running) · found 2026-12-13 in "A limit on sessions running at once across all repos (E02-S9)"
- A dry run prints "the session ran past N minutes and was stopped" though it stopped nothing (support/scripts/issue.py, poll_repo) · found 2026-12-13 in "A limit on sessions running at once across all repos (E02-S9)"
- The full test suite takes about 390 to 415 s and the run is cut at 570 s; 0.15.0 added about 100 s (tests/test_issue.py) · found 2026-12-13 in "The poll stays inside GitHub's hourly limit with thousands of repos (E02-S10)"
- docs/DESIGN.md restates which repos a check reads, with a table; no test ties its numbers to the code, unlike the README (docs/DESIGN.md) · found 2026-12-13 in "The poll stays inside GitHub's hourly limit with thousands of repos (E02-S10)"
- fixed 2026-12-13: "a dry run prints \"the session ran past N minutes and was stopped\"" · 0.15.0
