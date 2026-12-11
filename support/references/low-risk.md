# Low-risk merging: what counts

`issue.py lowrisk <owner/repo> <pr>` decides from the pull request's changed file paths alone. No model judges
it. A renamed file is checked under its old name and its new name. Matching ignores upper and lower case.

It answers **stop** or **low-risk**, with the path that decided.

## Deny wins

If any path matches anything below, the answer is **stop**, whatever else is in the pull request.

| What | A path that matches |
|---|---|
| Workflows, hooks, agent settings | anything under `.github/`, `.claude/`, `.husky/`, `.githooks/`, or a `hook/` or `hooks/` folder |
| Infrastructure | a folder named `infra`, `terraform`, `k8s`, `kubernetes`, `helm`, `ansible` or `docker`; a `.tf` or `.tfvars` file; anything with `dockerfile` or `docker-compose` in it; a `compose.yml` |
| Sign-in and access | anything with `auth`, `login`, `session`, `permission`, `rbac`, `oauth`, `oidc`, `jwt`, `security` or `crypt` in it |
| Migrations | anything with `migrat` in it |
| Schemas | anything with `schema` in it |
| Secrets | anything with `secret`, `credential`, `password` or `token` in it; a `.env` file; a `.pem`, `.key` or `.p12` file; `id_rsa`, `id_ed25519` |
| Installers | anything with `install` or `bootstrap` in it; `setup.py`, `setup.sh`, `setup.cfg` |
| Release or deploy | anything with `release`, `deploy`, `publish`, `version` or `changelog` in it |
| Lock files | a `.lock` file; a `-lock.json` or `-lock.yaml` file; `go.sum`; `npm-shrinkwrap.json` |

These are plain substring matches, so they catch more than they need to (`author.md` stops because it
contains `auth`). That is on purpose: a wrong "stop" costs a human a look; a wrong "low-risk" costs a merge.

## Then every path must be allowed

Only when **every** path matches one of these is the answer **low-risk**:

| What | A path that matches |
|---|---|
| Docs | anything under `doc/` or `docs/` at the top of the repo |
| Markdown | a file ending `.md`, `.mdx` or `.markdown` |
| Tests | anything under a `test/`, `tests/`, `__tests__/` or `spec/` folder; `test_*.py`; `*_test.py`; `*_test.go`; `*.test.js` / `.ts` / `.jsx` / `.tsx`; `*.spec.js` / `.ts` / `.jsx` / `.tsx` |

Anything else (code, config, data, a pull request with no files, or one too big to list in full) is **stop**.

## Low-risk is not enough to merge

A merge also needs all of these, checked by the session at the time of merging:

1. The repo opted in: `merge_low_risk: true` for it in `~/.claude/issue-it/config.json`.
2. Every check on the pull request's current head is green.
3. The branch is current with the default branch.
4. An independent review (a separate subagent that did not write the fix) passed, and is recorded on the pull
   request.
5. Nothing in the project's own `CLAUDE.md` says otherwise. The project's rules outrank this list.

Keep this file and the `DENY` and `ALLOW` lists in `support/scripts/issue.py` the same.
