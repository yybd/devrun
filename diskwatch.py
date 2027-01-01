#!/usr/bin/env python3
"""diskwatch: a small local server that measures, once a day, what development
leaves on the disk and may be deleted, and shows on one page what holds the disk and what grew.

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
LISTS = {"if_deleted": "0-if-deleted.json", "kinds": "0-kinds.json", "not_measured": "0-not-measured.json",
         "projects": "1-projects.json", "tools": "2-tools.json", "system": "3-system.json", "devrun": "4-devrun.json"}
ALL = ("projects", "tools", "system")  # the environments, each a list of places
PLACES = ALL[1:]  # the ones with a fixed path on the disk; those of a project are looked for in every project
IN = "{project}/"
OWN = CONFIG.parent / "places"  # a file with the same name here is read instead


def full(p):
    if p.startswith("{user_cache}"):  # a folder macOS makes for each user, under a random name
        p = os.path.realpath(os.confstr(65538) or "/var/empty") + p[len("{user_cache}"):]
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
    l = {which: read_list(which) for which in LISTS if which != "devrun"}
    kinds, after = ({v["id"] for v in l[k]["values"]} for k in ("kinds", "if_deleted"))
    seen = set()
    for which in ALL:
        for x in flat(l[which]["places"]):
            p = x["path"]
            bad = (f"needs a kind from {LISTS['kinds']}" if x.get("kind") not in kinds else
                   f"needs an if_deleted from {LISTS['if_deleted']}" if x.get("if_deleted") not in after else
                   "is declared twice" if p in seen else
                   f"belongs in {LISTS[environment(l, p)]}" if environment(l, p) != which else "")
            if bad:
                raise ValueError(f"{short(list_file(which))}: {p} {bad}")
            seen.add(p)
    return l


def flat(rows):
    """The paths of a list of places, one by one, each in full and with the number of its place."""
    return [{**y, "place": i, "whole": y["path"] == ".", "path": x["path"] if y["path"] == "." else x["path"].rstrip("/") + "/" + y["path"]}
            for i, x in enumerate(rows) for y in x["paths"]]


def declared(l):
    """Every declared path outside the projects, with its environment."""
    return [{**x, "category": c} for c in PLACES for x in flat(l[c]["places"])]


def in_projects(l):
    """The folders looked for inside projects: "folder" is a name, or the end of a path (gen/apple/Externals)."""
    return [{**x, "folder": x["path"][len(IN):]} for x in flat(l["projects"]["places"])]


def environment(l, path):
    """Where a path is: in a folder all apps share (the system), or in a folder a tool made for itself."""
    if path.startswith(IN):
        return "projects"
    at = str(full(path)) + "/"
    return "system" if any(at.startswith(f"{full(x['path'])}/") for x in l["system"]["shared_folders"]) else "tools"


def check_places(rows, inside=False):
    """The one format of every list. A place is a tool or a subject ("pip"), a path is a folder or a file on
    the disk. A place has a name, the path where it is, a description, and one path or more in "paths"."""
    for x in rows:
        x["name"], x["path"], x["description"]
        if not x.get("paths"):
            raise ValueError(f"a place needs one path or more, in \"paths\": {x['path']}")
        if "if_deleted" in x or "kind" in x:
            raise ValueError(f"kind and if_deleted belong to a path in \"paths\", not to the place: {x['path']}")
        for y in x["paths"]:
            if not all(y[k] for k in ("name", "path", "kind", "if_deleted")) or "/" in y["path"]:
                raise ValueError(f"inside {x['path']}, a path is one name, without /: {y['path']}")
            if y["path"] == "." and len(x["paths"]) > 1:
                raise ValueError(f"\".\" is the whole folder and must be the only path of {x['path']}")
            if y.get("item_names", READERS[0]) not in READERS:
                raise ValueError(f"item_names must be one of: {', '.join(READERS)}")
    paths = [x["path"] for x in flat(rows)]
    if not inside:
        return check_paths(paths)
    for p in paths:
        if not p.startswith(IN) or "*" in p or not all(p.split("/")) or {".", ".."} & set(p.split("/")):
            raise ValueError(f"a path in a project starts with {IN}, without *: {p}")


def check_paths(paths):
    if not isinstance(paths, list):
        raise ValueError("a list of paths is needed")
    for p in paths:
        if not isinstance(p, str) or not p.startswith(("~/", "/", "{user_cache}/")) or ".." in p.split("/"):
            raise ValueError(f"a path must start with ~/ or /: {p}")
        if "*" in p.rstrip("/").rpartition("/")[0]:
            raise ValueError(f"* may stand only in the last part: {p}")
        if p.rstrip("/") in ("", "~", "~/*", "~/.*", "/*"):
            raise ValueError(f"too wide: {p}")


def check_names(names):
    if not isinstance(names, list) or not all(isinstance(n, str) and n and "/" not in n for n in names):
        raise ValueError("a folder inside a project is given by its name, without /")


def check_category(c):
    c["name"], c["about"]


def check_projects(c):
    check_category(c)
    check_paths(c["look_in"])
    if any("*" in p for p in c["look_in"]):
        raise ValueError("look_in holds folders, without *")
    check_places(c["places"], inside=True)
    check_names(c["do_not_enter"])
    if not isinstance(c["worktrees"], list) or not all(isinstance(x, str) and x.strip("/") for x in c["worktrees"]):
        raise ValueError("worktrees must be a list of paths inside a project")


def check_list(c):
    check_category(c)
    check_places(c["places"])


def check_system(c):
    check_list(c)
    for x in c["shared_folders"]:
        if "*" in x["path"] or not x["path"].startswith(("~/", "/", "{user_cache}")) or not x["path"].strip("~/"):
            raise ValueError(f"shared_folders holds folders, without *: {x['path']}")


def check_devrun(c):
    check_places(c["more_build_folders"], inside=True)
    check_names([x["path"][len(IN):] for x in flat(c["more_build_folders"])])
    check_names(c["never_remove"])
    check_places(c["shared"])
    check_places(c["removable"])
    for x in flat(c["removable"]):  # devrun deletes in these, so never a folder that may hold your own files
        if not re.match(r"~/(Library/[^/]+/|\.[^/]+)", x["path"]) or "*" in x["path"]:
            raise ValueError(f"removable must be inside ~/Library or a hidden folder: {x['path']}")
        if x.get("remove_with", "simctl") != "simctl":
            raise ValueError("remove_with can only be simctl")
        check_names(x.get("keep", []))


def check_values(c):
    ids = [v["id"] for v in c["values"] if v["name"]]
    if len(set(ids)) < len(ids):
        raise ValueError("every value needs an id of its own")


def check_not_measured(c):
    check_paths([x["path"] for x in c["values"] if x["name"] and "path" in x])


CHECK = {"if_deleted": check_values, "kinds": check_values, "not_measured": check_not_measured, "projects": check_projects,
         "tools": check_list, "system": check_system, "devrun": check_devrun}


def build_names(l):
    return {x["folder"] for x in in_projects(l)}


def build_name(path, names):
    """Which of the build folder names a path has; the longer one, when two fit."""
    return max((n for n in names if f"/{path}".endswith(f"/{n}")), key=len, default=None)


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
            "add": [{**x, "path": full(x["path"])} for x in map(by_hand, c.get("add_places", []))], "remove": [full(p) for p in c.get("remove_places", [])],
            "at": c.get("at", "03:30")}


def by_hand(x):
    """A path added in Settings: the path alone, or with its kind."""
    x = {"path": x} if isinstance(x, str) else x
    return {"path": x["path"], "kind": x.get("kind")}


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
    if not all(isinstance(v, list) and all(isinstance(x, str) or k == "add" and isinstance(x, dict) and isinstance(x.get("path"), str) for x in v)
               for k, v in kept.items()):
        raise ValueError("bad settings")
    if "add" in kept:
        l, rows = lists(), {}
        usual, kinds = find(l), {v["id"] for v in l["kinds"]["values"]}
        for x in map(by_hand, kept["add"]):
            if x["kind"] not in {None, *kinds}:
                raise ValueError("bad settings")
            for p in clean_folders([x["path"]]):
                if any(p == q or q in p.parents for q in usual):
                    raise ValueError(f"already measured: {short(p)}")
                if any(p == q or q in p.parents or p in q.parents for q in projects):
                    raise ValueError(f"overlaps a projects folder: {short(p)}")
                rows[short(p)] = {**x, "path": short(p)}
        kept["add"] = list(rows.values())
    if "remove" in kept:  # a place that is gone from the disk may stay in this list
        kept["remove"] = [short(Path(HOME / x[2:] if x.startswith("~/") else x)) for x in dict.fromkeys(kept["remove"])]
        for p in map(full, kept["remove"]):
            if not p.is_absolute() or ".." in p.parts or p == HOME or p in HOME.parents:
                raise ValueError(f"no such folder: {p}")
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    c.update(projects=[short(p) for p in projects], exclude=[short(p) for p in clean_folders(new["exclude"])], at=new["at"])
    c.update({f"{k}_places": v for k, v in kept.items()})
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


def find(l, add=()):
    """{path: what the list says of it}, for every declared path that is on the disk now, and the added ones.
    A path may be inside another; it is then counted by itself, and not in the outer one."""
    rows = [x for x in declared(l) if "DEVRUN_HOME" not in os.environ or x["path"].startswith("~/")]  # the tests stay in their own home
    out = {}
    for x in sorted(rows, key=lambda x: "*" not in x["path"]):  # a path written in full wins over one with *
        out.update({p: x for p in expand(x["path"]) if p.exists() and not p.is_symlink()})
    for x in add:
        if x["path"].is_dir() and x["path"] not in out:
            out[x["path"]] = {**x, "path": short(x["path"]), "category": environment(l, short(x["path"])), "added": True, "whole": True}
    return out


def places(conf, found):
    """What is measured: the paths found, without the removed ones and what is in them."""
    return [p for p in sorted(found) if not any(p == q or q in p.parents for q in conf["remove"])]


def build_dirs(conf):
    l = lists()
    names, closed = build_names(l), set(l["projects"]["do_not_enter"])
    for root in conf["projects"]:
        for d, dirs, _ in os.walk(root):
            if conf["exclude"] and os.path.realpath(d) in conf["exclude"]:
                dirs[:] = []
                continue
            for n in dirs:
                if build_name(f"{d}/{n}", names) and not os.path.islink(os.path.join(d, n)):
                    yield root, Path(d) / n
            dirs[:] = [n for n in dirs if n not in closed and not build_name(f"{d}/{n}", names)]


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


def lookup(rows):
    """A function from a path to the declaration that holds it, the nearest one; None when nothing does.
    By name only, so it also works for a path in an old measurement that is gone from the disk."""
    one = lambda p: re.compile(re.escape(short(full(p.rstrip("/")))).replace(r"\*", "[^/]*") + "(?:/|$)")
    near = sorted(((p.count("/"), "*" not in p, one(p), x) for x in rows for p in [x["path"].rstrip("/")]), key=lambda t: t[:2], reverse=True)
    return lambda path: next((x for _, _, r, x in near if r.match(path)), None)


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


READERS = ("xcode-projects", "simulators", "simulator-systems", "claude-projects")  # what item_names may be


def label(reader, place, name, projects):
    """A readable name for a part whose folder name says little: which project or which device."""
    if reader == "xcode-projects":
        w = plist(place / name / "info.plist").get("WorkspacePath")
        return short(Path(w).parent) if w else name
    if reader == "simulators":
        d = plist(place / name / "device.plist")
        return f"{d['name']} ({str(d.get('runtime', '')).rsplit('.', 1)[-1]})" if d.get("name") else name
    if reader == "simulator-systems":  # the folder of each platform holds one folder for a version
        v = plist(place / name / "Info.plist").get("MobileAssetProperties", {}).get("SimulatorVersion")
        return f"{re.sub('^.*_|SimulatorRuntime$', '', place.name)} {v}" if v else name
    if reader == "claude-projects":  # Claude Code writes the path with every other sign as a dash
        dash = lambda p: re.sub(r"[^A-Za-z0-9]", "-", str(p))
        for p in sorted(projects, key=lambda p: -len(str(p))):
            if name == dash(p) or name.startswith(dash(p) + "-"):
                rest = name[len(dash(p)):].strip("-")
                return short(p) + (f" ({rest})" if rest else "")
        return name.replace(dash(HOME) + "-", "~ ", 1)
    return name


def sample():
    conf, l = config(), lists()
    found, bs = find(l, conf["add"]), list(build_dirs(conf))
    ps = places(conf, found)
    alone = [p for p in found if p not in ps and any(q in p.parents for q in ps)]  # removed, inside one that is measured
    with ThreadPoolExecutor(6) as pool:
        sizes = list(pool.map(du, ps + [b for _, b in bs] + alone))
    raw = {p: n or 0 for p, (n, _) in list(zip(ps, sizes)) + list(zip(alone, sizes[len(ps) + len(bs):]))}
    at = {p: i for i, p in enumerate(ps)}
    for q in raw:  # a path inside another is not counted again in the outer one, nor in its part
        p = next((p for p in q.parents if p in raw), None)
        if p in at and sizes[at[p]][0] is not None:
            n, sub = sizes[at[p]]
            k = q.relative_to(p).parts[0]
            sizes[at[p]] = max(n - raw[q], 0), {**sub, k: sub[k] - raw[q]} if k in sub else sub
    worktrees = [Path(w).parts for w in l["projects"]["worktrees"]]
    names, by_name = build_names(l), {}
    projects, folders = {}, set()
    missed = [short(p) for p, (n, _) in zip(ps + [b for _, b in bs], sizes) if n is None]
    for (root, p), (n, _) in zip(bs, sizes[len(ps):]):
        name, wt = project(root, p, worktrees)
        folders.add(name)
        row = projects.setdefault(short(name), {"bytes": 0, "worktrees": 0, "count": 0, "parts": {}})
        row["bytes"] += n or 0
        by_name[build_name(p, names)] = by_name.get(build_name(p, names), 0) + (n or 0)
        row["count"] += 1
        row["worktrees"] += (n or 0) if wt else 0
        if n and n >= SMALL:
            row["parts"][str(p.relative_to(name))] = n
    parts, labels = {}, {}
    for p, (n, sub) in zip(ps, sizes):
        big = {k: v for k, v in sub.items() if v >= PART}
        if big:
            parts[short(p)] = big
            named = {k: label(found[p].get("item_names"), p, k, folders) for k in big}
            labels.update({f"{short(p)}/{k}": v for k, v in named.items() if v != k})
    st = os.statvfs(HOME)
    return {"date": date.today().isoformat(), "time": time.strftime("%H:%M"),
            "free": st.f_bavail * st.f_frsize, "disk": st.f_blocks * st.f_frsize,
            "places": {short(p): n for p, (n, _) in zip(ps, sizes) if n and n >= SMALL}, "parts": parts, "labels": labels,
            "projects": {k: v for k, v in projects.items() if v["bytes"] >= SMALL}, "build": by_name, "unmeasured": missed,
            "roots": sorted(short(p) for p in conf["projects"]), "left_out": sorted(short(p) for p in conf["exclude"]),
            "lists": marks(l), "added": sorted(short(p) for p in found if found[p].get("added")), "removed": sorted(short(p) for p in conf["remove"])}


def marks(l):
    """A mark for each list, so the page knows when two measurements did not look for the same things."""
    mark = lambda x: crc32(json.dumps(x).encode())
    return {"projects": mark([sorted(build_names(l)), l["projects"]["do_not_enter"]]),
            "places": mark(sorted(x["path"] for x in declared(l)))}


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

def totals(s, l, where):
    """({environment: bytes}, {kind: {environment: bytes}}). What no list declares any more is in neither."""
    kind = {x["folder"]: x["kind"] for x in in_projects(l)}
    rows = [("projects", kind.get(k), n) for k, n in s.get("build", {}).items()]
    rows += [(environment(l, p), x["kind"], n) for p, n in s["places"].items() for x in [where(p)] if x]
    kinds = {}
    for c, k, n in rows:
        of = kinds.setdefault(k or "", {})
        of[c] = of.get(c, 0) + n
    return {"projects": sum(v["bytes"] for v in s["projects"].values()), **{c: sum(n for e, _, n in rows if e == c) for c in PLACES}}, kinds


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


def covers(conf, l):
    """What is looked at, for the page: the lists, and every declared path that is on the disk now."""
    found = find(l, conf["add"])
    says = lambda x: {k: v for k, v in x.items() if k in ("name", "description", "kind", "if_deleted", "category", "place", "whole", "added")}
    return {"projects": [short(p) for p in conf["projects"]], "exclude": [short(p) for p in sorted(conf["exclude"])],
            "add": [{**x, "path": short(x["path"])} for x in conf["add"]], "remove": [short(p) for p in conf["remove"]],
            "category": {c: {"name": l[c]["name"], "about": l[c]["about"]} for c in ("projects", *PLACES)},
            "build": in_projects(l), "places": {c: l[c]["places"] for c in ALL}, "shared": l["system"]["shared_folders"],
            **{k: l[k]["values"] for k in ("kinds", "if_deleted", "not_measured")}, "files": {k: short(list_file(k)) for k in LISTS},
            "found": [{"path": short(p), "dir": p.is_dir(), **says(found[p])} for p in places(conf, found)]}


def data(state):
    hist, conf, l = history(), config(), lists()
    out = {"measuring": state["measuring"], "error": state["error"], "at": conf["at"], "runs": runs(),
           "series": [{"date": h["date"], "free": h["free"]} for h in hist], "now": None, "past": {}, "covers": covers(conf, l),
           "about": {"url": f"http://127.0.0.1:{port()}/", "folder": short(Path(__file__).resolve().parent),
                     "lists": short(HERE / "places"), "data": short(STORE), "config": short(CONFIG)}}
    if hist:
        where = lookup(declared(l) + [{**x, "path": short(x["path"])} for x in conf["add"]])
        whole = lambda s: dict(s, **dict(zip(("totals", "kinds"), totals(s, l, where))))
        now, today = whole(hist[-1]), date.fromisoformat(hist[-1]["date"])
        kept = {p: n for p, n in now["places"].items() if where(p)}  # not what a list no longer declares
        out["now"] = dict(now, places=kept, groups={p: environment(l, p) for p in kept})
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
