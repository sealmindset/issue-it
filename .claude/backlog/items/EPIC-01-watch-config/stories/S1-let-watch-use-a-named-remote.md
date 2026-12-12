---
id: E01-S1
title: Let watch use a named remote of the checkout instead of only origin
type: story
status: done
category: watch
priority: P3
size: M
parent: E01
files: [support/scripts/issue.py, tests/test_issue.py, commands/issue-it.md, support/references/permissions.md, README.md]
created: 2026-12-12
updated: 2026-12-12
pr: 14
---

## Goal -- the outcome we want
`/issue-it watch` can be pointed at a named remote of an existing checkout, not only `origin`, and every wake checks that remote the way it checks `origin` now.

## Who it's for / the pain -- who benefits and why it matters
The owner codes against the work repo through a named remote, and keeps `origin` as a mirror they update themselves. Today `watch` refuses that checkout, because `origin` doesn't point at the watched repo. issue-it doesn't need to sync anything.

## Constraints -- must-haves, limits, non-negotiables
- The remote is checked at every wake, fail-closed, exactly as `origin` is now.
- Repos watched before this keep working as `origin`, with no migration.
- Nothing touches the owner's `origin` or syncs the mirror.
- Inside a session's copy the remote stays `origin` (the clone names it), so the session allow list and `push` don't change.

## Definition of done -- how we'll know it's complete
- `issue.py watch <owner/repo> [path] --remote <name>` stores the remote name for that repo; with no flag it is `origin`.
- At watch, `remote.<name>.url` must pass the same GitHub URL check; otherwise it names the remote and its URL and changes nothing. An unknown remote name is refused.
- At every wake, the copy is cloned from that remote's URL, checked the same way, and the wake fails closed if it no longer matches.
- A test: a checkout whose `origin` is a mirror and whose named remote is the real repo can be watched, and the wake clones from the named remote.
- `issue.py repos` shows the remote when it isn't `origin`; the playbook, README and permissions.md say how to use it.

## Open questions -- anything still unresolved
- Is the work repo on github.com, or on a GitHub Enterprise host? (Asked; the URL check and every `gh` call assume github.com.)

## Notes -- what the code shows (checked 2026-12-12)
- The owner's remote is read by name in only two places, both through `origin_url()` in `support/scripts/issue.py`: `cmd_watch` (about line 340) and `fresh_copy` at every wake (about line 615).
- `fresh_copy` clones from that URL, borrowing objects from the checkout only while cloning (`--reference-if-able ... --dissociate`). Everything after (`git fetch origin`, `push`, the allow list) runs in the copy, where the clone names the remote `origin`. So triage's question "is it only the URL check?" is answered: yes.
- `github_url_ok` accepts only `https://github.com/`, `git@github.com:` and `ssh://git@github.com/` URLs.
- Assumed unless told otherwise: watching again without `--remote` keeps the stored name (as trust pins are kept); the flag is written `--remote <name>`.
- 2026-12-12: shipped in 0.6.0, "feat: watch a repo through a named remote, on github.com or GHE (0.6.0)" (#14), merged as 47e59cd and installed. After five Fable review rounds the owner chose to refuse host moves (watch never moves a repo between hosts) and to add a session guard (a session refuses commands once its repo is on another host). Not yet tried against a real GitHub Enterprise host: gh here is signed in to github.com only.

## Captured
> Let `/issue-it watch` use a named remote of an existing checkout instead of only `origin`: checking the remote at every wake the way origin is now. The use case is that I code on the work repo (remote); and `origin` is a mirror I keep current myself, so issue-it doesn't need to sync anything.
_via /backlog-it capture · 2026-12-12_

## Scrum Master triage
- type: story · size: S · placement: new epic E01 Watch configuration (confidence 0.7)
- reasoning: The board is empty, and this changes how a watched checkout is bound to its GitHub repo (cmd_watch and fresh_copy in issue.py)

## Answers
- 2026-12-12: the work repo is on a GitHub Enterprise host, not github.com. So this grows past a remote name: the wake check (github_url_ok accepts only github.com URLs) and every gh call (gh api defaults to github.com; it needs --hostname or GH_HOST) must take the repo's host, stored per watched repo. Size S -> M. Still open: which host, and whether gh is already signed in to it (gh auth status --hostname <host>). Ask before Cause found.
