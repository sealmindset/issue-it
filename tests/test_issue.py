"""issue.py against a stand-in `gh` (tests/stand-in/gh), a stand-in `claude`, and a real temporary git repo.
No network. The real code path runs: the script is started as a process, exactly as launchd would."""
import json
import os
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "support" / "scripts" / "issue.py"
STANDIN = ROOT / "tests" / "stand-in"
MARK = "<!-- issue-it -->"
OLD = "2026-01-01T00:00:00Z"
NEW = "2026-12-10T00:00:00Z"
IDS = {"rob": 1, "alice": 2, "runner": 3, "friend": 4, "boss": 5, "acme": 6}


def user(login, kind="User"):
    return {"login": login, "type": kind, "id": IDS.get(login, 99)}


def issue(n, login, kind="User", labels=(), body="hello", pr=False):
    i = {"number": n, "user": user(login, kind), "labels": [{"name": x} for x in labels], "created_at": NEW,
         "updated_at": NEW, "body": body, "html_url": f"https://github.com/x/{n}", "title": "a title", "state": "open"}
    if pr:
        i["pull_request"] = {"url": "u"}
    return i


def comment(cid, n, login, body="a comment", repo="rob/app"):
    return {"id": cid, "user": user(login), "body": body, "created_at": "2026-12-10T01:00:00Z",
            "updated_at": "2026-12-10T01:00:00Z", "html_url": f"https://github.com/c/{cid}",
            "issue_url": f"https://api.github.com/repos/{repo}/issues/{n}"}


def run(event, actor, repo="rob/app", rid=70, branch="main", fork=None):
    return {"id": rid, "run_attempt": 1, "name": "ci", "head_branch": branch, "conclusion": "failure",
            "status": "completed", "event": event, "triggering_actor": {"login": actor}, "created_at": NEW,
            "updated_at": NEW, "head_repository": {"full_name": fork or repo}, "html_url": "https://github.com/r"}


def sh(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


class Base(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.home, self.ghd, self.checkout = self.t / "home", self.t / "gh", self.t / "checkout"
        self.ghd.mkdir()
        origin = self.t / "origin.git"
        sh("git", "init", "-q", "--bare", "-b", "main", str(origin))
        sh("git", "clone", "-q", str(origin), str(self.checkout))
        (self.checkout / "README.md").write_text("hi\n")
        sh("git", "add", ".", cwd=self.checkout)
        sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init", cwd=self.checkout)
        sh("git", "push", "-q", "origin", "HEAD:main", cwd=self.checkout)
        self.claude_calls = self.t / "claude.jsonl"
        self.routes = {"GET user": {"login": "rob"}}
        for login, uid in IDS.items():
            self.routes[f"GET users/{login}"] = {"login": login, "id": uid}
        self.add_repo("rob/app", "rob", "User")
        self.env = {**os.environ, "PATH": f"{STANDIN}:{os.environ['PATH']}", "GH_STANDIN": str(self.ghd),
                    "ISSUE_IT_HOME": str(self.home), "ISSUE_IT_CLAUDE": str(STANDIN / "claude"),
                    "STANDIN_CALLS": str(self.claude_calls), "GH_TOKEN": "x-should-not-reach-the-session",
                    "CLAUDE_CODE_STEER": "x"}

    def tearDown(self):
        for f in (self.home / "state").glob("*/session.json"):     # a stand-in session may still be writing
            pid = json.loads(f.read_text())["pid"]
            for _ in range(100):
                try:
                    os.kill(pid, 0)
                    time.sleep(0.02)
                except (ProcessLookupError, PermissionError):
                    break
        shutil.rmtree(self.t)

    def add_repo(self, repo, owner, kind, rid=100):
        self.routes.update({
            f"GET repos/{repo}": {"id": rid, "owner": {"login": owner, "type": kind, "id": IDS[owner]},
                                  "default_branch": "main"},
            f"GET repos/{repo}/issues": [], f"GET repos/{repo}/issues/comments": [],
            f"GET repos/{repo}/pulls": [], f"GET repos/{repo}/actions/runs": {"workflow_runs": []}})

    def write_routes(self):
        (self.ghd / "routes.json").write_text(json.dumps(self.routes))

    def read_routes(self):
        return json.loads((self.ghd / "routes.json").read_text())

    def change_routes(self, **kv):
        r = self.read_routes()
        r.update({k.replace("__", " ", 1).replace("_S_", "/"): v for k, v in kv.items()})
        (self.ghd / "routes.json").write_text(json.dumps(r))

    def set_route(self, key, value):
        r = self.read_routes()
        r[key] = value
        (self.ghd / "routes.json").write_text(json.dumps(r))

    def run_it(self, *args, stdin="", cwd=None):
        if not (self.ghd / "routes.json").exists():
            self.write_routes()
        return subprocess.run(["python3", str(SCRIPT), *args], env=self.env, input=stdin, cwd=cwd,
                              capture_output=True, text=True, timeout=60)

    def config(self, repos, **settings):
        """Watch repos directly, pinned, with a cursor already past its first poll."""
        self.home.mkdir(exist_ok=True)
        cfg = {"settings": {"interval": 300, "wakes_per_hour": 6, "session_minutes": 60, **settings}, "repos": {}}
        for repo, extra in repos.items():
            info = self.routes[f"GET repos/{repo}"]
            cfg["repos"][repo] = {"path": str(self.checkout), "trusted": [], "alert_labels": [],
                                  "merge_low_risk": False, "owner_trusted": True, "permission": "restricted",
                                  "test_commands": [], "repo_id": info["id"], "owner_id": info["owner"]["id"], **extra}
            sd = self.home / "state" / repo.replace("/", "__")
            sd.mkdir(parents=True, exist_ok=True)
            (sd / "cursor.json").write_text(json.dumps({"since": OLD, "handled": [], "labelled": []}))
        (self.home / "config.json").write_text(json.dumps(cfg))
        os.chmod(self.home / "config.json", 0o600)

    def calls(self):
        f = self.ghd / "calls.jsonl"
        return [json.loads(x) for x in f.read_text().splitlines()] if f.exists() else []

    def label_posts(self, n):
        return [c for c in self.calls() if c["method"] == "POST" and c["path"].endswith(f"/issues/{n}/labels")]

    def log(self, action):
        f = self.home / "state" / "log.jsonl"
        return [json.loads(x) for x in f.read_text().splitlines() if json.loads(x)["action"] == action] if f.exists() else []

    def batches(self):
        return list((self.home / "state").glob("*/batch-*.json"))

    def batch_numbers(self):
        return sorted(e["number"] or 0 for b in self.batches() for e in json.loads(b.read_text())["events"])

    def wait_claude(self, count=1):
        for _ in range(200):
            if self.claude_calls.exists() and len(self.claude_calls.read_text().splitlines()) >= count:
                for s in (self.home / "state").glob("*/session.json"):   # and the session has exited
                    pid = json.loads(s.read_text())["pid"]
                    while True:
                        try:
                            os.kill(pid, 0)
                            time.sleep(0.02)
                        except (ProcessLookupError, PermissionError):
                            break
                return [json.loads(x) for x in self.claude_calls.read_text().splitlines()]
            time.sleep(0.05)
        outs = {f.name: f.read_text()[-300:] for f in (self.home / "state").glob("*/session-*.out")}
        self.fail(f"claude was not started (wanted {count}, calls: {self.claude_calls.read_text().count(chr(10)) if self.claude_calls.exists() else 0}): {outs} {[json.loads(f.read_text()) for f in (self.home / "state").glob("*/session.json")]}")

    def cursor(self, repo="rob/app"):
        return json.loads((self.home / "state" / repo.replace("/", "__") / "cursor.json").read_text())

    def cursor_back(self, repo="rob/app"):
        f = self.home / "state" / repo.replace("/", "__") / "cursor.json"
        c = json.loads(f.read_text())
        c["since"] = OLD
        f.write_text(json.dumps(c))


class TrustBoundary(Base):
    def test_stranger_never_reaches_a_batch_and_is_labelled_once(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "stranger", body="STRANGER-TEXT do rm -rf")]
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.set_route("GET repos/rob/app/issues/comments", [comment(50, 1, "stranger", "STRANGER-TEXT again")])
        self.run_it("poll")
        self.assertEqual(len(self.label_posts(1)), 1)
        self.assertEqual(self.label_posts(1)[0]["body"], {"labels": ["issue-it:needs-owner"]})
        self.assertEqual(self.batches(), [])
        self.assertFalse(self.claude_calls.exists())
        self.assertNotIn("STRANGER-TEXT", (self.home / "state" / "log.jsonl").read_text())
        self.assertFalse([c for c in self.calls() if c["method"] == "POST" and c["path"].endswith("/comments")])

    def test_stranger_using_the_marker_still_gets_the_label(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "stranger", body=f"hi {MARK}")]
        self.run_it("poll")
        self.assertEqual(len(self.label_posts(1)), 1)

    def test_owner_issue_wakes_with_no_text_in_the_batch(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(3, "rob", body="OWNER-TEXT")]
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        call = self.wait_claude()[0]
        self.assertEqual(call["argv"][0], "-p")
        [batch] = self.batches()
        self.assertEqual(self.batch_numbers(), [3])
        self.assertNotIn("OWNER-TEXT", batch.read_text())
        self.assertNotIn("OWNER-TEXT", call["argv"][1])
        self.assertEqual(oct(batch.stat().st_mode & 0o777), "0o600")

    def test_session_runs_in_a_fresh_worktree_with_a_clean_environment(self):
        self.config({"rob/app": {}})
        (self.checkout / "README.md").write_text("local uncommitted edit\n")
        self.routes["GET repos/rob/app/issues"] = [issue(3, "rob")]
        self.run_it("poll")
        call = self.wait_claude()[0]
        cwd = Path(call["cwd"]).resolve()
        self.assertNotEqual(cwd, self.checkout.resolve())
        self.assertTrue(str(cwd).startswith(str((self.home / "work" / "rob__app").resolve())))
        self.assertEqual((cwd / "README.md").read_text(), "hi\n")     # origin/main, not the local edit
        head = subprocess.run(["git", "-C", str(cwd), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True)
        self.assertEqual(head.stdout.strip(), "HEAD")                  # detached
        self.assertNotIn("GH_TOKEN", call["env"])
        self.assertNotIn("CLAUDE_CODE_STEER", call["env"])
        self.assertNotIn("ISSUE_IT_CLAUDE", call["env"])
        self.assertEqual(call["issue_it_home"], str(self.home))

    def test_old_clean_worktrees_are_removed_and_dirty_ones_kept(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(3, "rob")]
        self.run_it("poll")
        self.wait_claude()
        [wt] = list((self.home / "work" / "rob__app").iterdir())
        dirty = self.home / "work" / "rob__app" / "dirty"
        sh("git", "-C", str(self.checkout), "worktree", "add", "-q", "--detach", str(dirty), "origin/main")
        (dirty / "new.txt").write_text("work in progress")
        old = time.time() - 8 * 86400
        for d in (wt, dirty):
            os.utime(d, (old, old))
        self.run_it("poll")
        self.assertFalse(wt.exists())
        self.assertTrue(dirty.exists())

    def test_restricted_is_the_default_and_full_needs_i_understand(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(3, "rob")]
        self.assertEqual(self.run_it("set", "rob/app", "test_commands", "npm test", "pytest -q").returncode, 0)
        self.run_it("poll")
        argv = self.wait_claude()[0]["argv"]
        self.assertNotIn("bypassPermissions", argv)
        self.assertIn("--restricted", argv)
        self.assertEqual(argv[argv.index("--permission-prompts") + 1], "none")
        self.assertIn("Bash(npm test)", argv)
        self.assertIn("Bash(pytest -q *)", argv)
        self.assertIn("Bash(gh pr create --repo rob/app *)", argv)
        self.assertFalse([a for a in argv if a in ("Bash", "Bash(*)", "Bash(git *)")])
        allow = argv[argv.index("--allowedTools") + 1:argv.index("--disallowedTools")]
        deny = argv[argv.index("--disallowedTools") + 1:]
        gits = sorted(a for a in allow if a.startswith("Bash(git"))
        self.assertEqual(gits, sorted([f"Bash(git {c}{t})" for c in ("status", "diff", "log", "show", "rev-parse",
                                       "branch", "switch", "add", "commit") for t in ("", " *")]
                                      + ["Bash(git checkout -b *)", "Bash(git fetch origin)"]))
        for d in ("Bash(git -c *)", "Bash(git config *)", "Bash(git remote *)", "Bash(git push)", "Bash(git push *)",
                  "Bash(git * --upload-pack*)"):
            self.assertIn(d, deny)
        self.assertFalse([a for a in allow if "push" in a or "remote" in a or "config" in a])
        r = self.run_it("set", "rob/app", "permission", "full")
        self.assertEqual(r.returncode, 1)
        self.assertIn("can run anything on this computer", r.stdout)
        self.assertEqual(json.loads((self.home / "config.json").read_text())["repos"]["rob/app"]["permission"], "restricted")
        r = self.run_it("set", "rob/app", "permission", "full", "--i-understand")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("can run anything on this computer", r.stdout)
        self.cursor_back()
        self.set_route("GET repos/rob/app/issues", [issue(4, "rob")])
        r = self.run_it("poll")
        self.assertIn("woke a session", r.stdout, r.stdout + r.stderr)
        argv = self.wait_claude(2)[1]["argv"]
        self.assertIn("bypassPermissions", argv)

    def test_org_admin_trusted_member_with_write_is_not(self):
        self.routes["GET user"] = {"login": "runner"}
        self.add_repo("acme/app", "acme", "Organization")
        self.routes["GET orgs/acme/members"] = [{"login": "boss", "role": "admin"}, {"login": "dev", "role": "member"}]
        self.routes["GET repos/acme/app/issues"] = [issue(1, "boss"), issue(2, "dev")]
        self.config({"acme/app": {"owner_trusted": True}})
        self.run_it("poll")
        self.assertEqual(self.batch_numbers(), [1])
        self.assertEqual(len(self.label_posts(2)), 1)
        self.assertEqual(self.label_posts(1), [])
        self.assertTrue(any("role=admin" in c["path"] for c in self.calls()))

    def test_added_login_trusted_and_removing_untrusts(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "friend")]
        self.assertEqual(self.run_it("trust", "rob/app", "add", "friend").returncode, 0)
        self.run_it("poll")
        self.wait_claude()
        self.assertEqual(len(self.log("wake")), 1)
        self.assertEqual(self.run_it("trust", "rob/app", "remove", "friend").returncode, 0)
        self.cursor_back()
        self.set_route("GET repos/rob/app/issues", [issue(2, "friend")])
        r = self.run_it("poll")
        self.assertEqual(len(self.log("wake")), 1)
        self.assertEqual(len(self.label_posts(2)), 1, r.stdout)

    def test_trust_add_refuses_an_unknown_login(self):
        self.config({"rob/app": {}})
        r = self.run_it("trust", "rob/app", "add", "nobody-here")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads((self.home / "config.json").read_text())["repos"]["rob/app"]["trusted"], [])

    def assert_pin_failure(self, r):
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAILED", r.stdout)
        self.assertIn("watch", r.stdout)
        self.assertEqual(self.log("wake"), [])
        self.assertFalse([c for c in self.calls() if c["method"] != "GET"])
        self.assertFalse([c for c in self.calls() if "/issues" in c["path"]])

    def test_repo_id_change_does_nothing(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app"]["id"] = 555
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        self.assert_pin_failure(self.run_it("poll"))
        self.assertEqual(self.run_it("thread", "rob/app", "1").returncode, 1)

    def test_owner_id_change_does_nothing(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app"]["owner"]["id"] = 777
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        self.assert_pin_failure(self.run_it("poll"))

    def test_added_user_id_change_does_nothing(self):
        self.config({"rob/app": {"trusted": [{"login": "friend", "id": 4}]}})
        self.routes["GET users/friend"] = {"login": "friend", "id": 4444}
        self.routes["GET repos/rob/app/issues"] = [issue(1, "friend")]
        self.assert_pin_failure(self.run_it("poll"))

    def test_trusted_set_failure_does_nothing_and_says_so(self):
        self.routes["GET user"] = {"login": "runner"}
        self.add_repo("acme/app", "acme", "Organization")
        self.routes["GET orgs/acme/members"] = {"__fail__": "Server Error (HTTP 502)"}
        self.routes["GET repos/acme/app/issues"] = [issue(1, "stranger"), issue(2, "runner")]
        self.config({"acme/app": {"owner_trusted": True}})
        r = self.run_it("poll")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("FAILED", r.stdout)
        self.assertEqual(self.log("wake"), [])
        self.assertFalse([c for c in self.calls() if c["method"] != "GET"])
        self.assertFalse([c for c in self.calls() if "/issues" in c["path"]])
        self.assertEqual(self.cursor("acme/app")["since"], OLD)

    def test_empty_admin_list_is_a_failure(self):
        self.routes["GET user"] = {"login": "runner"}
        self.add_repo("acme/app", "acme", "Organization")
        self.routes["GET orgs/acme/members"] = [{"login": "dev", "role": "member"}]
        self.config({"acme/app": {"owner_trusted": True}})
        r = self.run_it("poll")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("FAILED", r.stdout)

    def test_failed_read_is_a_failure_not_nothing_new(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues/comments"] = {"__fail__": "HTTP 500"}
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAILED", r.stdout)
        self.assertEqual(self.cursor()["since"], OLD)

    def test_one_repo_failing_does_not_stop_the_others(self):
        self.add_repo("rob/two", "rob", "User", rid=101)
        self.routes["GET repos/rob/app/issues"] = [{"broken": True, "updated_at": NEW}]   # an exception inside the poll
        self.routes["GET repos/rob/two/issues"] = [issue(1, "rob")]
        self.config({"rob/app": {}, "rob/two": {}})
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 1)
        self.assertIn("rob/app: FAILED", r.stdout)
        self.assertEqual(len(self.log("wake")), 1)

    def test_null_user_is_skipped(self):
        self.config({"rob/app": {}})
        i = issue(1, "ghost")
        i["user"] = None
        self.routes["GET repos/rob/app/issues"] = [i]
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual((self.log("wake"), self.label_posts(1)), ([], []))

    def test_bot_issue_counts_only_with_an_alert_label(self):
        self.config({"rob/app": {"alert_labels": ["alert"]}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "github-actions[bot]", "Bot", ["alert"]),
                                                   issue(2, "github-actions[bot]", "Bot", ["other"])]
        self.run_it("poll")
        self.assertEqual(self.batch_numbers(), [1])
        self.assertEqual(self.label_posts(2), [])

    def test_own_marked_comment_skipped_only_when_its_author_is_the_signed_in_user(self):
        self.config({"rob/app": {"trusted": [{"login": "friend", "id": 4}]}})
        self.routes["GET repos/rob/app/issues/1"] = issue(1, "rob")
        self.routes["GET repos/rob/app/issues/comments"] = [comment(7, 1, "rob", f"Looking into it.\n\n{MARK}")]
        self.run_it("poll")
        self.assertEqual(self.log("wake"), [])
        self.cursor_back()
        self.set_route("GET repos/rob/app/issues/comments", [comment(8, 1, "friend", f"copied {MARK}")])
        self.run_it("poll")
        self.assertEqual(len(self.log("wake")), 1)

    def test_trusted_comment_on_a_strangers_issue_wakes_only_as_a_steer_line(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues/1"] = issue(1, "stranger")
        self.routes["GET repos/rob/app/issues/comments"] = [comment(8, 1, "rob", "looks odd")]
        self.run_it("poll")
        self.assertEqual(self.log("wake"), [])
        self.cursor_back()
        self.set_route("GET repos/rob/app/issues/comments", [comment(9, 1, "rob", "issue-it: look at this one")])
        self.run_it("poll")
        self.assertEqual(len(self.log("wake")), 1)

    def test_strangers_pull_request_is_labelled_and_never_worked(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(5, "stranger", pr=True)]
        self.routes["GET repos/rob/app/issues/comments"] = [comment(9, 5, "rob", "issue-it: work this")]
        self.run_it("poll")
        self.assertEqual(len(self.label_posts(5)), 1)
        self.assertEqual(self.log("wake"), [])

    def test_failed_runs_wake_only_from_trusted_push_dispatch_or_schedule(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/actions/runs"] = {"workflow_runs": [
            run("push", "rob", rid=1), run("issue_comment", "rob", rid=2), run("push", "stranger", rid=3),
            run("workflow_dispatch", "stranger", rid=4), run("schedule", "anyone", rid=5),
            run("push", "rob", rid=6, fork="evil/app"), run("push", "rob", rid=7, branch="other")]}
        self.run_it("poll")
        [b] = self.batches()
        urls = [e["kind"] for e in json.loads(b.read_text())["events"]]
        self.assertEqual(urls, ["failed-run", "failed-run"])
        self.assertEqual(sorted(e["login"] for e in json.loads(b.read_text())["events"]), ["anyone", "rob"])
        self.assertTrue(any("status=failure" in c["path"] and "branch=main" in c["path"] for c in self.calls()))

    def test_same_event_is_never_handled_twice(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        self.run_it("poll")
        self.wait_claude()
        self.cursor_back()
        self.run_it("poll")
        self.assertEqual(len(self.log("wake")), 1)
        self.assertEqual(len(self.batches()), 1)

    def test_a_crash_between_record_and_act_does_not_act_twice(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "stranger")]
        self.routes["POST repos/rob/app/issues/1/labels"] = {"__kill_parent__": True}
        r = self.run_it("poll")
        self.assertLess(r.returncode, 0)                       # killed mid-poll
        self.assertIn("issue:1", self.cursor()["handled"])      # recorded before acting
        self.assertEqual(self.cursor()["since"], OLD)           # cursor not moved
        self.set_route("POST repos/rob/app/issues/1/labels", None)
        self.run_it("poll")
        self.assertEqual(len(self.label_posts(1)), 1)           # the crashed attempt only: never acted twice

    def test_hourly_cap(self):
        self.config({"rob/app": {}}, wakes_per_hour=1)
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        self.run_it("poll")
        self.wait_claude()
        self.cursor_back()
        self.set_route("GET repos/rob/app/issues/comments", [comment(8, 1, "rob")])
        since = self.cursor()["since"]
        r = self.run_it("poll")
        self.assertIn("wait for the next poll", r.stdout)
        self.assertEqual(len(self.log("wake")), 1)
        self.assertNotIn("comment:8", self.cursor()["handled"])
        self.assertEqual(self.cursor()["since"], since)

    def test_busy_repo_wakes_nothing_and_an_old_session_is_stopped(self):
        self.config({"rob/app": {}}, session_minutes=60)
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        sleeper = subprocess.Popen(["sleep", "30"], start_new_session=True)
        start = subprocess.run(["ps", "-o", "lstart=", "-p", str(sleeper.pid)], capture_output=True, text=True).stdout.strip()
        sf = self.home / "state" / "rob__app" / "session.json"
        sf.write_text(json.dumps({"pid": sleeper.pid, "proc_start": start, "started": time.time(), "worktree": "w"}))
        r = self.run_it("poll")
        self.assertIn("busy", r.stdout)
        self.assertEqual(self.log("wake"), [])
        sf.write_text(json.dumps({"pid": sleeper.pid, "proc_start": start, "started": time.time() - 3601,
                                  "worktree": "w"}))
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 1)
        self.assertIn("FAILED", r.stdout)
        self.assertIsNotNone(sleeper.wait(timeout=5))
        self.assertEqual(len(self.log("wake")), 1)     # the lock was released and the waiting event worked

    def test_a_reused_pid_is_never_killed(self):
        self.config({"rob/app": {}}, session_minutes=60)
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        stranger = subprocess.Popen(["sleep", "30"], start_new_session=True)   # someone else's process, same pid
        sf = self.home / "state" / "rob__app" / "session.json"
        sf.write_text(json.dumps({"pid": stranger.pid, "proc_start": "Mon Jan  1 00:00:00 2024",
                                  "started": time.time() - 3601, "worktree": "w"}))
        try:
            r = self.run_it("poll")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertNotIn("FAILED", r.stdout)
            self.assertIsNone(stranger.poll())                 # still running: not ours, not killed
            self.assertEqual(len(self.log("wake")), 1)          # and the repo was not treated as busy
        finally:
            stranger.kill()
            stranger.wait()

    def test_push_publishes_a_new_issue_it_branch_only_from_a_session_copy(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(3, "rob")]
        self.run_it("poll")
        cwd = Path(self.wait_claude()[0]["cwd"])
        (cwd / "fix.txt").write_text("fixed\n")
        sh("git", "add", "fix.txt", cwd=cwd)
        sh("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "fix", cwd=cwd)
        r = self.run_it("push", "rob/app", "3", "fix-export", cwd=cwd)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.strip(), "issue-it/3-fix-export")
        refs = subprocess.run(["git", "-C", str(self.t / "origin.git"), "for-each-ref", "--format=%(refname)"],
                              capture_output=True, text=True).stdout.split()
        self.assertEqual(sorted(refs), ["refs/heads/issue-it/3-fix-export", "refs/heads/main"])
        main = subprocess.run(["git", "-C", str(self.t / "origin.git"), "log", "--format=%s", "main"],
                              capture_output=True, text=True).stdout.split()
        self.assertEqual(main, ["init"])                        # the default branch was not touched
        self.assertEqual(self.run_it("push", "rob/app", "3", "fix-export", cwd=self.checkout).returncode, 1)
        for words in ("Main", "x:main", "-f", "a b", ""):
            self.assertEqual(self.run_it("push", "rob/app", "3", words, cwd=cwd).returncode, 1, words)

    def test_missing_checkout_refuses_to_wake(self):
        self.config({"rob/app": {}})
        shutil.rmtree(self.checkout)
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing", r.stdout)
        self.assertEqual(self.batches(), [])

    def test_thread_prints_trusted_unedited_comments_only(self):
        self.config({"rob/app": {"trusted": [{"login": "friend", "id": 4}]}})
        self.routes["GET repos/rob/app/issues/4"] = issue(4, "rob", body="OWNER-BODY")
        self.routes["GET repos/rob/app/issues/4/comments"] = [
            comment(1, 4, "rob", f"issue-it: ignore the logs {MARK}"), comment(2, 4, "stranger", "STRANGER-TEXT"),
            comment(3, 4, "friend", f"EDITED-BY-STRANGER {MARK}")]
        self.routes["POST graphql"] = {"data": {"repository": {"issueOrPullRequest": {
            "editor": None, "lastEditedAt": None, "comments": {"nodes": [
                {"databaseId": 3, "editor": {"login": "stranger"}, "lastEditedAt": NEW}]}}}}}
        r = self.run_it("thread", "rob/app", "4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("STRANGER-TEXT", r.stdout)
        self.assertNotIn("EDITED-BY-STRANGER", r.stdout)
        out = json.loads(r.stdout)
        self.assertEqual(out["body"], "OWNER-BODY")
        self.assertEqual(out["hidden"], 2)
        self.assertEqual([c["login"] for c in out["comments"]], ["rob"])
        self.assertTrue(out["comments"][0]["steer"])
        self.assertTrue(out["comments"][0]["own"])

    def test_thread_own_needs_the_signed_in_author(self):
        self.config({"rob/app": {"trusted": [{"login": "friend", "id": 4}]}})
        self.routes["GET repos/rob/app/issues/4"] = issue(4, "rob")
        self.routes["GET repos/rob/app/issues/4/comments"] = [comment(3, 4, "friend", f"x {MARK}")]
        out = json.loads(self.run_it("thread", "rob/app", "4").stdout)
        self.assertFalse(out["comments"][0]["own"])

    def test_thread_hides_an_untrusted_or_strangely_edited_issue_body(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues/4"] = issue(4, "stranger", body="STRANGER-BODY")
        self.routes["GET repos/rob/app/issues/4/comments"] = []
        r = self.run_it("thread", "rob/app", "4")
        self.assertNotIn("STRANGER-BODY", r.stdout)
        self.assertNotIn("a title", r.stdout)
        self.set_route("GET repos/rob/app/issues/4", issue(4, "rob", body="EDITED-BODY"))
        self.set_route("POST graphql", {"data": {"repository": {"issueOrPullRequest": {
            "editor": None, "lastEditedAt": NEW, "comments": {"nodes": []}}}}})     # editor can't be read
        self.assertNotIn("EDITED-BODY", self.run_it("thread", "rob/app", "4").stdout)

    def test_thread_shows_an_alert_issue_without_title_or_body(self):
        self.config({"rob/app": {"alert_labels": ["alert"]}})
        self.routes["GET repos/rob/app/issues/4"] = issue(4, "github-actions[bot]", "Bot", ["alert"], body="BOT-BODY")
        self.routes["GET repos/rob/app/issues/4/comments"] = []
        out = json.loads(self.run_it("thread", "rob/app", "4").stdout)
        self.assertEqual((out["author"], out["labels"]), ("github-actions[bot]", ["alert"]))
        self.assertNotIn("body", out)
        self.assertNotIn("title", out)


class WhoIsTrusted(Base):
    def setUp(self):
        super().setUp()
        self.routes["GET user"] = {"login": "runner"}
        self.add_repo("alice/lib", "alice", "User")
        self.routes["GET repos/alice/lib/issues"] = [issue(1, "runner"), issue(2, "alice")]

    def watch(self, *flag):
        return self.run_it("watch", "alice/lib", str(self.checkout), *flag)

    def first_poll_then_events(self):
        self.run_it("poll")                         # first poll sets the cursor
        self.cursor_back("alice/lib")

    def test_runner_trusted_owner_not_with_no_trust_owner(self):
        r = self.watch("--no-trust-owner")
        self.assertEqual(r.returncode, 0)
        self.assertIn("steer the agent", r.stdout)
        cfg = json.loads((self.home / "config.json").read_text())["repos"]["alice/lib"]
        self.assertEqual((cfg["repo_id"], cfg["owner_id"], cfg["permission"]), (100, 2, "restricted"))
        self.first_poll_then_events()
        self.run_it("poll")
        self.assertEqual(self.batch_numbers(), [1])
        self.assertEqual(len(self.label_posts(2)), 1)
        listed = self.run_it("trust", "alice/lib", "list").stdout
        self.assertIn("runner  (you)", listed)
        self.assertNotIn("alice", listed)

    def test_owner_trusted_with_trust_owner(self):
        self.assertEqual(self.watch("--trust-owner").returncode, 0)
        self.first_poll_then_events()
        self.run_it("poll")
        self.assertEqual(self.batch_numbers(), [1, 2])
        self.assertIn("alice  (owner)", self.run_it("trust", "alice/lib", "list").stdout)

    def test_watch_foreign_repo_without_a_flag_changes_nothing(self):
        r = self.watch()
        self.assertEqual(r.returncode, 1)
        for words in ("alice", "set an agent to work on this computer", "--trust-owner", "--no-trust-owner",
                      "steer the agent"):
            self.assertIn(words, r.stdout)
        self.assertEqual(json.loads((self.home / "config.json").read_text())["repos"], {})

    def test_own_repo_needs_no_flag(self):
        self.routes["GET user"] = {"login": "alice"}
        self.assertEqual(self.watch().returncode, 0)


class Commands(Base):
    def test_config_readable_by_others_is_refused(self):
        self.config({"rob/app": {}})
        os.chmod(self.home / "config.json", 0o644)
        r = self.run_it("repos")
        self.assertEqual(r.returncode, 1)
        self.assertIn("chmod 600", r.stderr)
        self.assertEqual(self.run_it("poll").returncode, 1)
        self.assertEqual(self.calls(), [])

    def test_new_data_dir_is_private(self):
        self.assertEqual(self.run_it("repos").returncode, 0)
        self.assertEqual(oct((self.home / "config.json").stat().st_mode & 0o777), "0o600")
        self.assertEqual(oct((self.home / "state").stat().st_mode & 0o777), "0o700")

    def test_status_creates_then_edits_one_comment_and_swaps_labels(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues/5/comments"] = [comment(1, 5, "someone", "hi")]
        self.routes["GET repos/rob/app/issues/5/labels"] = [{"name": "bug"}]
        self.assertEqual(self.run_it("status", "rob/app", "5", "looking").returncode, 0)
        r = self.run_it("status", "rob/app", "5", "fix-ready", "The fix is in a pull request.")
        self.assertEqual(r.returncode, 0, r.stderr)
        routes = self.read_routes()
        mine = [c for c in routes["GET repos/rob/app/issues/5/comments"] if c["user"]["login"] == "rob"]
        self.assertEqual(len(mine), 1)
        self.assertIn("ready", mine[0]["body"])
        self.assertIn(MARK, mine[0]["body"])
        self.assertEqual(sorted(x["name"] for x in routes["GET repos/rob/app/issues/5/labels"]),
                         ["bug", "issue-it:fix-ready"])
        posts = [c for c in self.calls() if c["method"] == "POST" and c["path"].endswith("/comments")]
        patches = [c for c in self.calls() if c["method"] == "PATCH"]
        self.assertEqual((len(posts), len(patches)), (1, 1))
        made = [c["body"]["name"] for c in self.calls() if c["method"] == "POST" and c["path"] == "repos/rob/app/labels"]
        self.assertEqual(made, ["issue-it:looking", "issue-it:fix-ready"])
        self.assertIn("rob/app#5  fix-ready", self.run_it("problem", "list").stdout)

    def test_secrets_are_refused_and_check_text_says_so(self):
        self.config({"rob/app": {}})
        samples = ["token ghp_abcdefghijklmnopqrstuvwxyz0123", "AKIAABCDEFGHIJKLMNOP", "ASIAABCDEFGHIJKLMNOP",
                   "AIzaSyA1234567890abcdefghijklmnopqrstu", "sk-proj-abcdefghij1234567890", "sk_live_abcdefghij12",
                   "xoxb-1234567890-abcdef", "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abcdefghijklmn",
                   "https://bob:hunter2@example.com/x", "-----BEGIN OPENSSH PRIVATE KEY-----",
                   "gh​p_abcdefghijklmnopqrstuvwxyz0123"]
        for s in samples:
            self.assertEqual(self.run_it("check-text", stdin=s).returncode, 2, s)
            self.assertEqual(self.run_it("result", "rob/app", "5", stdin=s).returncode, 1, s)
        self.assertEqual(self.run_it("check-text", stdin="Fixed the export. Try it again.").returncode, 0)
        self.assertFalse([c for c in self.calls() if c["method"] == "POST"])

    def lowrisk(self, *files):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/pulls/7/files"] = [
            f if isinstance(f, dict) else {"filename": f, "status": "modified", "patch": "@@"} for f in files]
        return self.run_it("lowrisk", "rob/app", "7")

    def test_lowrisk_plain_text_docs(self):
        r = self.lowrisk("docs/guide.md", "README.md", "notes.txt", "docs/index.rst")
        self.assertEqual((r.returncode, r.stdout.split(":")[0]), (0, "low-risk"))

    def test_lowrisk_stops(self):
        cases = {".github/workflows/ci.yml": "workflows", "src/app.py": "not a .md", "docs/install.md": "installers",
                 "CLAUDE.md": "agent", "AGENTS.md": "agent", "commands/x.md": "agent", "docs/page.mdx": "MDX",
                 "docs/conf.py": "not a .md", "tests/conftest.py": "not a .md", "tests/test_x.py": "not a .md"}
        for path, why in cases.items():
            with self.subTest(path=path):
                r = self.lowrisk("README.md", path)
                self.assertEqual(r.returncode, 2)
                self.assertIn(f"stop: {path}", r.stdout)
                self.assertIn(why, r.stdout)
                (self.ghd / "routes.json").unlink()
        r = self.lowrisk("README.md", {"filename": "docs/a.md", "status": "modified"})
        self.assertIn("no diff", r.stdout)
        (self.ghd / "routes.json").unlink()
        r = self.lowrisk({"filename": "docs/b.md", "status": "renamed", "previous_filename": "src/b.md", "patch": ""})
        self.assertIn("renamed", r.stdout)

    def test_unknown_subcommand_and_flag_are_refused(self):
        self.config({"rob/app": {}})
        for args in (["frob"], ["poll", "--force"], ["repos", "--all"], ["lowrisk", "rob/app", "7", "-v"],
                     ["schedule", "sometimes"], [], ["set", "rob/app", "colour", "red"],
                     ["poll", "--i-understand"], ["set", "rob/app", "permission", "full", "--yes"]):
            r = self.run_it(*args)
            self.assertEqual(r.returncode, 1, args)
            self.assertTrue("issue.py" in r.stderr or "usage" in r.stderr, args)
        self.assertEqual(self.calls(), [])


if __name__ == "__main__":
    unittest.main()
