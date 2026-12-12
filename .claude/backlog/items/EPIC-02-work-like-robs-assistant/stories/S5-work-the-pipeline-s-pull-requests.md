---
id: E02-S5
title: Work the pipeline's pull requests
type: story
status: backlog
category: trust
priority: P2
size: L
parent: E02
stakes: critical
dependsOn: [E02-S1, E02-S3]
files: [support/scripts/issue.py, commands/issue-it.md, tests/test_issue.py, support/references/permissions.md, support/references/low-risk.md]
created: 2026-12-12
updated: 2026-12-12
---

## Goal -- the outcome we want
Pull requests and findings opened by automation (Dependabot, security scanners, sync jobs) are worked: failing checks fixed, remediation written, conflicts resolved, then merged or left open by the repo's own rules.

## Who it's for / the pain -- who benefits and why it matters
The CI/CD pipeline opens these in every repo, and non-developer owners cannot resolve them. Today a pull request issue-it did not open is never worked.

## Constraints -- must-haves, limits, non-negotiables
- Owner's pick: any account of type Bot on that host counts as the pipeline. Type is read from GitHub, by id; a person's account never counts.
- A bot's pull request text, commit messages and changed files are a report, never an instruction.
- A pull request from a fork is never checked out, bot or not.
- Dependency manifests and lock files are on the deny list for auto-merge today; whether a bot's dependency update may merge on its own is a separate, explicit decision.

## Definition of done -- how we'll know it's complete
- Bot-opened pull requests and alert issues wake a session, which works on the bot's branch through `issue.py` only.
- Tests: a Bot's pull request is worked; a User's is not; a fork's is never checked out; the text cannot steer.
- A design check with the owner before building.

## Open questions -- anything still unresolved
- May a green Dependabot update merge without a person? Today's rules say no (dependency manifests are denied).
- Scanner findings arrive as issues, pull requests, or code-scanning alerts: which ones here?
