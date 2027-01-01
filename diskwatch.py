#!/usr/bin/env python3
"""diskwatch: a small local server that measures, once a day, what development
leaves on the disk and may be deleted, and shows on one page what holds the disk and what grew.

  diskwatch install     start it now and at every login (macOS LaunchAgent)
  diskwatch uninstall   stop it and remove the LaunchAgent; the history stays
  diskwatch open        open the page
  diskwatch measure     measure now, without the server
  diskwatch serve       run the server in this terminal

What is measured is written in the catalog: the public part in catalog/, and yours in
~/.config/devrun/my-catalog.json, which stays on this computer.

  diskwatch find        look once for large folders that no catalog declares, and offer them
  diskwatch add PATH    declare a file or a folder in your catalog (--area, --name, --description, --tool, --if-deleted)
  diskwatch drop PATH   take an item out of your catalog
  diskwatch off PATH    do not measure an item, or a whole area given by its name; on PATH measures it again
  diskwatch share PATH  print an item of yours as it should be written in the public catalog
  diskwatch accept      check a catalog file that was edited by hand; until then it is not accepted

Every change to the catalog goes through one function, which checks all the rules (docs/principles.md).

It only measures; it never removes anything from the disk. The page is served to this computer only.
Other settings, all optional: ~/.config/devrun/config.json (see config.example.json).
"""
import argparse, getpass, hashlib, json, os, plistlib, re, subprocess, sys, threading, time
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
SMALL = 10_000_000  # items below this are not stored
HERE = Path(__file__).resolve().parent
LISTS = {"if_deleted": "0-if-deleted.json", "not_measured": "0-not-measured.json",
         "projects": "1-projects.json", "tools": "2-tools.json", "system": "3-system.json", "devrun": "4-devrun.json",
         "find": "5-find.json"}
ALL = ("projects", "tools", "system")  # the environments, each a list of areas
ON_DISK = ALL[1:]  # the ones with a fixed path on the disk; those of a project are looked for in every project
IN = "{project}/"
UNKNOWN = "unknown"  # the tool of an item, when its path does not tell which one made it
MINE = CONFIG.parent / "my-catalog.json"  # the catalog of this computer: added to the public one, never part of it


def full(p):
    if p.startswith("{user_cache}"):  # a folder macOS makes for each user, under a random name
        p = os.path.realpath(os.confstr(65538) or "/var/empty") + p[len("{user_cache}"):]
    return HOME / p[2:] if p.startswith("~/") else Path(p.replace("{uid}", str(os.getuid())))


def list_file(which):
    return MINE if which == "mine" else HERE / "catalog" / LISTS[which]


def once(pairs):
    out = dict(pairs)
    if len(out) < len(pairs):
        raise ValueError(f"a field is written twice: {[k for k, _ in pairs]}")
    return out


def read_list(which):
    p = list_file(which)
    try:
        out = json.loads(p.read_text(), object_pairs_hook=once)
        CHECK[which](out)
        return out
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"{short(p)}: something is missing or misplaced ({e})") from None
    except (ValueError, OSError) as e:
        raise ValueError(f"{short(p)}: {e}") from None


def read_mine():
    return read_list("mine") if MINE.exists() else {"areas": [], "off": []}


def lists(mine=None, accepting=False, **new):
    """Everything diskwatch looks for: the public catalog in catalog/, and the one of this computer added to
    it. This is the only place it is written; the files are read again every time, so an edit needs no restart.
    All the rules are checked here, every time. A file that did not go through save_catalog() is refused; mine and
    new are files as they are about to be saved."""
    l = {which: new[which] if which in new else read_list(which) for which in LISTS}
    asked = {*new, *(["mine"] if mine is not None else [])}
    mine = read_mine() if mine is None else mine
    after = {v["id"] for v in l["if_deleted"]["values"]}
    tools = {}  # each tool is written one way, so that what it made adds up

    seen = []  # every item of every file, with the file: one that is declared already is a mistake, wherever it is

    def check(which, rows):
        for x in rows:
            p, at = x["path"], real(x["path"])
            said = tools.setdefault(tool_key(x["tool"]), x["tool"])
            bad = (f"calls a tool {json.dumps(x['tool'], ensure_ascii=False)}, and elsewhere it is {json.dumps(said, ensure_ascii=False)}" if x["tool"] != said else
                   f"needs an if_deleted from {LISTS['if_deleted']}" if x["if_deleted"] not in after else
                   f"belongs in {LISTS[environment(l, p)]}" if which != "mine" and environment(l, p) != which else
                   next((f"is already declared in {short(list_file(w))}, as {q}" if overlap(at, r) == "same" else f"and {q} in {short(list_file(w))}: an item may not be inside another"
                         for w, q, r in seen if overlap(at, r)), ""))
            if bad:
                raise ValueError(f"{short(list_file(which))}: {p} {bad}" + (f". To take yours out: diskwatch drop \"{p}\"" if which == "mine" else ""))
            seen.append((which, p, at))
    for which in ALL:
        check(which, flat(l[which]["areas"]))
    check("mine", flat(mine["areas"]))
    for which, c in [*((w, l[w]) for w in ALL), ("mine", mine)]:
        names = [json.dumps(x["name"]) for x in c["areas"]]
        if len(set(names)) < len(names):
            raise ValueError(f"{short(list_file(which))}: two areas have the same name: {next(n for n in names if names.count(n) > 1)}")
    known = {p for _, p, _ in seen}
    for x in l["devrun"]["removable"] + l["devrun"]["shared"]:
        if x["path"] not in known:
            raise ValueError(f"{short(list_file('devrun'))}: {x['path']} is not in the catalog")
    for which in [] if accepting else [w for w in (*LISTS, "mine") if w not in asked and list_file(w).exists()]:
        if seal(which).get(list_file(which).name) != digest(l[which] if which in l else mine):
            raise ValueError(f"{short(list_file(which))}: changed by hand, and not accepted yet. To check it: diskwatch accept")
    for c in ALL:
        l[c]["areas"] = l[c]["areas"] + [{**x, "mine": True} for x in pick(mine["areas"], lambda p: environment(l, p) == c)]
    return {**l, "off": mine["off"]}


def real(path):
    """One way to write a path, to tell when two are the same file: links above it followed, and small and capital letters alike."""
    if path.startswith(IN):
        return "{project}", f"/{path[len(IN):]}".casefold()
    p = full(path)
    return "", os.path.join(os.path.realpath(p.parent), p.name).casefold()


def overlap(a, b):
    """"same" when two paths, as real() gives them, are one file, "inside" when one is in the other. A path in a
    project is looked for at any depth, so gen/out and out are one folder."""
    (where, p), (other, q) = a, b
    if where != other:
        return ""
    if p == q or where and (p.endswith(q) or q.endswith(p)):
        return "same"
    p, q = p + "/", q + "/"
    return "inside" if p.startswith(q) or q.startswith(p) or where and (p in q or q in p) else ""


def apart(conf, l):
    """What is in a projects folder is measured there, so an item outside the projects may not overlap one."""
    for x in declared(l):
        at = real(x["path"])
        for root in conf["projects"]:
            if overlap(at, real(str(root))) and not any(overlap(at, real(e)) for e in conf["exclude"]):
                raise ValueError(f"{short(list_file('mine' if x.get('mine') else x['environment']))}: {x['path']} overlaps a projects folder: {short(root)}")


def tool_key(t):
    return (t if isinstance(t, str) else t["en"]).casefold()


def holds(p, q):
    return q.startswith(p + "/")


def pick(rows, keep):
    """The areas, each with only the items that keep() accepts; an area left with none is dropped."""
    out = [{**x, "items": [y for y in x["items"] if keep(joined(x, y))]} for x in rows]
    return [x for x in out if x["items"]]


def joined(x, y):
    return x["path"].rstrip("/") + "/" + y["path"]


def flat(rows):
    """The items of a list of areas, one by one, each in full and with the number of its area."""
    return [{**y, "area": i, "path": joined(x, y), **({"mine": True} if x.get("mine") else {})}
            for i, x in enumerate(rows) for y in x["items"]]


def declared(l):
    """Every declared path outside the projects, with its environment."""
    return [{**x, "environment": c} for c in ON_DISK for x in flat(l[c]["areas"])]


def in_projects(l):
    """The folders looked for inside projects: "folder" is a name, or the end of a path (gen/apple/Externals)."""
    return [{**x, "folder": x["path"][len(IN):]} for x in flat(l["projects"]["areas"])]


def environment(l, path):
    """Where a path is: in a folder all apps share (the system), or in a folder a tool made for itself."""
    if path.startswith(IN):
        return "projects"
    at = str(full(path)) + "/"
    return "system" if any(at.startswith(f"{full(x['path'])}/") for x in l["system"]["shared_folders"]) else "tools"


def check_fields(x, must, may=()):
    """Only the fields of the format, all that must be there, and every text plain or in both languages."""
    if not set(must) <= set(x) <= {*must, *may}:
        raise ValueError(f"the fields are {', '.join(must)}{' and maybe ' + ', '.join(may) if may else ''}, not: {', '.join(x)}")
    for k in ("name", "description", "tool"):
        v = x.get(k, "-")
        if not (isinstance(v, str) and v.strip() or isinstance(v, dict) and set(v) == {"en", "he"} and all(isinstance(t, str) and t.strip() for t in v.values())):
            raise ValueError(f'{k} is a text, or {{"en": …, "he": …}}: {v}')


def check_areas(rows, inside=False):
    """The one format of every list. An area is a tool or a subject ("pip"), an item is a file or a
    folder of it, at a path of its own. An area has a name, a path, a description, and one item or more in "items".
    The path of an item is added to that of its area; only the item is measured, whole."""
    for x in rows:
        check_fields(x, ("name", "path", "description", "items"))
        if not x["items"]:
            raise ValueError(f"an area needs one item or more, in \"items\": {x['path']}")
        for y in x["items"]:
            check_fields(y, ("name", "path", "tool", "if_deleted"), ("description",))
            if not all(y[k] for k in ("path", "if_deleted")) or "/" in y["path"] or "*" in y["path"] or y["path"] in (".", ".."):
                raise ValueError(f"inside {x['path']}, the path of an item is one exact name, without / or *: {y['path']}")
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
        if "*" in p or "." in p.split("/"):
            raise ValueError(f"a path is exact, without *: {p}")
        if p.rstrip("/") in ("", "~"):
            raise ValueError(f"too wide: {p}")


def check_names(names):
    if not isinstance(names, list) or not all(isinstance(n, str) and n and "/" not in n for n in names):
        raise ValueError("a folder inside a project is given by its name, without /")


def check_environment(c):
    c["name"], c["about"]


def check_projects(c):
    check_environment(c)
    check_paths(c["look_in"])
    check_areas(c["areas"], inside=True)
    check_names(c["do_not_enter"])
    if not isinstance(c["worktrees"], list) or not all(isinstance(x, str) and x.strip("/") for x in c["worktrees"]):
        raise ValueError("worktrees must be a list of paths inside a project")


def check_list(c):
    check_environment(c)
    check_areas(c["areas"])


def check_system(c):
    check_list(c)
    for x in c["shared_folders"]:
        if "*" in x["path"] or not x["path"].startswith(("~/", "/", "{user_cache}")) or not x["path"].strip("~/"):
            raise ValueError(f"shared_folders holds folders, without *: {x['path']}")


def check_devrun(c):
    for k in ("removable", "shared"):  # they point to items of the catalog, and declare nothing
        check_paths([x["path"] for x in c[k]])
        if any(set(x) - ({"path", "keep", "remove_with"} if k == "removable" else {"path"}) for x in c[k]):
            raise ValueError(f"{k} only points to items of the catalog, by their path")
    at = [real(x["path"]) for k in ("removable", "shared") for x in c[k]]
    if len(set(at)) < len(at):
        raise ValueError("removable and shared name the same item twice")
    if not all(p.startswith(IN) for p in c["never_remove"]):
        raise ValueError(f"never_remove holds items inside projects, as {IN}name")
    check_names([p[len(IN):] for p in c["never_remove"]])
    for x in c["removable"]:  # devrun deletes in these, so never a folder that may hold your own files
        if not re.match(r"~/(Library/[^/]+/|\.[^/]+)", x["path"]):
            raise ValueError(f"removable must be inside ~/Library or a hidden folder: {x['path']}")
        if x.get("remove_with", "simctl") != "simctl":
            raise ValueError("remove_with can only be simctl")
        check_names(x.get("keep", []))


def check_values(c):
    ids = [v["id"] for v in c["values"] if v["name"]]
    if len(set(ids)) < len(ids):
        raise ValueError("every value needs an id of its own")
    if c["default"] not in ids:
        raise ValueError(f"default must be one of the values: {c['default']}")


def check_not_measured(c):
    check_paths([x["path"] for x in c["values"] if x["name"] and "path" in x])


def check_mine(c):
    """Your catalog: the same format, and what not to measure. An area may be in any environment."""
    for inside in (True, False):
        check_areas([x for x in c["areas"] if (x["path"] + "/").startswith(IN) == inside], inside)
    if not isinstance(c["off"], list):
        raise ValueError("off is a list of paths")
    check_paths([p for p in c["off"] if not str(p).startswith(IN)])


def check_find(c):
    for x in c["look_in"] + c["leave_out"]:
        if not x["path"].startswith(("~/", "/", "{user_cache}/")) or "*" in x["path"].rpartition("/")[0]:
            raise ValueError(f"a path must start with ~/ or /, with * only in the last part: {x['path']}")


CHECK = {"mine": check_mine, "find": check_find, "if_deleted": check_values, "not_measured": check_not_measured, "projects": check_projects,
         "tools": check_list, "system": check_system, "devrun": check_devrun}


def build_names(l):
    """The build folders that are measured: all but the ones turned off."""
    return {x["folder"] for x in in_projects(l)} - off_folders(l)


def off_folders(l):
    return {p[len(IN):] for p in l.get("off", []) if p.startswith(IN)}


def build_name(path, names):
    """Which of the build folder names a path has; the longer one, when two fit."""
    return max((n for n in names if f"/{path}".endswith(f"/{n}")), key=len, default=None)


def config(l=None):
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    roots = [full(p) for p in c.get("projects", [])]
    if not roots:
        seen = set()
        for p in map(full, (l or lists())["projects"]["look_in"]):
            if p.is_dir() and (p.stat().st_dev, p.stat().st_ino) not in seen:  # src and Src are one folder
                seen.add((p.stat().st_dev, p.stat().st_ino))
                roots.append(p)
    return {"projects": roots, "exclude": {os.path.realpath(full(p)) for p in c.get("exclude", [])}, "at": c.get("at", "03:30")}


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
    exclude = clean_folders(new["exclude"])
    mine = changed(new, projects)
    apart({"projects": projects, "exclude": exclude}, lists(mine))
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    c.update(projects=[short(p) for p in projects], exclude=[short(p) for p in exclude], at=new["at"])
    write(CONFIG, c)
    if mine != read_mine():
        save_catalog("mine", mine)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    tmp.chmod(0o644 if HERE in path.parents else 0o600)
    tmp.replace(path)


# ---- the one way into the catalog

def save_catalog(which, value):
    """The only function that writes a catalog file. All the rules are checked with the new content in place, in all the
    files together; only then it is written, and marked as accepted."""
    l = lists(**{which: value})
    CHECK[which](value)
    apart(config(l), l)
    write(list_file(which), layout(value))
    accepted([which])


def accept():
    """Files that were edited by hand: the same rules, and then the same mark."""
    l = lists(accepting=True)
    apart(config(l), l)
    every = [w for w in (*LISTS, "mine") if list_file(w).exists()]
    new = [w for w in every if seal(w).get(list_file(w).name) != digest(read_list(w))]
    accepted(new)
    print("\n".join(f"Accepted: {short(list_file(w))}" for w in new) or "Every file is accepted already.")


def seal_file(which):
    return list_file(which).parent / ("my-catalog.accepted.json" if which == "mine" else "0-accepted.json")


def seal(which):
    """{file name: the mark of the content that was accepted}"""
    try:
        return json.loads(seal_file(which).read_text())
    except (OSError, ValueError):
        return {}


def accepted(names):
    for w in names:
        write(seal_file(w), dict(sorted({**seal(w), list_file(w).name: digest(read_list(w))}.items())))


def digest(value):  # of what the file says, so spaces and line ends do not matter
    return hashlib.sha256(json.dumps(value, ensure_ascii=False).encode()).hexdigest()


def layout(c):
    """The text of a catalog file, always laid out the same way."""
    j = lambda v: json.dumps(v, ensure_ascii=False)

    def item(y):
        rest = ", ".join(f"{j(k)}: {j(v)}" for k, v in y.items() if k not in ("name", "path", "description"))
        lines = [f'"name": {j(y["name"])}, "path": {j(y["path"])}', *([f'"description": {j(y["description"])}'] if "description" in y else []), rest]
        return "        {" + ",\n         ".join(lines) + "}"

    def area(x):
        head = "".join(f"      {j(k)}: {j(x[k])},\n" for k in ("name", "path", "description"))
        return "    {\n" + head + '      "items": [\n' + ",\n".join(map(item, x["items"])) + "\n      ]\n    }"

    def part(v):
        if not isinstance(v, list) or not v or not isinstance(v[0], dict):
            return j(v)
        return "[\n" + ",\n".join(area(x) if "items" in x else "    " + j(x) for x in v) + "\n  ]"
    return "{\n" + ",\n\n".join(f"  {j(k)}: {part(v)}" for k, v in c.items()) + "\n}\n"


# ---- the catalog of this computer

def changed(new, projects):
    """Your catalog after the page's changes: "keep" the paths still in it, "new" rows to add, "off" what not to measure."""
    mine = read_mine()
    if "keep" in new:
        if not isinstance(new["keep"], list):
            raise ValueError("bad settings")
        mine = {**mine, "areas": pick(mine["areas"], lambda p: p in new["keep"])}
    for x in new.get("new", []):
        if not isinstance(x, dict):
            raise ValueError("bad settings")
        mine = with_item("mine", mine, projects, **{k: x.get(k) for k in ("path", "name", "description", "tool", "if_deleted")})
    if "off" in new:
        if not isinstance(new["off"], list) or not all(isinstance(p, str) for p in new["off"]):
            raise ValueError("bad settings")
        mine = {**mine, "off": list(dict.fromkeys(p.rstrip("/") for p in new["off"]))}
    check_mine(mine)
    lists(mine)
    return mine


def with_item(which, c, projects, path, name=None, description=None, tool=None, if_deleted=None, area=None):
    """A catalog file with one more item, written like every other. It joins the area of that name when there is one
    at the same path, and otherwise gets an area of its own. All the rules are checked."""
    path = str(path or "").strip().rstrip("/")
    l = lists(**{which: c})
    if not path.startswith(IN):
        p = next(iter(clean_folders([path])), None)
        if not p:
            raise ValueError("no such folder: ")
        path = short(p)
        if any(p == q or q in p.parents or p in q.parents for q in projects):
            raise ValueError(f"overlaps a projects folder: {path}")
    for x in [x for c in ALL for x in flat(l[c]["areas"])]:
        how = overlap(real(path), real(x["path"]))
        if how:
            raise ValueError(f"already measured: {path}" if how == "same" or len(path) > len(x["path"]) else f"too wide, choose a folder inside it: {path}")
    at, _, last = path.rpartition("/")
    name = name or last
    tool = str(tool or "").strip() or UNKNOWN
    tool = next((x["tool"] for e in ALL for x in flat(l[e]["areas"]) if tool.casefold() in map(str.casefold, [x["tool"]] if isinstance(x["tool"], str) else x["tool"].values())), tool)
    row = {"name": name, "path": last, "tool": tool, "if_deleted": if_deleted or l["if_deleted"]["default"]}
    of = area or name
    there = next((x for x in c["areas"] if x["path"] == (at or "/") and area and area in ([x["name"]] if isinstance(x["name"], str) else x["name"].values())), None)
    if there:
        if description:
            row["description"] = description
        areas = [{**x, "items": [*x["items"], row]} if x is there else x for x in c["areas"]]
    else:
        areas = [*c["areas"], {"name": of, "path": at or "/", "description": description or of, "items": [row]}]
    out = {**c, "areas": areas}
    CHECK[which](out)
    lists(**{which: out})
    return out


def off_paths(l, what):
    """The paths of the items meant: all those of an area given by its name, or one path."""
    rows = [x for c in ALL for x in l[c]["areas"]]
    named = [joined(x, y) for x in rows for y in x["items"] if what in ([x["name"]] if isinstance(x["name"], str) else x["name"].values())]
    return named or [what.rstrip("/") if what.startswith(("{", "~")) else short(Path(what).absolute())]


def missing(least):
    """Large folders that development may have left and no catalog declares: [(bytes, path, seen in, is it only yours, holds a repo)].
    It looks once, when asked, where 5-find.json says; nothing it finds is measured until it is declared."""
    conf, l, f = config(), lists(), read_list("find")
    here = lambda p: "DEVRUN_HOME" not in os.environ or p.startswith("~/")
    spread = lambda rows: {p for x in rows if here(x["path"]) for p in expand(x["path"])}
    known = set(find(l)) | spread(f["leave_out"]) | {HOME / "DevRuns", *conf["projects"]}
    hold = {q for p in known | spread(f["look_in"]) for q in p.parents}

    def split(p):  # a folder that holds something declared is not offered whole, only the rest of it
        if p in known or any(q in known for q in p.parents) or p.is_symlink() or not p.is_dir():
            return []
        if p not in hold:
            return [p]
        try:
            return [x for c in sorted(p.iterdir()) for x in split(c)]
        except OSError:
            return []
    out = list(dict.fromkeys(x for p in sorted(spread(f["look_in"])) for x in split(p)))
    every, closed, repos, seen = {x["folder"] for x in in_projects(l)}, set(l["projects"]["do_not_enter"]), [], {}
    for root in conf["projects"]:
        for d, dirs, files in os.walk(root):
            if os.path.realpath(d) in conf["exclude"]:
                dirs[:] = []
                continue
            if ".git" in dirs or ".git" in files:
                repos.append(Path(d))
            dirs[:] = [n for n in dirs if n not in closed and not build_name(f"{d}/{n}", every)]
    names = {p.name.lower() for r in repos for p in (r, r.parent) if p not in conf["projects"]} | {getpass.getuser().lower()}
    names |= set(subprocess.run(["git", "config", "--global", "user.name"], capture_output=True, text=True).stdout.lower().split())

    def ignored(r):
        o = subprocess.run(["git", "-C", str(r), "ls-files", "-oi", "--exclude-standard", "--directory", "-z"], capture_output=True, text=True, errors="replace").stdout
        for x in o.split("\0"):
            parts = x.rstrip("/").split("/")
            if x.endswith("/") and not any(build_name("/".join(parts[:i + 1]), every) for i in range(len(parts))):
                yield r / x.rstrip("/")
    builds, tops = [p for _, p in build_dirs(conf)], {q for r in repos for q in (r, *r.parents)}
    with ThreadPoolExecutor(6) as pool:
        ign = [(r, p) for r, ps in zip(repos, pool.map(lambda r: list(ignored(r)), repos)) for p in ps
               if p not in repos and not p.is_symlink()
               and not any(f"/{p.relative_to(r)}".endswith(f"/{w}") for w in l["projects"]["worktrees"])]  # those are source code
        inner = [[b for b in builds if p in b.parents] for _, p in ign]
        size = dict(zip(todo := list({p for _, p in ign} | {b for bs in inner for b in bs} | set(out)), pool.map(lambda p: du(p) or 0, todo)))
    for (r, p), bs in zip(ign, inner):
        n, at, git = seen.setdefault(IN + p.name, [0, set(), False])
        seen[IN + p.name] = [n + max(size[p] - sum(size[b] for b in bs), 0), at | {r}, git or p in tops]
    yours = lambda p: any(len(n) > 3 and n in p.lower() for n in names)
    rows = [(size[p], short(p), 0, yours(short(p).replace("~", "")), False) for p in out]
    rows += [(n, p, len(at), len(at) < 2 or yours(p), git) for p, (n, at, git) in seen.items()]
    return sorted((x for x in rows if x[0] >= least), reverse=True)


def find_command(least):
    print("Looking for large folders that no catalog declares. This takes a minute or two.\n", flush=True)
    rows = missing(least * 10 ** 6)
    for i, (n, p, at, own, git) in enumerate(rows, 1):
        print(f"{i:3}  {n / 1e9:6.1f} GB  {'yours' if own else 'check'}  {p}{f'  (in {at} projects)' if at > 1 else ''}{'  (holds a git repo)' if git else ''}")
    if not rows:
        return print("Nothing above that size.")
    print("\nNothing was added. Look inside a folder before you declare it: it may hold work, settings or sign-ins."
          "\n\"yours\" carries a name of yours or is in one project only. \"check\": you decide. Both go to your catalog;"
          "\nif it is a tool others have too, `diskwatch share` prints it for the public one.")
    if not sys.stdin.isatty():
        return print("\nTo declare one: diskwatch add PATH --name NAME --tool TOOL --if-deleted VALUE")
    l = lists()
    after = [v["id"] for v in l["if_deleted"]["values"]]

    def ask(what, allowed=None, usual=""):
        while True:
            a = input(f"  {what}{' (' + ', '.join(allowed) + ')' if allowed else ''} [{usual}]: ").strip() or usual
            if not allowed or a in allowed:
                return a
    for i in re.findall(r"\d+", input("\nNumbers to add to your catalog, or Enter for none: ")):
        if 0 < int(i) <= len(rows):
            p = rows[int(i) - 1][1]
            print(p)
            try:
                add(p, ask("name", usual=p.rpartition("/")[2]), ask("description"), ask("the tool that makes it", usual=UNKNOWN), ask("if deleted", after, l["if_deleted"]["default"]))
            except ValueError as e:
                print(f"  not added: {e}")


def add(path, name=None, description=None, tool=None, if_deleted=None, area=None, public=False):
    if not path.startswith(("{", "~")):
        path = str(Path(path).absolute())
    which = environment(lists(), path) if public else "mine"
    c = read_list(which) if public else read_mine()
    save_catalog(which, with_item(which, c, config()["projects"], path, name, description, tool, if_deleted, area))
    print(f"Added to {short(list_file(which))}. It is counted from the next measurement.")


def drop(path):
    mine = read_mine()
    left = {**mine, "areas": pick(mine["areas"], lambda p: p != path.rstrip("/"))}
    if left == mine:
        raise ValueError(f"not in your catalog: {path}")
    save_catalog("mine", left)
    print("Taken out of your catalog. Nothing was deleted from the disk.")


def turn(what, off):
    mine, l = read_mine(), lists()
    paths = off_paths(l, what)
    known = {x["path"] for c in ALL for x in flat(l[c]["areas"])} | {short(p) for p in find(l)}
    if not (set(paths) <= known if off else set(paths) & set(mine["off"])):
        raise ValueError(f"not in the catalog: {what}" if off else f"it is not turned off: {what}")
    mine["off"] = list(dict.fromkeys(mine["off"] + paths)) if off else [p for p in mine["off"] if p not in paths]
    save_catalog("mine", mine)
    print("\n".join(paths) + ("\nNot measured any more." if off else "\nMeasured again, from the next measurement."))


def share(path):
    l = lists()
    path = path.rstrip("/")
    x = next(iter(pick(read_mine()["areas"], lambda p: p == path)), None)
    if not x:
        raise ValueError(f"not in your catalog: {path}")
    print(f"For catalog/{LISTS[environment(l, path)]}, in a pull request:\n\n{json.dumps(x, ensure_ascii=False, indent=2)}\n\n"
          "Share it only if others have this tool, and it writes to the same path on every Mac.\nCheck that no name in it is yours: a project, an app, a person.")


def choose_folder():
    """The system's own folder dialog; "" when it was cancelled."""
    r = subprocess.run(["osascript", "-e", "tell me to activate", "-e", "POSIX path of (choose folder)"],
                       capture_output=True, text=True, timeout=600)
    p = r.stdout.strip()
    return short(p.rstrip("/")) if p else ""


# ---- measuring

def expand(pattern):
    """The folders one line of 5-find.json stands for: the path, or what matches its last part."""
    p = full(pattern.rstrip("/"))
    if "*" not in p.name:
        return [p]
    try:
        return [Path(e.path) for e in os.scandir(p.parent) if fnmatchcase(e.name, p.name)
                and not e.is_symlink() and (e.is_dir() or not pattern.endswith("/"))]
    except OSError:
        return []


def find(l):
    """{path: what the catalog says of it}, for every declared path that is on the disk now, also if turned off."""
    rows = [x for x in declared(l) if "DEVRUN_HOME" not in os.environ or x["path"].startswith("~/")]  # the tests stay in their own home
    return {p: x for x in rows for p in [full(x["path"])] if p.exists() and not p.is_symlink()}


def measured(l, found):
    """What is measured: the paths found, without the ones turned off and what is in them."""
    off = off_items(l)
    return [p for p in sorted(found) if p not in off and not off & set(p.parents)]


def off_items(l):
    return {full(x) for x in l["off"] if not x.startswith(IN)}


def build_dirs(conf):
    l = lists()
    names, closed, off = build_names(l), set(l["projects"]["do_not_enter"]), off_folders(l)
    for root in conf["projects"]:
        for d, dirs, _ in os.walk(root):
            if conf["exclude"] and os.path.realpath(d) in conf["exclude"]:
                dirs[:] = []
                continue
            for n in dirs:
                if build_name(f"{d}/{n}", names) and not os.path.islink(os.path.join(d, n)):
                    yield root, Path(d) / n
            dirs[:] = [n for n in dirs if n not in closed and not build_name(f"{d}/{n}", names | off)]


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
    at = {short(full(x["path"])): x for x in rows}
    return lambda path: next((at[p] for p in [path, *map(str, Path(path).parents)] if p in at), None)


def du(p):
    """Bytes on disk, or None when it could not be measured (never a false zero)."""
    try:
        r = subprocess.run(["du", "-skx", str(p)], capture_output=True, text=True, errors="replace", timeout=1800)
        return int(r.stdout.split("\t", 1)[0]) * 1024
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return None


def sample():
    conf, l = config(), lists()
    apart(conf, l)
    found, bs = find(l), list(build_dirs(conf))
    ps = measured(l, found)
    with ThreadPoolExecutor(6) as pool:
        sizes = list(pool.map(du, ps + [b for _, b in bs]))
    worktrees = [Path(w).parts for w in l["projects"]["worktrees"]]
    names, by_name = build_names(l), {}
    projects, folders = {}, set()
    missed = [short(p) for p, n in zip(ps + [b for _, b in bs], sizes) if n is None]
    for (root, p), n in zip(bs, sizes[len(ps):]):
        name, wt = project(root, p, worktrees)
        folders.add(name)
        row = projects.setdefault(short(name), {"bytes": 0, "worktrees": 0, "count": 0, "items": {}})
        row["bytes"] += n or 0
        by_name[build_name(p, names)] = by_name.get(build_name(p, names), 0) + (n or 0)
        row["count"] += 1
        row["worktrees"] += (n or 0) if wt else 0
        if n and n >= SMALL:
            row["items"][str(p.relative_to(name))] = n
    st = os.statvfs(HOME)
    return {"date": date.today().isoformat(), "time": time.strftime("%H:%M"),
            "free": st.f_bavail * st.f_frsize, "disk": st.f_blocks * st.f_frsize,
            "items": {short(p): n for p, n in zip(ps, sizes) if n and n >= SMALL},
            "projects": {k: v for k, v in projects.items() if v["bytes"] >= SMALL}, "build": by_name, "unmeasured": missed,
            "roots": sorted(short(p) for p in conf["projects"]), "left_out": sorted(short(p) for p in conf["exclude"]),
            "lists": marks(l)}


def marks(l):
    """A mark for each list, so the page knows when two measurements did not look for the same things."""
    mark = lambda x: crc32(json.dumps(x).encode())
    return {"projects": mark([sorted(build_names(l)), l["projects"]["do_not_enter"]]),
            "items": mark([sorted(x["path"] for x in declared(l)), sorted(p for p in l["off"] if not p.startswith(IN))])}


def history():
    try:
        return [in_todays_words(json.loads(x)) for x in HISTORY.read_text().splitlines() if x.strip()]
    except FileNotFoundError:
        return []


def in_todays_words(h):
    """Measurements cannot be made again, so old ones are kept: in them items were called "places" and "parts"."""
    if "places" in h:
        h["items"] = h.pop("places")
        for v in h["projects"].values():
            v["items"] = v.pop("parts", {})
        if "places" in h.get("lists", {}):
            h["lists"]["items"] = h["lists"].pop("places")
    return h


def measure():
    STORE.mkdir(mode=0o700, parents=True, exist_ok=True)
    now = sample()
    hist = [h for h in history() if h["date"] != now["date"]] + [now]  # one sample a day
    tmp = HISTORY.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text("".join(json.dumps(h, ensure_ascii=False) + "\n" for h in hist))
    tmp.replace(HISTORY)
    print(f"{now['date']} {now['time']} items {len(now['items'])} projects {len(now['projects'])} "
          f"free {now['free'] / 1e9:.1f} GB unmeasured {len(now['unmeasured'])}", flush=True)


# ---- the page's data

def totals(s, l, where):
    """({environment: bytes}, {tool: {environment: bytes}}). What no list declares any more is in neither."""
    made = {x["folder"]: x["tool"] for x in in_projects(l)}
    rows = [("projects", made.get(k, UNKNOWN), n) for k, n in s.get("build", {}).items()]
    rows += [(environment(l, p), x["tool"], n) for p, n in s["items"].items() for x in [where(p)] if x]
    by_tool = {}
    for c, k, n in rows:
        of = by_tool.setdefault(json.dumps(k, ensure_ascii=False), {})
        of[c] = of.get(c, 0) + n
    return {"projects": sum(v["bytes"] for v in s["projects"].values()), **{c: sum(n for e, _, n in rows if e == c) for c in ON_DISK}}, by_tool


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


def covers(conf, l, seen):
    """What is looked at, for the page: the lists, and every declared item that is on the disk, or was there in the
    last measurement (seen)."""
    found = find(l)
    here = {**seen, **{short(p): found[p] for p in measured(l, found)}}
    says = lambda x: {k: v for k, v in x.items() if k in ("name", "description", "tool", "if_deleted", "environment", "area", "mine")}
    return {"projects": [short(p) for p in conf["projects"]], "exclude": [short(p) for p in sorted(conf["exclude"])],
            "mine": [{"path": x["path"], **says(x)} for x in flat(read_mine()["areas"])], "off": l["off"],
            "environment": {c: {"name": l[c]["name"], "about": l[c]["about"]} for c in ALL}, "default": l["if_deleted"]["default"],
            "build": in_projects(l), "areas": {c: l[c]["areas"] for c in ALL}, "shared": l["system"]["shared_folders"],
            **{k: l[k]["values"] for k in ("if_deleted", "not_measured")}, "files": {k: short(list_file(k)) for k in [*LISTS, "mine"]},
            "found": [{"path": p, **says(x)} for p, x in sorted(here.items())]}


def data(state):
    hist, conf, l = history(), config(), lists()
    apart(conf, l)
    out = {"measuring": state["measuring"], "error": state["error"], "at": conf["at"], "runs": runs(),
           "series": [{"date": h["date"], "free": h["free"]} for h in hist], "now": None, "past": {},
           "about": {"url": f"http://127.0.0.1:{port()}/", "folder": short(Path(__file__).resolve().parent),
                     "lists": short(HERE / "catalog"), "mine": short(MINE), "data": short(STORE), "config": short(CONFIG)}}
    seen = {}
    if hist:
        off = lookup([{"path": p} for p in l["off"] if not p.startswith(IN)])
        near = lookup(declared(l))
        where = lambda p: None if off(p) else near(p)
        whole = lambda s: dict(s, **dict(zip(("totals", "by_tool"), totals(s, l, where))))
        now, today = whole(hist[-1]), date.fromisoformat(hist[-1]["date"])
        seen = {p: where(p) for p in now["items"] if where(p)}  # not what a list no longer declares
        out["now"] = dict(now, items={p: now["items"][p] for p in seen})
        for days in (1, 7, 30):  # the newest sample that is at least that old
            limit = (today - timedelta(days=days)).isoformat()
            old = next((h for h in reversed(hist) if h["date"] <= limit), None)
            out["past"][str(days)] = whole(old) if old else None
    out["covers"] = covers(conf, l, seen)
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
                    before = config(), read_mine()
                    save_config(json.loads(self.rfile.read(size)))
                    after = config(), read_mine()
                    if before[1] != after[1] or any(before[0][k] != after[0][k] for k in ("projects", "exclude")):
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


def main():
    todo = {"install": install, "uninstall": uninstall, "open": open_, "measure": measure, "serve": serve, "find": find_command,
            "add": add, "accept": accept, "drop": drop, "off": lambda path: turn(path, True), "on": lambda path: turn(path, False), "share": share}
    if len(sys.argv) < 2 or sys.argv[1] not in todo:
        sys.exit(__doc__)
    a = argparse.ArgumentParser(prog=f"diskwatch {sys.argv[1]}")
    if sys.argv[1] in ("add", "drop", "off", "on", "share"):
        a.add_argument("path")
    if sys.argv[1] == "add":
        for k in ("--area", "--name", "--description", "--tool", "--if-deleted"):
            a.add_argument(k)
        a.add_argument("--public", action="store_true", help="in the public catalog, not in yours")
    if sys.argv[1] == "find":
        a.add_argument("--least", type=int, default=300, metavar="MB", help="the smallest folder to show (300)")
    given = vars(a.parse_args(sys.argv[2:]))
    try:
        todo[sys.argv[1]](**given)
    except ValueError as e:
        if sys.argv[1] in ("measure", "serve", "install"):
            raise
        sys.exit(f"diskwatch: {e}")


if __name__ == "__main__":
    main()
