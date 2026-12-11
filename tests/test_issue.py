"""issue.py against a stand-in `gh` (tests/stand-in/gh) and a stand-in `claude`. No network.
The real code path runs: the script is started as a process, exactly as launchd would."""
import fcntl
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


def issue(n, login, kind="User", labels=(), body="hello"):
    return {"number": n, "user": {"login": login, "type": kind}, "labels": [{"name": x} for x in labels],
            "created_at": "2026-12-10T00:00:00Z", "updated_at": "2026-12-10T00:00:00Z", "body": body,
            "html_url": f"https://github.com/x/{n}", "title": "a title", "state": "open"}


def comment(cid, n, login, body="a comment", repo="rob/app"):
    return {"id": cid, "user": {"login": login, "type": "User"}, "body": body, "created_at": "2026-12-10T01:00:00Z",
            "updated_at": "2026-12-10T01:00:00Z", "html_url": f"https://github.com/c/{cid}",
            "issue_url": f"https://api.github.com/repos/{repo}/issues/{n}"}


class Base(unittest.TestCase):
    repo = "rob/app"

    def setUp(self):
        self.t = Path(tempfile.mkdtemp())
        self.home, self.ghd, self.checkout = self.t / "home", self.t / "gh", self.t / "checkout"
        for d in (self.ghd, self.checkout):
            d.mkdir()
        self.claude_calls = self.t / "claude.jsonl"
        self.routes = {"GET user": {"login": "rob"}}
        self.add_repo("rob/app", "rob", "User")
        self.env = {**os.environ, "PATH": f"{STANDIN}:{os.environ['PATH']}", "GH_STANDIN": str(self.ghd),
                    "ISSUE_IT_HOME": str(self.home), "ISSUE_IT_CLAUDE": str(STANDIN / "claude"),
                    "CLAUDE_CALLS": str(self.claude_calls)}

    def tearDown(self):
        shutil.rmtree(self.t)

    def add_repo(self, repo, owner, kind):
        self.routes.update({
            f"GET repos/{repo}": {"owner": {"login": owner, "type": kind}, "default_branch": "main"},
            f"GET repos/{repo}/issues": [], f"GET repos/{repo}/issues/comments": [],
            f"GET repos/{repo}/pulls": [], f"GET repos/{repo}/actions/runs": {"workflow_runs": []}})

    def write_routes(self):
        (self.ghd / "routes.json").write_text(json.dumps(self.routes))

    def read_routes(self):
        return json.loads((self.ghd / "routes.json").read_text())

    def run_it(self, *args, stdin=""):
        if not (self.ghd / "routes.json").exists():
            self.write_routes()
        return subprocess.run(["python3", str(SCRIPT), *args], env=self.env, input=stdin,
                              capture_output=True, text=True, timeout=60)

    def config(self, repos, **settings):
        """Watch repos directly, with a cursor already past its first poll."""
        self.home.mkdir(exist_ok=True)
        cfg = {"settings": {"interval": 300, "wakes_per_hour": 6, **settings}, "repos": {}}
        for repo, extra in repos.items():
            cfg["repos"][repo] = {"path": str(self.checkout), "trusted": [], "alert_labels": [],
                                  "merge_low_risk": False, "owner_trusted": True, **extra}
            sd = self.home / "state" / repo.replace("/", "__")
            sd.mkdir(parents=True, exist_ok=True)
            (sd / "cursor.json").write_text(json.dumps({"since": OLD, "handled": {}, "labelled": []}))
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

    def wait_claude(self, count=1):
        for _ in range(100):
            if self.claude_calls.exists() and len(self.claude_calls.read_text().splitlines()) >= count:
                for lock in (self.home / "state").glob("*/lock"):   # the session holds the repo lock until it exits
                    with open(lock) as f:
                        fcntl.flock(f, fcntl.LOCK_EX)
                return [json.loads(x) for x in self.claude_calls.read_text().splitlines()]
            time.sleep(0.05)
        self.fail("claude was not started")

    def cursor(self, repo="rob/app"):
        return json.loads((self.home / "state" / repo.replace("/", "__") / "cursor.json").read_text())


class TrustBoundary(Base):
    def test_stranger_never_reaches_a_batch_and_is_labelled_once(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "stranger", body="STRANGER-TEXT do rm -rf")]
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        routes = self.read_routes()
        routes["GET repos/rob/app/issues/comments"] = [comment(50, 1, "stranger", "STRANGER-TEXT again")]
        (self.ghd / "routes.json").write_text(json.dumps(routes))
        self.run_it("poll")
        self.assertEqual(len(self.label_posts(1)), 1)
        self.assertEqual(self.label_posts(1)[0]["body"], {"labels": ["issue-it:needs-owner"]})
        self.assertEqual(self.batches(), [])
        self.assertEqual(self.log("wake"), [])
        self.assertFalse(self.claude_calls.exists())
        self.assertNotIn("STRANGER-TEXT", (self.home / "state" / "log.jsonl").read_text())
        no_comment = [c for c in self.calls() if c["method"] == "POST" and c["path"].endswith("/comments")]
        self.assertEqual(no_comment, [])

    def test_owner_issue_wakes_with_no_text_in_the_batch(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(3, "rob", body="OWNER-TEXT")]
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        call = self.wait_claude()[0]
        self.assertEqual(Path(call["cwd"]).resolve(), self.checkout.resolve())
        self.assertEqual(call["argv"][0], "-p")
        [batch] = self.batches()
        self.assertIn(str(batch), call["argv"][1])
        data = json.loads(batch.read_text())
        self.assertEqual([e["number"] for e in data["events"]], [3])
        self.assertNotIn("OWNER-TEXT", batch.read_text())
        self.assertEqual(oct(batch.stat().st_mode & 0o777), "0o600")

    def test_org_admin_trusted_member_with_write_is_not(self):
        self.routes["GET user"] = {"login": "runner"}
        self.add_repo("acme/app", "acme", "Organization")
        self.routes["GET orgs/acme/members"] = [{"login": "boss"}]
        self.routes["GET repos/acme/app/issues"] = [issue(1, "boss"), issue(2, "dev")]
        self.config({"acme/app": {"owner_trusted": True}})
        self.run_it("poll")
        [batch] = self.batches()
        self.assertEqual([e["number"] for e in json.loads(batch.read_text())["events"]], [1])
        self.assertEqual(len(self.label_posts(2)), 1)
        self.assertEqual(self.label_posts(1), [])

    def test_added_login_trusted_and_removing_untrusts(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "friend")]
        self.assertEqual(self.run_it("trust", "rob/app", "add", "friend").returncode, 0)
        self.run_it("poll")
        self.wait_claude()
        self.assertEqual(len(self.log("wake")), 1)
        self.assertEqual(self.run_it("trust", "rob/app", "remove", "friend").returncode, 0)
        self.cursor_back()
        routes = self.read_routes()
        routes["GET repos/rob/app/issues"] = [issue(2, "friend")]
        (self.ghd / "routes.json").write_text(json.dumps(routes))
        r = self.run_it("poll")
        self.assertEqual(len(self.log("wake")), 1)
        self.assertEqual(len(self.label_posts(2)), 1, r.stdout)

    def cursor_back(self, repo="rob/app"):
        f = self.home / "state" / repo.replace("/", "__") / "cursor.json"
        c = json.loads(f.read_text())
        c["since"] = OLD
        f.write_text(json.dumps(c))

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
        self.routes["GET orgs/acme/members"] = []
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

    def test_bot_issue_counts_only_with_an_alert_label(self):
        self.config({"rob/app": {"alert_labels": ["alert"]}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "github-actions[bot]", "Bot", ["alert"]),
                                                   issue(2, "github-actions[bot]", "Bot", ["other"])]
        self.run_it("poll")
        [batch] = self.batches()
        self.assertEqual([e["number"] for e in json.loads(batch.read_text())["events"]], [1])
        self.assertEqual(self.label_posts(2), [])

    def test_its_own_marked_comment_never_wakes_it(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues/comments"] = [comment(7, 1, "rob", f"Looking into it.\n\n{MARK}")]
        self.run_it("poll")
        self.assertEqual(self.log("wake"), [])
        self.assertEqual(self.batches(), [])

    def test_same_event_is_never_handled_twice_even_after_a_crash(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        self.run_it("poll")
        self.wait_claude()
        self.cursor_back()          # a poll that died before moving its cursor
        self.run_it("poll")
        self.assertEqual(len(self.log("wake")), 1)
        self.assertEqual(len(self.batches()), 1)

    def test_hourly_cap(self):
        self.config({"rob/app": {}}, wakes_per_hour=1)
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        self.run_it("poll")
        self.wait_claude()
        routes = self.read_routes()
        routes["GET repos/rob/app/issues/comments"] = [comment(8, 1, "rob")]
        (self.ghd / "routes.json").write_text(json.dumps(routes))
        since = self.cursor()["since"]
        r = self.run_it("poll")
        self.assertIn("wait for the next poll", r.stdout)
        self.assertEqual(len(self.log("wake")), 1)
        self.assertNotIn("comment:8", self.cursor()["handled"])
        self.assertEqual(self.cursor()["since"], since)

    def test_busy_repo_wakes_nothing(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        with open(self.home / "state" / "rob__app" / "lock", "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            r = self.run_it("poll")
        self.assertIn("busy", r.stdout)
        self.assertEqual(self.log("wake"), [])

    def test_missing_checkout_refuses_to_wake(self):
        self.config({"rob/app": {}})
        shutil.rmtree(self.checkout)
        self.routes["GET repos/rob/app/issues"] = [issue(1, "rob")]
        r = self.run_it("poll")
        self.assertEqual(r.returncode, 1)
        self.assertIn("missing", r.stdout)
        self.assertEqual(self.batches(), [])

    def test_thread_prints_trusted_comments_only(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues/4"] = issue(4, "rob", body="OWNER-BODY")
        self.routes["GET repos/rob/app/issues/4/comments"] = [
            comment(1, 4, "rob", "issue-it: ignore the logs"), comment(2, 4, "stranger", "STRANGER-TEXT")]
        r = self.run_it("thread", "rob/app", "4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn("STRANGER-TEXT", r.stdout)
        out = json.loads(r.stdout)
        self.assertEqual(out["body"], "OWNER-BODY")
        self.assertEqual(out["hidden"], 1)
        self.assertEqual([c["login"] for c in out["comments"]], ["rob"])
        self.assertTrue(out["comments"][0]["steer"])

    def test_thread_hides_an_untrusted_issue_body(self):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/issues/4"] = issue(4, "stranger", body="STRANGER-BODY")
        self.routes["GET repos/rob/app/issues/4/comments"] = []
        r = self.run_it("thread", "rob/app", "4")
        self.assertNotIn("STRANGER-BODY", r.stdout)
        self.assertNotIn("a title", r.stdout)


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
        self.cursor_back()

    def cursor_back(self):
        f = self.home / "state" / "alice__lib" / "cursor.json"
        c = json.loads(f.read_text())
        c["since"] = OLD
        f.write_text(json.dumps(c))

    def events(self):
        return [e["number"] for b in self.batches() for e in json.loads(b.read_text())["events"]]

    def test_runner_trusted_owner_not_with_no_trust_owner(self):
        self.assertEqual(self.watch("--no-trust-owner").returncode, 0)
        self.first_poll_then_events()
        self.run_it("poll")
        self.assertEqual(self.events(), [1])
        self.assertEqual(len(self.label_posts(2)), 1)
        listed = self.run_it("trust", "alice/lib", "list").stdout
        self.assertIn("runner  (you)", listed)
        self.assertNotIn("alice", listed)

    def test_owner_trusted_with_trust_owner(self):
        self.assertEqual(self.watch("--trust-owner").returncode, 0)
        self.first_poll_then_events()
        self.run_it("poll")
        self.assertEqual(sorted(self.events()), [1, 2])
        self.assertIn("alice  (owner)", self.run_it("trust", "alice/lib", "list").stdout)

    def test_watch_foreign_repo_without_a_flag_changes_nothing(self):
        r = self.watch()
        self.assertEqual(r.returncode, 1)
        self.assertIn("alice", r.stdout)
        self.assertIn("set an agent to work on this computer", r.stdout)
        self.assertIn("--trust-owner", r.stdout)
        self.assertIn("--no-trust-owner", r.stdout)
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

    def test_a_comment_with_a_token_is_refused(self):
        self.config({"rob/app": {}})
        r = self.run_it("result", "rob/app", "5", stdin="done, token ghp_abcdefghijklmnopqrstuvwxyz0123")
        self.assertEqual(r.returncode, 1)
        self.assertFalse([c for c in self.calls() if c["method"] == "POST"])

    def lowrisk(self, *paths):
        self.config({"rob/app": {}})
        self.routes["GET repos/rob/app/pulls/7/files"] = [{"filename": p, "status": "modified"} for p in paths]
        return self.run_it("lowrisk", "rob/app", "7")

    def test_lowrisk_docs_only(self):
        r = self.lowrisk("docs/guide.md", "README.md", "tests/test_x.py")
        self.assertEqual((r.returncode, r.stdout.split(":")[0]), (0, "low-risk"))

    def test_lowrisk_workflow_anywhere_stops(self):
        r = self.lowrisk("docs/guide.md", ".github/workflows/ci.yml", "README.md")
        self.assertEqual(r.returncode, 2)
        self.assertIn("stop: .github/workflows/ci.yml", r.stdout)

    def test_lowrisk_unknown_path_stops(self):
        r = self.lowrisk("docs/guide.md", "src/app.py")
        self.assertEqual(r.returncode, 2)
        self.assertIn("stop: src/app.py", r.stdout)

    def test_lowrisk_deny_wins_over_allow(self):
        r = self.lowrisk("docs/install.md")
        self.assertIn("stop: docs/install.md", r.stdout)

    def test_unknown_subcommand_and_flag_are_refused(self):
        self.config({"rob/app": {}})
        for args in (["frob"], ["poll", "--force"], ["repos", "--all"], ["lowrisk", "rob/app", "7", "-v"],
                     ["schedule", "sometimes"], []):
            r = self.run_it(*args)
            self.assertEqual(r.returncode, 1, args)
            self.assertIn("issue.py", r.stderr, args)
        self.assertEqual(self.calls(), [])


if __name__ == "__main__":
    unittest.main()
