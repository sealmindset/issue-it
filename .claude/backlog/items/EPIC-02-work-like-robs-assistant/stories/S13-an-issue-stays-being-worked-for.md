---
id: E02-S13
title: An issue stays "being worked" for ever after a person finishes it by hand
type: breakfix
status: backlog
stage: Reported
category: workflow
priority: P2
size: S
parent: E02
files: [support/scripts/issue.py, tests/test_issue.py]
created: 2026-12-13
updated: 2026-12-13
---

## Goal -- the outcome we want
When a person merges the pull request, closes the issue, or it simply ends outside the skill, the issue's stage on this Mac ends too, so `issue.py problem list` and `/issue-it` stop showing it as being worked.

## Who it's for / the pain -- who benefits and why it matters
The owner. Nothing moves an issue off an open stage (`fix-ready`, a question asked) except a session; `swap_stage` is the only writer. In a restricted repo every fix ends at an open pull request a person merges, so every one is left behind. The list then says something untrue, and from 0.15.0 such a repo also counts as work in flight for a time.

## Constraints -- must-haves, limits, non-negotiables
- Read from GitHub's facts (the issue is closed; its pull request is merged or closed), never guessed from age alone.
- Inside the call budget: checked when the repo is visited anyway.

## Definition of done -- how we'll know it's complete
- A stand-in test: an issue at `fix-ready` whose pull request a person merged is shown as done after the next visit; one whose pull request is still open is unchanged.

## Notes
- Found 2026-12-13 by the review of "The poll stays inside GitHub's hourly limit with thousands of repos (E02-S10)", probe P10. Older than that change.
