# Low-risk merging: what counts

`issue.py lowrisk <owner/repo> <pr>` decides from the pull request's list of changed files and their diffs alone.
No model judges it. Matching ignores upper and lower case. It answers **stop**, **low-risk** or **code-fix**,
with the file that decided.

Plain text documents can be **low-risk**. A small code fix that comes with its test can be a **code-fix** (part 4).
Everything else is **stop**. The two answers are merged under separate switches (below).

## 1. Stop on the shape of the change

The answer is **stop** if any file in the list:

- was renamed or copied, or is anything other than added, changed or removed;
- has no diff GitHub can show (a binary file, a file too large to diff, or a submodule).

## 2. Deny wins

If any file's path matches anything below, the answer is **stop**, whatever else is in the pull request.

| What | A path that matches |
|---|---|
| Agent instructions | a file named `CLAUDE.md`, `AGENTS.md`, `SKILL.md`, `GEMINI.md`, `CONVENTIONS.md` or `copilot-instructions.md` anywhere; anything under a `commands/`, `skills/`, `prompts/`, `agents/`, `.claude/`, `.cursor/`, `.windsurf/` or `.clinerules/` folder |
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
| Payments | anything with `payment`, `billing`, `checkout`, `invoice`, `stripe` or `paypal` in it |
| Admin, middleware, sandbox or SQL | anything with `admin`, `middleware`, `sandbox` or `sql` in it |
| Dependency manifests | a file named `package.json`, `pyproject.toml`, `Pipfile`, `go.mod`, `Cargo.toml`, `Gemfile`, `pom.xml`, `build.gradle`, `build.gradle.kts` or `composer.json`; `requirements*.txt`; a `.gemspec` file |

Configuration and settings files are not denied by name: a code fix may change `config.py`. They still have to pass
part 4 like any other source file.

Most of these are plain substring matches, so they catch more than they need to (`author.md` stops because it
contains `auth`). That is on purpose: a wrong "stop" costs a human a look; a wrong "low-risk" costs a merge.

## 3. Documents only: low-risk

When **every** file ends in `.md`, `.markdown` or `.rst`, the answer is **low-risk**. A pull request with no files,
or one too big to list in full (3000 files or more), is **stop**. `.txt` is not on the list: `requirements.txt`,
`CMakeLists.txt` and `llms.txt` are configuration, build files or agent instructions, not documents.

## 4. A small, tested code fix: code-fix

Otherwise, the answer is **code-fix** only when all of these hold. The first one that fails is the **stop**.

1. Every file that is not a document is code in one of these languages: `.py`, `.js`, `.mjs`, `.cjs`, `.ts`,
   `.tsx`, `.jsx`, `.go`, `.rb`. Shell scripts and every other language stop: the risky-call check below only
   knows these.
2. A **test file** is one under a `test/`, `tests/`, `__tests__/` or `spec/` folder, or named `test_*.py`,
   `*_test.py`, `*_test.go`, `*.test.js` (or `.mjs`, `.cjs`, `.ts`, `.tsx`, `.jsx`), `*.spec.js` (the same) or
   `*_spec.rb`. Every other code file is a **source file**.
3. Source files are only changed: none added, removed or renamed. Test files may be added.
4. No added line, in a source or a test file, does any of these:

   | What | Added text that matches |
   |---|---|
   | Runs a process | `subprocess`, `os.system`, `os.popen`, `os.exec*`, `os.spawn*`, `os.fork`, `child_process`, `execSync`, `spawnSync`, `exec.Command`, `syscall`, `system(`, `spawn(`, `popen(`, `Open3`, `%x(`, `%x{` |
   | Runs code from text | `eval(`, `exec(`, `compile(`, `new Function`, `__import__`, `importlib`, `instance_eval`, `class_eval`, `module_eval` |
   | Reaches the network | `socket`, `urllib`, `requests`, `httpx`, `aiohttp`, `http.client`, `fetch(`, `XMLHttpRequest`, `axios`, `net/http`, `Net::HTTP`, `WebSocket`, a quoted `http`, `https`, `net`, `dgram` or `tls` module, `smtplib`, `ftplib` |
   | Deserializes | `pickle`, `marshal`, `shelve`, `dill`, `yaml.load`, `unserialize`, `Marshal.load`, `YAML.load` |
   | Calls native code | `ctypes`, `cffi`, `ffi`, `"unsafe"` |
   | Deletes files | `rmtree`, `os.remove`, `os.unlink`, `os.rmdir`, `os.removedirs`, `.unlink(`, `fs.rm`, `fs.rmSync`, `fs.unlink`, `fs.unlinkSync`, `fs.rmdir`, `fs.rmdirSync`, `os.RemoveAll`, `os.Remove`, `FileUtils.rm*` |

   These are whole words, so `re.compile` and `rx.exec(` pass. They match the text of a line, so they stop an
   accident or a careless fix, not someone set on hiding a call (a name built from strings). The review, the
   tests and the revert below are the guard against that.
5. Some source file changed, and some test file gained added lines (removing a test is not a test).
6. At most **5** source files, with at most **100** changed lines between them (added plus removed). Test files
   don't count toward that, but have their own limit of **300** changed lines.

## Low-risk is not enough to merge

Sessions never merge. The background check does, at a poll, and only when every one of these holds. The script
reads each one from GitHub or this Mac; no model judges any of them at merge time.

1. The repo allows it. For **low-risk**: `merge_low_risk: true` for it in `~/.claude/issue-it/config.json`. A
   newly watched repo starts with it on; set it to `false` there to keep every merge for a person. A repo already
   watched keeps the value it had. For **code-fix**: `merge_code_fixes: true`, which is off for every repo until
   you run `issue.py set <repo> merge_code_fixes on`; and code merges are not paused after a revert (below).
2. The repo's permission is `full`. Turning `full` on is the only other yes this takes: the warning
   `set ... permission full` prints says so.
3. It is a pull request this skill opened, from its own branch in the same repo, against the default branch, not
   a draft, and the branch is still at the commit this skill published (or GitHub's rebase of it). Its issue is
   not `stuck`.
4. The session marked it ready (`issue.py ready`, refused outside `full`): its independent review (a separate
   subagent that did not write the fix) passed, and the project's own `CLAUDE.md` does not forbid the merge.
   Publishing new commits clears it, and so does waking a session for that issue: whatever woke it may change the
   verdict.
5. No event this poll has not yet handled names the pull request or its issue: a new comment or review is read
   first.
6. `lowrisk` above says low-risk.
7. The branch is current with the default branch. The background check keeps it so: when the default branch moves,
   it has GitHub rebase the pull request (see `permissions.md`), and the checks run again on the new head.
8. Every check run and commit status on the current head finished green (success, neutral or skipped; a check
   skipped by its own conditions counts), there is at least one, and every workflow run on that head has finished.
   With nothing checking it, it waits for a person.
9. GitHub reports it `clean`: no conflict, and every branch protection rule met, such as required reviews and
   required checks. The poll never merges past a rule, even though your sign-in might be allowed to.

A **code-fix** also needs all of these:

10. The repo has test commands (`set ... test_commands`) and names the CI checks that run its tests
    (`set ... test_checks "<check name>" ...`). Each named check ran on the current head and **succeeded**: skipped
    or neutral is not proof the tests ran, and no other green check (a secret scan, a lint) stands in for one. You
    may add a CI job that runs the new tests against the default branch and must fail there, and name it here too.
11. A separate **review session** passed it, for this exact head. When everything else holds, the background
    check wakes a read-only session (restricted mode, whatever the repo's permission: it can read, run `git
    status`, `diff`, `log` and `show`, read the thread and record a verdict, nothing else). Its verdict is posted
    on the pull request. A push clears it; GitHub's rebase of the same change carries it to the new head.
12. No earlier code fix on this repo is still being watched on the default branch or reverted: one at a time.

It is squash-merged at the head it checked (GitHub refuses if the head moved since), its branch is deleted, and
the issue is marked done; the issue closes from the pull request's "Fixes #n".

## After a code fix merges

The background check watches the commit it made on the default branch. When every check named in `test_checks`
succeeds there, the fix is settled. When one fails there:

1. It makes a revert of that commit with git alone, no model, in a fresh copy, pushes it to `issue-it/<n>-revert`
   and opens a pull request for it.
2. Code merges pause for that repo (`code_merge_paused` in the config), until you run `set ... merge_code_fixes on`
   again.
3. It reopens the issue, says why on it, and marks it `stuck`. A failed run on the reverted commit wakes no session.
4. It squash-merges the revert once it is still at the commit it made, current, `clean` and green, including the
   `test_checks`. A revert behind a moving default branch, or one a person changed or closed, waits for a person.

If the revert can't be made (it conflicts), it stops: code merges pause, the issue says the owner is undoing it,
and the poll prints FAILED. Inside a session,
`lowrisk` judges only a pull request this skill opened for one of that session's issues; any other number is refused
before GitHub is asked. See `permissions.md`.

Keep this file and the `DENY`, `ALLOW`, `CODE`, `TEST` and `RISKY` lists and the limits in
`support/scripts/issue.py` the same. A test checks that every row name and limit is in both.
