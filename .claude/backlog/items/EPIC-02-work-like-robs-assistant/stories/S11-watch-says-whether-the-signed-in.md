---
id: E02-S11
title: Watch says whether the signed-in account will get an email for every event
type: story
status: backlog
category: workflow
priority: P2
size: S
parent: E02
dependsOn: [E02-S10]
files: [support/scripts/issue.py, tests/test_issue.py, tests/stand-in/gh, commands/issue-it.md, README.md]
created: 2026-12-13
updated: 2026-12-13
---

## Goal -- the outcome we want
When a repo is watched, the owner is told plainly whether the signed-in account will be sent an email for every event on it, so 2,000 repos are never subscribed into an inbox flood by surprise.

## Who it's for / the pain -- who benefits and why it matters
The owner and the DevOps engineer. From 0.15.0 the poll reads GitHub's notifications feed, so `watch` subscribes the sign-in to each repo. GitHub then also emails that account for every event unless email is off, and no API can change an account's own notification settings (checked 2026-12-13: GitHub's docs, and its list of GraphQL operations).

## Constraints -- must-haves, limits, non-negotiables
- Read-only: it asks GitHub and says what it found. It never changes an account's or an organisation's settings.
- It warns; it never refuses a watch and never asks for a confirmation step.
- One line, in plain words, with what to do about it. Said once per organisation, not once per repo.
- When GitHub cannot say, it says "could not tell" and carries on.
- No email address is printed, stored or logged.

## Definition of done -- how we'll know it's complete
- For a repo owned by an organisation, `watch` asks GitHub whether the signed-in account can receive that organisation's emails when notification email is restricted (the User field `canReceiveOrganizationEmailsWhenNotificationsRestricted`), and whether the organisation restricts notification email at all, and says one of: no email will be sent; email will be sent, with the two ways to stop it; could not tell.
- `repos` shows the same answer per organisation.
- README says how to stop the email without opening the account: the organisation's restriction to approved domains, or a watcher account with no verified address, and that one test on a single repo comes before a rollout.
- Tests against the stand-in for each of the three answers.
- A design check with the owner before building: the exact fields are read from GitHub's schema, not yet tried against a real organisation.

## Open questions
- Does the company's organisation already restrict notification email to approved domains, and does it use managed accounts? Either may mean nothing needs doing.
- Do web notifications keep arriving in the feed when email is restricted? Expected, but no GitHub page says so. To be tested on one repo with a second account.
- Is the watcher a dedicated account (GitHub's docs call it a machine user) or a person's own?

## Notes
- Found 2026-12-13 while building "The poll stays inside GitHub's hourly limit with thousands of repos (E02-S10)". Sources: docs.github.com pages on restricting email notifications for an organisation and for an enterprise, on configuring notifications, and the email addresses reference ("If you do not verify your email address, you cannot ... Receive email notifications"); GitHub's GraphQL schema lists `updateNotificationRestrictionSetting` and no operation for a user's own notification settings.
- Outside collaborators are exempt from the restriction, so the watcher account must be a member for it to stop the email.
