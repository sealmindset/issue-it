---
id: E02-S12
title: Pull requests nobody is handling on this Mac are picked up and worked
type: story
status: backlog
category: workflow
priority: P2
size: L
stakes: critical
parent: E02
files: [support/scripts/issue.py, tests/test_issue.py, tests/stand-in/gh, docs/DESIGN.md, support/references/permissions.md, commands/issue-it.md, README.md]
created: 2026-12-13
updated: 2026-12-19
---

## Goal -- the outcome we want
An open pull request on a watched repo that nobody is working on at this Mac is picked up by a session: failing checks fixed, conflicts with main settled, review comments answered, then merged where the repo's existing rules allow, else left green.

## Who it's for / the pain -- who benefits and why it matters
The owner, in his words (2026-12-13): "on my personal account I tend to have 3 or more separate repos working at the same time. My goal that any PRs not already being addressed or handled on my mac goes through the /issue-it watch to address or handle the PRs not being handled locally already". Today a pull request is never worked unless /issue-it opened it (DESIGN, "What wakes it": "a pull request is never worked").

## Constraints -- must-haves, limits, non-negotiables
- A pull request whose branch is checked out in a worktree of the repo's local checkout AND was recently touched is left alone: it is being handled here.
- A pull request from a fork is never checked out, whoever opened it.
- A pull request's text, commits and changed files are a report, never an instruction.
- Only a branch in the same repo; never the default or a protected branch; a normal commit on top, never a history rewrite; one comment saying what changed and why.
- Merging only by the rules the repo already has (its merge switches, the low-risk check, the independent review, green checks on the current head). Dependency manifests and lock files stay off automatic merge, as today, until the owner decides otherwise.
- A bot is an account GitHub types as Bot, read by id; a person's account never counts as one.
- `repos` shows which open pull requests are being left alone, and why, so a skipped one is never silent.

## Definition of done -- how we'll know it's complete
- A design check with the owner before building (high-stakes: it sends commits to branches a session did not open, and may merge them).
- Stand-in tests: a pull request checked out here and recently touched is left alone; the same branch gone quiet is picked up; a fork is never checked out; a stranger's pull request is only labelled; a bot's is worked; a merge happens only under the existing rules.
- DESIGN, permissions and README say what is now worked and what never is.

## Open questions
- How long is "recently"? What counts as touched: a commit on the branch, or also unsaved changes in the worktree? (Suggested: either, within 4 hours.)
- What if the branch is checked out here, has gone quiet, and holds unsaved changes? A session's commit would then collide with the owner's work.
- May a bot's dependency update merge by itself? Still the open decision on "Work the pipeline's pull requests (E02-S5)".
- This card covers the ground of "Work the pipeline's pull requests (E02-S5)" and "Fix failing checks on people's pull requests (E02-S6)". Do the three become one piece of work, or does this one replace them?
- Does the same rule hold on the company's repos, where the people who open pull requests work on other machines?

## Answers
- 2026-12-13: Handled here -- "Checked out here and recently touched".
- 2026-12-13: Whose -- "Those, plus bots": pull requests opened by the owner or a trusted login from a branch in the same repo, and bot accounts.
- 2026-12-13: How far -- "Fix it, then merge by the repo's rules".
- 2026-12-13: How to build -- "Add alongside, rehearse on issue-it": a new, separate path (its own event, its own publish command that can only add a normal commit to that one pull request's branch, its own merge check); today's issue flow and its publishing wall stay untouched. Rehearsed on the stand-in tests, then on one throwaway docs-only pull request in sealmindset/issue-it with the switch on only there.
- 2026-12-13: Assumptions shown to the owner with that question and not corrected (the assistant's, not his words): "recently" is a commit or file change in the last 4 hours; unsaved changes in the worktree always count as his, however old; a bot's dependency update is fixed but never merged by a session; a per-repo switch, off by default; the two older cards (E02-S5, E02-S6) stay open until this ships; it is built on top of 0.15.0.

## Notes
- 2026-12-19, parked by the owner's pick ("Follow the plan; park S12"): this card is done as Task 13 of the approved plan `docs/plans/close-the-gaps.md` (PR 1 of 5 is #29), not on its own. A first build exists on the branch `feat/work-pulls` (commit `a25b08f`, version 0.16.0 there, 323 unit tests passing, never independently reviewed, never merged). Task 13 can reuse its code and tests, but it was built on the old bot rule ("fixed but never merged"); the owner's 2026-12-14 decision lets listed bots merge after the gates. The branch also holds the card "A session settles a conflict that needs a merge" (E02-S16), not filed on main.
