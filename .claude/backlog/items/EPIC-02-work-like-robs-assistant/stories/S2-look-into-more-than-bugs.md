---
id: E02-S2
title: Look into more than bugs
type: story
status: done
category: workflow
priority: P2
size: M
parent: E02
dependsOn: [E02-S3]
files: [commands/issue-it.md, tests/test_issue.py]
created: 2026-12-12
updated: 2026-12-12
pr: [20]
---

## Goal -- the outcome we want
A session looks into questions, plain information and change requests as well as bugs: it answers, or builds the change as a pull request. An admin request (access, permissions, repos, secrets, branch rules) is checked and prepared for a person to approve, never done.

## Who it's for / the pain -- who benefits and why it matters
Today only a bug is worked; an idea or request is noted and waits for a steer line, which keeps the two maintainers in every request.

## Constraints -- must-haves, limits, non-negotiables
- Text stays a report: a change request from someone untrusted is built only within what a restricted session may do, and stops at the pull request.
- An admin request changes nothing; it becomes an escalation (the escalation card) with exactly what to change and why.

## Definition of done -- how we'll know it's complete
- The playbook's sorting covers question, information, change request and admin request, each with what to do.
- A change request ends in a pull request, or a plain answer saying why not.
- An admin request ends in an escalation brief; a test shows no setting changed.

## Open questions -- anything still unresolved
- Which change requests are small enough to build without a person: a size limit, or the low-risk and code-fix rules already there?

## Answers
- 2026-12-12: Rules already there -- a clear request from a trusted person is built to a pull request, whatever its size; unclear gets one question; a CI, hook or settings file or an admin change is escalated. No size limit. The pull request waits for a person to merge.
- 2026-12-12: Patch the playbook again -- after three review rounds each found a new way a later step drops the hand-over label and Teams message on an issue that is both built and escalated, the owner chose to keep it a rule the session keeps (a sentence in the playbook), not a wall in the script and not "escalate only".
