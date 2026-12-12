---
id: E02-S1
title: The full fix method in every session
type: story
status: done
category: workflow
priority: P1
size: M
parent: E02
files: [commands/issue-it.md, support/scripts/issue.py, tests/test_issue.py, README.md, docs/DESIGN.md]
created: 2026-12-12
updated: 2026-12-12
pr: 18
---

## Goal -- the outcome we want
Every woken session follows the `/resolve-it` and `/debug-it` method: evidence first, the cause proven before any change, a failing test for each form of the problem, independent review rounds, and a stop after repeated failed attempts. Full-permission sessions run the whole `/resolve-it`, not `--propose`.

## Who it's for / the pain -- who benefits and why it matters
Today the playbook calls `/resolve-it --propose` only, in full permission only; restricted sessions follow a shorter method. So most fixes skip the variations, the review rounds and the stop rule.

## Constraints -- must-haves, limits, non-negotiables
- The method is written into `commands/issue-it.md`, so a restricted session, which loads no skills, follows it too.
- `/resolve-it` still ends where issue-it ends: the open pull request, or the per-repo merge rules. It never deploys, releases, or sends its drafts to a person.
- Never-rules unchanged. No new permission for any session.

## Definition of done -- how we'll know it's complete
- The playbook's working steps carry the method in plain steps, and name the stop rule (change the angle after 2 failed attempts, report `stuck` after 3).
- In full permission with `/resolve-it` installed the playbook runs it without `--propose`, limited to the pull request.
- A test pins the playbook's method lines and that `--propose` is gone.
- README, DESIGN and CHANGELOG say it; version bumped.

## Open questions -- anything still unresolved
None.
