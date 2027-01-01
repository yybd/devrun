#!/usr/bin/env python3
"""diskwatch: a small local server that measures, every day, what development
leaves on the disk and may be deleted, and shows on one page what holds the disk and what grew.

  diskwatch install     start it now and at every login (macOS LaunchAgent)
  diskwatch uninstall   stop it and remove the LaunchAgent; the history stays
  diskwatch open        open the page
  diskwatch measure     measure now, without the server
  diskwatch serve       run the server in this terminal

What is measured follows from the instructions: the public ones in instructions/, and yours in
~/.config/devrun/my-instructions.json, which stay on this computer. From them and from the disk diskwatch makes the
catalog, ~/DevRuns/catalog.json: the items that are on this computer. What has no instruction is not in it.

  diskwatch add PATH    add an instruction to yours: --area, --name, --tool, --if-deleted and --why, all needed
  diskwatch drop PATH   take an instruction out of yours
  diskwatch off PATH    leave an item out of the catalog, or a whole area given by its name; on PATH puts it back
  diskwatch accept      check a file of instructions that was edited by hand; until then it is not accepted
  diskwatch areas       the closed list of areas; --add NAME puts one in yours, --drop NAME takes one out
  diskwatch tools       the same, for the tools
  diskwatch translate   what in the Hebrew version does not follow the English, which is the source; translate PATH --name --why
  diskwatch share PATH  print an instruction of yours, for the public ones
  diskwatch projects PARENT
                        look for projects in a folder once, and add to the settings the ones you approve
  diskwatch find        a helper for writing instructions: look once for large folders that have none

Every change to the instructions goes through one function, which checks all the rules (docs/principles.md).

It only measures; it never removes anything from the disk. The page is served to this computer only.
Other settings, all optional: ~/.config/devrun/config.json (see config.example.json).
"""
import argparse, getpass, hashlib, json, os, plistlib, re, subprocess, sys, threading, time, unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from fnmatch import fnmatchcase
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zlib import crc32

import space

HOME = Path(os.environ.get("DEVRUN_HOME") or Path.home())
STORE = HOME / "DevRuns"
HISTORY = STORE / "disk-history.jsonl"
CONFIG = HOME / ".config/devrun/config.json"
LIB = HOME / "Library"
LABEL = "local.diskwatch"
TIMES = (1, 2, 4)  # how many measurements a day can be chosen
SMALL = 10_000_000  # items below this are not stored
WAY = "freed"  # what a size says: what comes back after deleting. Measurements made in another way are not compared with these
HERE = Path(__file__).resolve().parent
LISTS = {"area_names": "0-areas.json", "tool_names": "0-tools.json", "if_deleted": "0-if-deleted.json", "not_measured": "0-not-measured.json",
         "environments": "0-environments.json", "book": "1-instructions.json", "hebrew": "1-instructions.he.json", "devrun": "2-devrun.json", "find": "3-find.json", "disk": "4-disk.json"}
YOURS = {"my_area_names": "my-areas.json", "my_tool_names": "my-tools.json", "mine": "my-instructions.json"}  # of this computer only
NAMED = {"area": "areas", "tool": "tools"}  # the fields whose value is a name from a closed list
BOOKS = ("book", "mine")  # the files that hold instructions: the public one, and the one of this computer
FIELDS = ("path", "area", "name", "tool", "if_deleted", "why")  # of an instruction, in the order they are written
ALL = ("projects", "tools", "system")  # the environments
ON_DISK = ALL[1:]  # the ones with a fixed path on the disk; those of a project are looked for in every project
IN = "{project}/"
BACK = ("rebuilt", "downloaded")  # the values of if_deleted that mean the whole item comes back
UNKNOWN = "unknown"  # the tool of an item, when its path does not tell which one made it
MINE = CONFIG.parent / YOURS["mine"]
CATALOG = STORE / "catalog.json"  # made by make_catalog(), and never written by hand


def full(p):
    if p.startswith("{user_cache}"):  # a folder macOS makes for each user, under a random name
        p = os.path.realpath(os.confstr(65538) or "/var/empty") + p[len("{user_cache}"):]
    return HOME / p[2:] if p.startswith("~/") else Path(p.replace("{uid}", str(os.getuid())))


def list_file(which):
    return CONFIG.parent / YOURS[which] if which in YOURS else HERE / "instructions" / LISTS[which]


def once(pairs):
    out = dict(pairs)
    if len(out) < len(pairs):
        raise ValueError(f"a field is written twice: {[k for k, _ in pairs]}")
    return out


def read_list(which):
    p = list_file(which)
    if which in YOURS and not p.exists():
        return {"instructions": [], "off": []} if which == "mine" else {"values": []}
    try:
        out = json.loads(p.read_text(), object_pairs_hook=once)
        CHECK[which](out)
        return out
    except (KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"{short(p)}: something is missing or misplaced ({e})") from None
    except (ValueError, OSError) as e:
        raise ValueError(f"{short(p)}: {e}") from None


def lists(*, accepting=False, **new):
    """Everything in the files: the public instructions, and the ones of this computer added to them, as "rows". This is
    the only place it is written; the files are read again every time, so an edit needs no restart. All the rules are
    checked here, every time. A file that did not go through save() is refused; new holds files as they are about to be saved."""
    l = {which: new[which] if which in new else read_list(which) for which in (*LISTS, *YOURS)}
    l.update({c: l["environments"][c] for c in ALL})
    mine, names = l["mine"], {k: names_of(l, k) for k in NAMED}
    after = {v["id"] for v in l["if_deleted"]["values"]}
    never = [(x["path"], real(x["path"])) for x in l["book"]["never"]]
    seen = []  # every instruction of both files: a path that has one already is a mistake, wherever it is

    def wrong(x, at, which):
        for k in NAMED:
            if x[k] not in names[k][which].values():
                return f"needs {'an area' if k == 'area' else 'a tool'} from {LISTS[k + '_names']}{'' if which == 'book' else ' or ' + YOURS[f'my_{k}_names']}, not {json.dumps(x[k], ensure_ascii=False)}"
        if x["if_deleted"] not in after:
            return f"needs an if_deleted from {LISTS['if_deleted']}"
        for p, r in never:
            if overlap(at, r):
                return f"never enters: {p} is under never in {LISTS['book']}"
        for w, q, r in seen:
            how = overlap(at, r)
            if how:
                return f"is already declared in {short(list_file(w))}, as {q}" if how == "same" else f"and {q} in {short(list_file(w))}: an item may not be inside another"
    for which, c in (("book", l["book"]), ("mine", mine)):
        for x in c["instructions"]:
            at = real(x["path"])
            bad = wrong(x, at, which)
            if bad:
                raise ValueError(f"{short(list_file(which))}: {x['path']} {bad}" + (f". To take yours out: diskwatch drop \"{x['path']}\"" if which == "mine" else ""))
            seen.append((which, x["path"], at))
    known = {p for _, p, _ in seen}
    for x in l["devrun"]["removable"] + l["devrun"]["shared"]:
        if x["path"] not in known:
            raise ValueError(f"{short(list_file('devrun'))}: {x['path']} has no instruction")
    for which in [] if accepting else [w for w in (*LISTS, *YOURS) if w not in new and list_file(w).exists()]:
        if seal(which).get(list_file(which).name) != digest(l[which]):
            raise ValueError(f"{short(list_file(which))}: changed by hand, and not accepted yet. To check it: diskwatch accept")
    l["rows"] = [{**x, "environment": environment(l, x["path"]), **more} for c, more in ((l["book"], {}), (mine, {"mine": True})) for x in c["instructions"]]
    return {**l, "off": mine["off"]}


def names_of(l, k):
    """The closed list of areas or of tools: {"book": the public names, "mine": the same with yours added}."""
    public, yours = ({v.casefold(): v for v in l[w]["values"]} for w in (f"{k}_names", f"my_{k}_names"))
    for n, v in yours.items():
        if public.get(n, v) != v:
            raise ValueError(f"{short(list_file(f'my_{k}_names'))}: {v} is another way to write {public[n]}, of {LISTS[f'{k}_names']}")
    return {"book": public, "mine": {**yours, **public}}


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
                raise ValueError(f"{short(list_file('mine' if x.get('mine') else 'book'))}: {x['path']} overlaps a projects folder: {short(root)}")


def declared(l):
    """Every instruction for a path outside the projects."""
    return [x for x in l["rows"] if x["environment"] in ON_DISK]


def in_projects(l):
    """The folders looked for inside projects: "folder" is a name, or the end of a path (gen/apple/Externals)."""
    return [{**x, "folder": x["path"][len(IN):]} for x in l["rows"] if x["environment"] == "projects"]


def environment(l, path):
    """Where a path is: in a folder all apps share (the system), or in a folder a tool made for itself."""
    if path.startswith(IN):
        return "projects"
    at = str(full(path)) + "/"
    return "system" if any(at.startswith(f"{full(x['path'])}/") for x in l["system"]["shared_folders"]) else "tools"


def check_text(k, v, source=False):
    """One text. In the public files it is in English, the source that every translation follows; yours are in any language."""
    if not isinstance(v, str) or not v.strip():
        raise ValueError(f"{k} is a text: {v}")
    if source and not in_english(v):
        raise ValueError(f"{k} is written in English here: {v}")


def in_english(v):
    return all(unicodedata.name(c, "").startswith("LATIN") for c in v if c.isalpha())


def check_words(k, v):
    """What the page itself says, in both its languages."""
    if not isinstance(v, dict) or set(v) != {"en", "he"}:
        raise ValueError(f'{k} is {{"en": …, "he": …}}: {v}')
    for t in v.values():
        check_text(k, t)


def check_instructions(rows, source=False):
    """The one format: an instruction is one item, at one exact path, and has all the fields and no other."""
    if not isinstance(rows, list):
        raise ValueError("instructions is a list")
    for x in rows:
        if set(x) != set(FIELDS):
            raise ValueError(f"the fields are {', '.join(FIELDS)}, all of them and no other, not: {', '.join(x)}")
        for k in ("name", "why"):
            check_text(k, x[k], source)
        for k in NAMED:
            if not isinstance(x[k], str) or not x[k].strip():
                raise ValueError(f"{k} is a name from the list of {NAMED[k]}: {x[k]}")
        p = x["path"]
        if not isinstance(p, str) or p != p.rstrip("/"):
            raise ValueError(f"a path is written without / at its end: {p}")
        if not p.startswith("{project}"):
            check_paths([p])
        elif not p.startswith(IN) or "*" in p or not all(p.split("/")) or {".", ".."} & set(p.split("/")):
            raise ValueError(f"a path in a project starts with {IN}, without *: {p}")
        else:
            check_variables(p)


def check_variables(p):
    """An instruction has no conditions, and a path has only three variables: {project} and {user_cache} at its start, and {uid}."""
    if re.search(r"[{}]", re.sub(r"^\{(project|user_cache)\}(?=/)", "", p).replace("{uid}", "")):
        raise ValueError(f"only {{project}}/ or {{user_cache}}/ at the start, and {{uid}}, can be in a path: {p}")


def check_paths(paths):
    if not isinstance(paths, list):
        raise ValueError("a list of paths is needed")
    for p in paths:
        if not isinstance(p, str) or not p.startswith(("~/", "/", "{user_cache}/")) or ".." in p.split("/"):
            raise ValueError(f"a path must start with ~/ or /: {p}")
        if "*" in p or "." in p.split("/"):
            raise ValueError(f"a path is exact, without *: {p}")
        check_variables(p)
        if p.rstrip("/") in ("", "~"):
            raise ValueError(f"too wide: {p}")


def check_names(names):
    if not isinstance(names, list) or not all(isinstance(n, str) and n and "/" not in n for n in names):
        raise ValueError("a folder inside a project is given by its name, without /")


def check_environments(c):
    for e in ALL:
        check_words("name", c[e]["name"])
        check_words("about", c[e]["about"])
    check_paths(c["projects"]["look_in"])
    check_names(c["projects"]["do_not_enter"])
    if not isinstance(c["projects"]["worktrees"], list) or not all(isinstance(x, str) and x.strip("/") for x in c["projects"]["worktrees"]):
        raise ValueError("worktrees must be a list of paths inside a project")
    for x in c["system"]["shared_folders"]:
        check_words("description", x["description"])
        if "*" in x["path"] or not x["path"].startswith(("~/", "/", "{user_cache}")) or not x["path"].strip("~/"):
            raise ValueError(f"shared_folders holds folders, without *: {x['path']}")


def check_book(c):
    """The public instructions, and what never enters: a path, and why."""
    check_instructions(c["instructions"], True)
    check_paths([x["path"] for x in c["never"]])
    for x in c["never"]:
        if set(x) != {"path", "why"}:
            raise ValueError(f"under never the fields are path and why, not: {', '.join(x)}")
        check_text("why", x["why"], True)


def check_devrun(c):
    for k in ("removable", "shared"):  # they point to instructions, and declare nothing
        check_paths([x["path"] for x in c[k]])
        if any(set(x) - ({"path", "keep", "remove_with"} if k == "removable" else {"path"}) for x in c[k]):
            raise ValueError(f"{k} only points to instructions, by their path")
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
    for v in c["values"]:
        check_words("name", v["name"])
        check_words("description", v["description"])
    ids = [v["id"] for v in c["values"]]
    if len(set(ids)) < len(ids):
        raise ValueError("every value needs an id of its own")
    if not {c["default"], *BACK} <= set(ids):
        raise ValueError(f"the values must hold the default, and {' and '.join(BACK)}")


def check_list_of_names(c, source=False):
    """Areas or tools: names, and each is written once."""
    if "values" not in c or set(c) - {"about", "values"} or not isinstance(c["values"], list):
        raise ValueError("a list of names has values, and about")
    seen = set()
    for v in c["values"]:
        check_text("a name", v, source)
        if v.casefold() in seen:
            raise ValueError(f"written twice: {v}")
        seen.add(v.casefold())


def check_tools(c):
    check_list_of_names(c, True)
    if UNKNOWN not in c["values"]:
        raise ValueError(f"{UNKNOWN} must stay in the list")


def check_hebrew(c):
    """The translation holds texts and nothing else, so it cannot disagree with the source on what enters."""
    if set(c) != {"about", "areas", "instructions", "never"}:
        raise ValueError(f"a translation has about, areas, instructions and never, not: {', '.join(c)}")
    for v in c["areas"].values():
        check_text("an area", v)
    for k, fields in (("instructions", {"of", "name", "why"}), ("never", {"of", "why"})):
        for p, x in c[k].items():
            if set(x) != fields:
                raise ValueError(f"the fields are {', '.join(sorted(fields))}: {p}")
            for f in fields:
                check_text(f, x[f])


def check_not_measured(c):
    for x in c["values"]:
        check_words("name", x["name"])
        check_words("description", x["description"])
    check_paths([x["path"] for x in c["values"] if "path" in x])


def check_mine(c):
    """Yours: the same format, and what to leave out of the catalog."""
    if set(c) != {"instructions", "off"}:
        raise ValueError(f"the lists are instructions and off, not: {', '.join(c)}")
    check_instructions(c["instructions"])
    if not isinstance(c["off"], list):
        raise ValueError("off is a list of paths")
    check_paths([p for p in c["off"] if not str(p).startswith(IN)])


def check_find(c):
    for x in c["look_in"] + c["leave_out"]:
        if not x["path"].startswith(("~/", "/", "{user_cache}/")) or "*" in x["path"].rpartition("/")[0]:
            raise ValueError(f"a path must start with ~/ or /, with * only in the last part: {x['path']}")


def check_disk(c):
    check_paths([x["path"] for x in c["do_not_enter"]])


CHECK = {"area_names": partial(check_list_of_names, source=True), "tool_names": check_tools, "my_area_names": check_list_of_names, "hebrew": check_hebrew,
         "my_tool_names": partial(check_list_of_names, source=True), "mine": check_mine, "book": check_book, "find": check_find, "if_deleted": check_values, "not_measured": check_not_measured,
         "environments": check_environments, "devrun": check_devrun, "disk": check_disk}


def build_names(l):
    """The build folders that are measured: all but the ones turned off."""
    return {x["folder"] for x in in_projects(l)} - off_folders(l)


def off_folders(l):
    return {p[len(IN):] for p in l["off"] if p.startswith(IN)}


def build_name(path, names):
    """Which of the build folder names a path has; the longer one, when two fit."""
    return max((n for n in names if f"/{path}".endswith(f"/{n}")), key=len, default=None)


def hours(at, times):
    """The hours of the measurements in a day: the one that was chosen, and the others at equal distances from it."""
    if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", str(at)):
        raise ValueError("the hour must look like 03:30")
    if type(times) is not int or times not in TIMES:
        raise ValueError(f"times, the measurements in a day, can be {', '.join(map(str, TIMES))}")
    return sorted(f"{(int(at[:2]) + i * 24 // times) % 24:02}{at[2:]}" for i in range(times))


def config():
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    at, times = c.get("at", "03:30"), c.get("times", 1)
    return {"projects": [full(p) for p in c.get("projects", [])],  # each is one project; nothing looks for others
            "exclude": {os.path.realpath(full(p)) for p in c.get("exclude", [])}, "at": at, "times": times, "hours": hours(at, times)}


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
    hours(new.get("at"), new.get("times"))
    projects = clean_folders(new["projects"])
    for p in projects:
        if not (p / ".git").exists() and any(q != p for q in scan(p)):
            raise ValueError(f"holds other projects, scan it: {short(p)}")
    exclude = clean_folders(new["exclude"])
    apart({"projects": projects, "exclude": exclude}, lists())
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    c.update(projects=[short(p) for p in projects], exclude=[short(p) for p in exclude], at=new["at"], times=new["times"])
    write(CONFIG, c)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    tmp.chmod(0o644 if HERE in path.parents else 0o600)
    tmp.replace(path)


# ---- the one way into the instructions

def save(which, value):
    """The only function that writes instructions. All the rules are checked with the new content in place, in all the
    files together; only then it is written, in one order, and marked as accepted."""
    CHECK[which](value)
    l = lists(**{which: value})
    apart(config(), l)
    write(list_file(which), layout(in_order(value)))
    accepted([which])
    if which in LISTS:
        write_pages(l)


def write_pages(l):
    for lang, p in BOOK_PAGES.items():
        write(p, book_page(l, lang))


def in_order(c):
    if "values" in c:
        return {**c, "values": sorted(c["values"], key=str.casefold)}
    if "areas" in c:
        return {k: dict(sorted(v.items(), key=lambda q: q[0].casefold())) if isinstance(v, dict) else v for k, v in c.items()}
    return {**c, "instructions": [{k: x[k] for k in FIELDS} for x in sorted(c["instructions"], key=lambda x: x["path"].casefold())]}


def accept():
    """Files that were edited by hand: the same rules, and then the same mark."""
    l = lists(accepting=True)
    apart(config(), l)
    every = [w for w in (*LISTS, *YOURS) if list_file(w).exists()]
    new = [w for w in every if seal(w).get(list_file(w).name) != digest(read_list(w))]
    accepted([w for w in new if w not in BOOKS])
    for w in [w for w in BOOKS if w in new]:
        accepted([w])  # the other files are checked while this one is saved
    for w in [w for w in BOOKS if w in new]:
        save(w, read_list(w))
    if {"environments", "if_deleted", "hebrew"} & set(new):  # their words are in the rulebook too
        write_pages(lists())
    print("\n".join(f"Accepted: {short(list_file(w))}" for w in new) or "Every file is accepted already.")
    make_catalog(config(), lists())


def seal_file(which):
    return list_file(which).parent / ("my-instructions.accepted.json" if which in YOURS else "0-accepted.json")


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
    """The text of a file, always laid out the same way: an instruction has a line for each field."""
    j = lambda v: json.dumps(v, ensure_ascii=False)

    def row(x):
        return "    {\n" + ",\n".join(f"      {j(k)}: {j(v)}" for k, v in x.items()) + "\n    }" if isinstance(x, dict) and "area" in x else "    " + j(x)

    def part(k, v):
        if "areas" in c and isinstance(v, dict):  # a translation: a line for each text
            return "{\n" + ",\n".join(f"    {j(p)}: {j(x)}" for p, x in v.items()) + "\n  }"
        return "[\n" + ",\n".join(map(row, v)) + "\n  ]" if isinstance(v, list) and v and (k == "values" or isinstance(v[0], dict)) else j(v)
    return "{\n" + ",\n\n".join(f"  {j(k)}: {part(k, v)}" for k, v in c.items()) + "\n}\n"


BOOK_PAGES = {"en": HERE / "docs/rulebook.md", "he": HERE / "docs/rulebook.he.md"}
BOOK_WORDS = {
    "en": {"title": "The rulebook", "other": "*English · [עברית](rulebook.he.md)*",
           "about": "What the script puts in the catalog. What an item is, and what may enter at all, is in [the principles](principles.md).",
           "made": "diskwatch writes this page from `instructions/1-instructions.json`. To change it: `diskwatch add` or `diskwatch drop`, with `--public`.",
           "how": "How the script works", "steps": ["It goes over the instructions, the public ones and yours.", "It checks whether the path is on this computer. If not, it goes on to the next one.",
                                                     "If it is, the item enters the catalog with the fields written here, as they are.", "What has no instruction does not enter, and is not shown."],
           "heads": ("If this exists", "Name", "Tool", "If deleted", "Why it enters"), "never": "What never enters", "why": "Why", "path": "Path", "unknown": "Not known"},
    "he": {"title": "ספר ההוראות", "other": "*[English](rulebook.md) · עברית*",
           "about": "מה הסקריפט מכניס לקטלוג. מהו פריט, ומה בכלל מותר להכניס, כתוב ב[עקרונות](principles.he.md).",
           "made": "diskwatch כותב את הדף הזה מתוך הקובץ <span dir=\"ltr\">`instructions/1-instructions.json`</span>. כדי לשנות אותו: <span dir=\"ltr\">`diskwatch add`</span> או <span dir=\"ltr\">`diskwatch drop`</span>, עם <span dir=\"ltr\">`--public`</span>.",
           "how": "איך הסקריפט פועל", "steps": ["הוא עובר על ההוראות, הציבוריות ושלך.", "הוא בודק אם הנתיב קיים במחשב הזה. אם לא, הוא ממשיך להוראה הבאה.",
                                                "אם כן, הפריט נכנס לקטלוג עם השדות שכתובים כאן, כמו שהם.", "מה שאין לו הוראה לא נכנס, ולא מוצג."],
           "heads": ("אם קיים", "שם", "כלי", "אם מוחקים", "למה נכנס"), "never": "מה לעולם לא נכנס", "why": "למה", "path": "נתיב", "unknown": "לא ידוע"}}


def of(x):
    """The mark of an English text, kept with its translation."""
    return f"{crc32(json.dumps([x[k] for k in ('name', 'why') if k in x], ensure_ascii=False).encode()):08x}"


def text(l, k, key, x):
    """The Hebrew of a public text, or the English when there is none, or when the English changed after it was translated."""
    t = l["hebrew"][k].get(key)
    return (t or x) if k == "areas" else {**x, **{f: t[f] for f in t if f != "of"}} if t and t["of"] == of(x) else x


def untranslated(l):
    """[(what, why)]: where the translation does not follow the source."""
    source = {"areas": dict.fromkeys(l["area_names"]["values"]), "instructions": {x["path"]: x for x in l["book"]["instructions"]},
              "never": {x["path"]: {"why": x["why"]} for x in l["book"]["never"]}}
    out = [(p, "not in the source any more") for k in source for p in l["hebrew"][k] if p not in source[k]]
    for k in ("instructions", "never"):
        out += [(p, "not translated" if p not in l["hebrew"][k] else "the English changed") for p, x in source[k].items() if l["hebrew"][k].get(p, {}).get("of") != of(x)]
    return out


def translate(what=None, name=None, why=None):
    """The Hebrew of a public area or instruction. English is the source: nothing can be added here that is not in it."""
    l = lists()
    if not what:
        return print("\n".join(f"{p}: {why}" for p, why in untranslated(l)) or "The Hebrew follows the English everywhere.")
    k, x = next(((k, x) for k in ("instructions", "never") for x in l["book"][k] if x["path"] == what.rstrip("/")), ("areas", None))
    if k == "areas" and what not in l["area_names"]["values"]:
        raise ValueError(f"not in the public files: {what}")
    need = {"areas": {"name": name}, "instructions": {"name": name, "why": why}, "never": {"why": why}}[k]
    if not all(need.values()) or k == "areas" and why or k == "never" and name:
        raise ValueError(f"needed: {' and '.join(f'--{f}' for f in need)}")
    c = read_list("hebrew")
    c[k][x["path"] if x else what] = {"of": of({"why": x["why"]} if k == "never" else x), **need} if x else name
    save("hebrew", c)
    print(f"Written in {short(list_file('hebrew'))}: {what}")


def forget(k, key):
    """What left the source leaves its translation too."""
    c = read_list("hebrew")
    if c[k].pop(key, None):
        save("hebrew", c)


def book_page(l, lang):
    """The public instructions as a page to read."""
    w, say, tr = BOOK_WORDS[lang], lambda v: v[lang], lambda k, key, x: text(l, k, key, x) if lang == "he" else x
    after = {v["id"]: say(v["name"]) for v in l["if_deleted"]["values"]}
    code = lambda p: f'<span dir="ltr">`{p}`</span>' if lang == "he" else f"`{p}`"
    table = lambda heads, rows: ["| " + " | ".join(r) + " |" for r in (heads, ["---"] * len(heads), *rows)]
    out = [w["other"], "", f"# {w['title']}", "", w["about"], "", w["made"], "", f"## {w['how']}", "", *(f"{i}. {x}" for i, x in enumerate(w["steps"], 1))]
    rows = [x for x in l["rows"] if "mine" not in x]
    for i, e in enumerate(ALL, 1):
        out += ["", f"## {i}. {say(l[e]['name'])}", "", say(l[e]["about"])]
        for name, its in by_area(x for x in rows if x["environment"] == e):
            out += ["", f"### {tr('areas', name, name)}", "", *table(w["heads"], [(code(x["path"]), y["name"], w["unknown"] if x["tool"] == UNKNOWN else x["tool"], after[x["if_deleted"]], y["why"]) for x in its for y in [tr("instructions", x["path"], x)]])]
    out += ["", f"## {w['never']}", "", *table((w["path"], w["why"]), [(code(x["path"]), tr("never", x["path"], x)["why"]) for x in l["book"]["never"]])]
    return "\n".join(['<div dir="rtl">', "", *out, "", "</div>"] if lang == "he" else out) + "\n"


def by_area(rows):
    """[(area, its instructions)], the areas by name."""
    out = {}
    for x in rows:
        out.setdefault(x["area"].casefold(), (x["area"], []))[1].append(x)
    return [out[k] for k in sorted(out)]


# ---- the catalog, made from the instructions and the disk

def make_catalog(conf, l, builds=None):
    """The items that have an instruction, are on this computer, and are not turned off. An instruction whose path is not
    here is passed over, so what was deleted from the disk leaves the catalog the next time it is made."""
    names, found = build_names(l), find(l)
    builds = build_dirs(conf) if builds is None else builds
    here = {IN + build_name(p, names) for _, p in builds} | {found[p]["path"] for p in measured(l, found)}
    out = {"about": "Made by diskwatch from the instructions and the disk. Nobody writes it: it is made again with every measurement and every change.",
           "made": time.strftime("%Y-%m-%d %H:%M")}
    for e in ALL:
        out[e] = [{"name": name, "path": above([x["path"] for x in its]), "items": [{k: v for k, v in x.items() if k not in ("area", "environment")} for x in its]}
                  for name, its in by_area(x for x in l["rows"] if x["environment"] == e and x["path"] in here)]
    write(CATALOG, out)
    return out


def above(paths):
    """The folder that holds all the items of an area; "" when they share none."""
    try:
        return os.path.commonpath([p.rpartition("/")[0] or "/" for p in paths])
    except ValueError:
        return ""


def read_catalog(conf, l):
    try:
        return json.loads(CATALOG.read_text())
    except (OSError, ValueError):
        return make_catalog(conf, l)


# ---- changing the instructions

def change_mine(new):
    """One change to your instructions, from the page: {"add": an instruction}, with "instead" of a path when it is an edit,
    or {"drop": path}, {"off": path}, {"on": path}. The same rules, and the same way in, as the commands."""
    if not isinstance(new, dict) or len(set(new) & {"add", "drop", "off", "on"}) != 1 or not set(new) <= {"add", "instead", "drop", "off", "on"}:
        raise ValueError("bad request")
    mine, old = read_list("mine"), new.get("instead", new.get("drop"))
    if "add" in new and not isinstance(new["add"], dict) or "add" not in new and not isinstance(next(iter(new.values())), str):
        raise ValueError("bad request")
    if old is not None:
        left = [x for x in mine["instructions"] if x["path"] != old]
        if len(left) == len(mine["instructions"]):
            raise ValueError(f"not in {short(MINE)}: {old}")
        mine = {**mine, "instructions": left}
    if "add" in new:
        mine = with_instruction("mine", mine, config()["projects"], **{k: new["add"].get(k) for k in FIELDS})
    if "off" in new or "on" in new:
        return turn(new.get("off", new.get("on")), "off" in new)
    save("mine", mine)
    make_catalog(config(), lists())


def with_instruction(which, c, projects, **x):
    """A file with one more instruction. Every field is needed, and nothing is filled in for the one who writes it."""
    x = {k: x[k].strip() if isinstance(x.get(k), str) else x.get(k) for k in FIELDS}
    empty = [k for k in FIELDS if not x[k]]
    if empty:
        raise ValueError(f"missing: {', '.join(empty)}")
    l, path = lists(**{which: c}), str(x["path"]).rstrip("/")
    if not path.startswith("{") and (which == "mine" or full(path).is_dir()):  # yours hold what is on this computer
        p = next(iter(clean_folders([path])))
        path = short(p)
        if any(p == q or q in p.parents or p in q.parents for q in projects):
            raise ValueError(f"overlaps a projects folder: {path}")
    for q in l["rows"]:
        how = overlap(real(path), real(q["path"]))
        if how:
            raise ValueError(f"already measured: {path}" if how == "same" or len(path) > len(q["path"]) else f"too wide, choose a folder inside it: {path}")
    for q in l["book"]["never"]:
        if overlap(real(path), real(q["path"])):
            raise ValueError(f"never enters: {path}")
    for k in NAMED:  # in any case, and it is written as it is in the list
        said = names_of(l, k)[which].get(str(x[k]).casefold())
        if not said:
            raise ValueError(f"not in the list of {NAMED[k]}: {x[k]} (to add it: diskwatch {NAMED[k]} --add \"{x[k]}\"{' --public' if which == 'book' else ''})")
        x[k] = said
    out = {**c, "instructions": [*c["instructions"], {**x, "path": path}]}
    CHECK[which](out)
    lists(**{which: out})
    return out


def names_command(k, add=None, drop=None, public=False):
    """diskwatch areas, diskwatch tools: show the closed list, or put a name in it or take one out."""
    which = f"{k}_names" if public else f"my_{k}_names"
    if add or drop:
        change_names(k, add, drop, public)
        return print(f"{'Added to' if add else 'Taken out of'} {short(list_file(which))}: {add or drop}")
    l = lists()
    rows, names = Counter(x[k] for x in l["rows"]), names_of(l, k)
    for n, v in sorted(names["mine"].items()):
        print(f"{rows[v]:4}  {v}{'' if n in names['book'] else '  (yours)'}")


def change_names(k, add=None, drop=None, public=False):
    """One change to the list of areas or of tools. A name in use cannot be taken out."""
    if not isinstance(add or drop, str) or add and drop:
        raise ValueError("bad request")
    which, said = f"{k}_names" if public else f"my_{k}_names", (add or drop).strip()
    c = read_list(which)
    if add:
        if any(said.casefold() == v.casefold() for w in (which, f"{k}_names") for v in read_list(w)["values"]):
            raise ValueError(f"already in the list of {NAMED[k]}: {said}")
        return save(which, {**c, "values": [*c["values"], said]})
    old = next((v for v in c["values"] if said.casefold() == v.casefold()), None)
    if old is None:
        raise ValueError(f"not in {short(list_file(which))}: {said}")
    other = read_list(f"my_{k}_names" if public else f"{k}_names")["values"]
    used = [x["path"] for w in (BOOKS if public else ("mine",)) for x in read_list(w)["instructions"] if x[k] == old and (w == "book" or old not in other)]
    if used:
        raise ValueError(f"in use: {old} ({', '.join(used)})")
    save(which, {**c, "values": [v for v in c["values"] if v != old]})
    if public and k == "area":
        forget("areas", old)


def off_paths(l, what):
    """The paths meant: of all the items of an area given by its name, or one path."""
    named = [x["path"] for x in l["rows"] if what == x["area"]]
    return named or [what.rstrip("/") if what.startswith(("{", "~")) else short(Path(what).absolute())]


def missing(least):
    """Large folders that development may have left and no instruction names: [(bytes, path, seen in, is it only yours, holds a repo)].
    It looks once, when asked, where 3-find.json says; nothing it finds is measured until it has an instruction."""
    conf, l, f = config(), lists(), read_list("find")
    here = lambda p: "DEVRUN_HOME" not in os.environ or p.startswith("~/")
    spread = lambda rows: {p for x in rows if here(x["path"]) for p in expand(x["path"])}
    known = set(find(l)) | spread(f["leave_out"]) | {full(x["path"]) for x in l["book"]["never"] if here(x["path"])} | {STORE, *conf["projects"]}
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
    names = {p.name.lower() for p in [*repos, *conf["projects"]]} | {getpass.getuser().lower()}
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
    print("Looking for large folders that have no instruction. This takes a minute or two.\n", flush=True)
    rows = missing(least * 10 ** 6)
    for i, (n, p, at, own, git) in enumerate(rows, 1):
        print(f"{i:3}  {n / 1e9:6.1f} GB  {'yours' if own else 'check'}  {p}{f'  (in {at} projects)' if at > 1 else ''}{'  (holds a git repo)' if git else ''}")
    if not rows:
        return print("Nothing above that size.")
    print("\nNothing was added. Look inside a folder before you add it: it may hold work, settings or sign-ins."
          "\n\"yours\" carries a name of yours or is in one project only. \"check\": you decide. Both go to your instructions;"
          "\nif it is a tool others have too, `diskwatch share` prints it for the public ones.")
    if not sys.stdin.isatty():
        return print("\nTo add one: diskwatch add PATH --area AREA --name NAME --tool TOOL --if-deleted VALUE --why WHY")
    l = lists()
    after = [v["id"] for v in l["if_deleted"]["values"]]

    def named(k, what, usual=""):
        while True:
            a = ask(f"{what}; diskwatch {NAMED[k]} shows the list", usual=usual)
            if a.casefold() in names_of(lists(), k)["mine"]:
                return a
            if input(f"  {a} is not in the list of {NAMED[k]}. Add it to yours? [n]: ").strip().lower() in ("y", "yes"):
                change_names(k, a)
                return a

    def ask(what, allowed=None, usual=""):
        while True:
            a = input(f"  {what}{' (' + ', '.join(allowed) + ')' if allowed else ''} [{usual}]: ").strip() or usual
            if a and (not allowed or a in allowed):
                return a
    for i in re.findall(r"\d+", input("\nNumbers to add to your instructions, or Enter for none: ")):
        if 0 < int(i) <= len(rows):
            p = rows[int(i) - 1][1]
            print(p)
            try:
                add(p, named("area", "the tool or subject it belongs to"), ask("name", usual=p.rpartition("/")[2]), named("tool", "the tool that makes it", UNKNOWN),
                    ask("if deleted", after, l["if_deleted"]["default"]), ask("why it may be deleted"))
            except ValueError as e:
                print(f"  not added: {e}")


def add(path, area=None, name=None, tool=None, if_deleted=None, why=None, public=False):
    if not path.startswith(("{", "~")):
        path = str(Path(path).absolute())
    which = "book" if public else "mine"
    c = with_instruction(which, read_list("book") if public else read_list("mine"), config()["projects"], path=path, area=area, name=name, tool=tool, if_deleted=if_deleted, why=why)
    save(which, c)
    cat, x = make_catalog(config(), lists()), c["instructions"][-1]["path"]
    print(f"Added to {short(list_file(which))}. " + ("It is in the catalog, and is counted from the next measurement." if any(x == y["path"] for e in ALL for a in cat[e] for y in a["items"])
                                                       else "It is not on this computer now, and enters the catalog when it is."))


def drop(path, public=False):
    which = "book" if public else "mine"
    c, path = read_list("book") if public else read_list("mine"), path.rstrip("/")
    left = {**c, "instructions": [x for x in c["instructions"] if x["path"] != path]}
    if left == c:
        raise ValueError(f"not in {short(list_file(which))}: {path}")
    save(which, left)
    if public:
        forget("instructions", path)
    make_catalog(config(), lists())
    print(f"Taken out of {short(list_file(which))}, and of the catalog. Nothing was deleted from the disk.")


def turn(what, off):
    mine, l = read_list("mine"), lists()
    paths = off_paths(l, what)
    if not (set(paths) <= {x["path"] for x in l["rows"]} if off else set(paths) & set(mine["off"])):
        raise ValueError(f"no instruction for: {what}" if off else f"it is not turned off: {what}")
    mine["off"] = list(dict.fromkeys(mine["off"] + paths)) if off else [p for p in mine["off"] if p not in paths]
    save("mine", mine)
    make_catalog(config(), lists())
    print("\n".join(paths) + ("\nOut of the catalog, and not measured any more." if off else "\nBack in the catalog, and measured from the next measurement."))


def share(path):
    path = path.rstrip("/")
    x = next((x for x in read_list("mine")["instructions"] if x["path"] == path), None)
    if not x:
        raise ValueError(f"not in {short(MINE)}: {path}")
    own = [f"{x[k]} is in your list of {NAMED[k]} only: it goes into {LISTS[f'{k}_names']} too.\n" for k in NAMED if x[k].casefold() not in names_of(lists(), k)["book"]]
    own += ["The public ones are in English: translate name and why.\n"] if not in_english(x["name"] + x["why"]) else []
    print(f"For instructions/{LISTS['book']}, in a pull request:\n\n{json.dumps(x, ensure_ascii=False, indent=2)}\n\n{''.join(own)}"
          "Share it only if others have this tool, and it writes to the same path on every Mac.\nCheck that no name in it is yours: a project, an app, a person.")


def choose_folder():
    """The system's own folder dialog; "" when it was cancelled."""
    r = subprocess.run(["osascript", "-e", "tell me to activate", "-e", "POSIX path of (choose folder)"],
                       capture_output=True, text=True, timeout=600)
    p = r.stdout.strip()
    return short(p.rstrip("/")) if p else ""


def scan(parent):
    """The project folders inside one folder, as an offer: nothing is saved here. A project is the outermost folder that has .git;
    or, without git, the outermost one with a build folder right in it, when no other project is inside it."""
    l, left = lists(), config()["exclude"]
    names, closed = {x["folder"] for x in in_projects(l)}, set(l["projects"]["do_not_enter"])

    def look(d):
        if os.path.realpath(d) in left:
            return []
        try:
            inside = [e for e in os.scandir(d) if e.name == ".git" or e.is_dir(follow_symlinks=False)]
        except OSError:
            return []
        if any(e.name == ".git" for e in inside):
            return [Path(d)]
        builds = {e.name for e in inside if build_name(e.path, names)}
        out = [p for e in sorted(inside, key=lambda e: e.name.casefold()) if e.name not in closed and e.name not in builds for p in look(e.path)]
        return [Path(d)] if builds and not any((p / ".git").exists() for p in out) else out
    return look(str(parent))


def projects_command(parents):
    """Look for projects once, show them, and save only what the user approves."""
    conf = config()
    parents = clean_folders(parents) if parents else clean_folders(x for x in lists()["projects"]["look_in"] if full(x).is_dir())
    rows = [p for q in parents for p in scan(q) if p not in conf["projects"]]
    print(f"In the list now: {len(conf['projects'])}. Found and not in it: {len(rows)}.\n")
    for i, p in enumerate(rows, 1):
        print(f"{i:3}  {short(p)}{'' if (p / '.git').exists() else '  (no git)'}")
    if not rows or not sys.stdin.isatty():
        return print("\nNothing was saved. Run it in Terminal to approve the list, or use Settings on the page." if rows else "")
    a = input("\nEnter to add them all, numbers to leave some out, or n to add none: ").strip()
    if a.lower().startswith("n"):
        return print("Nothing was saved.")
    out = {int(n) for n in re.findall(r"\d+", a)}
    add = [p for i, p in enumerate(rows, 1) if i not in out]
    save_config({"projects": [short(p) for p in conf["projects"] + add], "exclude": [short(p) for p in conf["exclude"]], "at": conf["at"], "times": conf["times"]})
    make_catalog(config(), lists())
    print(f"Added {len(add)}. To change the list: Settings on the page, or {short(CONFIG)}")


# ---- measuring

def expand(pattern):
    """The folders one line of 3-find.json stands for: the path, or what matches its last part."""
    p = full(pattern.rstrip("/"))
    if "*" not in p.name:
        return [p]
    try:
        return [Path(e.path) for e in os.scandir(p.parent) if fnmatchcase(e.name, p.name)
                and not e.is_symlink() and (e.is_dir() or not pattern.endswith("/"))]
    except OSError:
        return []


def find(l):
    """{path: its instruction}, for every declared path that is on the disk now, also if turned off."""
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


def in_worktree(root, p, worktrees):
    parts = p.relative_to(root).parts
    return any(parts[i:i + len(w)] == w for w in worktrees for i in range(len(parts)))


def short(p):
    return "~" + str(p)[len(str(HOME)):] if str(p).startswith(f"{HOME}/") else str(p)


def lookup(rows):
    """A function from a path to the declaration that holds it, the nearest one; None when nothing does.
    By name only, so it also works for a path in an old measurement that is gone from the disk."""
    at = {short(full(x["path"])): x for x in rows}
    return lambda path: next((at[p] for p in [path, *map(str, Path(path).parents)] if p in at), None)


def du(p):
    """What find shows: the bytes of a folder, or None when they are not known. A place that files share is counted for each."""
    try:
        r = subprocess.run(["du", "-skx", str(p)], capture_output=True, text=True, errors="replace", timeout=1800)
        return int(r.stdout.split("\t", 1)[0]) * 1024
    except (subprocess.TimeoutExpired, OSError, ValueError):
        return None


def on_disk(p):
    """(the top of the volume a path is on, the path from there). In the tests, the home they made."""
    p = os.path.realpath(p)
    if "DEVRUN_HOME" in os.environ:
        return os.path.realpath(HOME), p
    if os.stat(p).st_dev == os.stat(space.DATA).st_dev:
        return space.DATA, space.DATA + p
    top = p
    while not os.path.ismount(top):
        top = os.path.dirname(top)
    return top, p


def freed(paths, closed):
    """space.freed(), for paths on any volume. Files on two volumes never share."""
    own, together, tops = [None] * len(paths), {}, {}
    for i, p in enumerate(paths):
        try:
            top, at = on_disk(p)
            tops.setdefault(top, []).append((i, at))
        except OSError:  # gone since it was found
            continue
    for top, its in tops.items():
        out = [space.DATA * (top == space.DATA) + os.path.realpath(c) for c in closed]
        sizes, shared = space.freed(top, [at for _, at in its], out)
        for (i, _), n in zip(its, sizes):
            own[i] = n
        together.update({tuple(its[k][0] for k in ks): n for ks, n in shared.items()})
    return own, together


def add_up(own, together, group):
    """{group: what deleting all that is in it frees}: what is its own, and what only its members share. None is in no group."""
    out = {}
    for who, n in [*(((k,), n) for k, n in own), *together]:
        at = {group(k) for k in who}
        if len(at) == 1 and n and None not in at:
            g = at.pop()
            out[g] = out.get(g, 0) + n
    return out


def sample():
    conf, l = config(), lists()
    apart(conf, l)
    bs = list(build_dirs(conf))
    cat = make_catalog(conf, l, bs)
    ps = sorted(full(x["path"]) for e in ON_DISK for a in cat[e] for x in a["items"])
    every = ps + [b for _, b in bs]
    sizes, together = freed(every, [*(full(x["path"]) for x in l["disk"]["do_not_enter"]), *conf["exclude"]])
    worktrees, names = [Path(w).parts for w in l["projects"]["worktrees"]], build_names(l)
    roots = [None] * len(ps) + [short(root) for root, _ in bs]
    units = [short(p) for p in ps] + [IN + build_name(p, names) for _, p in bs]  # the instruction of each
    extra = [None] * len(ps) + [short(root) if in_worktree(root, p, worktrees) else None for root, p in bs]
    sums = lambda of: add_up(list(enumerate(sizes)), list(together.items()), of.__getitem__)
    whole, in_trees, by_unit, count = sums(roots), sums(extra), sums(units), Counter(roots)
    projects = {r: {"bytes": whole.get(r, 0), "worktrees": in_trees.get(r, 0), "count": count[r], "items": {}} for r in dict.fromkeys(roots) if r}
    for (root, p), n in zip(bs, sizes[len(ps):]):
        if n and n >= SMALL:
            projects[short(root)]["items"][str(p.relative_to(root))] = n
    shared = {}  # what items of more than one instruction share
    for who, n in together.items():
        at = tuple(sorted({units[i] for i in who}))
        if len(at) > 1:
            shared[at] = shared.get(at, 0) + n
    st = os.statvfs(HOME)
    return {"date": date.today().isoformat(), "time": time.strftime("%H:%M"),
            "free": st.f_bavail * st.f_frsize, "disk": st.f_blocks * st.f_frsize,
            "way": WAY, "items": {short(p): n for p, n in zip(ps, sizes) if n and n >= SMALL},
            "projects": {k: v for k, v in projects.items() if v["bytes"] >= SMALL}, "build": {u[len(IN):]: n for u, n in by_unit.items() if u.startswith(IN)},
            "shared": [[n, *at] for at, n in shared.items()], "unmeasured": [short(p) for p, n in zip(every, sizes) if n is None],
            "roots": sorted(short(p) for p in conf["projects"]), "left_out": sorted(short(p) for p in conf["exclude"]),
            "lists": marks(l)}


def marks(l):
    """A mark for each list, so the page knows when two measurements did not look for the same things."""
    mark = lambda x: crc32(json.dumps(x).encode())
    return {"projects": mark([sorted(build_names(l)), l["projects"]["do_not_enter"]]),
            "items": mark([sorted(x["path"] for x in declared(l)), sorted(p for p in l["off"] if not p.startswith(IN))])}


def history():
    try:
        return [json.loads(x) for x in HISTORY.read_text().splitlines() if x.strip()]
    except FileNotFoundError:
        return []


def measure():
    STORE.mkdir(mode=0o700, parents=True, exist_ok=True)
    now = sample()
    hist = [h for h in history() if h["date"] != now["date"]] + [now]  # the last one of each day is kept
    tmp = HISTORY.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text("".join(json.dumps(h, ensure_ascii=False) + "\n" for h in hist))
    tmp.replace(HISTORY)
    print(f"{now['date']} {now['time']} items {len(now['items'])} projects {len(now['projects'])} "
          f"free {now['free'] / 1e9:.1f} GB unmeasured {len(now['unmeasured'])}", flush=True)


# ---- the page's data

def totals(s, l, where):
    """What is freed together by all the items of: an environment, an area, a tool, a kind of if_deleted, the kinds that come back, and
    everything. What has no instruction any more is in none."""
    made = {x["path"]: ("projects", x) for x in in_projects(l)}
    of = lambda p: made.get(p) or next(((x["environment"], x) for x in [where(p)] if x), None)
    own = [(IN + k, n) for k, n in s["build"].items()] + list(s["items"].items())
    together = [(at, n) for n, *at in s["shared"]]
    known = {p: of(p) for at in ([p for p, _ in own], *(at for at, _ in together)) for p in at}

    def by(kind):
        return add_up(own, together, lambda p: known[p] and kind(*known[p]))

    def divided(k):
        """{value of the field k: {"all": bytes, environment: bytes}}"""
        out = {v: {"all": n} for v, n in by(lambda e, x: x[k]).items()}
        for (v, e), n in by(lambda e, x: (x[k], e)).items():
            out[v][e] = n
        return out
    envs = by(lambda e, x: e)
    return {"totals": {e: envs.get(e, 0) for e in ALL}, "all": by(lambda e, x: True).get(True, 0), "back": by(lambda e, x: x["if_deleted"] in BACK or None).get(True, 0),
            "by_tool": divided("tool"), "by_deleted": divided("if_deleted"), "by_area": divided("area")}


def left(run):
    """Bytes a run left that are still on the disk: what something else removed since is not counted."""
    return sum(x["bytes"] for x in run["items"] if not x.get("removed") and os.path.lexists(x["path"]))


def runs(limit=30):
    out = []
    for p in sorted((STORE / "runs").glob("*.json"), reverse=True)[:limit]:
        try:
            r = json.loads(p.read_text())
            out.append({"id": r["id"], "project": Path(r["cwd"]).name, "command": " ".join(r["command"])[:120],
                        "exit": r["exit"], "left": left(r),
                        "removed": sum(x["bytes"] for x in r["items"] if x.get("removed"))})
        except (OSError, ValueError, KeyError):
            continue
    return out


def covers(conf, l, cat):
    """What is looked at, for the page: the catalog, and the settings."""
    def both(x):  # the public texts in the two languages of the page; yours as you wrote them
        t = x if x.get("mine") else text(l, "instructions", x["path"], x)
        return {**x, **{k: {"en": x[k], "he": t[k]} for k in ("name", "why") if t[k] != x[k]}}
    names = {k: names_of(l, k) for k in NAMED}
    area = lambda n: {"en": n, "he": text(l, "areas", n, n)} if n in l["hebrew"]["areas"] else n
    cat = {e: [{**a, "name": area(a["name"]), "items": [both(x) for x in a["items"]]} for a in cat[e]] for e in ALL}
    return {"projects": [short(p) for p in conf["projects"]], "exclude": [short(p) for p in sorted(conf["exclude"])],
            "gone": [short(p) for p in conf["projects"] if not p.is_dir()],
            "mine": l["mine"]["instructions"], "public": len(l["book"]["instructions"]), "off": l["off"], "areas": cat,
            "names": {k: [{"name": area(v) if k == "area" else v, "mine": n not in names[k]["book"]} for n, v in names[k]["mine"].items()] for k in NAMED},
            "shared": l["system"]["shared_folders"],
            "environment": {e: {k: l[e][k] for k in ("name", "about")} for e in ALL}, "default": l["if_deleted"]["default"],
            "build": [{**x, "folder": x["path"][len(IN):]} for a in cat["projects"] for x in a["items"]],
            "found": [{**x, "path": short(full(x["path"])), "environment": e, "area": i} for e in ON_DISK for i, a in enumerate(cat[e]) for x in a["items"]],
            **{k: l[k]["values"] for k in ("if_deleted", "not_measured")}, "files": {k: short(list_file(k)) for k in [*LISTS, *YOURS]}}


def data(state):
    hist, conf, l = history(), config(), lists()
    apart(conf, l)
    out = {"measuring": state["measuring"], "error": state["error"], "at": conf["at"], "times": conf["times"], "hours": conf["hours"], "runs": runs(),
           "series": [{"date": h["date"], "free": h["free"]} for h in hist], "now": None, "past": {},
           "about": {"url": f"http://127.0.0.1:{port()}/", "folder": short(HERE),
                     "book": short(list_file("book")), "mine": short(MINE), "catalog": short(CATALOG), "data": short(STORE), "config": short(CONFIG)}}
    cat = read_catalog(conf, l)
    hist = [h for h in hist if h.get("way") == WAY]
    if hist:
        off = lookup([{"path": p} for p in l["off"] if not p.startswith(IN)])
        near = lookup(declared(l))
        where = lambda p: None if off(p) else near(p)
        whole = lambda s: dict(s, **totals(s, l, where))
        here, today = {short(full(x["path"])) for e in ON_DISK for a in cat[e] for x in a["items"]}, date.fromisoformat(hist[-1]["date"])
        out["now"] = whole(dict(hist[-1], items={p: n for p, n in hist[-1]["items"].items() if p in here},
                                shared=[x for x in hist[-1]["shared"] if all(p in here or p.startswith(IN) for p in x[1:])]))  # only what is in the catalog
        for days in (1, 7, 30):  # the newest sample that is at least that old
            limit = (today - timedelta(days=days)).isoformat()
            old = next((h for h in reversed(hist) if h["date"] <= limit), None)
            out["past"][str(days)] = whole(old) if old else None
    out["covers"] = covers(conf, l, cat)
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
        """Whether one of the hours passed since the last measurement."""
        hist, today = history(), now.date()
        past = [f"{d} {h}" for d in (today - timedelta(days=1), today) for h in config()["hours"] if f"{d} {h}" <= f"{now:%Y-%m-%d %H:%M}"]
        return (not hist or f"{hist[-1]['date']} {hist[-1]['time']}" < past[-1]) and time.time() > self.retry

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

        def body(self):
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size < 100_000:
                raise ValueError("bad request")
            return json.loads(self.rfile.read(size))

        def do_GET(self):
            if not self.ok_host():
                return
            if self.path in FILES:
                name, kind = FILES[self.path]
                self.reply(200, (HERE / name).read_bytes(), kind)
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
            elif self.path == "/scan":  # an offer for the settings form; only /config saves
                try:
                    parent, = clean_folders([self.body()["path"]])
                    self.reply(200, json.dumps({"projects": [short(p) for p in scan(parent)]}, ensure_ascii=False).encode())
                except (OSError, ValueError, KeyError, TypeError) as e:
                    self.reply(400, json.dumps({"error": str(e)}, ensure_ascii=False).encode())
            elif self.path == "/instructions":
                try:
                    new = self.body()
                    k = next((k for k in NAMED if isinstance(new, dict) and set(new) == {k}), None)
                    if k:  # a name in a list changes no size
                        if not isinstance(new[k], dict) or set(new[k]) - {"add", "drop"}:
                            raise ValueError("bad request")
                        change_names(k, **new[k])
                    else:
                        change_mine(new)
                        watch.start(again=True)
                    self.reply(200, b"{}")
                except (OSError, ValueError, TypeError, AttributeError) as e:
                    self.reply(400, json.dumps({"error": str(e)}, ensure_ascii=False).encode())
            elif self.path == "/config":
                try:
                    before = config()
                    save_config(self.body())
                    after = config()
                    if any(before[k] != after[k] for k in ("projects", "exclude")):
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
    todo = {"install": install, "uninstall": uninstall, "open": open_, "measure": measure, "serve": serve, "projects": projects_command, "find": find_command,
            "add": add, "accept": accept, "drop": drop, "off": lambda path: turn(path, True), "on": lambda path: turn(path, False), "share": share, "translate": translate,
            **{name: partial(names_command, k) for k, name in NAMED.items()}}
    if len(sys.argv) < 2 or sys.argv[1] not in todo:
        sys.exit(__doc__)
    a = argparse.ArgumentParser(prog=f"diskwatch {sys.argv[1]}")
    if sys.argv[1] in ("add", "drop", "off", "on", "share"):
        a.add_argument("path")
    if sys.argv[1] == "add":
        for k in ("--area", "--name", "--tool", "--if-deleted", "--why"):
            a.add_argument(k)
    if sys.argv[1] in NAMED.values():
        a.add_argument("--add", metavar="NAME", help="put a name in the list")
        a.add_argument("--drop", metavar="NAME", help="take a name out")
    if sys.argv[1] in ("add", "drop", *NAMED.values()):
        a.add_argument("--public", action="store_true", help="in the public files, not in yours")
    if sys.argv[1] == "translate":
        a.add_argument("what", nargs="?", help="an area, or the path of an instruction; without it: what does not follow the English")
        a.add_argument("--name")
        a.add_argument("--why")
    if sys.argv[1] == "projects":
        a.add_argument("parents", nargs="*", metavar="PARENT", help="a folder that holds projects; without one, the usual ones")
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
