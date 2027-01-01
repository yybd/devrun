#!/usr/bin/env python3
"""devrun: run a build or test, write down what it left on the disk, remove exactly that.

  devrun run [--name NAME] -- COMMAND...   run it, then record where it wrote
  devrun list                              every recorded run and what it still holds
  devrun show ID                           one run, item by item
  devrun clean ID [--yes] [--used]         what would go; --yes removes it

Only items that did not exist before the run can be removed, and only build output and
caches that are rebuilt on demand. Growth inside shared caches is reported, never removed.
"""
import argparse, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from fnmatch import fnmatchcase
from pathlib import Path

import diskwatch
from diskwatch import HOME, STORE, left


def lists():
    """(folders where a new item can be removed, shared caches, names of build folders), from the instructions: the public ones and yours."""
    try:
        own, l = diskwatch.read_list("devrun"), diskwatch.lists()
    except ValueError as e:
        sys.exit(f"devrun: {e}")
    return (own["removable"], [diskwatch.full(x["path"]) for x in own["shared"]],
            {x["folder"] for x in diskwatch.in_projects(l) if "/" not in x["folder"] and x["path"] not in own["never_remove"]})


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if abs(n) < 1000 or u == "GB":
            return f"{n:.1f} {u}" if u == "GB" else f"{n:.0f} {u}"
        n /= 1000


def walk(p):
    """(bytes on disk, newest change) of a file or folder; links are not followed."""
    size = newest = 0
    stack, seen = [str(p)], set()
    while stack:
        cur = stack.pop()
        try:
            st = os.lstat(cur)
            if st.st_nlink > 1 and not os.path.isdir(cur):
                if (st.st_dev, st.st_ino) in seen:
                    continue
                seen.add((st.st_dev, st.st_ino))
            size += st.st_blocks * 512
            newest = max(newest, st.st_ctime)
            if os.path.isdir(cur) and not os.path.islink(cur):
                stack += [e.path for e in os.scandir(cur)]
        except OSError:
            pass
    return size, newest


def written_since(root, start, end=float("inf")):
    """(bytes, files) added between start and end. Files are looked at only in folders whose entries
    changed, which keeps this fast on huge caches; a file that grew in place is not seen."""
    size = count = 0
    stack = [str(root)]
    while stack:
        d = stack.pop()
        try:
            changed = os.lstat(d).st_mtime >= start - 1
            for e in os.scandir(d):
                if e.is_dir(follow_symlinks=False):
                    stack.append(e.path)
                elif changed:
                    st = e.stat(follow_symlinks=False)
                    if start <= st.st_ctime <= end:
                        size += st.st_blocks * 512
                        count += 1
        except OSError:
            continue
    return size, count


def children(root):
    try:
        return {e.name for e in os.scandir(root)}
    except OSError:
        return set()


def git(cwd, *a):
    r = subprocess.run(["git", "-C", str(cwd), *a], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def ignored(top):
    out = git(top, "status", "--porcelain=v1", "--ignored", "-z")
    return {x[3:].rstrip("/") for x in (out or b"").decode("utf-8", "surrogateescape").split("\0")
            if x.startswith("!! ")}


def snapshot(top, removable):
    return {x["path"]: children(diskwatch.full(x["path"])) for x in removable}, ignored(top) if top else set()


def item(path, kind):
    size, _ = walk(path)
    st = os.lstat(path)
    return {"path": str(path), "kind": kind, "bytes": size, "inode": st.st_ino}


def put(p, text, new=False):
    """Write a whole file at once, while other runs may write too. new: False when a file of that name is already there."""
    tmp = p.with_name(f"{p.name}.{os.getpid()}.tmp")
    tmp.write_text(text)
    try:
        if new:
            os.link(tmp, p)  # fails when the name is taken, unlike replace
        else:
            tmp.replace(p)
    except FileExistsError:
        return False
    finally:
        tmp.unlink(missing_ok=True)
    return True


def save(run, new=False):
    """new: a first record, which takes the next free id when another run took this one."""
    STORE.mkdir(mode=0o700, parents=True, exist_ok=True)
    STORE.chmod(0o700)  # commands can hold secrets
    (STORE / "runs").mkdir(exist_ok=True)
    while not put(STORE / "runs" / f"{run['id']}.json", json.dumps(run, ensure_ascii=False, indent=1), new):
        run["id"] += "x"
    ledger()


def load_all():
    return [json.loads(p.read_text()) for p in sorted((STORE / "runs").glob("*.json"))]


def load(i):
    p = STORE / "runs" / f"{i}.json"
    if "/" in i or not p.exists():
        sys.exit(f"no run {i}; see: devrun list")
    return json.loads(p.read_text())


def ledger():
    rows = ["# Development runs: what each one wrote to the disk", "",
            "Written by `devrun`. To remove what a run left: `devrun clean <id>`.", "",
            "| Run | Project | Command | Removable | Written to shared caches | Removed |", "|---|---|---|---|---|---|"]
    for r in reversed(load_all()):
        cmd = " ".join(r["command"])[:60].replace("|", "\\|").replace("\n", " ")
        shared = "measuring" if r["shared"] is None else human(sum(s["bytes"] for s in r["shared"]))
        gone = sum(x["bytes"] for x in r["items"] if x.get("removed"))
        rows.append(f"| `{r['id']}` | {Path(r['cwd']).name} | `{cmd}` | {human(left(r))} | "
                    f"{shared} | {human(gone) if gone else ''} |")
    put(STORE / "ledger.md", "\n".join(rows) + "\n")


def cmd_run(a):
    cmd = a.command[1:] if a.command[:1] == ["--"] else a.command
    if not cmd:
        sys.exit("nothing to run: devrun run -- COMMAND")
    removable, shared, build = lists()  # read before the command runs, so a mistake there is seen at once
    cwd = Path.cwd()
    top = git(cwd, "rev-parse", "--show-toplevel")
    top = Path(top.decode().rstrip("\n")) if top else None
    before, ign = snapshot(top, removable)
    free = shutil.disk_usage(HOME).free
    start = time.time()
    try:
        code = subprocess.run(cmd).returncode
    except KeyboardInterrupt:
        code = 130
    except OSError as e:
        print(f"devrun: {e}", file=sys.stderr)
        code = 127
    end = time.time()
    after, ign2 = snapshot(top, removable)
    items, other = [], []
    kept = lambda x, n: any(fnmatchcase(n, k) for k in x.get("keep", []))
    for x in removable:
        r, root = x["path"], diskwatch.full(x["path"])
        items += [item(root / n, "simulator" if x.get("remove_with") == "simctl" else "cache")
                  for n in sorted(after[r] - before[r]) if (root / n).is_dir() and not kept(x, n)]
    for rel in sorted(ign2 - ign):
        p = top / rel
        if not os.path.lexists(p):
            continue
        ok = p.name in build and p.is_dir() and not p.is_symlink()
        (items if ok else other).append(item(p, "build"))
    reported = list(shared)
    for x in removable:  # folders that were already there, and the ones to keep
        r = x["path"]
        reported += [diskwatch.full(r) / n for n in sorted(after[r]) if n in before[r] or kept(x, n)]
    run = {"id": time.strftime("%Y%m%d-%H%M%S", time.localtime(start)), "name": a.name, "command": cmd, "cwd": str(cwd), "exit": code,
           "start": start, "end": end, "free_change": shutil.disk_usage(HOME).free - free,
           "items": items, "other": other, "shared": None}
    save(run, new=True)
    rid = run["id"]
    print(f"\ndevrun {rid}: exit {code}, removable {human(left(run))}. Details: devrun show {rid}",
          file=sys.stderr)
    if os.environ.get("DEVRUN_WAIT"):
        scan_shared(rid, reported, start, end)
    elif os.fork() == 0:  # the big shared caches are measured after the command has returned
        try:
            os.setsid()
            os.nice(10)
            null = os.open(os.devnull, os.O_RDWR)
            for fd in (0, 1, 2):
                os.dup2(null, fd)
            scan_shared(rid, reported, start, end)
        finally:
            os._exit(0)
    return code


def scan_shared(rid, reported, start, end):
    with ThreadPoolExecutor(12) as pool:
        found = list(pool.map(lambda p: written_since(p, start, end + 1), reported))
    run = load(rid)
    run["shared"] = [{"path": str(p), "bytes": n, "files": c} for p, (n, c) in zip(reported, found) if c]
    save(run)


def cmd_list(a):
    for r in load_all():
        print(f"{r['id']}  {human(left(r)):>9}  {Path(r['cwd']).name}  {' '.join(r['command'])[:60]}")


def cmd_show(a):
    r = load(a.id)
    print(f"{r['id']}  {' '.join(r['command'])}\nin {r['cwd']}, exit {r['exit']}, "
          f"{r['end'] - r['start']:.0f}s, free space changed by {human(r['free_change'])}")
    for title, rows in (("Removable", r["items"]), ("New, never removed by devrun", r["other"]),
                        ("Written into folders that were already there", r["shared"] or [])):
        if rows:
            print(f"\n{title}:")
            for x in rows:
                print(f"  {human(x['bytes']):>9}  {x['path']}{'  (removed)' if x.get('removed') else ''}")
    if r["shared"] is None:
        print("\nShared caches are still being measured.")


def why_not(x, run, used, removable, build):
    """The reason an item must stay, or None."""
    p = Path(x["path"])
    try:
        st = os.lstat(p)
    except OSError:
        return "already gone"
    if p.is_symlink() or not p.is_dir() or st.st_ino != x["inode"]:
        return "replaced since the run"
    if p.parent.resolve() / p.name != p.resolve():
        return "path changed"
    if x["kind"] == "build":
        if p.name not in build:
            return "not a build folder"
        if git(p.parent, "check-ignore", "-q", p.name) is None:
            return "git no longer ignores it"
        if git(p.parent, "ls-files", "--", p.name):
            return "holds files git tracks"
    elif p.parent.resolve() not in [diskwatch.full(x["path"]).resolve() for x in removable]:
        return "outside the known caches"
    if not used and walk(p)[1] > run["end"] + 5:
        return "used after the run (--used removes it too)"
    return None


def cmd_clean(a):
    r, (removable, _, build) = load(a.id), lists()
    freed = 0
    for x in r["items"]:
        if x.get("removed"):
            continue
        no = why_not(x, r, a.used, removable, build)
        if no:
            print(f"  keep    {x['path']}: {no}")
            if no == "already gone":
                x["removed"] = "elsewhere"
            continue
        size = walk(x["path"])[0]
        print(f"  {'remove' if a.yes else 'would remove'}  {human(size)}  {x['path']}")
        if a.yes:
            if x["kind"] == "simulator":
                subprocess.run(["xcrun", "simctl", "delete", Path(x["path"]).name])
            else:
                shutil.rmtree(x["path"], ignore_errors=True)
            if os.path.lexists(x["path"]):
                print("  FAILED: still there")
                continue
            x["removed"] = time.strftime("%Y-%m-%d %H:%M")
        freed += size
    save(r)
    print(f"{'Removed' if a.yes else 'Would free'} {human(freed)}." + ("" if a.yes else f" To remove: devrun clean {a.id} --yes"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="c", required=True)
    p = s.add_parser("run"); p.add_argument("--name", default=""); p.add_argument("command", nargs=argparse.REMAINDER)
    s.add_parser("list")
    p = s.add_parser("show"); p.add_argument("id")
    p = s.add_parser("clean"); p.add_argument("id"); p.add_argument("--yes", action="store_true"); p.add_argument("--used", action="store_true")
    a = ap.parse_args()
    sys.exit(globals()["cmd_" + a.c](a))


if __name__ == "__main__":
    main()
