#!/usr/bin/env python3
"""issue-it lessons: one private library on this Mac, tagged by repo. Nothing here goes to GitHub.

  lessons.py search <words...>          the 6 closest confirmed lessons, from every repo: id, repo, plain, next_time
  lessons.py add                        one JSON lesson on stdin; prints its id; it waits for the owner (in a
                                        session, stdin is a pipe, a here-document or a file inside the copy)
  lessons.py list [waiting]             every lesson in full, or only those waiting for the owner
  lessons.py confirm|ignore|undo <id>   the owner's call on a lesson (never from a woken session)
  lessons.py stats                      counts by repo, fault and status

A lesson: repo, issue (number), reported (what was reported, in plain words), was (what it really was),
fault (code | human | outside), fix, verified (what was seen after the fix), plain (two or three sentences
the owner can judge), next_time (one sentence: what to check first next time). Only these keys are kept, each
cut to 600 characters, so nothing the owner doesn't see when approving can ride along. In a session the repo is
always the session's own.

In a rehearsal (ISSUE_IT_REHEARSE=1) add, confirm, ignore and undo still refuse what they refuse, then print one
line starting REHEARSAL: that says what they would save, save nothing and exit 0.
"""
import fcntl
import json
import os
import re
import stat
import sys
import tempfile
from collections import Counter
from datetime import date
from pathlib import Path

HOME = Path(os.environ.get("ISSUE_IT_HOME", "~/.claude/issue-it")).expanduser()
FILE = HOME / "lessons.jsonl"
# Where issue.py puts the session copies (its WORK, the same rule): a run from inside one is a session.
WORK = Path(os.environ.get("ISSUE_IT_WORK") or (HOME / "work" if os.environ.get("ISSUE_IT_HOME")
                                                else "~/.local/share/issue-it/work")).expanduser()
REQUIRED = ("repo", "issue", "reported", "was", "fault", "fix", "verified", "plain", "next_time")
FAULTS = ("code", "human", "outside")
FIELD_CAP = 600
SHOWN = ("id", "repo", "plain", "next_time")      # all a later session sees of a confirmed lesson
STOP = set("the a an is are was it to of in on for and or not with that this be but so if at as by from".split())


def rehearsing():
    """A rehearsal: ISSUE_IT_REHEARSE=1, which `issue.py poll --rehearse` gives every session it wakes, read the
    way issue.py reads it. Every command that would save a lesson says what it would save instead, and writes
    nothing."""
    return os.environ.get("ISSUE_IT_REHEARSE") == "1"


def one_line(s):
    """Text from a lesson, safe in a one-line message: anything that is not printable (a newline, a terminal
    escape) becomes a space."""
    return "".join(c if c.isprintable() else " " for c in str(s))


def status(e):
    return "waiting" if e.get("status", "waiting") in ("new", "waiting") else e["status"]


def in_session():
    """A woken session: the variable wake() sets, or a working folder inside a session copy."""
    try:
        here = Path.cwd().resolve()
    except OSError:
        return True       # a working folder that can't be read: fail closed, as issue.py does
    return bool(os.environ.get("ISSUE_IT_SESSION")) or here.is_relative_to(WORK.resolve())


def session_repo():
    """The repo a session works on, from the variable wake() sets or from the copy's folder; None outside one."""
    if os.environ.get("ISSUE_IT_SESSION"):
        return os.environ.get("ISSUE_IT_REPO", "")
    try:
        rel = Path.cwd().resolve().relative_to(WORK.resolve())
    except OSError:       # a session, as in_session() says, whose repo can't be told
        raise SystemExit("refused: this session's repo can't be told (its working folder can't be read), "
                         "so no lesson is stored")
    except ValueError:
        return None
    return rel.parts[0].replace("__", "/", 1) if rel.parts else ""


def stdin_path():
    """issue.py's stdin_path, the same rule: the path of the file open on stdin (macOS's fcntl F_GETPATH, 50 there
    for a Python whose fcntl lacks the name; Linux's /proc/self/fd/0), None where neither exists, OSError when one
    exists but can't tell."""
    getpath = getattr(fcntl, "F_GETPATH", 50 if sys.platform == "darwin" else None)
    if getpath is not None:
        return os.fsdecode(fcntl.fcntl(0, getpath, bytes(1024)).split(b"\0", 1)[0])     # MAXPATHLEN bytes
    if os.path.isdir("/proc/self/fd"):
        return os.readlink("/proc/self/fd/0")
    return None


def stdin_outside():
    """issue.py's stdin_outside, the same rule, for `add` in a session: True when stdin is a regular file outside the
    copy this runs in (no folder of its path, links resolved, is the copy's top folder WORK/<owner>__<repo>/<copy>,
    or WORK when the working folder is not in a copy; folders compared, not names). False for a pipe, a terminal or
    /dev/null; for a regular file with no name left on disk (link count 0: a shell's here-document or here-string,
    the session's own text, as a pipe's is); and where the system can't tell a file's path (neither mechanism exists;
    sessions are woken on macOS). A file whose path or folders can't be read counts as outside. A test holds this
    copy and issue.py's to the same decisions."""
    try:
        st = os.fstat(0)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink == 0:
            return False
    except OSError:     # no stdin at all: nothing to read
        return False
    try:
        path = stdin_path()
        if path is None:
            return False
        here, work = Path.cwd().resolve(), WORK.resolve()
        parts = here.relative_to(work).parts if here.is_relative_to(work) else ()
        top = os.stat(work.joinpath(*parts[:2]) if len(parts) >= 2 else work)
        return not any(os.path.samestat(os.stat(p), top) for p in Path(path).resolve().parents)
    except (OSError, RuntimeError, ValueError):
        return True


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
    return [{k: e.get(k) for k in SHOWN} for _, e in sorted(hits, key=lambda x: -x[0])[:6]]


def add(e):
    if not isinstance(e, dict):
        raise SystemExit("give one JSON object")
    e = {k: str(e.get(k, "")).strip()[:FIELD_CAP] for k in REQUIRED}      # nothing else is kept
    repo = session_repo()
    if repo is not None:
        e["repo"] = repo
    missing = [k for k in REQUIRED if not e[k]]
    if missing or e.get("fault") not in FAULTS:
        raise SystemExit(f"missing {missing}, or fault not one of {FAULTS}")
    if str(e["verified"]).strip().lower().rstrip(".") in ("not recorded", "n/a", "none", "unknown", "tbd"):
        raise SystemExit("say what was seen after the fix, not 'not recorded'")
    if rehearsing():      # after every refusal; nothing is written, not even the lock or the folder
        lid = f"L{len(load()) + 1:04d}"
        return (f"REHEARSAL: would save lesson {lid} for {one_line(e['repo'])}#{one_line(e['issue'])}, waiting for "
                f"the owner; nothing was saved")
    with lock():
        es = load()
        e.update(id=f"L{len(es) + 1:04d}", date=date.today().isoformat(), status="waiting")
        save(es + [e])
    return e["id"]


def review(lid, status):
    """Returns the line to print. In a rehearsal, an unknown id is still refused first; nothing is written."""
    if rehearsing():
        if not any(e["id"] == lid.upper() for e in load()):
            raise SystemExit(f"no lesson {lid}")
        return f"REHEARSAL: would mark lesson {one_line(lid.upper())} {status}; nothing was saved"
    with lock():
        es = load()
        hit = [e for e in es if e["id"] == lid.upper()]
        if not hit:
            raise SystemExit(f"no lesson {lid}")
        hit[0].update(status=status, reviewed=date.today().isoformat())
        save(es)
    return None


def main(a):
    if len(a) > 1 and a[0] == "search":
        print(json.dumps(search(" ".join(a[1:])), ensure_ascii=False, indent=1))
    elif a == ["add"]:
        if os.environ.get("ISSUE_IT_SESSION") and stdin_outside():     # before anything is read
            print("refused: lessons.py add reads stdin only from a pipe, a here-document or a file inside the copy, "
                  "and this is a named file outside it; nothing was read", file=sys.stderr)
            return 1
        try:
            data = json.load(sys.stdin)
        except ValueError:
            print("give one JSON object on stdin", file=sys.stderr)
            return 1
        print(add(data))
    elif a in (["list"], ["list", "waiting"]):
        for e in load():
            if len(a) == 1 or status(e) == "waiting":   # in full: this is what the owner approves
                print(f'{e["id"]}  {e.get("date", "")}  {status(e)}  {e.get("repo", "")}#{e.get("issue", "")}\n'
                      f'  what happened: {e.get("plain", "")}\n  next time: {e.get("next_time", "")}')
    elif len(a) == 2 and a[0] in ("confirm", "ignore", "undo"):
        if in_session():
            print("refused: only the owner confirms or ignores a lesson, never a woken session", file=sys.stderr)
            return 1
        said = review(a[1], {"confirm": "confirmed", "ignore": "ignored", "undo": "waiting"}[a[0]])
        print(said or f"{a[1].upper()}: {a[0]}")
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
