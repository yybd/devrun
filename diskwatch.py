#!/usr/bin/env python3
"""diskwatch: a small local server that measures, once a day, the places development tools
write to, and shows on one page what holds the disk and what grew.

  diskwatch install     start it now and at every login (macOS LaunchAgent)
  diskwatch uninstall   stop it and remove the LaunchAgent; the history stays
  diskwatch open        open the page
  diskwatch measure     measure now, without the server
  diskwatch serve       run the server in this terminal

It only measures; it never removes anything. The page is served to this computer only.
What it looks for is written in the files in places/. Settings, all optional:
~/.config/devrun/config.json (see config.example.json).
"""
import json, os, plistlib, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from fnmatch import fnmatchcase
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zlib import crc32

HOME = Path(os.environ.get("DEVRUN_HOME") or Path.home())
STORE = HOME / "DevRuns"
HISTORY = STORE / "disk-history.jsonl"
CONFIG = HOME / ".config/devrun/config.json"
LIB = HOME / "Library"
LABEL = "local.diskwatch"
SMALL = 10_000_000  # places below this are not stored
PART = 100_000_000  # nor parts of a place below this
HERE = Path(__file__).resolve().parent
LISTS = {"if_deleted": "0-if-deleted.json", "projects": "1-projects.json", "fixed": "2-fixed.json", "rest": "3-everything-else.json",
         "devrun": "4-devrun.json"}
OWN = CONFIG.parent / "places"  # a file with the same name here is read instead


def full(p):
    return HOME / p[2:] if p.startswith("~/") else Path(p.replace("{uid}", str(os.getuid())))


def list_file(which):
    own = OWN / LISTS[which]
    return own if own.exists() else HERE / "places" / LISTS[which]


def read_list(which):
    p = list_file(which)
    try:
        out = json.loads(p.read_text())
        CHECK[which](out)
        return out
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"{short(p)}: something is missing or misplaced ({e})") from None
    except (ValueError, OSError) as e:
        raise ValueError(f"{short(p)}: {e}") from None


def lists():
    """Everything diskwatch looks for, from the files in places/. This is the only place it is written; the
    files are read again every time, so an edit needs no restart."""
    l = {which: read_list(which) for which in ("if_deleted", "projects", "fixed", "rest")}
    known = {v["id"] for v in l["if_deleted"]["values"]}
    for which, rows in (("projects", l["projects"]["build_folders"]), ("fixed", declared(l))):
        for x in rows:
            for y in x.get("paths", [x]):
                if y.get("if_deleted") not in {None, *known}:
                    raise ValueError(f"{short(list_file(which))}: if_deleted is not in {LISTS['if_deleted']}: {y['if_deleted']}")
    return l


def check_places(rows):
    """A place is a tool or a subject ("pip"), a path is a folder or a file on the disk.
    A place has a name, the path where it is, and one path or more in "paths"; only
    a path says what happens if it is deleted."""
    for x in rows:
        x["name"]
        if "if_deleted" in x:
            raise ValueError(f"if_deleted belongs to a path in \"paths\", not to the place: {x['path']}")
        if len(x.get("paths", [])) > 1 and any(y["path"] == "." for y in x["paths"]):
            raise ValueError(f"\".\" is the whole folder and must be the only path of {x['path']}")
        for y in x.get("paths", []):
            if y["path"] != ".":
                y["name"]
            if y.get("item_names", "simulators") not in READERS:
                raise ValueError(f"item_names must be one of: {', '.join(READERS)}")
            if not y["path"] or "/" in y["path"]:
                raise ValueError(f"inside {x['path']}, a path is one name, without /: {y['path']}")
    check_paths([x["path"] for x in rows])


def check_paths(paths):
    if not isinstance(paths, list):
        raise ValueError("a list of paths is needed")
    for p in paths:
        if not isinstance(p, str) or not p.startswith(("~/", "/")) or ".." in p.split("/"):
            raise ValueError(f"a path must start with ~/ or /: {p}")
        if "*" in p.rstrip("/").rpartition("/")[0]:
            raise ValueError(f"* may stand only in the last part: {p}")
        if p.rstrip("/") in ("", "~", "~/*", "/*"):
            raise ValueError(f"too wide: {p}")


def check_names(names):
    if not isinstance(names, list) or not all(isinstance(n, str) and n and "/" not in n for n in names):
        raise ValueError("a folder inside a project is given by its name, without /")


def check_projects(c):
    check_paths(c["look_in"])
    if any("*" in p for p in c["look_in"]):
        raise ValueError("look_in holds folders, without *")
    check_names([b["name"] for b in c["build_folders"]])
    check_names(c["do_not_enter"])
    if not isinstance(c["worktrees"], list) or not all(isinstance(x, str) and x.strip("/") for x in c["worktrees"]):
        raise ValueError("worktrees must be a list of paths inside a project")


def check_fixed(c):
    ids = [k["id"] for k in c["kinds"]]
    if len(set(ids)) < len(ids) or {"projects", "added", "other"} & set(ids):
        raise ValueError("every kind needs an id of its own, other than projects, added and other")
    for k in c["kinds"]:
        k["name"]
        check_places(k["places"])
        for x in k["places"]:
            if not x.get("paths"):
                raise ValueError(f"a place needs one path or more, in \"paths\": {x['path']}")


def check_rest(c):
    check_places(c["places"])
    check_places(c["skip"])
    check_paths([x["path"] for x in c["not_measured"] if x["name"] and "path" in x])


def check_devrun(c):
    check_names([b["name"] for b in c["more_build_folders"]])
    check_places(c["shared"])
    check_places(c["removable"])
    for x in c["removable"]:  # devrun deletes in these, so never a folder that may hold your own files
        if not re.match(r"~/(Library/[^/]+/|\.[^/]+)", x["path"]) or "*" in x["path"]:
            raise ValueError(f"removable must be inside ~/Library or a hidden folder: {x['path']}")
        if x.get("remove_with", "simctl") != "simctl":
            raise ValueError("remove_with can only be simctl")
        check_names(x.get("keep", []))


def check_if_deleted(c):
    for v in c["values"]:
        v["id"], v["name"]


CHECK = {"if_deleted": check_if_deleted, "projects": check_projects, "fixed": check_fixed, "rest": check_rest, "devrun": check_devrun}


def build_names(l):
    return {b["name"] for b in l["projects"]["build_folders"]}


def config():
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    roots = [full(p) for p in c.get("projects", [])]
    if not roots:
        seen = set()
        for p in map(full, lists()["projects"]["look_in"]):
            if p.is_dir() and (p.stat().st_dev, p.stat().st_ino) not in seen:  # src and Src are one folder
                seen.add((p.stat().st_dev, p.stat().st_ino))
                roots.append(p)
    return {"projects": roots, "exclude": {os.path.realpath(full(p)) for p in c.get("exclude", [])},
            "add": [full(p) for p in c.get("add_places", [])], "remove": [full(p) for p in c.get("remove_places", [])],
            "at": c.get("at", "03:30")}


def port():  # apart from config(), so that a mistake in a list does not stop the server
    try:
        return int(json.loads(CONFIG.read_text()).get("port", 7321))
    except FileNotFoundError:
        return 7321


def clean_folders(paths):
    """The folders as they will be stored: real ones only, once each, none inside another."""
    out = []
    for raw in paths:
        raw = str(raw).strip()
        if not raw:
            continue
        p = Path(HOME / raw[2:] if raw.startswith("~/") else raw)
        if not p.is_absolute() or not p.is_dir():
            raise ValueError(f"no such folder: {raw}")
        p = Path(os.path.realpath(p))
        if p == p.parent or HOME == p or p in HOME.parents:
            raise ValueError(f"too wide, choose a folder inside it: {raw}")
        if not any(os.path.samefile(p, q) for q in out):
            out.append(p)
    return [p for p in out if not any(q in p.parents for q in out)]


def save_config(new):
    """Change what the page can set; every other key in the file stays."""
    if not isinstance(new, dict) or not all(isinstance(new.get(k), list) for k in ("projects", "exclude")):
        raise ValueError("bad settings")
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(new.get("at"))):
        raise ValueError("the hour must look like 03:30")
    projects = clean_folders(new["projects"])
    if not projects:
        raise ValueError("choose at least one projects folder")
    kept = {k: new[k] for k in ("add", "remove") if k in new}
    if not all(isinstance(v, list) and all(isinstance(x, str) for x in v) for v in kept.values()):
        raise ValueError("bad settings")
    if "add" in kept:
        kept["add"] = clean_folders(kept["add"])
        usual = found_places()
        for p in kept["add"]:
            if any(p == q or q in p.parents for q in usual):
                raise ValueError(f"already measured: {short(p)}")
            if any(p == q or q in p.parents or p in q.parents for q in projects):
                raise ValueError(f"overlaps a projects folder: {short(p)}")
    if "remove" in kept:  # a place that is gone from the disk may stay in this list
        kept["remove"] = [Path(HOME / x[2:] if x.startswith("~/") else x) for x in kept["remove"]]
        for p in kept["remove"]:
            if not p.is_absolute() or ".." in p.parts or p == HOME or p in HOME.parents:
                raise ValueError(f"no such folder: {p}")
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    c.update(projects=[short(p) for p in projects], exclude=[short(p) for p in clean_folders(new["exclude"])], at=new["at"])
    c.update({f"{k}_places": list(dict.fromkeys(short(p) for p in v)) for k, v in kept.items()})
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG.with_suffix(".tmp")
    tmp.write_text(json.dumps(c, ensure_ascii=False, indent=2) + "\n")
    tmp.chmod(0o600)
    tmp.replace(CONFIG)


def choose_folder():
    """The system's own folder dialog; "" when it was cancelled."""
    r = subprocess.run(["osascript", "-e", "tell me to activate", "-e", "POSIX path of (choose folder)"],
                       capture_output=True, text=True, timeout=600)
    p = r.stdout.strip()
    return short(p.rstrip("/")) if p else ""


# ---- measuring

def expand(pattern):
    """The places one line of a list stands for: the path, or what matches its last part."""
    p = full(pattern.rstrip("/"))
    if "*" not in p.name:
        return [p]
    try:
        return [Path(e.path) for e in os.scandir(p.parent) if fnmatchcase(e.name, p.name)
                and not e.is_symlink() and (e.is_dir() or not pattern.endswith("/"))]
    except OSError:
        return []


def pattern(x):  # a place is measured item by item, unless its only path is "." (the whole folder)
    return x["path"].rstrip("/") + "/*" if any(y["path"] != "." for y in x.get("paths", [])) else x["path"]


def declared(l):
    return [x for k in l["fixed"]["kinds"] for x in k["places"]]


def found_places():
    """Every place the lists find, none inside another. A folder whose content is listed one by one
    ("paths", or a path that ends in /*) is not a place itself."""
    l = lists()
    patterns = [pattern(x) for x in declared(l) + l["rest"]["places"]]
    if "DEVRUN_HOME" in os.environ:  # the tests look only inside their own home folder
        patterns = [p for p in patterns if p.startswith("~/")]
    apart = {full(p).parent for p in patterns if p.endswith("/*")}
    skip = {full(x["path"]) for x in l["rest"]["skip"]}
    out = {p for x in patterns for p in expand(x)}
    out = {p for p in out if p not in apart and not skip & {p, *p.parents} and p.exists() and not p.is_symlink()}
    return sorted(p for p in out if not any(q in out for q in p.parents))


def places(conf):
    """What is measured: the places found, without the removed ones, and the added ones."""
    usual = found_places()
    gone = lambda p: any(p == q or q in p.parents for q in conf["remove"])
    return [p for p in usual if not gone(p)] + added(conf, usual)


def added(conf, usual):
    """The places added by hand that exist and that no other place already counts."""
    return [p for p in conf["add"] if p.is_dir() and not any(p == q or q in p.parents for q in usual)]


def build_dirs(conf):
    l = lists()
    names, closed = build_names(l), set(l["projects"]["do_not_enter"])
    for root in conf["projects"]:
        for d, dirs, _ in os.walk(root):
            if conf["exclude"] and os.path.realpath(d) in conf["exclude"]:
                dirs[:] = []
                continue
            for n in dirs:
                if n in names and not os.path.islink(os.path.join(d, n)):
                    yield root, Path(d) / n
            dirs[:] = [n for n in dirs if n not in names and n not in closed]


def project(root, p, worktrees):
    """(project folder, is it in a worktree): the outermost folder that has .git."""
    parts = p.relative_to(root).parts
    wt = any(parts[i:i + len(w)] == w for w in worktrees for i in range(len(parts)))
    for i in range(len(parts)):
        if (root.joinpath(*parts[:i]) / ".git").exists():
            return root.joinpath(*parts[:i]), wt
    return root.joinpath(*parts[:-1][:2]), wt


def short(p):
    return "~" + str(p)[len(str(HOME)):] if str(p).startswith(f"{HOME}/") else str(p)


def kinds():
    """[(kind, what its places look like)], in the order of the list; the first match wins."""
    one = lambda p: re.escape(short(full(p[:-2] if p.endswith("/*") else p.rstrip("/")))).replace(r"\*", "[^/]*")
    return [(k["id"], re.compile(f"(?:{'|'.join(one(pattern(x)) for x in k['places'])})(?:/|$)")) for k in lists()["fixed"]["kinds"] if k["places"]]


def group(path, by_hand=(), known=None):
    if path in by_hand:
        return "added"
    return next((g for g, r in known or kinds() if r.match(path)), "other")


def du(p):
    """(bytes on disk, {direct subfolder: bytes}), or (None, {}) when it could not be
    measured (never a false zero)."""
    try:
        r = subprocess.run(["du", "-kx", "-d", "1", str(p)], capture_output=True, text=True, errors="replace", timeout=1800)
        rows = [x.split("\t", 1) for x in r.stdout.splitlines() if "\t" in x]
        return int(rows[-1][0]) * 1024, {Path(x).name: int(n) * 1024 for n, x in rows[:-1]}
    except (subprocess.TimeoutExpired, OSError, IndexError, ValueError):
        return None, {}


def plist(p):
    try:
        return plistlib.loads(p.read_bytes())
    except Exception:  # missing, unreadable or not a plist
        return {}


READERS = ("xcode-projects", "simulators", "claude-projects")  # what item_names may be


def label(reader, place, name, projects):
    """A readable name for a part whose folder name says little: which project or which device."""
    if reader == "xcode-projects":
        w = plist(place / name / "info.plist").get("WorkspacePath")
        return short(Path(w).parent) if w else name
    if reader == "simulators":
        d = plist(place / name / "device.plist")
        return f"{d['name']} ({str(d.get('runtime', '')).rsplit('.', 1)[-1]})" if d.get("name") else name
    if reader == "claude-projects":  # Claude Code writes the path with every other sign as a dash
        dash = lambda p: re.sub(r"[^A-Za-z0-9]", "-", str(p))
        for p in sorted(projects, key=lambda p: -len(str(p))):
            if name == dash(p) or name.startswith(dash(p) + "-"):
                rest = name[len(dash(p)):].strip("-")
                return short(p) + (f" ({rest})" if rest else "")
        return name.replace(dash(HOME) + "-", "~ ", 1)
    return name


def sample():
    conf = config()
    ps, bs = places(conf), list(build_dirs(conf))
    usual = found_places()
    hand = added(conf, usual)
    inner = [p for p in usual if p not in ps and any(q in p.parents for q in hand)]  # removed, inside an added one
    with ThreadPoolExecutor(6) as pool:
        sizes = list(pool.map(du, ps + [b for _, b in bs] + inner))
    size_of = {p: n or 0 for p, (n, _) in list(zip(ps, sizes)) + list(zip(inner, sizes[len(ps) + len(bs):]))}
    for i, p in enumerate(ps):  # an added place does not count again the places inside it
        n, sub = sizes[i]
        if p in hand and n is not None:
            for q in (q for q in size_of if p in q.parents):
                n -= size_of[q]
                k = q.relative_to(p).parts[0]
                if k in sub:
                    sub[k] -= size_of[q]
            sizes[i] = max(n, 0), sub
    l = lists()
    worktrees = [Path(w).parts for w in l["projects"]["worktrees"]]
    readers = {f"{x['path']}/{y['path']}": y["item_names"] for x in declared(l) for y in x.get("paths", []) if "item_names" in y}
    projects, folders = {}, set()
    missed = [short(p) for p, (n, _) in zip(ps + [b for _, b in bs], sizes) if n is None]
    for (root, p), (n, _) in zip(bs, sizes[len(ps):]):
        name, wt = project(root, p, worktrees)
        folders.add(name)
        row = projects.setdefault(short(name), {"bytes": 0, "worktrees": 0, "count": 0, "parts": {}})
        row["bytes"] += n or 0
        row["count"] += 1
        row["worktrees"] += (n or 0) if wt else 0
        if n and n >= SMALL:
            row["parts"][str(p.relative_to(name))] = n
    parts, labels = {}, {}
    for p, (n, sub) in zip(ps, sizes):
        big = {k: v for k, v in sub.items() if v >= PART}
        if big:
            parts[short(p)] = big
            named = {k: label(readers.get(short(p)), p, k, folders) for k in big}
            labels.update({f"{short(p)}/{k}": v for k, v in named.items() if v != k})
    st = os.statvfs(HOME)
    return {"date": date.today().isoformat(), "time": time.strftime("%H:%M"),
            "free": st.f_bavail * st.f_frsize, "disk": st.f_blocks * st.f_frsize,
            "places": {short(p): n for p, (n, _) in zip(ps, sizes) if n and n >= SMALL}, "parts": parts, "labels": labels,
            "projects": {k: v for k, v in projects.items() if v["bytes"] >= SMALL}, "unmeasured": missed,
            "roots": sorted(short(p) for p in conf["projects"]), "left_out": sorted(short(p) for p in conf["exclude"]),
            "lists": marks(), "added": sorted(short(p) for p in hand), "removed": sorted(short(p) for p in conf["remove"])}


def marks():
    """A mark for each list, so the page knows when two measurements did not look for the same things."""
    l = lists()
    mark = lambda x: crc32(json.dumps(x).encode())
    return {"projects": mark([sorted(build_names(l)), l["projects"]["do_not_enter"]]),
            "places": mark([[pattern(x) for x in rows] for rows in (declared(l), l["rest"]["places"], l["rest"]["skip"])])}


def history():
    try:
        return [json.loads(x) for x in HISTORY.read_text().splitlines() if x.strip()]
    except FileNotFoundError:
        return []


def measure():
    STORE.mkdir(mode=0o700, parents=True, exist_ok=True)
    now = sample()
    hist = [h for h in history() if h["date"] != now["date"]] + [now]  # one sample a day
    tmp = HISTORY.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text("".join(json.dumps(h, ensure_ascii=False) + "\n" for h in hist))
    tmp.replace(HISTORY)
    print(f"{now['date']} {now['time']} places {len(now['places'])} projects {len(now['projects'])} "
          f"free {now['free'] / 1e9:.1f} GB unmeasured {len(now['unmeasured'])}", flush=True)


# ---- the page's data

def totals(s, known=None):
    t = {"projects": sum(v["bytes"] for v in s["projects"].values())}
    for p, n in s["places"].items():
        g = group(p, s.get("added", ()), known)
        t[g] = t.get(g, 0) + n
    if s.get("added"):
        t.setdefault("added", 0)
    return t


def runs(limit=30):
    out = []
    for p in sorted((STORE / "runs").glob("*.json"), reverse=True)[:limit]:
        try:
            r = json.loads(p.read_text())
            out.append({"id": r["id"], "project": Path(r["cwd"]).name, "command": " ".join(r["command"])[:120],
                        "exit": r["exit"], "left": sum(x["bytes"] for x in r["items"] if not x.get("removed")),
                        "removed": sum(x["bytes"] for x in r["items"] if x.get("removed"))})
        except (OSError, ValueError, KeyError):
            continue
    return out


def covers():
    """What is looked at, for the page: the lists, and every place they find right now."""
    c, l, known = config(), lists(), kinds()
    found = {}
    hand = [short(p) for p in c["add"]]
    says = lambda x: {k: x[k] for k in ("name", "description", "if_deleted") if k in x}
    about = {short(p): {"description": x["name"]} for x in l["rest"]["places"] for p in expand(x["path"])}  # which wide place found it
    for x in declared(l):  # which place holds it, and what the list says of it
        about.update({short(p): {"place": x["path"]} for p in expand(pattern(x))})
        for y in x["paths"]:
            whole = y["path"] == "."
            for p in expand(x["path"] if whole else f"{x['path']}/{y['path']}"):
                about[short(p)] = {**(says(x) if whole else {}), **says(y), "place": x["path"], "whole": whole}
    for p in sorted(places(c)):
        found.setdefault(group(short(p), hand, known), []).append({"path": short(p), "dir": p.is_dir(), **about.get(short(p), {})})
    return {"projects": [short(p) for p in c["projects"]], "exclude": [short(p) for p in sorted(c["exclude"])],
            "add": hand, "remove": [short(p) for p in c["remove"]], "build": l["projects"]["build_folders"],
            "kinds": l["fixed"]["kinds"], "rest": l["rest"], "if_deleted": l["if_deleted"]["values"], "files": {k: short(list_file(k)) for k in LISTS}, "found": found}


def data(state):
    hist = history()
    out = {"measuring": state["measuring"], "error": state["error"], "at": config()["at"], "runs": runs(),
           "series": [{"date": h["date"], "free": h["free"]} for h in hist], "now": None, "past": {}, "covers": covers(),
           "about": {"url": f"http://127.0.0.1:{port()}/", "folder": short(Path(__file__).resolve().parent),
                     "lists": short(HERE / "places"), "data": short(STORE), "config": short(CONFIG)}}
    if hist:
        known = kinds()
        whole = lambda s: dict(s, totals=totals(s, known))
        now, today = hist[-1], date.fromisoformat(hist[-1]["date"])
        out["now"] = dict(whole(now), groups={p: group(p, now.get("added", ()), known) for p in now["places"]})
        for days in (1, 7, 30):  # the newest sample that is at least that old
            limit = (today - timedelta(days=days)).isoformat()
            old = next((h for h in reversed(hist) if h["date"] <= limit), None)
            out["past"][str(days)] = whole(old) if old else None
    return out


# ---- the server

class Watch:
    def __init__(self):
        self.state = {"measuring": False, "error": ""}
        self.lock = threading.Lock()
        self.retry = 0
        self.again = False

    def start(self, again=False):
        """Measure in a separate low-priority process. False when one is already running;
        again=True then runs another right after it, for settings it did not see."""
        with self.lock:
            if self.state["measuring"]:
                self.again = self.again or again
                return False
            self.state.update(measuring=True, error="")
        threading.Thread(target=self._measure, daemon=True).start()
        return True

    def _measure(self):
        r = subprocess.run(["nice", "-n", "10", sys.executable, os.path.abspath(__file__), "measure"],
                           capture_output=True, text=True)
        print((r.stdout + r.stderr).strip(), flush=True)
        if r.returncode:
            self.retry = time.time() + 3600
            self.state["error"] = (r.stderr.strip().splitlines() or ["failed"])[-1]
        with self.lock:
            self.state["measuring"] = False
            again, self.again = self.again, False
        if again:
            self.start()

    def due(self, now):
        hist = history()
        return (not hist or (hist[-1]["date"] < now.date().isoformat() and now.strftime("%H:%M") >= config()["at"])) \
            and time.time() > self.retry

    def loop(self):  # checked every minute, so a computer that slept through the hour catches up
        while True:
            try:
                if self.due(datetime.now()):
                    self.start()
            except Exception as e:
                self.state["error"] = str(e)
            time.sleep(60)


FILES = {"/": ("page.html", "text/html"), "/icon.svg": ("icon.svg", "image/svg+xml"),
         "/icon.png": ("icon.png", "image/png"), "/manifest.json": ("manifest.json", "application/manifest+json")}


def handler(watch, port):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class H(BaseHTTPRequestHandler):
        def reply(self, code, body=b"", kind="application/json"):
            self.send_response(code)
            for k, v in (("Content-Type", f"{kind}; charset=utf-8"), ("Content-Length", str(len(body))),
                         ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
                         ("Content-Security-Policy", "default-src 'none'; connect-src 'self'; img-src 'self'; manifest-src 'self'; style-src 'unsafe-inline'; "
                          "script-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def ok_host(self):  # another site must not read this page through a name that points here
            if self.headers.get("Host") in hosts:
                return True
            self.reply(403)
            return False

        def do_GET(self):
            if not self.ok_host():
                return
            if self.path in FILES:
                name, kind = FILES[self.path]
                self.reply(200, Path(__file__).resolve().with_name(name).read_bytes(), kind)
            elif self.path == "/data":
                try:
                    self.reply(200, json.dumps(data(watch.state), ensure_ascii=False).encode())
                except (OSError, ValueError, KeyError) as e:
                    self.reply(500, json.dumps({"error": str(e)}).encode())
            else:
                self.reply(404)

        def do_POST(self):
            if not self.ok_host():
                return
            if self.headers.get("X-Diskwatch") != "1":  # another site cannot send this header
                return self.reply(403)
            if self.path == "/measure":
                self.reply(202 if watch.start() else 409)
            elif self.path == "/choose":
                try:
                    self.reply(200, json.dumps({"path": choose_folder()}, ensure_ascii=False).encode())
                except (OSError, subprocess.TimeoutExpired):
                    self.reply(500)
            elif self.path == "/config":
                try:
                    size = int(self.headers.get("Content-Length") or 0)
                    if not 0 < size < 100_000:
                        raise ValueError("bad settings")
                    before = config()
                    save_config(json.loads(self.rfile.read(size)))
                    after = config()
                    if any(before[k] != after[k] for k in ("projects", "exclude", "add", "remove")):
                        watch.start(again=True)
                    self.reply(200, b"{}")
                except (OSError, ValueError) as e:
                    self.reply(400, json.dumps({"error": str(e)}, ensure_ascii=False).encode())
            else:
                self.reply(404)

        def log_message(self, *a):
            pass

    return H


def serve():
    at = port()
    watch = Watch()
    server = ThreadingHTTPServer(("127.0.0.1", at), handler(watch, at))
    threading.Thread(target=watch.loop, daemon=True).start()
    print(f"diskwatch: http://127.0.0.1:{at}/", flush=True)
    server.serve_forever()


def install():
    plist, log = LIB / f"LaunchAgents/{LABEL}.plist", str(LIB / "Logs/diskwatch.log")
    plist.parent.mkdir(exist_ok=True)
    python = "/usr/bin/python3"  # stays put when Homebrew upgrades its own
    plist.write_bytes(plistlib.dumps({
        "Label": LABEL, "ProgramArguments": [python, str(Path(__file__).resolve()), "serve"],
        "RunAtLoad": True, "KeepAlive": True, "LowPriorityIO": True,
        "StandardOutPath": log, "StandardErrorPath": log}))
    dom = f"gui/{os.getuid()}"
    subprocess.run(["launchctl", "bootout", f"{dom}/{LABEL}"], capture_output=True)
    for _ in range(20):  # bootout returns before the old one is gone
        r = subprocess.run(["launchctl", "bootstrap", dom, str(plist)], capture_output=True, text=True)
        if r.returncode == 0:
            print(f"diskwatch runs at http://127.0.0.1:{port()}/ and starts at login.")
            return
        time.sleep(.5)
    sys.exit(r.stderr)


def uninstall():
    subprocess.run(["launchctl", "bootout", f"gui/{os.getuid()}/{LABEL}"], capture_output=True)
    (LIB / f"LaunchAgents/{LABEL}.plist").unlink(missing_ok=True)
    print(f"Removed. The history is still in {STORE}.")


def open_():
    subprocess.run(["open", f"http://127.0.0.1:{port()}/"])


if __name__ == "__main__":
    todo = {"install": install, "uninstall": uninstall, "open": open_, "measure": measure, "serve": serve}
    if len(sys.argv) != 2 or sys.argv[1] not in todo:
        sys.exit(__doc__)
    todo[sys.argv[1]]()
