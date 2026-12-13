---
id: E02-S14
title: A test here fails when something make-it relies on changes
type: task
status: backlog
category: workflow
priority: P2
size: S
parent: E02
files: [tests/test-install.sh, tests/test_issue.py]
created: 2026-12-13
updated: 2026-12-13
---

## Goal -- the outcome we want
A change to an interface make-it depends on fails this repo's own checks before it reaches main, so make-it's users are not the first to find out.

## Who it's for / the pain -- who benefits and why it matters
Everyone who installs /issue-it through `/make-it update`, which installs from this repo's main by running its installer. Today nothing here knows make-it depends on it; make-it's CI only notices afterwards. Reported 2026-12-13 by the make-it session (its card E12-S17).

## Constraints -- must-haves, limits, non-negotiables
- The test names each item and says "make-it relies on this", so a failure reads as a decision, not a nuisance.
- A deliberate change is still possible: the test is updated in the same pull request, and make-it is told first.

## Definition of done -- how we'll know it's complete
One test covers: `install.sh --check` and `install.ps1 --check` exit codes (0 current, 2 update, other = could not check); both installers refusing unknown arguments; the refusal sentence "changed or added after it was installed" with its indented file list; `~/.claude/issue-it-support/VERSION`; `install.ps1` reading `ISSUE_IT_OVERWRITE` and `ISSUE_IT_CHECK`; the sentences make-it quotes word for word (permissions.md: "A session there has no walls..." and "With `merge_low_risk` on, the background check also merges..."; README: "With `merge_low_risk`, on for a new watch, ..."; "These people will be able to set an agent to work on this computer by opening an issue"); `issue.py watch`, `schedule on` and the "is not yours" refusal.

## Open questions
- Should the list live in one file both repos read, so the two never drift?

## Notes
- 2026-12-13, from the make-it session: its drift check will also quote three more sentences of support/references/permissions.md word for word ("A newly watched repo starts in full permission."; "It also loads your own Claude setup, as any session you start does: your settings, hooks, installed skills and connectors."; "With `merge_low_risk`, on for a new watch, a document change someone asked for can merge with no person reading it, from the first issue."), and read these facts in support/scripts/issue.py without running it: what a new watch starts with in cmd_watch (permission full, merge_low_risk on, merge_code_fixes off, members off); that watch's last line names `permission:`; that `set <repo> permission restricted` needs no --i-understand; that `repos` prints each repo's permission. A refactor that moves that dict turns make-it's check red: tell that session first.
- 2026-12-13, from the make-it session: two README.md sentences are also quoted word for word: "But a branch it publishes does run the workflows you already have, on code it wrote, with the secrets those workflows use." and "If your pull request workflows hold secrets that matter, keep them behind a GitHub environment that needs your approval, or don't watch that repo."
