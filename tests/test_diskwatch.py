import json, os, re, subprocess, sys, tempfile, time, unittest, urllib.error, urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["DEVRUN_HOME"] = tempfile.mkdtemp()  # the tests never read the catalog of this computer
TOOL = ROOT / "diskwatch.py"
PORT = 17321


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.home = Path(self.t.name).resolve()
        self.env = {**os.environ, "DEVRUN_HOME": str(self.home)}
        self.put(".claude/projects/a", 11)
        self.put(".cache/uv/x", 11)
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
        self.mine = self.home / ".config/devrun/my-catalog.json"
        self.hist = self.home / "DevRuns/disk-history.jsonl"

    def tearDown(self):
        self.t.cleanup()

    def put(self, rel, mb):
        p = self.home / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(os.urandom(mb * 1000000))

    def tool(self, *a, ok=True):
        r = subprocess.run([sys.executable, TOOL, *a], capture_output=True, text=True, env=self.env, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def go(self):
        subprocess.run([sys.executable, TOOL, "measure"], check=True, capture_output=True, env=self.env)
        return [json.loads(x) for x in self.hist.read_text().splitlines()]

    def test_measures_places_projects_and_worktrees(self):
        s = self.go()[-1]
        self.assertEqual(list(s["projects"]), ["~/work/app"])  # the excluded folder is not there
        self.assertAlmostEqual(s["projects"]["~/work/app"]["bytes"] / 1e6, 26, delta=.5)
        self.assertAlmostEqual(s["projects"]["~/work/app"]["worktrees"] / 1e6, 14, delta=.5)
        self.assertEqual(set(s["places"]), {"~/.cache/uv", "~/.claude/projects"})  # what no list declares is not measured
        self.assertEqual(s["projects"]["~/work/app"]["count"], 2)
        self.assertEqual(set(s["projects"]["~/work/app"]["parts"]), {"target", ".claude/worktrees/w/target"})
        self.assertNotIn(str(self.home), json.dumps(s))

    def test_your_catalog_is_added_to_the_public_one(self):
        import diskwatch as d
        app = "~/Library/Application Support/Claude/"
        self.put("Library/Application Support/Tool/x", 12)
        self.put("Library/Application Support/Claude/scratch-workspaces/x", 11)
        self.put("Library/Application Support/Claude/simulator-builds/x", 13)
        self.put("work/app/renders/x", 15)
        self.tool("add", "~/Library/Application Support/Tool", "--name", "My tool", "--kind", "rust", "--if-deleted", "lost")
        self.tool("add", "{project}/renders", "--description", "Videos")
        self.assertEqual(json.loads(self.mine.read_text())["areas"], [
            {"name": "My tool", "path": "~/Library/Application Support", "description": "My tool",
             "items": [{"name": "My tool", "path": "Tool", "kind": "rust", "if_deleted": "lost"}]},
            {"name": "renders", "path": "{project}", "description": "Videos",
             "items": [{"name": "renders", "path": "renders", "kind": "general", "if_deleted": "unknown"}]}])
        for bad in (["~/.cache/uv"], ["~/.cache"], ["~/Library/Application Support"], ["~/missing"], ["~"], ["~/work/app"], ["{project}/dist"], ["{project}/../x"], ["~/.undeclared", "--kind", "z"], ["~/.undeclared", "--if-deleted", "z"]):
            self.assertIn("diskwatch: ", self.tool("add", *bad, ok=False), bad)
        for x in (app + "simulator-builds", "Claude Code", "~/.cache/uv", "{project}/target"):  # one path, or an area by its name
            self.tool("off", x)
        self.tool("on", "~/.cache/uv")
        self.tool("off", "~/nothing", ok=False)
        s = self.go()[-1]
        self.assertEqual(set(s["places"]), {"~/.cache/uv", "~/Library/Application Support/Tool", app + "scratch-workspaces"})
        self.assertAlmostEqual(s["places"]["~/Library/Application Support/Tool"] / 1e6, 12, delta=.5)
        self.assertEqual(set(s["projects"]["~/work/app"]["parts"]), {"renders"})  # target is turned off
        l = d.lists(json.loads(self.mine.read_text()))
        cats, kinds = d.totals(s, l, d.lookup(d.declared(l)))
        self.assertAlmostEqual(cats["tools"] / 1e6, 23, delta=1)
        self.assertAlmostEqual(cats["system"] / 1e6, 11, delta=.5)  # .cache is a folder all tools share
        self.assertAlmostEqual(kinds["claude"]["tools"] / 1e6, 11, delta=.5)
        self.assertAlmostEqual(kinds["rust"]["tools"] / 1e6, 12, delta=.5)
        self.assertAlmostEqual(kinds["general"]["projects"] / 1e6, 15, delta=.5)
        self.assertIn("catalog/1-projects.json", self.tool("share", "{project}/renders"))
        self.tool("drop", "{project}/renders")
        self.assertEqual(len(json.loads(self.mine.read_text())["areas"]), 1)

    def test_yours_counts_when_both_declare_a_path(self):
        import diskwatch as d
        mine = {"areas": [{"name": "x", "path": "~/.cache", "description": "x", "items": [{"name": "x", "path": "uv", "kind": "rust", "if_deleted": "lost"}]}], "off": []}
        self.assertEqual([x["kind"] for x in d.declared(d.lists(mine)) if x["path"] == "~/.cache/uv"], ["rust"])

    def test_settings_of_an_earlier_version_move_to_your_catalog(self):
        c = self.home / ".config/devrun/config.json"
        c.write_text(json.dumps({**json.loads(c.read_text()), "add_places": ["~/.undeclared", {"path": "~/old", "kind": "js"}, "~/.cache/uv"], "remove_places": ["~/.claude"]}))
        self.assertEqual(set(self.go()[-1]["places"]), {"~/.cache/uv", "~/.undeclared"})
        m = json.loads(self.mine.read_text())
        self.assertEqual(([x["path"] for x in m["areas"]], m["off"]), (["~", "~"], ["~/.claude"]))
        self.assertEqual(set(json.loads(c.read_text())), {"projects", "exclude", "port"})

    def test_find_offers_and_adds_nothing(self):
        subprocess.run(["git", "init", "-q", self.home / "work/site"], check=True)
        (self.home / "work/site/.gitignore").write_text("renders/\nnode_modules/\nios/\n")
        for rel, mb in (("work/site/renders/x", 11), ("work/site/node_modules/x", 11), ("work/site/ios/build/x", 11), ("work/site/ios/other", 12),
                        (".gemini/tmp/x", 11), (".gemini/new/x", 13), (".ssh/x", 11)):
            self.put(rel, mb)
        self.put("work/app/.claude/worktrees/w/big", 20)  # source code, and not offered
        (self.home / "work/app/.git/HEAD").write_text("ref: refs/heads/main")
        out = self.tool("find", "--least", "10")
        self.assertEqual(set(re.findall(r"(?:yours|check)  (\S+)", out)), {"~/.undeclared", "~/.gemini/new", "{project}/renders", "{project}/ios"})
        self.assertRegex(out, r"yours  \{project\}/renders")
        self.assertRegex(out, r"check  ~/.gemini/new")
        self.assertRegex(out, r"0\.0 GB .*ios")  # without the build folder in it
        self.assertFalse(self.mine.exists())

    def test_an_item_is_never_inside_another(self):
        import diskwatch as d
        rows = [x["path"] for c in d.ALL for x in d.flat(d.lists({"areas": [], "off": []})[c]["areas"])]
        self.assertEqual([(p, q) for p in rows for q in rows if d.holds(p, q)], [])
        area = lambda path, name: {"name": name, "path": path, "description": "x", "items": [{"name": "x", "path": name, "kind": "js", "if_deleted": "lost"}]}
        with self.assertRaisesRegex(ValueError, "my-catalog.json: .*may not be inside another"):
            d.lists({"areas": [area("~", ".a"), area("~/.a", "b")], "off": []})
        mine = d.lists({"areas": [area("~", ".npm"), area("~/.claude/projects", "x")], "off": []})  # yours holds public items, or is in one
        paths = [x["path"] for x in d.declared(mine)]
        self.assertIn("~/.npm", paths)
        self.assertFalse({"~/.npm/_cacache", "~/.claude/projects/x"} & set(paths))

    def test_devrun_declares_the_same_items(self):
        """What devrun reports or may remove is an item of the catalog, said the same way."""
        import diskwatch as d
        own = d.read_list("devrun")
        cat = {x["path"]: (x["kind"], x["if_deleted"]) for x in d.declared(d.lists({"areas": [], "off": []}))}
        for x in d.flat(own["shared"] + own["removable"]):
            self.assertEqual(cat.get(x["path"]), (x["kind"], x["if_deleted"]), x["path"])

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
            self.assertIn(("~/.cache/uv", True, "python"), [(x["path"], x["dir"], x["kind"]) for x in d["covers"]["found"]])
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
            new = lambda path, **k: {"new": [{"path": path, "name": "Tools", "kind": "js", "if_deleted": "lost", **k}]}
            for bad in (new("~/.cache/uv"), new("~/tools", kind="no such kind"), new("~/tools", if_deleted="z"), new(None), new("~/.claude/projects/a"), new("~/work/app"), new("~/missing"), new("~"),
                        {"new": ["~/tools"]}, {"keep": "x"}, {"off": [3]}, {"off": ["~/../x"]}, {"off": ["/"]}, {"off": ["relative"]}):
                self.assertEqual(send(**ok, **bad), 400, bad)
            self.assertFalse(self.mine.exists())
            self.assertEqual(send(**ok, **new("~/tools"), off=["~/.cache/uv", "~/.deleted-later", "{project}/target"]), 200)
            self.assertEqual(send(**ok), 200)  # a page that does not send them leaves them as they are
            m = json.loads(self.mine.read_text())
            self.assertEqual(([x["path"] for x in m["areas"]], m["off"]), (["~"], ["~/.cache/uv", "~/.deleted-later", "{project}/target"]))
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

    def test_the_docs_name_every_file_word_and_command(self):
        """The docs explain the catalog and do not repeat it: what is declared is read in the files and on the page."""
        import diskwatch as d
        l = d.lists()
        fields = {"name", "path", "description", "items", "kind", "if_deleted", "item_names", "keep", "remove_with", "off"}
        for name in ("docs/catalog.md", "docs/catalog.he.md"):
            text = (ROOT / name).read_text()
            for w in [*d.LISTS.values(), "my-catalog.json", *(v["id"] for v in l["if_deleted"]["values"]), *fields]:
                self.assertTrue(re.search(r"(?<![\w.])" + re.escape(w) + r"\b", text), f"{w} is missing from {name}")
            for c in ("find", "add", "drop", "off", "on", "share"):
                self.assertIn(f"diskwatch {c}", text, name)
        for name in ("README.md", "README.he.md"):
            text = (ROOT / name).read_text()
            for c in ("install", "uninstall", "open", "find"):
                self.assertIn(f"diskwatch {c}", text, name)
            self.assertIn("docs/catalog", text)
        for f in ROOT.glob("**/*.md"):  # no link to a file that is not there
            for link in re.findall(r"\]\((?!http|#)([^)#]+)", f.read_text()):
                self.assertTrue((f.parent / link).exists(), f"{link} in {f.name}")

    def test_the_lists_are_read_from_the_files(self):
        import diskwatch as d
        import shutil
        tool = self.home / "copy"
        shutil.copytree(ROOT, tool, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        own = tool / "catalog"
        go = lambda: subprocess.run([sys.executable, tool / "diskwatch.py", "measure"], capture_output=True, text=True, env=self.env)
        projects = json.loads((ROOT / "catalog/1-projects.json").read_text())

        def put(name, value):
            (own / name).write_text(value if isinstance(value, str) else json.dumps(value))

        def one(*items, **area):
            return {"name": "Tools", "about": "x", "areas": [{"name": "x", "path": "~/.tool", "description": "x", "items": list(items), **area}]}
        y = {"name": "y", "path": "b", "kind": "js", "if_deleted": "rebuilt"}
        self.put("work/app/my-output/x", 15)
        self.put("work/app/deep/my/output/x", 16)
        self.put("work/app/output/x", 16)
        self.put(".tool/data-a/x", 11)
        self.put(".tool/data-b/x", 12)
        self.put(".tool/unlisted/x", 11)
        go()
        a = json.loads(self.hist.read_text())
        self.assertFalse([p for p in a["places"] if "tool" in p])
        mine = {"name": "x", "path": "my-output", "kind": "js", "if_deleted": "rebuilt"}
        inside = lambda at="{project}", **k: {**projects, "areas": [{"name": "Me", "path": at, "description": "x", "items": [{**mine, **k}]}]}
        for bad in (inside("~/x"), inside("{project}", path="a*"), inside("{project}/.."), inside(kind="z"), inside(if_deleted=None)):
            put("1-projects.json", bad)
            self.assertIn("ValueError: ", go().stderr, bad)
        put("1-projects.json", {**projects, "areas": inside()["areas"] + [{**inside("{project}/my", path="output")["areas"][0], "name": "Other"}]})
        good = one({**y, "path": "data-a"}, {**y, "path": "data-b", "kind": "rust"})
        put("2-tools.json", good)
        go()
        s = json.loads(self.hist.read_text())
        self.assertEqual(set(s["places"]), {"~/.tool/data-a", "~/.tool/data-b", "~/.cache/uv"})  # .cache is in the list of the system
        self.assertEqual(set(s["projects"]["~/work/app"]["parts"]), {"my-output", "deep/my/output"})
        self.assertEqual(d.lookup(d.declared({"tools": good, "system": {"areas": []}}))("~/.tool/data-b/x")["kind"], "rust")  # the item that holds it
        self.assertTrue(s["lists"]["projects"] != a["lists"]["projects"] and s["lists"]["places"] != a["lists"]["places"])
        bads = [one({**y, "path": p}) for p in ("b/c", ".", "..", "*", "data-*", "")] + [one(y, path=p) for p in ("~/a/*", "~/a/./b", "~/a/../b", "Library", "{project}", "~/Library/Caches")]
        for bad in ("{", "{}", one(), one(y, name=None, items=None), one(y, y), one(y, if_deleted="lost"), one(y, kind="js"), one({**y, "name": ""}), one({**y, "item_names": "z"}),
                    one({**y, "kind": None}), one({k: v for k, v in y.items() if k != "if_deleted"}), one({**y, "kind": "z"}), one({**y, "if_deleted": "z"}),
                    {**one(y), "areas": one(y)["areas"] + one(y, name="z", path="~/.tool/b")["areas"]}, {**one(y), "areas": one(y)["areas"] + one(y, path="~/.z")["areas"]}, *bads):
            put("2-tools.json", bad)
            r = go()
            self.assertIn("ValueError: ~/copy/catalog/2-tools.json: ", r.stderr.splitlines()[-1], bad)
        self.assertEqual(json.loads(self.hist.read_text().splitlines()[-1])["places"], s["places"])  # the last good one stays

    def test_a_mistake_in_your_catalog_names_the_file(self):
        y = {"name": "x", "path": "b", "kind": "js", "if_deleted": "lost"}
        one = lambda x=y, path="~/a", **k: json.dumps({"areas": [{"name": "x", "path": path, "description": "x", "items": [x]}], "off": [], **k})
        for bad in ("{", "{}", one({**y, "kind": "z"}), one({**y, "if_deleted": ""}), one(path="~/*"), one(off="x"), one(off=["x"]), one({**y, "path": "."}), one(path="{project}/..")):
            self.mine.write_text(bad)
            self.assertIn("ValueError: ~/.config/devrun/my-catalog.json: ", self.tool("measure", ok=False), bad)

    def test_every_list_has_one_format(self):
        """An area and its items are written with the same fields in every file."""
        import diskwatch as d
        l, own = d.lists(), d.read_list("devrun")
        example = json.loads((ROOT / "my-catalog.example.json").read_text())
        d.check_mine(example)
        for rows in [example["areas"]] + [l[c]["areas"] for c in d.ALL] + [own[k] for k in ("more_build_folders", "removable", "shared")]:
            for x in rows:
                self.assertEqual(list(x), ["name", "path", "description", "items"])
                for y in x["items"]:
                    self.assertTrue({"name", "path", "kind", "if_deleted"} <= set(y) <= {"name", "path", "description", "kind", "if_deleted", "item_names", "keep", "remove_with"}, y)
                    self.assertIn(y["kind"], [v["id"] for v in l["kinds"]["values"]])
                    self.assertIn(y["if_deleted"], [v["id"] for v in l["if_deleted"]["values"]])

    def test_the_code_names_nothing_it_looks_for(self):
        """What is looked for is written only in catalog/."""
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
