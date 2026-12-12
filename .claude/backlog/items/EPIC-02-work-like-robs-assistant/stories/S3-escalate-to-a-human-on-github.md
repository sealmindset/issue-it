---
id: E02-S3
title: Escalate to a human, on GitHub and in Teams
type: story
status: done
category: workflow
priority: P1
size: M
parent: E02
files: [support/scripts/issue.py, commands/issue-it.md, tests/test_issue.py, support/references/permissions.md]
created: 2026-12-12
updated: 2026-12-12
pr: 19
---

## Goal -- the outcome we want
When something needs a person (stuck, an admin request, a high-stakes change), the issue gets a `needs-human` label, is assigned to the people the repo names, carries a short brief with the choices, and a message goes to a Teams channel.

## Who it's for / the pain -- who benefits and why it matters
Today a stuck issue gets a label and a comment only. Two people serving 2,000+ repos need to be told, in one place, only when they are needed.

## Constraints -- must-haves, limits, non-negotiables
- The brief is decision-ready: what was found, what it would do, why it stopped, the choices.
- The Teams webhook address lives only in the local config (mode 600) and is never posted or logged. The Teams message carries the issue's title and link, never its text or any log.
- A failed Teams send never blocks or fails the escalation on GitHub.
- A session cannot change who is assigned or the webhook; those are the owner's settings.

## Definition of done -- how we'll know it's complete
- `issue.py set <owner/repo> escalate_to <login> ...` and `set <owner/repo> teams_webhook <url>`; both refused in a session.
- `issue.py escalate <owner/repo> <n>` (brief on stdin) labels, assigns, comments and sends the Teams message; `stuck` uses it.
- Tests: the label, assignees and brief; the webhook never appears in any comment, log or output; a failing webhook still escalates.

## Open questions -- anything still unresolved
- Does Teams accept a plain incoming webhook on your tenant, or only a Workflows (Power Automate) URL? The payload differs.

## Answers
- 2026-12-12: go from the owner. The background check sends the Teams message, never the session: the session labels, assigns and posts the brief; the poll sends at its next pass and retries. Both webhook kinds are supported, picked from the address.
