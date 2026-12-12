---
id: E02-S4
title: Any org member can open a request
type: story
status: backlog
category: trust
priority: P2
size: L
parent: E02
stakes: critical
dependsOn: [E02-S1, E02-S3]
files: [support/scripts/issue.py, commands/issue-it.md, tests/test_issue.py, support/references/permissions.md, docs/DESIGN.md]
created: 2026-12-12
updated: 2026-12-12
---

## Goal -- the outcome we want
An issue opened by any member of the repo's organisation wakes a session. Their text is a report; the session runs restricted whatever the repo's permission; only trusted logins steer.

## Who it's for / the pain -- who benefits and why it matters
Today only the owner and named logins reach the model, so every other user's issue waits for a maintainer.

## Constraints -- must-haves, limits, non-negotiables
- Membership is checked on GitHub at every wake, by id, fail closed.
- An org member's session is always restricted and report-only, even in a full-permission repo, and never merges on its own word.
- Rate limits per person and per repo, so one account cannot keep the machine busy.
- Off by default; the owner turns it on per repo after reading a warning.

## Definition of done -- how we'll know it's complete
- A per-repo switch, refused in a session, with its warning.
- Tests: a member's issue wakes a restricted session; a non-member's does not; a member's steer line is ignored; limits hold.
- permissions.md and DESIGN say exactly who reaches the model now.
- A design check with the owner before building.

## Open questions -- anything still unresolved
- Org members only, or outside collaborators with access to the repo too?
- What the per-person limit should be.
