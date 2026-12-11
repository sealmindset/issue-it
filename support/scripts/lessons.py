#!/usr/bin/env python3
"""issue-it lessons: one private library on this Mac, tagged by repo. Nothing here goes to GitHub.

  lessons.py search <words...>          the 6 closest confirmed lessons, from every repo
  lessons.py add                        one JSON lesson on stdin; prints its id; it waits for the owner
  lessons.py list [waiting]             every lesson, or only those waiting for the owner
  lessons.py confirm|ignore|undo <id>   the owner's call on a lesson (never from a woken session)
  lessons.py stats                      counts by repo, fault and status

A lesson: repo, issue (number), reported (what was reported, in plain words), was (what it really was),
fault (code | human | outside), fix, verified (what was seen after the fix), plain (two or three sentences
the owner can judge), next_time (one sentence: what to check first next time).
"""
import fcntl
import json
import os
import re
import sys
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path

HOME = Path(os.environ.get("ISSUE_IT_HOME", "~/.claude/issue-it")).expanduser()
FILE = HOME / "lessons.jsonl"
WORK = HOME / "work"
REQUIRED = ("repo", "issue", "reported", "was", "fault", "fix", "verified", "plain", "next_time")
FAULTS = ("code", "human", "outside")
STOP = set("the a an is are was it to of in on for and or not with that this be but so if at as by from".split())


def status(e):
    return "waiting" if e.get("status", "waiting") in ("new", "waiting") else e["status"]


def in_session():
    """A woken session: the variable wake() sets, or a working folder inside a session copy."""
    return bool(os.environ.get("ISSUE_IT_SESSION")) or Path.cwd().resolve().is_relative_to(WORK.resolve())


def lock():
    HOME.mkdir(mode=0o700, parents=True, exist_ok=True)
    f = open(HOME / ".lessons.lock", "w")
    fcntl.flock(f, fcntl.LOCK_EX)
    return f


def load():
    return [json.loads(x) for x in FILE.read_text().splitlines() if x.strip()] if FILE.exists() else []


def save(es):
    fd, tmp = tempfile.mkstemp(dir=HOME, suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        f.writelines(json.dumps(e, ensure_ascii=False) + "\n" for e in es)
    os.chmod(tmp, 0o600)
    os.replace(tmp, FILE)


def words(s):
    return {w for w in re.findall(r"[a-z0-9]+", str(s).lower()) if w not in STOP and len(w) > 2}


def search(q):
    q = words(q)
    hits = []
    for e in load():
        if status(e) != "confirmed":     # only what the owner has confirmed guides a session
            continue
        n = len(q & words(" ".join(str(e.get(k, "")) for k in ("repo", "reported", "was", "fix", "next_time"))))
        if n:
            hits.append((n, e))
    return [e for _, e in sorted(hits, key=lambda x: -x[0])[:6]]


def add(e):
    missing = [k for k in REQUIRED if not str(e.get(k, "")).strip()]
    if missing or e.get("fault") not in FAULTS:
        raise SystemExit(f"missing {missing}, or fault not one of {FAULTS}")
    if str(e["verified"]).strip().lower().rstrip(".") in ("not recorded", "n/a", "none", "unknown", "tbd"):
        raise SystemExit("say what was seen after the fix, not 'not recorded'")
    with lock():
        es = load()
        e.update(id=f"L{len(es) + 1:04d}", date=e.get("date") or date.today().isoformat(), status="waiting")
        save(es + [e])
    return e["id"]


def review(lid, status):
    with lock():
        es = load()
        hit = [e for e in es if e["id"] == lid.upper()]
        if not hit:
            raise SystemExit(f"no lesson {lid}")
        hit[0].update(status=status, reviewed=date.today().isoformat())
        save(es)


def main(a):
    if len(a) > 1 and a[0] == "search":
        print(json.dumps(search(" ".join(a[1:])), ensure_ascii=False, indent=1))
    elif a == ["add"]:
        print(add(json.load(sys.stdin)))
    elif a in (["list"], ["list", "waiting"]):
        for e in load():
            if len(a) == 1 or status(e) == "waiting":
                print(f'{e["id"]}  {e.get("date", "")}  {status(e):9}  {e.get("repo", "")}#{e.get("issue", "")}  {str(e.get("plain", ""))[:100]}')
    elif len(a) == 2 and a[0] in ("confirm", "ignore", "undo"):
        if in_session():
            print("refused: only the owner confirms or ignores a lesson, never a woken session", file=sys.stderr)
            return 1
        review(a[1], {"confirm": "confirmed", "ignore": "ignored", "undo": "waiting"}[a[0]])
        print(f"{a[1].upper()}: {a[0]}")
    elif a == ["stats"]:
        es = load()
        print(json.dumps({"total": len(es), "status": dict(Counter(status(e) for e in es).most_common()),
                          **{k: dict(Counter(e.get(k) for e in es).most_common()) for k in ("repo", "fault")}}, indent=1))
    else:
        print(__doc__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
