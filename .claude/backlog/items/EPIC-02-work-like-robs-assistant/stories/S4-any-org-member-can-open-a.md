---
id: E02-S4
title: Any org member can open a request
type: story
status: done
category: trust
priority: P2
size: L
parent: E02
stakes: critical
dependsOn: [E02-S1, E02-S3]
files: [support/scripts/issue.py, commands/issue-it.md, tests/test_issue.py, support/references/permissions.md, docs/DESIGN.md]
created: 2026-12-12
updated: 2026-12-12
pr: [22]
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

## Answers
- 2026-12-12: Add alongside, rehearse in the test suite -- a separate path for members beside the trusted one, off by default; no organisation repo is signed in, so the stand-in gh tests are the only rehearsal.
- 2026-12-12: Who counts -- org members and outside collaborators on the repo.
- 2026-12-12: Tests -- a session woken by a member's issue gets no test commands, whatever the repo has set.
- 2026-12-12: Limits -- 1 session a person an hour, 6 a repo an hour; over the limit the issue wakes nothing and waits for a trusted person.
- 2026-12-12: Limits, changed by the owner -- no separate limit for members. An earlier pick (1 a person an hour, 6 a repo an hour) is withdrawn: a limit that hands extra issues to a person is the tedious work this skill exists to remove. A member wake counts as an ordinary wake under the repo's existing wakes_per_hour, where a busy hour only delays; trusted events go first.
