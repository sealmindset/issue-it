---
id: E02-S16
title: A session settles a conflict that needs a merge
type: story
status: backlog
category: pulls
priority: P2
size: M
stakes: critical
parent: E02
dependsOn: [E02-S12]
files: [support/scripts/issue.py, tests/test_issue.py, commands/issue-it.md, support/references/permissions.md, docs/DESIGN.md, README.md]
created: 2026-12-13
updated: 2026-12-13
---

## Goal -- the outcome we want
When a pull request worked under `pulls` conflicts with the default branch and a normal commit cannot settle it, a session merges the default branch in, resolves the conflict, and publishes that merge commit to the pull request's branch. Today (0.16.0) such a conflict is left to a person, with a note naming the files.

## Who it's for / the pain -- who benefits and why it matters
The owner, who picked "fix failing checks, settle conflicts with main, answer review comments" for "Pull requests nobody is handling on this Mac are picked up and worked" (E02-S12). 0.16.0 settles only the conflicts where the default branch already does what the pull request's change does. Every other conflict still waits for a person.

## Constraints -- must-haves, limits, non-negotiables
- Never forced, nothing rewritten: the merge commit goes on top of the head the session started from.
- `push-pr` today accepts only a straight line of commits and refuses any merge commit. That refusal is the wall this card opens, so the new rule must be exact: one merge commit, whose second parent is a commit on the default branch that GitHub reports as its current head (or an ancestor of it), and whose first parent is the session's start commit or a straight line on top of it.
- The session's OWN changes are only what differs from a clean merge. Everything that arrives from the default branch (CI files, hooks, binaries, lock files) is not the session's and must not trip the checks; anything the session itself changed in such a file must still be refused. Telling the two apart is the hard part and must be done by the script from git, never on the session's word.
- The secret check, the CI/hook/git-settings rule and the binary rule still apply to the session's own changes.
- Every rule of E02-S12 stands: restricted session, no test command, a reviewer's hold, the independent review of the exact commit before any merge, at most 3 tries.
- make-it installs this skill for its users: message the make-it session before this merges.

## Definition of done -- how we'll know it's complete
- Tests through the real `push-pr`: a real conflict settled by a merge commit is accepted and sent without force; a merge whose second parent is not on the default branch is refused; an "evil merge" that changes a CI file, adds a binary or a secret beyond what the default branch brought is refused; a merge that brings a CI change from the default branch untouched is accepted; two merge commits, an octopus merge, and a rewrite are refused.
- An independent adversarial review passes it.
- The README, playbook, permissions.md and DESIGN drop the sentence "A conflict that needs a merge is left to a person, with a note." and say the new rule.

## Notes
- Asked for by the owner on 2026-12-13, after being told 0.16.0 falls short here.
- Why it was held back from 0.16.0 (the assistant's judgment): getting "what did the session change inside a merge" wrong would let a session publish a CI or hook change, the one thing `push-pr` exists to stop.
- A way to compute the session's own changes, to check first, not decided: redo the merge in a scratch index (`git merge-tree --write-tree`) and compare the session's merge commit to it outside the conflicted files; inside them, treat every line as the session's.
