---
id: E02-S10
title: The poll stays inside GitHub's hourly limit with thousands of repos
type: story
status: done
category: workflow
priority: P1
size: L
parent: E02
files: [support/scripts/issue.py, tests/test_issue.py, tests/stand-in/gh, docs/DESIGN.md, README.md, CHANGELOG.md, commands/issue-it.md, support/references/permissions.md, support/references/low-risk.md]
created: 2026-12-13
updated: 2026-12-13
pr: [27]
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

## Answers
- 2026-12-13: Who runs it -- one machine, one sign-in, all repos.
- 2026-12-13: Which GitHub -- Enterprise Cloud (github.com). The limit is 5,000 calls an hour for a sign-in on any plan (GitHub docs, read the same day); the 15,000 limit is only for apps an Enterprise Cloud organisation owns.
- 2026-12-13: GitHub App -- not now: stay with gh and a sign-in.
- 2026-12-13: What it is for, in the owner's words: "meant for GitHub Enterprise where a separate entity like a DevOps engineer with separate scans that generates PRs or entering Issues and Comments"; "a pseudo proxy of the non-technical developer to that DevOps engineer to respond specifically and precisely in order to speed development as well as reduce DevSecOps fatigue". Not needed on his personal repos, where he is the only developer and DevOps engineer.
- 2026-12-13: Design -- "#1 but filter on the specific repo versus every repo": build the poll on GitHub's notifications feed, and act only on the repos issue-it watches, never on everything the sign-in is subscribed to. (Read by the assistant as: one feed call, filtered to watched repos. The other reading, one notifications call per repo, would bring back a call per repo.)
- 2026-12-13: an untrue doc sentence turned up in three review rounds, each in a different file. Owner's pick: "Say it once, then merge": the README keeps the full rule; the playbook and the two reference docs carry one short line and point to it; a test ties the README's numbers to the code.

## Finding
- 2026-12-13, measured read-only with the owner's sign-in: `gh api notifications` answers 200 with `X-Poll-Interval: 60`; the gh sign-in's scopes include `repo`, which the feed needs. A repeat with `If-Modified-Since` set to the `Last-Modified` it gave came back 200, not 304, three times, and each cost one call: the "nothing new is free" answer in the docs was not seen. At one call a check that is 12 an hour.
- GitHub sends no notification for what the signed-in account does itself. So the feed alone would miss an issue the owner files on his own repo, which is how the two repos watched today are used. The design keeps a full read of each repo as a safety round inside a fixed call budget: with a few repos every one is still read at every check, as today.
- 2026-12-13, after installing 0.15.0 on the owner's Mac: a dry run and a real check both exit 0; `repos` shows checks {reads_per_poll 40, watched 2, visited_last_poll 2, feed read}; both repos recorded as subscribed and GitHub reports sealmindset/issue-it subscribed; both repos' settings unchanged; config mode 600.
- Not explained: GitHub's own counter (`rate_limit`, core used) rose by 1 across a whole real check and by 0 across two single reads, so the live call cost could not be confirmed from it. The count in DESIGN is from the stand-in's record of calls.
