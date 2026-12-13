---
id: E02-S9
title: A limit on sessions running at once across all repos
type: story
status: done
category: workflow
priority: P2
size: M
parent: E02
files: [support/scripts/issue.py, tests/test_issue.py, support/references/permissions.md, docs/DESIGN.md, README.md]
created: 2026-12-13
updated: 2026-12-13
pr: [25]
---

## Goal -- the outcome we want
One Mac never runs more sessions at the same time than it can carry, however many repos are watched. Over the limit, work waits its turn and is then done: nothing is dropped, labelled or handed to a person.

## Who it's for / the pain -- who benefits and why it matters
Two people serve 2,000+ repos from one computer. Today the only limits are per repo: one session at a time, and `wakes_per_hour` (6). Nothing counts across repos, so a busy morning on a few hundred repos starts a session on each in the same five minutes. Since 0.13.0 each of those is a full-permission session, up to `session_minutes` (60) long, loading the owner's own Claude setup.

## Constraints -- must-haves, limits, non-negotiables
- A queue, not a gate: an event over the limit is not handled this poll and is read again at the next one, the way a repo's own hourly cap already works. No label, no message, no person.
- Trusted people's events go before members' when both wait.
- No behaviour scoring, block lists or per-person counters: the owner ruled those out on 2026-12-12 as work this skill exists to remove.
- One number, with a sensible default, changed by the owner only (refused in a session). A review session counts as a session.
- It touches the path trusted people's issues take, so every existing wake test still passes unchanged when the limit is not reached.

## Definition of done -- how we'll know it's complete
- With the limit reached, the next repo's events wait and wake at a later poll once a session ends; a test shows nothing is lost and the cursor does not move past them.
- A stale or dead session record does not hold a slot for ever.
- `repos` or the status view shows how many sessions are running and how many repos are waiting.
- permissions.md, DESIGN and README say what the limit is and that it only delays.
- A design check with the owner before building.

## Open questions
- What should the default be: a fixed number (for example 4), or worked out from the computer?
- When several repos wait, which goes first: the one waiting longest, or the one with a trusted person's event?
- Should a repo's own `wakes_per_hour` stay once this exists, or does this replace it?

## Notes
- Found 2026-12-12 while building "Any org member can open a request (E02-S4)": `wakes_last_hour` reads one repo's state folder, and no code counts sessions across repos.
- The owner asked for this card on 2026-12-13, after "A newly watched repo starts in full permission (E02-S8)" shipped.

## Answers
- 2026-12-13: Default -- "#1 & #2 with 4 as a start": worked out from the computer, never below 4. Built as the larger of 4 and half the processor cores, unless the owner sets a number. (The reading of "4 as a start" as a floor is the assistant's.)
- 2026-12-13: Who goes first -- longest waiting, with a repo holding a trusted person's event before one holding only members' events.
- 2026-12-13: The per-repo cap of 6 wakes an hour stays: it stops one repo looping; the new limit protects the computer.
- 2026-12-13: Dry run -- "Ship as it is". The real poll is right; `poll --dry-run` disagreed with it in three review rounds, and two known cases ship unfixed (a missing checkout, a session past its time limit), recorded on the epic's running list. The owner's note names the two ways to settle it later: make the dry run share the real decision code outright, or document it as an estimate. Not chosen yet.
