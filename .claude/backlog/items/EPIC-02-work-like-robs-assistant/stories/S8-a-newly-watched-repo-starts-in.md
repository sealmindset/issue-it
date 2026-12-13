---
id: E02-S8
title: A newly watched repo starts in full permission
type: story
status: done
category: trust
priority: P2
size: S
parent: E02
files: [support/scripts/issue.py, commands/issue-it.md, tests/test_issue.py, support/references/permissions.md, README.md, docs/DESIGN.md]
created: 2026-12-13
updated: 2026-12-13
stage: Fix ready
pr: [23]
---

## Goal -- the outcome we want
`watch` starts a new repo in full permission, so its sessions can use installed skills (`/resolve-it`, `/dispatch-it`, `/subagent-it`) and run the repo's tests from the first issue, with no per-repo step.

## Who it's for / the pain -- who benefits and why it matters
Two people serve 2,000+ repos. Moving each one to full by hand, after the same warning each time, is a step per repo that buys nothing once the decision is made.

## Constraints -- must-haves, limits, non-negotiables
- `watch` prints the full-permission warning every time it starts a repo in full, with the one command that makes it restricted.
- A repo already watched keeps the permission it has. A config with no permission recorded is still read as restricted.
- A member's session and a review session stay restricted whatever the repo's permission.
- Going from restricted to full with `set` still needs `--i-understand`.

## Definition of done -- how we'll know it's complete
- A new watch stores full and prints the warning; a re-watch changes nothing.
- README, permissions.md, DESIGN and the playbook's watch route say a repo starts in full, with nothing still saying restricted is the default.
- Tests cover the new default, the warning, the kept permission and the member session.

## Answers
- 2026-12-13: "Change the skill's default for everyone" -- the owner's pick when asked what "enable full permission as default" meant, over a setting for this Mac only. The argument against, given with the question: anyone who installs the public skill gets sessions with no walls on their computer. The warning at `watch` is the answer to that.
