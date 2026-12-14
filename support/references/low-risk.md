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
   `.tsx`, `.jsx`, `.go`. Shell scripts, Ruby and every other language stop: the risky-call check below only
   knows these (Ruby can start a process in too many unmarked ways, such as backticks or `system "x"`).
2. A **test file** is known by its name: `test_*.py`, `*_test.py`, `*_test.go`, `*.test.js` or `*.spec.js` (or
   `.mjs`, `.cjs`, `.ts`, `.tsx`, `.jsx`), or a JavaScript or TypeScript file directly inside a `__tests__/`
   folder. A folder alone doesn't make a test: `tests/conftest.py` or `spec/helpers.py` is a **source file**,
   like every other code file.
3. Source files are only changed: none added, removed or renamed. Test files may be added or changed, never
   removed, and no test file loses more lines than it gains.
4. Every added line can be read: the diff GitHub gives holds as many added lines as the file's count of additions
   (a cut-short diff stops).
5. No added line, in a source or a test file, does any of these:

   | What | Added text that matches |
   |---|---|
   | Runs a process | `subprocess`, `os.system`, `os.popen`, `os.exec*`, `os.spawn*`, `os.posix_spawn*`, `os.fork*`, `create_subprocess_*`, `pty`, `child_process`, `execSync`, `execFile`, `execFileSync`, `spawnSync`, `exec.Command*`, `"os/exec"`, `os.StartProcess`, `Bun.spawn*`, `syscall`, `system(`, `spawn(`, `popen(` |
   | Runs code from text | `eval(`, `exec(`, `compile(`, `Function(`, `new Function`, `__import__`, `importlib`, `builtins`, `runpy`, `vm.` anything, a quoted `vm` module |
   | Reaches the network | `socket`, `urllib`, `requests`, `httpx`, `aiohttp`, `http.client`, `fetch(`, `window.fetch`, `globalThis.fetch`, `self.fetch`, `this.fetch`, `sendBeacon`, `ListenAndServe*`, `XMLHttpRequest`, `axios`, `WebSocket`, a quoted (or backquoted) `http`, `https`, `net`, `dgram` or `tls` module, `net/http`, `net.Dial*`, `net.Listen*`, `http.Get`, `http.Post`, `http.Head`, `http.PostForm`, `http.NewRequest*`, `http.DefaultClient`, `http.Client`, `smtplib`, `ftplib` |
   | Deserializes | `pickle`, `marshal`, `shelve`, `dill`, `yaml.load`, `unsafe_load`, `full_load` |
   | Calls native code | `ctypes`, `cffi`, `ffi`, `"unsafe"`, Go's `import "C"` |
   | Deletes files | `rmtree`, `os.remove`, `os.unlink`, `os.rmdir`, `os.removedirs`, `.unlink(`, `.unlinkSync(`, `.rm(`, `.rmSync(`, `.rmdir(`, `.rmdirSync(`, `fs.rm`, `fs.unlink`, `fs.rmdir` and their `Sync` and `fs.promises.` forms, `os.RemoveAll`, `os.Remove` |

   These are whole words, so `re.compile` and `rx.exec(` pass. They match the text of a line, so they stop an
   accident or a careless fix, not someone set on hiding a call (a name built from strings, `getattr`). The
   review, the tests and the revert below are the guard against that.
6. Some source file changed, and some test file gained added lines.
7. At most **5** source files, with at most **100** changed lines between them (added plus removed). Test files
   don't count toward that, but have their own limit of **300** changed lines.

## Low-risk is not enough to merge

Sessions never merge. The background check does, at a poll, and only when every one of these holds. The script
reads each one from GitHub or this Mac; no model judges any of them at merge time.

1. The repo allows it. For **low-risk**: `merge_low_risk` is on. A newly watched repo starts with it on;
   `issue.py set <repo> merge_low_risk off` keeps every merge for a person, and `on` turns it back on. A repo
   already watched keeps the value it had. For **code-fix**: `merge_code_fixes` is on, which it is for no repo
   until you run `issue.py set <repo> merge_code_fixes on --i-understand` (without the flag it prints what that
   allows and changes nothing); and code merges are not paused after a revert (below).
2. The repo's permission is `full`. A newly watched repo starts there, so from its first issue nothing else is
   asked; on a restricted repo, `issue.py set <repo> permission full` is the only other step this takes.
3. It is a pull request this skill opened, from its own branch in the same repo, against the default branch, not
   a draft, and the branch is still at the commit this skill published (or GitHub's rebase of it). Its issue is
   not `stuck`.
4. The session marked it ready (`issue.py ready`, refused outside `full`): its independent review (a separate
   subagent that did not write the fix) passed, and the project's own `CLAUDE.md` does not forbid the merge.
   Publishing new commits clears it, and so does waking a session for that issue: whatever woke it may change the
   verdict. A change a trusted person asked for (a change request) is marked the same way and judged by the
   same rules: the script can't tell it from a bug fix, and since 0.11.0 it is not meant to.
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
    (`set ... test_checks "<check name>" ...`). Every run of each named check on the current head **succeeded**:
    skipped or neutral is not proof the tests ran, and no other green check (a secret scan, a lint) stands in for
    one. Those checks must also run on pushes to the default branch, or a merged fix never settles (below). You
    may add a CI job that runs the new tests against the default branch and must fail there, and name it here too.
11. A separate **review session** passed it, for this exact head. When everything else holds, the background
    check wakes a read-only session (restricted mode, whatever the repo's permission: it can read, run `git
    status`, `diff`, `log` and `show`, read the thread and record a verdict, nothing else). It may record a
    verdict only for the commit it was given. Its verdict is posted on the pull request. A push, or waking a
    fixing session for the issue, clears it, and a later round asks again; GitHub's rebase of the same change
    carries it to the new head. A review session that ends without a verdict leaves the pull request for you,
    with a FAILED line.
12. No earlier code fix on this repo is still being watched on the default branch: one at a time.

While a revert (below) is pending, the poll merges nothing at all, documents included.

**What this is worth in full permission.** Code fixes merge only in `full` repos, where a fixing session runs with
no limits as you. It could edit `~/.claude/issue-it/config.json` (`merge_code_fixes`, `test_checks`, the pause)
or write a review record itself. So the switch, the named checks and the separate review are rules a session
keeps, not walls. The walls are GitHub's: turn on branch protection for the default branch with your test checks
**required**, and the poll can't merge past them (rule 9).

It is squash-merged at the head it checked (GitHub refuses if the head moved since), its branch is deleted, and
the issue is marked done; the issue closes from the pull request's "Fixes #n".

## A pull request it did not open

With `pulls` on for a repo, the background check may also merge an open pull request this skill did not open
(the README, "Pull requests it did not open", says which ones it works). That is a separate check with the same
rules, except for these:

- **It never merges a bot's pull request**, or a draft, and only with `pulls` on, in `full` permission.
- Rules 3 and 4 become: it is from a branch in the same repo, against the default branch, and nobody is working
  on it on this Mac. There is no `ready`: a document change no session has touched merges on rules 1, 2 and 5
  to 9 alone, so with `merge_low_risk` on, a trusted person's document change can merge with no second person
  reading it.
- **Once a session has sent a commit to its branch** (`push-pr`), a document change too needs rule 11: a review
  session's pass recorded for this exact head. The mark is kept by branch name and never cleared: closing and
  reopening the pull request or opening another from that branch keeps it, whatever is on top of the session's
  commit, and a later commit, anyone's, needs a new pass. If the record of these marks is missing, nothing under
  `pulls` merges on that repo until you end that by hand (README), and each one that would merge goes to the owner; if it is damaged, nothing under `pulls` is
  worked or merged there. Either way the check says so.
- **People's words, by what `decide` says of the change** (the rule is in the README, "Pull requests it did not
  open"). A comment, a review comment or a review by you or a trusted person (never a bot, never this skill's own
  note), and a request for changes not dismissed or followed by that person's approval, whenever written, are read
  whole right before a merge (`pull_talk`, the same rule `thread` shows by).
  - `low-risk`: noted and merged. No review for the words, and a word `thread` hides does not hold it.
  - `code-fix`: the review session's pass for this exact head also answers, for the words it was shown, `none`,
    `ordinary`, `security` or `size`. `none` merges; `ordinary` is noted and merges; `security`, `size`, no answer,
    or a word `thread` hides (edited after it was written, by someone not trusted or where the edit can't be read)
    goes to the owner once a head. A newer word, a later "looks good" included, needs a new pass.
  - `stop`: never merged here. A person's word on it other than an approving review goes to the owner, with the
    denied row's name (never a file name), once until a newer word, when that row is `auth`, `secrets`, `admin,
    middleware, sandbox or SQL`, `migrations`, `schemas`, `workflows or hooks` or `infrastructure` (`SERIOUS_ROWS`).
    Any other stop holds nothing: its words wake the session as anywhere, and when ready it gets the ready message.
  - Noted: one fixed comment carrying this skill's marker, so it is never words itself, posted right before the
    merge; if it can't be posted, nothing merges at that check.
- **A standing request for changes always blocks the merge**, whatever the review says, until the person who asked
  approves or it is dismissed. It is still worked; once a session's fix passed its review, `issue.py repos` says
  "fixed; waiting for <login> to approve or dismiss their review", and nobody else is told.
- **A bot's that changes the agent's own instruction files** (the "Agent instructions" row under "Deny wins":
  `CLAUDE.md`, `.claude/` and the like, by its new or old name) is neither worked nor merged: it goes to the owner.
  A person's is worked like any other, and "Deny wins" still keeps it from merging here.
- **Ready, and never merged here: the owner is told.** A person's pull request (never a bot's) whose merge stops
  on a setting that stays true for this head (restricted; `decide` says stop, and on a `SERIOUS_ROWS` stop nobody
  but an approver wrote on it; a code fix with `merge_code_fixes` off; a document change with `merge_low_risk` off)
  goes to the owner once
  it is ready: GitHub reports it clean, every check on the head finished green, nothing waits for a session, no
  request for changes stands, and the branch record is not lost. Through the same escalation, once per branch
  (`ready_told`): a head GitHub's own update made keeps the mark, any other push drops it. The note: "It is ready
  to merge; <why>." (a stop on a "Deny wins" row names the row; any other stop is "this kind of change"), then who
  was asked to merge it, or that it waits for the owner. A change already sent to the
  owner for a person's word on it is not sent again as ready.
- **Nothing waits for someone on the repo.** After 3 sessions, 3 reviews that did not pass, a conflict that needs
  a merge, or a review that did not pass and a session that then changed nothing, the pull request goes to the
  owner or DevOps through the stuck issue's escalation, once per head (a serious objection: above), with a note that asks nothing of its author and says who was asked to look.
  `issue.py repos` says so.
- A **code-fix** needs rules 10 to 12, and its review session's pass recorded for this exact head. A new commit,
  anyone's, needs a new pass.
- It is kept current by GitHub adding a merge commit to its branch; nothing is rewritten.
- Dependency manifests and lock files stay "stop", as above.
- It is squash-merged at the head it checked, and its branch is left as it is. A merged code fix is watched on
  the default branch as below; if it is reverted, the pull request gets a comment and nothing is reopened.

## After a code fix merges

The background check watches the commit it made on the default branch. When every check named in `test_checks`
succeeds there, the fix is settled. When one fails there:

1. It makes a revert of that commit with git alone, no model, in a fresh copy, pushes it to
   `issue-it/<n>-revert-<pr>` and opens a pull request for it. The copy is removed afterwards.
2. Code merges pause for that repo (`code_merge_paused` in the config), until you run
   `set ... merge_code_fixes on --i-understand` again.
3. It reopens the issue, says why on it, and marks it `stuck`. A failed run on the reverted commit wakes no session.
4. It squash-merges the revert once it is still at the commit it made, current, `clean` and green, including the
   `test_checks`. A revert a person changed or closed is theirs. One left behind the default branch is reported
   with a FAILED line at every poll, for a person to update or merge, and so is one that has not merged after 6
   hours for any other reason (red, or blocked by a protection rule).

A failed run is one that ended `failure`, `timed_out` or `startup_failure`, in any run of a named check, even if
another run of the same name passed. `cancelled` or `skipped` is no result. If the named checks give no result on
the default branch for 6 hours, the poll says so with a FAILED line at every poll, and code fixes keep waiting;
`set ... merge_code_fixes on --i-understand` lets that one go. With more repos than `reads_per_poll`, every poll here
means every check that reads the repo, which is not every check (the rule is in the README, "Thousands of repos
from one sign-in").

If the revert can't be made (it conflicts), it stops: code merges pause, the issue says the owner is undoing it,
and the poll prints FAILED. Inside a session,
`lowrisk` judges only a pull request this skill opened for one of that session's issues; any other number is refused
before GitHub is asked. See `permissions.md`.

Keep this file and the `DENY`, `ALLOW`, `CODE`, `TEST` and `RISKY` lists and the limits in
`support/scripts/issue.py` the same. A test checks that every row name and limit is in both.
