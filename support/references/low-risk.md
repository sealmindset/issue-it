# Low-risk merging: what counts

`issue.py lowrisk <owner/repo> <pr>` decides from the pull request's list of changed files alone. No model judges
it. Matching ignores upper and lower case. It answers **stop** or **low-risk**, with the file that decided.

Only plain text documents can be low-risk. Code, tests and configuration never are: tests are code that runs.

## 1. Stop on the shape of the change

The answer is **stop** if any file in the list:

- was renamed or copied, or is anything other than added, changed or removed;
- has no diff GitHub can show (a binary file, a file too large to diff, or a submodule).

## 2. Deny wins

If any file's path matches anything below, the answer is **stop**, whatever else is in the pull request.

| What | A path that matches |
|---|---|
| Agent instructions | a file named `CLAUDE.md`, `AGENTS.md` or `SKILL.md` anywhere; anything under a `commands/`, `skills/`, `prompts/`, `agents/`, `.claude/` or `.cursor/` folder |
| Workflows and hooks | anything under `.github/`, `.husky/`, `.githooks/`, or a `hook/` or `hooks/` folder |
| Infrastructure | a folder named `infra`, `terraform`, `k8s`, `kubernetes`, `helm`, `ansible` or `docker`; a `.tf` or `.tfvars` file; anything with `dockerfile` or `docker-compose` in it; a file ending `compose.yml` or `compose.yaml` |
| Sign-in and access | anything with `auth`, `login`, `session`, `permission`, `rbac`, `oauth`, `oidc`, `jwt`, `security` or `crypt` in it |
| Migrations | anything with `migrat` in it |
| Schemas | anything with `schema` in it |
| Secrets | anything with `secret`, `credential`, `password` or `token` in it; a file or folder whose name starts with `.env`; a `.pem`, `.key` or `.p12` file; `id_rsa`, `id_ed25519` |
| Installers | anything with `install` or `bootstrap` in it; `setup.py`, `setup.sh`, `setup.cfg` |
| Release or deploy | anything with `release`, `deploy`, `publish`, `version` or `changelog` in it |
| Lock files | a `.lock` file; a `-lock.json` or `-lock.yaml` file; `go.sum`; anything with `shrinkwrap` in it |
| MDX | a `.mdx` file (MDX can run code when the site is built) |

Most of these are plain substring matches, so they catch more than they need to (`author.md` stops because it
contains `auth`). That is on purpose: a wrong "stop" costs a human a look; a wrong "low-risk" costs a merge.

## 3. Then every file must be allowed

Only when **every** file ends in `.md`, `.markdown`, `.rst` or `.txt` is the answer **low-risk**. Anything else
is **stop**, and so is a pull request with no files or one too big to list in full (3000 files or more).

## Low-risk is not enough to merge

Sessions never merge. The background check does, at a poll, and only when every one of these holds. The script
reads each one from GitHub or this Mac; no model judges any of them at merge time.

1. The repo allows it: `merge_low_risk: true` for it in `~/.claude/issue-it/config.json`. A newly watched
   repo starts with it on; set it to `false` there to keep every merge for a person. A repo already watched keeps
   the value it had.
2. The repo's permission is `full`.
3. It is a pull request this skill opened, from its own branch in the same repo, not a draft, and the branch is
   still at the commit this skill published (or GitHub's rebase of it).
4. The session marked it ready (`issue.py ready`): its independent review (a separate subagent that did not write
   the fix) passed, and the project's own `CLAUDE.md` does not forbid the merge. Publishing new commits clears it.
5. `lowrisk` above says low-risk.
6. The branch is current with the default branch. The background check keeps it so: when the default branch moves,
   it has GitHub rebase the pull request (see `permissions.md`), and the checks run again on the new head.
7. Every check run and commit status on the current head finished green (success, neutral or skipped), and there
   is at least one. With nothing checking it, it waits for a person.
8. GitHub says it can merge.

It is squash-merged at the head it checked (GitHub refuses if the head moved since), its branch is deleted, and
the issue is marked done; the issue closes from the pull request's "Fixes #n". Inside a session,
`lowrisk` judges only a pull request this skill opened for one of that session's issues; any other number is refused
before GitHub is asked. See `permissions.md`.

Keep this file and the `DENY` and `ALLOW` lists in `support/scripts/issue.py` the same.
