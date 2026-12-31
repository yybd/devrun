#!/usr/bin/env python3
"""diskwatch: a small local server that measures, once a day, the places development tools
write to, and shows on one page what holds the disk and what grew.

  diskwatch install     start it now and at every login (macOS LaunchAgent)
  diskwatch uninstall   stop it and remove the LaunchAgent; the history stays
  diskwatch open        open the page
  diskwatch measure     measure now, without the server
  diskwatch serve       run the server in this terminal

It only measures; it never removes anything. The page is served to this computer only.
Settings, all optional: ~/.config/devrun/config.json (see config.example.json).
"""
import json, os, plistlib, re, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOME = Path(os.environ.get("DEVRUN_HOME") or Path.home())
STORE = HOME / "DevRuns"
HISTORY = STORE / "disk-history.jsonl"
CONFIG = HOME / ".config/devrun/config.json"
LIB = HOME / "Library"
LABEL = "local.diskwatch"
SMALL = 10_000_000  # places below this are not stored
PART = 100_000_000  # nor parts of a place below this
USUAL_ROOTS = ["Developer", "Projects", "projects", "Code", "code", "dev", "src", "repos", "workspace"]
BUILD = {"node_modules", "target", ".build", "build", "dist", "out", ".next", ".venv", "venv", "Pods",
         "DerivedData", ".gradle", ".turbo"}
GROUPS = [  # first match wins; anything else is "other"
    ("claude", [".claude", ".local/share/claude", "Library/Application Support/Claude", "Library/Logs/Claude",
                "Library/Caches/claude-cli-nodejs", "Library/Caches/com.anthropic."]),
    ("ai", [".ollama", ".lmstudio", ".gemini", ".antigravity", ".antigravity-ide", ".codex",
            "Library/Caches/Codex", "Library/Caches/com.google.antigravity", "Library/Caches/antigravity-updater"]),
    ("containers", [".colima", ".docker", ".orbstack", ".lima", "Library/Caches/colima", "Library/Caches/lima"]),
    ("apple", ["Library/Developer", "Library/Caches/CocoaPods", "Library/Caches/org.swift.swiftpm", ".swiftpm"]),
    ("android", [".android", "Library/Android", ".gradle", ".m2"]),
    ("js", [".npm", ".bun", ".nvm", ".yarn", "Library/pnpm", "Library/Caches/ms-playwright", "Library/Caches/pnpm",
            "Library/Caches/Yarn", "Library/Caches/node-gyp", "Library/Caches/electron"]),
    ("rust", [".cargo", ".rustup", "Library/Caches/cargo-xwin"]),
    ("python", [".pyenv", ".conda", ".local/share/uv", "Library/Caches/pip"]),
    ("homebrew", ["/opt/homebrew", "/usr/local/Cellar", "Library/Caches/Homebrew"]),
]
FIXED = ["/opt/homebrew", "/usr/local/Cellar", "/Library/Developer/CoreSimulator",
         "/Library/Developer/CommandLineTools", f"/private/tmp/claude-{os.getuid()}"]


def config():
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    full = lambda p: HOME / p[2:] if p.startswith("~/") else Path(p)
    roots = [full(p) for p in c.get("projects", [])]
    if not roots:
        seen = set()
        for p in (HOME / r for r in USUAL_ROOTS):
            if p.is_dir() and (p.stat().st_dev, p.stat().st_ino) not in seen:  # src and Src are one folder
                seen.add((p.stat().st_dev, p.stat().st_ino))
                roots.append(p)
    return {"projects": roots, "exclude": {os.path.realpath(full(p)) for p in c.get("exclude", [])},
            "port": int(c.get("port", 7321)), "at": c.get("at", "03:30")}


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
    try:
        c = json.loads(CONFIG.read_text())
    except FileNotFoundError:
        c = {}
    c.update(projects=[short(p) for p in projects], exclude=[short(p) for p in clean_folders(new["exclude"])], at=new["at"])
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

def kids(p):
    try:
        return [Path(e.path) for e in os.scandir(p) if not e.is_symlink()]
    except OSError:
        return []


SPLIT = [".claude", "Library/Application Support/Claude", "Library/Caches", "Library/Developer/Xcode",
         "Library/Developer/CoreSimulator"]  # each folder in these is a place of its own
SINGLE = ["Library/pnpm", "Library/Android", "Library/Logs/Claude"]


def places():
    """Every fixed place, none inside another. Hidden folders and caches are listed from the
    disk, so a tool installed tomorrow shows up by itself."""
    out = [k for s in SPLIT for k in kids(HOME / s)]
    out += [p for p in kids(HOME) if p.name.startswith(".") and p.is_dir()
            and p.name not in (".Trash", ".claude", ".local")]
    out += [p for q in kids(HOME / ".local") for p in (kids(q) if q.name == "share" else [q])]
    out += [p for p in kids(LIB / "Developer") if p.name not in ("Xcode", "CoreSimulator")]
    out += [HOME / p for p in SINGLE]
    if "DEVRUN_HOME" not in os.environ:
        out += [Path(p) for p in FIXED]
    return [p for p in out if p.exists() and not p.is_symlink()]


def build_dirs(conf):
    for root in conf["projects"]:
        for d, dirs, _ in os.walk(root):
            if conf["exclude"] and os.path.realpath(d) in conf["exclude"]:
                dirs[:] = []
                continue
            for n in dirs:
                if n in BUILD and not os.path.islink(os.path.join(d, n)):
                    yield root, Path(d) / n
            dirs[:] = [n for n in dirs if n not in BUILD and n != ".git"]


def project(root, p):
    """(project folder, is it in a Claude worktree): the outermost folder that has .git."""
    parts = p.relative_to(root).parts
    wt = any(parts[i:i + 2] == (".claude", "worktrees") for i in range(len(parts)))
    for i in range(len(parts)):
        if (root.joinpath(*parts[:i]) / ".git").exists():
            return root.joinpath(*parts[:i]), wt
    return root.joinpath(*parts[:-1][:2]), wt


def short(p):
    return "~" + str(p)[len(str(HOME)):] if str(p).startswith(f"{HOME}/") else str(p)


def group(path):
    if path.startswith("/private/tmp/claude-"):
        return "claude"
    if path.startswith("/Library/Developer"):
        return "apple"
    rel = path[2:] if path.startswith("~/") else path
    for g, prefixes in GROUPS:
        for x in prefixes:
            if rel == x or rel.startswith(x + "/") or (x.endswith(".") and rel.startswith(x)):
                return g
    return "other"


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


def label(place, name, projects):
    """A readable name for a part whose folder name says little: which project or which device."""
    where = short(place)
    if where == "~/Library/Developer/Xcode/DerivedData":
        w = plist(place / name / "info.plist").get("WorkspacePath")
        return short(Path(w).parent) if w else name
    if where == "~/Library/Developer/CoreSimulator/Devices":
        d = plist(place / name / "device.plist")
        return f"{d['name']} ({str(d.get('runtime', '')).rsplit('.', 1)[-1]})" if d.get("name") else name
    if where == "~/.claude/projects":  # Claude Code writes the path with every other sign as a dash
        dash = lambda p: re.sub(r"[^A-Za-z0-9]", "-", str(p))
        for p in sorted(projects, key=lambda p: -len(str(p))):
            if name == dash(p) or name.startswith(dash(p) + "-"):
                rest = name[len(dash(p)):].strip("-")
                return short(p) + (f" ({rest})" if rest else "")
        return name.replace(dash(HOME) + "-", "~ ", 1)
    return name


def sample():
    conf = config()
    ps, bs = places(), list(build_dirs(conf))
    with ThreadPoolExecutor(6) as pool:
        sizes = list(pool.map(du, ps + [b for _, b in bs]))
    projects, folders = {}, set()
    missed = [short(p) for p, (n, _) in zip(ps + [b for _, b in bs], sizes) if n is None]
    for (root, p), (n, _) in zip(bs, sizes[len(ps):]):
        name, wt = project(root, p)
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
            named = {k: label(p, k, folders) for k in big}
            labels.update({f"{short(p)}/{k}": v for k, v in named.items() if v != k})
    st = os.statvfs(HOME)
    return {"date": date.today().isoformat(), "time": time.strftime("%H:%M"),
            "free": st.f_bavail * st.f_frsize, "disk": st.f_blocks * st.f_frsize,
            "places": {short(p): n for p, (n, _) in zip(ps, sizes) if n and n >= SMALL}, "parts": parts, "labels": labels,
            "projects": {k: v for k, v in projects.items() if v["bytes"] >= SMALL}, "unmeasured": missed,
            "roots": sorted(short(p) for p in conf["projects"]), "left_out": sorted(short(p) for p in conf["exclude"])}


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

def totals(s):
    t = {"projects": sum(v["bytes"] for v in s["projects"].values())}
    for p, n in s["places"].items():
        t[group(p)] = t.get(group(p), 0) + n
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
    """What is looked at, for the page: the rules, and every place they find right now."""
    c = config()
    found = {}
    for p in sorted(places()):
        found.setdefault(group(short(p)), []).append({"path": short(p), "dir": p.is_dir()})
    return {"projects": [short(p) for p in c["projects"]], "exclude": [short(p) for p in sorted(c["exclude"])],
            "build": sorted(BUILD),
            "groups": {g: [p if p.startswith("/") else "~/" + p + ("*" if p.endswith(".") else "") for p in ps]
                       + [f for f in FIXED if group(f) == g and f not in ps] for g, ps in GROUPS},
            "found": found}


def data(state):
    hist = history()
    out = {"measuring": state["measuring"], "error": state["error"], "at": config()["at"], "runs": runs(),
           "series": [{"date": h["date"], "free": h["free"]} for h in hist], "now": None, "past": {}, "covers": covers(),
           "about": {"url": f"http://127.0.0.1:{config()['port']}/", "folder": short(Path(__file__).resolve().parent),
                     "data": short(STORE), "config": short(CONFIG)}}
    if hist:
        full = lambda s: dict(s, totals=totals(s))
        now, today = hist[-1], date.fromisoformat(hist[-1]["date"])
        out["now"] = dict(full(now), groups={p: group(p) for p in now["places"]})
        for days in (1, 7, 30):  # the newest sample that is at least that old
            limit = (today - timedelta(days=days)).isoformat()
            old = next((h for h in reversed(hist) if h["date"] <= limit), None)
            out["past"][str(days)] = full(old) if old else None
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


def handler(watch, port):
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class H(BaseHTTPRequestHandler):
        def reply(self, code, body=b"", kind="application/json"):
            self.send_response(code)
            for k, v in (("Content-Type", f"{kind}; charset=utf-8"), ("Content-Length", str(len(body))),
                         ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"),
                         ("Content-Security-Policy", "default-src 'none'; connect-src 'self'; style-src 'unsafe-inline'; "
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
            if self.path == "/":
                self.reply(200, Path(__file__).resolve().with_name("page.html").read_bytes(), "text/html")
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
    port = config()["port"]
    watch = Watch()
    server = ThreadingHTTPServer(("127.0.0.1", port), handler(watch, port))
    threading.Thread(target=watch.loop, daemon=True).start()
    print(f"diskwatch: http://127.0.0.1:{port}/", flush=True)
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
            print(f"diskwatch runs at http://127.0.0.1:{config()['port']}/ and starts at login.")
            return
        time.sleep(.5)
    sys.exit(r.stderr)


def uninstall():
    subprocess.run(["launchctl", "bootout", f"gui/{os.getuid()}/{LABEL}"], capture_output=True)
    (LIB / f"LaunchAgents/{LABEL}.plist").unlink(missing_ok=True)
    print(f"Removed. The history is still in {STORE}.")


def open_():
    subprocess.run(["open", f"http://127.0.0.1:{config()['port']}/"])


if __name__ == "__main__":
    todo = {"install": install, "uninstall": uninstall, "open": open_, "measure": measure, "serve": serve}
    if len(sys.argv) != 2 or sys.argv[1] not in todo:
        sys.exit(__doc__)
    todo[sys.argv[1]]()
