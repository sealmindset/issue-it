---
id: E02-S7
title: A change request merges under the rules a bug fix has
type: story
status: done
category: workflow
priority: P2
size: S
parent: E02
files: [commands/issue-it.md, support/scripts/issue.py, support/references/low-risk.md, tests/test_issue.py]
created: 2026-12-12
updated: 2026-12-12
pr: [21]
---

## Goal -- the outcome we want
A pull request a session built for a change request can be marked ready, and the background check merges it only under the rules a bug fix already has: small, off the deny list, the named test checks green, a separate review session's pass. Anything else waits for a person.

## Who it's for / the pain -- who benefits and why it matters
In 0.10.0 every change request waits for one of the two maintainers to merge it, document changes included, which keeps them in every request.

## Constraints -- must-haves, limits, non-negotiables
- No new merge path: the same switches (`merge_low_risk`, `merge_code_fixes`), limits and deny list decide.
- The review session judges a change request by what was asked: it does that and nothing else, with tests.
- An admin change and a removed guard are still never built, and a stuck issue's pull request is still never merged.
- The warning `merge_code_fixes` prints says it now covers a small change someone asked for.

## Definition of done -- how we'll know it's complete
- The playbook lets a session mark a change request ready, as step 8 says, and no line still forbids it.
- The review session's pass rules cover a change request.
- Tests pin both, and the docs and the warning say what can now merge unread.

## Answers
- 2026-12-12: "Change requests, same rules as fixes" -- the owner's pick when asked what "automatically merge after every test passes" meant. It reverses the 0.10.0 rule that a person always merges a change request.
