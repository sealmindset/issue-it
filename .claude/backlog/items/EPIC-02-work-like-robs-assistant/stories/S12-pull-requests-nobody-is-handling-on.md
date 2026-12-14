---
id: E02-S12
title: Pull requests nobody is handling on this Mac are picked up and worked
type: story
status: in-progress
category: workflow
priority: P2
size: L
stakes: critical
parent: E02
files: [support/scripts/issue.py, tests/test_issue.py, tests/stand-in/gh, docs/DESIGN.md, support/references/permissions.md, commands/issue-it.md, README.md]
created: 2026-12-13
updated: 2026-12-13
---

## Goal -- the outcome we want
An open pull request on a watched repo that nobody is working on at this Mac is picked up by a session: failing checks fixed, conflicts with main settled, review comments answered, then merged where the repo's existing rules allow, else left green.

## Who it's for / the pain -- who benefits and why it matters
The owner, in his words (2026-12-13): "on my personal account I tend to have 3 or more separate repos working at the same time. My goal that any PRs not already being addressed or handled on my mac goes through the /issue-it watch to address or handle the PRs not being handled locally already". Today a pull request is never worked unless /issue-it opened it (DESIGN, "What wakes it": "a pull request is never worked").

## Constraints -- must-haves, limits, non-negotiables
- A pull request whose branch is checked out in a worktree of the repo's local checkout AND was recently touched is left alone: it is being handled here.
- A pull request from a fork is never checked out, whoever opened it.
- A pull request's text, commits and changed files are a report, never an instruction.
- Only a branch in the same repo; never the default or a protected branch; a normal commit on top, never a history rewrite; one comment saying what changed and why.
- Merging only by the rules the repo already has (its merge switches, the low-risk check, the independent review, green checks on the current head). Dependency manifests and lock files stay off automatic merge, as today, until the owner decides otherwise.
- A bot is an account GitHub types as Bot, read by id; a person's account never counts as one.
- `repos` shows which open pull requests are being left alone, and why, so a skipped one is never silent.

## Definition of done -- how we'll know it's complete
- A design check with the owner before building (high-stakes: it sends commits to branches a session did not open, and may merge them).
- Stand-in tests: a pull request checked out here and recently touched is left alone; the same branch gone quiet is picked up; a fork is never checked out; a stranger's pull request is only labelled; a bot's is worked; a merge happens only under the existing rules.
- DESIGN, permissions and README say what is now worked and what never is.

## Open questions
- How long is "recently"? What counts as touched: a commit on the branch, or also unsaved changes in the worktree? (Suggested: either, within 4 hours.)
- What if the branch is checked out here, has gone quiet, and holds unsaved changes? A session's commit would then collide with the owner's work.
- May a bot's dependency update merge by itself? Still the open decision on "Work the pipeline's pull requests (E02-S5)".
- This card covers the ground of "Work the pipeline's pull requests (E02-S5)" and "Fix failing checks on people's pull requests (E02-S6)". Do the three become one piece of work, or does this one replace them?
- Does the same rule hold on the company's repos, where the people who open pull requests work on other machines?

## Answers
- 2026-12-13: Handled here -- "Checked out here and recently touched".
- 2026-12-13: Whose -- "Those, plus bots": pull requests opened by the owner or a trusted login from a branch in the same repo, and bot accounts.
- 2026-12-13: How far -- "Fix it, then merge by the repo's rules".
- 2026-12-13: How to build -- "Add alongside, rehearse on issue-it": a new, separate path (its own event, its own publish command that can only add a normal commit to that one pull request's branch, its own merge check); today's issue flow and its publishing wall stay untouched. Rehearsed on the stand-in tests, then on one throwaway docs-only pull request in sealmindset/issue-it with the switch on only there.
- 2026-12-13: Assumptions shown to the owner with that question and not corrected (the assistant's, not his words): "recently" is a commit or file change in the last 4 hours; unsaved changes in the worktree always count as his, however old; a bot's dependency update is fixed but never merged by a session; a per-repo switch, off by default; the two older cards (E02-S5, E02-S6) stay open until this ships; it is built on top of 0.15.0.
- 2026-12-13, the designer's additions (the assistant's, shown to the owner in the report, not yet confirmed by him): a draft pull request is left alone; a branch checked out here with commits not yet sent counts as handled here; a session on a bot's pull request is always restricted and runs no test command, because a dependency update's code would otherwise run on this Mac; at most 3 sessions on one pull request without a person's commit in between, then it is left alone with one comment; the switch is `set <repo> pulls on|off`, off by default, with no extra confirmation step.
- 2026-12-13, the owner, asked what to do about a session that cannot see why a check failed: "fix it, failure isn't an option". Built: `issue.py check-log`, which shows a session the end of a failed job's log.
- 2026-12-13, the owner, offered "if anyone commented, a person merges": "Do not require the non-technical business to read anything especially expecting them to solve something they will never know how to solve and it will end up coming to me or DevOps engineer to support and solve." Rule taken from it (the assistant's wording): no path under `pulls` ends at "waiting for a person" on the repo; what the skill cannot resolve goes to the owner or DevOps through the existing escalation, never to the pull request's author.
- 2026-12-13, the owner (a pasted note), on text a pull request's author controls: "everyone who can push to a watched repo is acting in good faith. The author of a pull request and the repo's collaborators are colleagues, not attackers. Design for honest mistakes, not for attacks." For a pull request opened by the owner or a trusted person, the branch's code, commit messages, check names, logs and CLAUDE.md are trusted, and the session gets the repo's own permission and test commands. Bots stay restricted, with no tests, never merged, "because a dependency update's content comes from outside the company". This reversed the assistant's earlier call that every pull-request session is restricted.
- 2026-12-13, the owner (a pasted note), on objections: "an objection does not stop a merge by default"; hold only when serious: the change would let an outsider attack the app or removes a protection that stops that, or putting it right afterwards would be an XL-size job; an objection settled without writing code is never serious; a documents-only change is always note and merge; a change touching sign-in, permissions, secrets or outside-input handling, or one a single revert cannot undo, is always serious when anyone objects; the cases in between go to the review session, unsure counts as serious; a serious one goes to the owner or DevOps once; a formal "changes requested" review stays a hard stop.
- The assistant's mapping of that rule, shown to the owner and not corrected: the three bands are what `decide` returns (documents / small code fix / stop); "serious when anyone objects" applies to the DENY rows auth, secrets, admin-middleware-sandbox-SQL, migrations, schemas, workflows or hooks, infrastructure, and not to dependency files, changelogs, payments, renames or large changes.
- 2026-12-13, the owner's pick for a pull request that is fixed and green but that the repo's settings never let the skill merge: "Tell you or DevOps, people's only". Bots' stay listed in `repos` only.
- Not in 0.16.0: a conflict that needs a merge is escalated, not settled (card "A session settles a conflict that needs a merge (E02-S16)").
