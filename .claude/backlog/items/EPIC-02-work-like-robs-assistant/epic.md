---
id: E02
title: Work like Rob's Assistant, for a repo
type: epic
status: in-progress
category: workflow
priority: P1
created: 2026-12-12
updated: 2026-12-12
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
