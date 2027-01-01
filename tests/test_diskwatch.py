import json, os, re, subprocess, sys, tempfile, time, unittest, urllib.error, urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TOOL = ROOT / "diskwatch.py"
PORT = 17321


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.home = Path(self.t.name).resolve()
        self.env = {**os.environ, "DEVRUN_HOME": str(self.home)}
        self.put(".claude/projects/a", 11)
        self.put(".cache/x", 11)
        self.put(".undeclared/x", 11)
        self.put(".tiny/x", 1)
        self.put("work/app/target/x", 12)
        (self.home / "work/app/.git").mkdir()
        self.put("work/app/.claude/worktrees/w/target/x", 14)
        (self.home / "work/app/.claude/worktrees/w/.git").write_text("gitdir: x")
        self.put("work/keys/build/secret", 11)
        c = self.home / ".config/devrun/config.json"
        c.parent.mkdir(parents=True)
        c.write_text(json.dumps({"projects": ["~/work"], "exclude": ["~/work/keys"], "port": PORT}))
        self.hist = self.home / "DevRuns/disk-history.jsonl"

    def tearDown(self):
        self.t.cleanup()

    def put(self, rel, mb):
        p = self.home / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(os.urandom(mb * 1000000))

    def go(self):
        subprocess.run([sys.executable, TOOL, "measure"], check=True, capture_output=True, env=self.env)
        return [json.loads(x) for x in self.hist.read_text().splitlines()]

    def test_measures_places_projects_and_worktrees(self):
        s = self.go()[-1]
        self.assertEqual(list(s["projects"]), ["~/work/app"])  # the excluded folder is not there
        self.assertAlmostEqual(s["projects"]["~/work/app"]["bytes"] / 1e6, 26, delta=.5)
        self.assertAlmostEqual(s["projects"]["~/work/app"]["worktrees"] / 1e6, 14, delta=.5)
        self.assertEqual(set(s["places"]), {"~/.cache", "~/.claude/projects"})  # what no list declares is not measured
        self.assertEqual(s["projects"]["~/work/app"]["count"], 2)
        self.assertEqual(set(s["projects"]["~/work/app"]["parts"]), {"target", ".claude/worktrees/w/target"})
        self.assertNotIn(str(self.home), json.dumps(s))

    def test_places_added_and_removed_by_hand(self):
        import diskwatch as d
        app = "~/Library/Application Support/Claude/"
        self.put("Library/Application Support/Tool/x", 12)
        self.put("Library/Application Support/Claude/scratch-workspaces/x", 11)
        self.put("Library/Application Support/Claude/simulator-builds/x", 13)
        c = self.home / ".config/devrun/config.json"
        base = json.loads(c.read_text())
        c.write_text(json.dumps({**base, "add_places": [{"path": "~/Library/Application Support", "kind": "rust"}, "~/.cache", "~/gone"],
                                 "remove_places": [app + "simulator-builds", "~/.claude"]}))
        s = self.go()[-1]
        self.assertEqual(s["added"], ["~/Library/Application Support"])  # .cache is declared already
        self.assertEqual(set(s["places"]), {"~/.cache", "~/Library/Application Support", app + "scratch-workspaces"})
        self.assertAlmostEqual(s["places"]["~/Library/Application Support"] / 1e6, 12, delta=.5)  # nothing counted twice
        l = d.lists()
        cats, kinds = d.totals(s, l, d.lookup(d.declared(l) + [{"path": "~/Library/Application Support", "kind": "rust"}]))
        self.assertAlmostEqual(cats["tools"] / 1e6, 23, delta=1)
        self.assertAlmostEqual(cats["system"] / 1e6, 11, delta=.5)  # .cache is a folder all tools share
        self.assertAlmostEqual(kinds["claude"]["tools"] / 1e6, 11, delta=.5)
        self.assertAlmostEqual(kinds["rust"]["tools"] / 1e6, 12, delta=.5)
        self.assertAlmostEqual(kinds["rust"]["projects"] / 1e6, 26, delta=.5)  # target, in the projects

    def test_a_path_inside_a_declared_one_is_counted_once(self):
        self.put("Library/Caches/Some App/x", 12)
        self.put("Library/Caches/pip/x", 15)
        s = self.go()[-1]
        self.assertAlmostEqual(s["places"]["~/Library/Caches"] / 1e6, 12, delta=.5)  # everything in it, apart from what has its own line
        self.assertAlmostEqual(s["places"]["~/Library/Caches/pip"] / 1e6, 15, delta=.5)

    def test_labels_say_which_project_or_device(self):
        import plistlib
        import diskwatch as d
        home, d.HOME = d.HOME, self.home
        try:
            for rel, value in (("Library/Developer/Xcode/DerivedData/App-abc/info.plist", {"WorkspacePath": f"{self.home}/work/app/App.xcodeproj"}),
                               ("Library/Developer/CoreSimulator/Devices/U1/device.plist", {"name": "iPhone 17", "runtime": "x.SimRuntime.iOS-26-0"})):
                f = self.home / rel
                f.parent.mkdir(parents=True)
                f.write_bytes(plistlib.dumps(value))
            app = self.home / "work/app"
            dash = "".join(c if c.isalnum() else "-" for c in str(app))
            self.assertEqual(d.label("xcode-projects", self.home / "Library/Developer/Xcode/DerivedData", "App-abc", []), "~/work/app")
            self.assertEqual(d.label("simulators", self.home / "Library/Developer/CoreSimulator/Devices", "U1", []), "iPhone 17 (iOS-26-0)")
            self.assertEqual(d.label("claude-projects", self.home / ".claude/projects", dash, {app}), "~/work/app")
            self.assertEqual(d.label("claude-projects", self.home / ".claude/projects", dash + "--claude-worktrees-x", {app}), "~/work/app (claude-worktrees-x)")
        finally:
            d.HOME = home

    def test_server(self):
        s = self.go()[-1]
        old = dict(s, date=(date.today() - timedelta(days=9)).isoformat())
        self.hist.write_text(json.dumps(old) + "\n" + json.dumps(s) + "\n")
        self.assertEqual(len(self.go()), 2)  # one sample a day
        p = subprocess.Popen([sys.executable, TOOL, "serve"], env=self.env, stdout=subprocess.PIPE)
        try:
            p.stdout.readline()

            def ask(path, method="GET", body=None, **h):
                r = urllib.request.Request(f"http://127.0.0.1:{PORT}{path}", method=method, headers=h, data=body)
                try:
                    with urllib.request.urlopen(r, timeout=5) as x:
                        return x.status, x.read()
                except urllib.error.HTTPError as e:
                    with e:
                        return e.code, b""
            self.assertEqual(ask("/")[0], 200)
            page = ask("/")[1].decode()
            icons = [i["src"] for i in json.loads(ask("/manifest.json")[1])["icons"]]
            for path in ["/manifest.json", *icons]:
                self.assertEqual(ask(path)[0], 200, path)
                self.assertIn(f'href="{path}"', page)
            d = json.loads(ask("/data")[1])
            self.assertEqual(d["past"]["7"]["date"], old["date"])
            self.assertIsNone(d["past"]["30"])
            self.assertEqual(d["about"]["url"], f"http://127.0.0.1:{PORT}/")
            self.assertIn(("~/.cache", True, "general"), [(x["path"], x["dir"], x["kind"]) for x in d["covers"]["found"]])
            self.assertEqual(ask("/data", Host="evil.example")[0], 403)
            self.assertEqual(ask("/../devrun.py")[0], 404)
            self.assertEqual(ask("/measure", "POST")[0], 403)
            self.assertEqual(ask("/measure", "POST", **{"X-Diskwatch": "1"})[0], 202)
            for _ in range(50):
                d = json.loads(ask("/data")[1])
                if not d["measuring"]:
                    break
                time.sleep(.1)
            self.assertEqual((d["measuring"], d["error"]), (False, ""))

            self.put("more/site/node_modules/x", 11)
            send = lambda **c: ask("/config", "POST", json.dumps({"exclude": [], "at": "04:15", **c}).encode(), **{"X-Diskwatch": "1"})[0]
            self.assertEqual(ask("/config", "POST", b"{}")[0], 403)
            for bad in ([], ["~/missing"], ["/"], [str(self.home)], ["relative"]):
                self.assertEqual(send(projects=bad), 400, bad)
            self.assertEqual(send(projects=["~/work"], at="25:00"), 400)
            self.assertEqual(send(projects=["~/work", "~/more", "~/work/", "~/more/site"], exclude=["~/work/keys"]), 200)
            c = json.loads((self.home / ".config/devrun/config.json").read_text())
            self.assertEqual(c, {"projects": ["~/work", "~/more"], "exclude": ["~/work/keys"], "port": PORT, "at": "04:15"})
            for _ in range(50):
                d = json.loads(ask("/data")[1])
                if not d["measuring"]:
                    break
                time.sleep(.1)
            self.assertEqual(set(d["now"]["projects"]), {"~/work/app", "~/more/site"})

            self.put("tools/x", 11)
            ok = dict(projects=["~/work"])
            for bad in ({"add": ["~/.cache"]}, {"add": [{"path": "~/tools", "kind": "no such kind"}]}, {"add": [{"kind": "js"}]}, {"add": ["~/.claude/projects/a"]}, {"add": ["~/work/app"]}, {"add": ["~/missing"]}, {"add": ["~"]},
                        {"add": "x"}, {"remove": [3]}, {"remove": ["~/../x"]}, {"remove": ["/"]}, {"remove": ["relative"]}):
                self.assertEqual(send(**ok, **bad), 400, bad)
            self.assertEqual(send(**ok, add=[{"path": "~/tools", "kind": "js"}], remove=["~/.cache", "~/.deleted-later"]), 200)
            self.assertEqual(send(**ok), 200)  # a page that does not send them leaves them as they are
            c = json.loads((self.home / ".config/devrun/config.json").read_text())
            self.assertEqual((c["add_places"], c["remove_places"]), ([{"path": "~/tools", "kind": "js"}], ["~/.cache", "~/.deleted-later"]))
            for _ in range(50):
                d = json.loads(ask("/data")[1])
                if not d["measuring"]:
                    break
                time.sleep(.1)
            self.assertEqual({x["path"]: x["kind"] for x in d["covers"]["found"]}, {"~/tools": "js", "~/.claude/projects": "claude"})
            self.assertEqual(set(d["now"]["places"]), {"~/tools", "~/.claude/projects"})
        finally:
            p.terminate()
            p.wait()
            p.stdout.close()

    def test_both_readmes_name_every_place(self):
        import diskwatch as d
        for name in ("README.md", "README.he.md"):
            text = (ROOT / name).read_text()
            l = d.lists()
            for n in d.build_names(l):
                self.assertTrue(f"`{n}`" in text, f"{n} is missing from {name}")
            for x in d.declared(l):
                self.assertTrue(x["path"].replace("{uid}", "").replace("{user_cache}/", "").rstrip("*").split("/")[-1].strip() in text
                                or l[x["category"]]["places"][x["place"]]["path"] in text, f"{x['path']} is missing from {name}")

    def test_the_lists_are_read_from_the_files(self):
        import diskwatch as d
        own = self.home / ".config/devrun/places"
        own.mkdir()
        projects = json.loads((ROOT / "places/1-projects.json").read_text())

        def put(name, value):
            (own / name).write_text(value if isinstance(value, str) else json.dumps(value))

        def one(*paths, **place):
            return {"name": "Tools", "about": "x", "places": [{"name": "x", "path": "~/.tool", "description": "x", "paths": list(paths), **place}]}
        y = {"name": "y", "path": "b", "kind": "js", "if_deleted": "rebuilt"}
        self.put("work/app/my-output/x", 15)
        self.put("work/app/deep/my/output/x", 16)
        self.put("work/app/output/x", 16)
        self.put(".tool/data-a/x", 11)
        self.put(".tool/data-b/x", 12)
        self.put(".tool/unlisted/x", 11)
        a = self.go()[-1]
        self.assertFalse([p for p in a["places"] if "tool" in p])
        mine = {"name": "x", "path": "my-output", "kind": "js", "if_deleted": "rebuilt"}
        inside = lambda at="{project}", **k: {**projects, "places": [{"name": "Me", "path": at, "description": "x", "paths": [{**mine, **k}]}]}
        for bad in (inside("~/x"), inside("{project}", path="a*"), inside("{project}/.."), inside(kind="z"), inside(if_deleted=None)):
            put("1-projects.json", bad)
            self.assertRaises(ValueError, self.lists_of_home)
        put("1-projects.json", {**projects, "places": inside()["places"] + inside("{project}/my", path="output")["places"]})
        good = one({**y, "path": "data-*"}, {**y, "path": "data-b", "kind": "rust"})
        put("2-tools.json", good)
        s = self.go()[-1]
        self.assertEqual(set(s["places"]), {"~/.tool/data-a", "~/.tool/data-b", "~/.cache"})  # .cache is in the list of the system
        self.assertEqual(set(s["projects"]["~/work/app"]["parts"]), {"my-output", "deep/my/output"})
        self.assertEqual(d.lookup(d.declared({"tools": good, "system": {"places": []}}))("~/.tool/data-b/x")["kind"], "rust")  # a full name wins over one with *
        self.assertTrue(s["lists"]["projects"] != a["lists"]["projects"] and s["lists"]["places"] != a["lists"]["places"])
        whole = {**y, "path": "."}
        for bad in ("{", "{}", one(whole, path="~/*"), one(whole, path="~/.*/"), one(whole, path="~/a/*/b"), one(whole, path="Library"), one(),
                    one(whole, name=None, paths=None), one({**y, "name": ""}), one(whole, path="{project}"), one({**y, "path": "b/c"}), one(whole, y), one(y, y),
                    one(whole, if_deleted="lost"), one({**y, "item_names": "z"}), one({**y, "kind": None}), one({k: v for k, v in y.items() if k != "if_deleted"}), one({**y, "kind": "z"}),
                    one({**y, "if_deleted": "z"}), one(whole, path="~/Library/Caches/x")):
            put("2-tools.json", bad)
            r = subprocess.run([sys.executable, TOOL, "measure"], capture_output=True, text=True, env=self.env)
            self.assertIn("ValueError: ~/.config/devrun/places/2-tools.json: ", r.stderr.splitlines()[-1], bad)
        self.assertEqual(json.loads(self.hist.read_text().splitlines()[-1])["places"], s["places"])  # the last good one stays

    def lists_of_home(self):
        r = subprocess.run([sys.executable, "-c", "import diskwatch; diskwatch.lists()"], cwd=ROOT, capture_output=True, text=True, env=self.env)
        if r.returncode:
            raise ValueError(r.stderr.splitlines()[-1])

    def test_every_list_has_one_format(self):
        """A place and its paths are written with the same fields in every file."""
        import diskwatch as d
        l, own = d.lists(), d.read_list("devrun")
        for rows in [l[c]["places"] for c in d.ALL] + [own[k] for k in ("more_build_folders", "removable", "shared")]:
            for x in rows:
                self.assertEqual(list(x), ["name", "path", "description", "paths"])
                for y in x["paths"]:
                    self.assertTrue({"name", "path", "kind", "if_deleted"} <= set(y) <= {"name", "path", "description", "kind", "if_deleted", "item_names", "keep", "remove_with"}, y)
                    self.assertIn(y["kind"], [v["id"] for v in l["kinds"]["values"]])
                    self.assertIn(y["if_deleted"], [v["id"] for v in l["if_deleted"]["values"]])

    def test_the_code_names_no_place(self):
        """What is looked for is written only in places/."""
        import diskwatch as d
        l = d.lists()
        own = d.read_list("devrun")
        words = {x["path"] for x in d.declared(l) + d.flat(own["shared"] + own["removable"])} - {"{user_cache}/clang"}
        words |= {n for n in d.build_names(l) if n not in ("build", "dist", "out", "target", "release")} | set(l["projects"]["worktrees"])
        for f in ("diskwatch.py", "devrun.py", "page.html"):
            text = (ROOT / f).read_text()
            for w in words:
                self.assertFalse(re.search(r"['\"/~]" + re.escape(w.lstrip("~/")) + r"['\"/ ]", text), f"{w} is written in {f}")

    def test_due(self):
        import diskwatch as d
        w, day = d.Watch(), datetime(2026, 5, 2, 9, 0)
        keep = d.history
        try:
            for hist, now, want in (([], day, True), ([{"date": "2026-05-01"}], day, True),
                                    ([{"date": "2026-05-01"}], day.replace(hour=2), False), ([{"date": "2026-05-02"}], day, False)):
                d.history = lambda: hist
                self.assertEqual(w.due(now), want)
        finally:
            d.history = keep


if __name__ == "__main__":
    unittest.main()
