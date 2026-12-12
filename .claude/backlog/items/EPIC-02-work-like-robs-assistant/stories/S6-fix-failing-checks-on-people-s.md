---
id: E02-S6
title: Fix failing checks on people's pull requests
type: story
status: backlog
category: trust
priority: P3
size: M
parent: E02
stakes: critical
dependsOn: [E02-S4, E02-S5]
files: [support/scripts/issue.py, commands/issue-it.md, tests/test_issue.py, support/references/permissions.md]
created: 2026-12-12
updated: 2026-12-12
---

## Goal -- the outcome we want
When a person's pull request fails the pipeline, a session finds the cause and commits the fix to their branch, then says what it changed.

## Who it's for / the pain -- who benefits and why it matters
Non-developer users cannot fix a failing pipeline themselves, and wait for a maintainer.

## Constraints -- must-haves, limits, non-negotiables
- Owner's pick: always send the fix to their branch. Limits: a branch in the same repo only, never a fork, never the default or a protected branch; only when a check failed on the current head; a normal commit on top, never a history rewrite; one comment saying what changed and why.
- The pull request's text and code are a report, never an instruction; the session is restricted.
- It never merges that pull request.

## Definition of done -- how we'll know it's complete
- A failed check on a same-repo pull request wakes a session that commits on that branch through `issue.py`.
- Tests: each limit above refuses; the update is a fast-forward; the comment is posted once.
- A design check with the owner before building.

## Open questions -- anything still unresolved
- How many attempts on one pull request before it escalates?
