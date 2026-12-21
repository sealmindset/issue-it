#!/usr/bin/env python3
"""issue-it lessons: one private library on this Mac, tagged by repo. Nothing here goes to GitHub.

  lessons.py search <words...>          the 6 closest confirmed lessons, from every repo: id, repo, plain, next_time
  lessons.py add <file>                 one JSON lesson, in file; prints its id; it waits for the owner (in a
                                        session, a plain file inside the copy, named by a relative path, never
                                        stdin; in your own shell, any path, or leave it out and use stdin)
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
REPO_RE = re.compile(r"^[A-Za-z0-9-]+/[A-Za-z0-9._-]+$")     # issue.py's: a repo is owner/name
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


def session_text(name):
    """issue.py's session_text, the same rule, for `add` in a session: the text of the file name, or None when the rule
    refuses it. name is a relative path with no .. part, not starting with ~ or -; the working folder is inside a copy
    of the session's own repo (below WORK/<owner>__<repo>, from ISSUE_IT_REPO; folders compared, not names); no part
    of name is a link (each folder opened with O_NOFOLLOW from the one before it); and the file is a regular file
    with one name: lstat first, then opened with O_NOFOLLOW and O_NONBLOCK, and fstat's device and inode must equal
    the lstat's. stdin is not read at all: under zsh, a session's shell, two redirects or a pipe and a redirect reach
    add as one pipe zsh fills from every source. A test holds this copy and issue.py's to the same decisions."""
    repo = os.environ.get("ISSUE_IT_REPO", "")
    if not name or name.startswith(("/", "~", "-")) or not REPO_RE.match(repo):
        return None
    parts = [p for p in name.split("/") if p not in ("", ".")]
    if not parts or ".." in parts:
        return None
    try:
        base = os.stat(WORK / repo.replace("/", "__"))
        if not any(os.path.samestat(os.stat(p), base) for p in Path.cwd().parents):
            return None
        d = os.open(".", os.O_RDONLY | os.O_DIRECTORY)
        try:
            for p in parts[:-1]:
                d, up = os.open(p, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=d), d
                os.close(up)
            seen = os.stat(parts[-1], dir_fd=d, follow_symlinks=False)
            if not stat.S_ISREG(seen.st_mode) or seen.st_nlink != 1:     # a hard link may have a name outside
                return None
            fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=d)
        finally:
            os.close(d)
        with open(fd, "rb") as f:
            got = os.fstat(fd)
            if not stat.S_ISREG(got.st_mode) or (got.st_dev, got.st_ino) != (seen.st_dev, seen.st_ino):
                return None
            return f.read().decode("utf-8", "replace")
    except (OSError, RuntimeError, ValueError):
        return None


def lesson_text(name):
    """The lesson's text for add, as issue.py's read_text: in a session (ISSUE_IT_SESSION set) only from the file
    named, by session_text, and never stdin; in the owner's shell, the file named at any path, or stdin when none is.
    Ends the run with the one refusal line when it can't."""
    if os.environ.get("ISSUE_IT_SESSION"):
        text = session_text(name)
        if text is None:
            raise SystemExit("refused: in a session, write the text to a file in the copy and name it: lessons.py add "
                             "<name>.issue-it.tmp (a plain file, by a relative path with no .. part, not a link; stdin "
                             "is not read)")
        return text
    if name is None:
        return sys.stdin.read()
    try:
        with open(name, encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError as e:
        raise SystemExit(f"refused: lessons.py add could not read {name!r}: {e.strerror or e}")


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
    elif a[:1] == ["add"] and len(a) <= 2:
        text = lesson_text(a[1] if len(a) == 2 else None)     # before anything else: refused, nothing is read
        try:
            data = json.loads(text)
        except ValueError:
            print("give one JSON object", file=sys.stderr)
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
