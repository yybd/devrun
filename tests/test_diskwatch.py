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
        self.put(".newtool/x", 11)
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
        self.assertEqual(set(s["places"]), {"~/.newtool", "~/.claude/projects"})
        self.assertEqual(s["projects"]["~/work/app"]["count"], 2)
        self.assertEqual(set(s["projects"]["~/work/app"]["parts"]), {"target", ".claude/worktrees/w/target"})
        self.assertNotIn(str(self.home), json.dumps(s))

    def test_places_added_and_removed_by_hand(self):
        import diskwatch as d
        self.put("Library/Application Support/Tool/x", 12)
        self.put("Library/Application Support/Claude/a/x", 11)
        self.put("Library/Application Support/Claude/b/x", 13)
        c = self.home / ".config/devrun/config.json"
        base = json.loads(c.read_text())
        c.write_text(json.dumps({**base, "add_places": ["~/Library/Application Support", "~/.newtool", "~/gone"],
                                 "remove_places": ["~/Library/Application Support/Claude/b", "~/.claude"]}))
        s = self.go()[-1]
        self.assertEqual(s["added"], ["~/Library/Application Support"])  # .newtool is measured already
        self.assertEqual(set(s["places"]), {"~/.newtool", "~/Library/Application Support", "~/Library/Application Support/Claude/a"})
        self.assertAlmostEqual(s["places"]["~/Library/Application Support"] / 1e6, 12, delta=.5)  # nothing counted twice
        t = d.totals(s)
        self.assertAlmostEqual(t["added"] / 1e6, 12, delta=.5)
        self.assertAlmostEqual(t["claude"] / 1e6, 11, delta=.5)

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
            self.assertIn(("~/.newtool", True), [(x["path"], x["dir"]) for x in d["covers"]["found"]["other"]])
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
            for bad in ({"add": ["~/.newtool"]}, {"add": ["~/.claude/projects/a"]}, {"add": ["~/work/app"]}, {"add": ["~/missing"]}, {"add": ["~"]},
                        {"add": "x"}, {"remove": [3]}, {"remove": ["~/../x"]}, {"remove": ["/"]}, {"remove": ["relative"]}):
                self.assertEqual(send(**ok, **bad), 400, bad)
            self.assertEqual(send(**ok, add=["~/tools"], remove=["~/.newtool", "~/.deleted-later"]), 200)
            self.assertEqual(send(**ok), 200)  # a page that does not send them leaves them as they are
            c = json.loads((self.home / ".config/devrun/config.json").read_text())
            self.assertEqual((c["add_places"], c["remove_places"]), (["~/tools"], ["~/.newtool", "~/.deleted-later"]))
            for _ in range(50):
                d = json.loads(ask("/data")[1])
                if not d["measuring"]:
                    break
                time.sleep(.1)
            self.assertEqual(d["now"]["groups"], {"~/tools": "added", "~/.claude/projects": "claude"})
            self.assertEqual(d["covers"]["found"]["added"], [{"path": "~/tools", "dir": True}])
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
            for k in l["fixed"]["kinds"]:
                for p in (x["path"] for x in k["places"]):
                    if "/Library/Developer/" in p:
                        p = "/Library/Developer"
                    if k["id"] in ("claude", "ai") and p.startswith("~/Library/Caches/"):
                        continue  # the README says "its folders in ~/Library/Caches"
                    self.assertTrue(p.replace("/*", "").replace("{uid}", "").split("/")[-1] in text, f"{p} is missing from {name}")

    def test_the_lists_are_read_from_the_files(self):
        own = self.home / ".config/devrun/places"
        own.mkdir()
        base = {n: json.loads((ROOT / "places" / n).read_text()) for n in ("1-projects.json", "2-fixed.json", "3-everything-else.json")}

        def put(name, value):
            (own / name).write_text(value if isinstance(value, str) else json.dumps(value))
        self.put("work/app/my-output/x", 15)
        self.put(".tool/data/a/x", 11)
        self.put(".tool/data/b/x", 11)
        a = self.go()[-1]
        self.assertIn("~/.tool", a["places"])
        base["1-projects.json"]["build_folders"] = [{"name": "my-output", "made_by": "Me"}]
        base["2-fixed.json"]["kinds"] = [{"id": "mine", "name": "Mine", "places": [
            {"name": "x", "path": p, "paths": [{"path": "."}]} for p in ("~/.tool/*", "~/.tool/data/*", "~/.newtool")]}]
        base["3-everything-else.json"]["skip"] = [{"name": "x", "path": "~/.claude", "paths": [{"path": "."}]}]
        for n, v in base.items():
            put(n, v)
        s = self.go()[-1]
        self.assertEqual(set(s["places"]), {"~/.newtool", "~/.tool/data/a", "~/.tool/data/b"})
        self.assertEqual(set(s["projects"]["~/work/app"]["parts"]), {"my-output"})
        self.assertTrue(s["lists"]["projects"] != a["lists"]["projects"] and s["lists"]["places"] != a["lists"]["places"])
        one = lambda id="x", **place: {"kinds": [{"id": id, "name": "X", "places": [place] if place else []}]}
        for bad in ("{", "{}", one(name="x", path="~/*"), one(name="x", path="~/a/*/b"), one(name="x", path="Library"),
                    one(path="~/a"), one(name="x"), one("other"), one(name="x", path="~/a", paths=[{"name": "y", "path": "b/c"}]),
                    one(name="x", path="~/a", paths=[{"path": "."}, {"name": "y", "path": "b"}]),
                    one(name="x", path="~/a", if_deleted="lost", paths=[{"name": "y", "path": "b"}]),
                    one(name="x", path="~/a", paths=[{"name": "y", "path": "b", "item_names": "z"}])):
            put("2-fixed.json", bad)
            r = subprocess.run([sys.executable, TOOL, "measure"], capture_output=True, text=True, env=self.env)
            self.assertIn("ValueError: ~/.config/devrun/places/2-fixed.json: ", r.stderr.splitlines()[-1], bad)
        self.assertEqual(json.loads(self.hist.read_text().splitlines()[-1])["places"], s["places"])  # the last good one stays

    def test_a_place_with_paths_is_measured_item_by_item(self):
        own = self.home / ".config/devrun/places"
        own.mkdir()
        self.put(".tool/data/x", 11)
        self.put(".tool/unlisted/x", 12)
        (own / "2-fixed.json").write_text(json.dumps({"kinds": [{"id": "mine", "name": "Mine", "places": [
            {"name": "Tool", "path": "~/.tool", "paths": [{"name": "Its data", "path": "data"}]}]}]}))
        s = self.go()[-1]
        self.assertEqual({p for p in s["places"] if "tool/" in p}, {"~/.tool/data", "~/.tool/unlisted"})  # nothing is lost
        out = subprocess.run([sys.executable, "-c", "import json, diskwatch as d; print(json.dumps(d.covers()['found']['mine']))"],
                             check=True, capture_output=True, text=True, cwd=ROOT, env=self.env).stdout
        self.assertEqual({x["path"]: x.get("name") for x in json.loads(out)}, {"~/.tool/data": "Its data", "~/.tool/unlisted": None})

    def test_if_deleted_must_be_a_known_value(self):
        import diskwatch as d
        l = d.lists()
        known = {v["id"] for v in l["if_deleted"]["values"]}
        for x in d.declared(l):  # only the paths of a place say it
            self.assertTrue(x["paths"], x["path"])
        own = self.home / ".config/devrun/places"
        own.mkdir()
        (own / "2-fixed.json").write_text(json.dumps({"kinds": [{"id": "mine", "name": "Mine", "places": [
            {"name": "x", "path": "~/.tool", "paths": [{"name": "y", "path": "z", "if_deleted": "whatever"}]}]}]}))
        r = subprocess.run([sys.executable, TOOL, "measure"], capture_output=True, text=True, env=self.env)
        self.assertIn("if_deleted is not in 0-if-deleted.json: whatever", r.stderr)

    def test_the_code_names_no_place(self):
        """What is looked for is written only in places/."""
        import diskwatch as d
        l = d.lists()
        own = d.read_list("devrun")
        rows = d.declared(l) + l["rest"]["places"] + l["rest"]["skip"] + own["shared"] + own["removable"]
        words = {x["path"] for x in rows} | {x["path"] + "/" + y["path"] for x in rows for y in x.get("paths", [])}
        words |= {n for n in d.build_names(l) if n not in ("build", "dist", "out", "target")} | set(l["projects"]["worktrees"])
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
