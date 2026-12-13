---
id: E02-S10
title: The poll stays inside GitHub's hourly limit with thousands of repos
type: story
status: backlog
category: workflow
priority: P1
size: L
parent: E02
files: [support/scripts/issue.py, tests/test_issue.py, docs/DESIGN.md]
created: 2026-12-13
updated: 2026-12-13
---

## Goal -- the outcome we want
Watching 2,000+ repos from one sign-in does not run into GitHub's limit on calls, and a new issue is still picked up within a few minutes.

## Who it's for / the pain -- who benefits and why it matters
The epic's aim is two people serving 2,000+ repos. Today the poll visits every watched repo every 5 minutes and makes several GitHub calls for each (the repo, each trusted login's id, the owner's people, then its events). GitHub allows one sign-in about 5,000 calls an hour. At 2,000 repos that is passed many times over, and once it is, every repo goes quiet at once, with FAILED lines for all of them.

## Constraints -- must-haves, limits, non-negotiables
- The identity checks stay: a repo, owner or trusted login whose id changed is still caught before a session wakes.
- Fail closed: when the limit is near or a call is refused, nothing wakes on a guess, and the poll says so once, not once per repo.
- No new service to run: it still works from one Mac with `gh`.

## Definition of done -- how we'll know it's complete
- A count of the calls one poll makes per repo, measured, written in DESIGN.
- A design the owner has picked (for example: one search across repos for what changed, then the per-repo calls only where something did; conditional requests; a slower round for quiet repos).
- A test with a stand-in for many repos shows the calls per poll stay under a stated budget.
- A design check with the owner before building.

## Open questions
- How many repos will really be watched in the first months, and across how many organisations?
- Is a GitHub App an option on the Enterprise host? It has a higher limit and can be told about events instead of asking.

## Notes
- Found 2026-12-13 while reading the poll for "A limit on sessions running at once across all repos (E02-S9)". The call count per repo was read from the code (`resolve`, `owner_people`, the events read), not measured.
