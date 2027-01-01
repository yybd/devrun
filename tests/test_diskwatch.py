import json, os, re, subprocess, sys, tempfile, time, unittest, urllib.error, urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["DEVRUN_HOME"] = tempfile.mkdtemp()  # the tests never read the instructions of this computer
TOOL = ROOT / "diskwatch.py"
PORT = 17321


def row(path, **k):
    """An instruction, with every field."""
    return {"path": path, "area": "npm", "name": "x", "tool": "npm", "if_deleted": "lost", "why": "x", **k}


def mine(*rows, off=()):
    return {"instructions": list(rows), "off": list(off)}


def words(path, **k):
    """The same, as it is written after diskwatch add."""
    return [path, *(w for f in ("area", "name", "tool", "if_deleted", "why") for w in ("--" + f.replace("_", "-"), row(path, **k)[f]))]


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
        self.put("work/app/keys/build/secret", 11)
        c = self.home / ".config/devrun/config.json"
        c.parent.mkdir(parents=True)
        c.write_text(json.dumps({"projects": ["~/work/app"], "exclude": ["~/work/app/keys"], "port": PORT}))
        self.mine = self.home / ".config/devrun/my-instructions.json"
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

    def test_measures_items_projects_and_worktrees(self):
        s = self.go()[-1]
        self.assertEqual(list(s["projects"]), ["~/work/app"])  # the excluded folder is not there
        self.assertAlmostEqual(s["projects"]["~/work/app"]["bytes"] / 1e6, 26, delta=.5)
        self.assertAlmostEqual(s["projects"]["~/work/app"]["worktrees"] / 1e6, 14, delta=.5)
        self.assertEqual(set(s["items"]), {"~/.cache/uv", "~/.claude/projects"})  # what no list declares is not measured
        self.assertEqual(s["projects"]["~/work/app"]["count"], 2)
        self.assertEqual(set(s["projects"]["~/work/app"]["items"]), {"target", ".claude/worktrees/w/target"})
        self.assertNotIn(str(self.home), json.dumps(s))

    def test_a_size_is_what_deleting_would_free(self):
        """A place that files share is counted for who would free it, and for nobody when a file outside uses it too."""
        import diskwatch as d
        clone = lambda a, b: subprocess.run(["cp", "-c", self.home / a, self.home / b], check=True)
        first, second, uv = "work/app/target/", "work/app/.claude/worktrees/w/target/", ".cache/uv/"
        clone(first + "x", first + "twin")  # twice in one folder: 12, once
        self.put(first + "both", 20)
        clone(first + "both", second + "both")  # in two folders of one project
        self.put(first + "kinds", 30)
        clone(first + "kinds", uv + "kinds")  # in two items
        self.put(uv + "out", 40)
        clone(uv + "out", "kept")  # also outside the catalog
        self.put(uv + "names", 50)
        os.link(self.home / uv / "names", self.home / uv / "names2")
        self.put(uv + "link", 60)
        os.link(self.home / uv / "link", self.home / "kept2")
        with open(self.home / second / "both", "r+b") as f:  # a part that is not shared any more
            f.write(os.urandom(5 * 2 ** 20))
        mb = lambda n: round(n / 1e6)
        s = self.go()[-1]
        p = s["projects"]["~/work/app"]
        self.assertEqual({k: mb(n) for k, n in p["items"].items()}, {"target": 17, ".claude/worktrees/w/target": 19})
        self.assertEqual(mb(p["bytes"]), 51)
        self.assertEqual(mb(s["build"]["target"]), 51)
        self.assertEqual(mb(s["items"]["~/.cache/uv"]), 61)
        self.assertEqual([(mb(n), *at) for n, *at in s["shared"]], [(30, "{project}/target", "~/.cache/uv")])
        self.assertNotIn("kept", json.dumps(s))  # nothing of what is outside
        l = d.lists(mine=mine())
        t = d.totals(s, l, d.lookup(d.declared(l)))
        self.assertEqual({e: mb(n) for e, n in t["totals"].items()}, {"projects": 51, "tools": 11, "system": 61})
        self.assertEqual((mb(t["all"]), mb(t["back"])), (51 + 11 + 61 + 30, 51 + 61 + 30))

    def test_your_instructions_are_added_to_the_public_ones(self):
        import diskwatch as d
        app = "~/Library/Application Support/Claude/"
        self.put("Library/Application Support/Tool/x", 12)
        self.put("Library/Application Support/Claude/scratch-workspaces/x", 11)
        self.put("Library/Application Support/Claude/simulator-builds/x", 13)
        self.put("work/app/renders/x", 15)
        self.tool("areas", "--add", "My tool")
        self.tool("tools", "--add", "Rust")
        self.tool("add", *words("~/Library/Application Support/Tool", area="My tool", tool="Rust"))
        self.tool("add", *words("{project}/renders", tool="unknown"))
        self.assertEqual(json.loads(self.mine.read_text())["instructions"],  # in the order of the paths, and with every field
                         [row("{project}/renders", tool="unknown"), row("~/Library/Application Support/Tool", area="My tool", tool="Rust")])
        for bad in ("~/.cache/uv", "~/.cache", "~/Library/Application Support", "~/missing", "~", "~/work/app", "{project}/dist", "{project}/../x"):
            self.assertIn("diskwatch: ", self.tool("add", *words(bad), ok=False), bad)
        self.tool("add", *words("~/.undeclared", if_deleted="z"), ok=False)
        self.put(".ssh/x", 1)
        self.assertIn("diskwatch: never enters: ~/.ssh", self.tool("add", *words("~/.ssh"), ok=False))
        for x in (app + "simulator-builds", "Claude Code", "~/.cache/uv", "{project}/target"):  # one path, or an area by its name
            self.tool("off", x)
        self.tool("on", "~/.cache/uv")
        self.tool("off", "~/nothing", ok=False)
        s = self.go()[-1]
        self.assertEqual(set(s["items"]), {"~/.cache/uv", "~/Library/Application Support/Tool", app + "scratch-workspaces"})
        self.assertAlmostEqual(s["items"]["~/Library/Application Support/Tool"] / 1e6, 12, delta=.5)
        self.assertEqual(set(s["projects"]["~/work/app"]["items"]), {"renders"})  # target is turned off
        l = d.lists(mine=json.loads(self.mine.read_text()), my_area_names={"values": ["My tool"]}, my_tool_names={"values": ["Rust"]})
        t = d.totals(s, l, d.lookup(d.declared(l)))
        cats, by_tool, by_deleted = t["totals"], t["by_tool"], t["by_deleted"]
        self.assertAlmostEqual(cats["tools"] / 1e6, 23, delta=1)
        self.assertAlmostEqual(cats["system"] / 1e6, 11, delta=.5)  # .cache is a folder all tools share
        self.assertAlmostEqual(by_tool['Claude desktop app']["tools"] / 1e6, 11, delta=.5)
        self.assertAlmostEqual(by_tool['Rust']["tools"] / 1e6, 12, delta=.5)
        self.assertAlmostEqual(by_tool['unknown']["projects"] / 1e6, 15, delta=.5)
        for by in (by_tool, by_deleted, t["by_area"]):  # each divides the same whole, when nothing is shared
            self.assertEqual(sum(x["all"] for x in by.values()), t["all"])
            self.assertEqual(sum(n for x in by.values() for e, n in x.items() if e != "all"), sum(cats.values()))
        self.assertAlmostEqual(by_deleted["lost"]["projects"] / 1e6, 15, delta=.5)
        self.assertIn("1-instructions.json", self.tool("share", "{project}/renders"))
        self.tool("drop", "{project}/renders")
        self.assertEqual(len(json.loads(self.mine.read_text())["instructions"]), 1)

    def test_every_field_is_needed_and_none_is_filled_in(self):
        self.assertIn("missing: area, name, tool, if_deleted, why", self.tool("add", "~/.undeclared", ok=False))
        for k in ("area", "name", "tool", "if_deleted", "why"):
            self.assertIn(f"missing: {k}", self.tool("add", *words("~/.undeclared", **{k: " "}), ok=False))
        self.assertFalse(self.mine.exists())

    def catalog(self):
        c = json.loads((self.home / "DevRuns/catalog.json").read_text())
        return {y["path"]: {**y, "area": x["name"], "environment": e} for e in ("projects", "tools", "system") for x in c[e] for y in x["items"]}

    def test_the_catalog_is_made_from_the_instructions_and_the_disk(self):
        import diskwatch as d
        import shutil
        self.tool("measure")
        c = self.catalog()
        self.assertEqual(set(c), {"{project}/target", "~/.cache/uv", "~/.claude/projects"})  # and nothing of what has no instruction
        rows = {x["path"]: x for x in d.read_list("book")["instructions"]}
        for p, x in c.items():
            self.assertEqual({k: x[k] for k in d.FIELDS}, rows[p])  # the fields are copied as they are
        before = (self.home / "DevRuns/catalog.json").read_text().split('"projects"')[1]
        self.tool("measure")
        self.assertEqual((self.home / "DevRuns/catalog.json").read_text().split('"projects"')[1], before)  # the same disk gives the same catalog
        shutil.rmtree(self.home / ".cache/uv")  # deleted from the computer: out of the catalog, and the instruction stays
        s = self.go()[-1]
        self.assertEqual(set(self.catalog()), {"{project}/target", "~/.claude/projects"})
        self.assertNotIn("~/.cache/uv", s["items"])
        self.put(".cache/uv/x", 11)
        self.tool("measure")
        self.assertIn("~/.cache/uv", self.catalog())
        self.tool("add", *words("~/.undeclared"))  # every change makes it again
        self.assertEqual(self.catalog()["~/.undeclared"]["mine"], True)
        self.tool("off", "~/.cache/uv")
        self.assertNotIn("~/.cache/uv", self.catalog())
        self.tool("drop", "~/.undeclared")
        self.assertNotIn("~/.undeclared", self.catalog())

    def test_a_file_is_declared_in_one_place_only(self):
        """In all the files together, also when the same file is written another way."""
        import diskwatch as d
        home = d.HOME
        (home / ".cache").mkdir(exist_ok=True)
        if not (home / "link").exists():
            (home / "link").symlink_to(home / ".cache")
        d.lists(mine=mine(row("~/.x/y"), row("{project}/renders")))
        for p, why in (("~/.cache/uv", "already declared in .*1-instructions.json"), ("~/.CACHE/Uv", "already declared"), ("~/link/uv", "already declared"),
                       (str(home / ".cache/uv"), "already declared"), ("~/.cache/uv/x", "inside another"), ("~/.npm", "inside another"),
                       ("{project}/Target", "already declared"), ("{project}/app/target", "already declared"), ("{project}/apple", "inside another"),
                       ("{project}/app/target/x", "inside another"), ("~/.ssh", "never enters"), ("~/.SSH/keys", "never enters"), ("~/.local", "never enters")):
            with self.assertRaisesRegex(ValueError, "my-instructions.json: .*" + why + ".*diskwatch drop", msg=p):
                d.lists(mine=mine(row(p)))
        with self.assertRaisesRegex(ValueError, "already declared in .*my-instructions.json"):
            d.lists(mine=mine(row("~/.x/y"), row("~/.X/y")))
        for k in ("area", "tool"):  # only a name from the list, as it is written there
            with self.assertRaisesRegex(ValueError, f"needs an? {k} from 0-{k}s.json or my-{k}s.json"):
                d.lists(mine=mine(row("~/.x/y", **{k: "OLLAMA"})))

    def test_a_double_declaration_stops_the_measurement_and_can_be_taken_out(self):
        self.mine.write_text(json.dumps(mine(row("~/.cache/uv"))))
        self.assertIn("already declared", self.tool("measure", ok=False))
        self.tool("drop", "~/.cache/uv")
        self.tool("measure")
        self.mine.write_text(json.dumps(mine(row("~/work/app/data"))))
        self.assertIn("overlaps a projects folder", self.tool("accept", ok=False))

    def test_a_file_edited_by_hand_is_refused_until_accepted(self):
        import diskwatch as d
        self.tool("add", *words("~/.undeclared"))
        self.tool("measure")
        c = json.loads(self.mine.read_text())
        c["instructions"][0]["tool"] = "Cargo"
        self.mine.write_text(json.dumps(c))
        for a in (["measure"], ["off", "~/.undeclared/x"]):
            self.assertIn("diskwatch accept", self.tool(*a, ok=False))
        self.mine.write_text(json.dumps(c, indent=4))
        self.assertIn("my-instructions.json: changed by hand", self.tool("measure", ok=False))
        self.assertIn("Accepted: ~/.config", self.tool("accept"))
        self.assertEqual(self.mine.read_text(), d.layout(c))  # laid out like every other
        self.tool("measure")
        self.assertIn("accepted already", self.tool("accept"))
        c["instructions"].append(row("~/.undeclared"))
        self.mine.write_text(json.dumps(c))
        self.assertIn("already declared", self.tool("accept", ok=False))
        self.mine.write_text('{"instructions": [], "instructions": [], "off": []}')
        self.assertIn("written twice", self.tool("accept", ok=False))
        d.lists(mine=mine())  # the public files, as they are in this project, are accepted

    def test_adding_to_an_area_and_to_the_public_instructions(self):
        import shutil
        for n in ("a", "b"):
            self.put(f".new/{n}/x", 1)
        self.assertIn('diskwatch areas --add "New tool"', self.tool("add", *words("~/.new/a", area="New tool"), ok=False))
        self.tool("areas", "--add", "New tool")
        self.tool("add", *words("~/.new/a", area="New tool"))
        self.tool("add", *words("~/.new/b", area="new TOOL", tool="NPM"))  # a name that is known is written as it is
        self.assertEqual([(x["area"], x["tool"]) for x in json.loads(self.mine.read_text())["instructions"]], [("New tool", "npm"), ("New tool", "npm")])
        c = json.loads((self.home / "DevRuns/catalog.json").read_text())
        self.assertEqual([(x["path"], len(x["items"])) for x in c["tools"] if x["name"] == "New tool"], [("~/.new", 2)])
        tool = self.home / "copy"
        shutil.copytree(ROOT, tool, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        go = lambda *a: subprocess.run([sys.executable, tool / "diskwatch.py", *a], capture_output=True, text=True, env=self.env)
        self.put("Library/Caches/some-tool/x", 1)
        self.assertIn("It is in the catalog", go("add", *words("~/Library/Caches/some-tool"), "--public").stdout)
        self.assertIn("not on this computer now", go("add", *words("~/.a-tool/cache"), "--public").stdout)
        book = lambda: {x["path"] for x in json.loads((tool / "instructions/1-instructions.json").read_text())["instructions"]}
        self.assertLessEqual({"~/Library/Caches/some-tool", "~/.a-tool/cache"}, book())
        self.assertIn("~/.a-tool/cache", (tool / "docs/rulebook.he.md").read_text())
        self.assertEqual(go("measure").returncode, 0)
        self.assertIn("already measured", go("add", *words("~/Library/Caches/some-tool")).stderr)
        self.assertEqual(go("drop", "~/.a-tool/cache", "--public").returncode, 0)
        self.assertNotIn("~/.a-tool/cache", book())
        self.assertIn("has no instruction", go("drop", "~/.cache/uv", "--public").stderr)  # devrun points to it

    def test_areas_and_tools_are_closed_lists(self):
        import shutil
        import diskwatch as d
        for k, name in d.NAMED.items():
            own = self.home / f".config/devrun/my-{name}.json"
            values = lambda: json.loads(own.read_text())["values"]
            self.tool(name, "--add", "Videos")
            self.assertEqual(values(), ["Videos"])
            for again in ("Videos", "videos", "NPM", " "):
                self.tool(name, "--add", again, ok=False)
            self.tool(name, "--add", "סרטונים", ok=k == "area")  # your areas in any language, the tools in English
            if k == "area":
                self.tool(name, "--drop", "סרטונים")
            self.tool("add", *words("~/.undeclared", **{k: "VIDEOS"}))  # written as it is in the list
            self.assertEqual(json.loads(self.mine.read_text())["instructions"][0][k], "Videos")
            self.assertIn("in use: Videos (~/.undeclared)", self.tool(name, "--drop", "Videos", ok=False))
            self.assertRegex(self.tool(name), r"1  Videos  \(yours\)")
            self.tool("drop", "~/.undeclared")
            self.tool(name, "--drop", "Videos")
            self.assertEqual(values(), [])
            self.assertIn("not in", self.tool(name, "--drop", "npm", ok=False))  # a public one is not taken out of yours
        tool = self.home / "copy"
        shutil.copytree(ROOT, tool, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        go = lambda *a: subprocess.run([sys.executable, tool / "diskwatch.py", *a], capture_output=True, text=True, env=self.env)
        self.tool("areas", "--add", "Shared")
        self.tool("add", *words("~/.undeclared", area="Shared"))
        self.assertIn("Shared is in your list of areas only", self.tool("share", "~/.undeclared"))
        self.assertIn("not in the list of areas", go("add", *words("~/.a-tool/b", area="Shared"), "--public").stderr)  # a public one names only public names
        self.assertEqual(go("areas", "--add", "Shared", "--public").returncode, 0)  # a name of yours can become public
        self.assertEqual(go("add", *words("~/.a-tool/b", area="Shared"), "--public").returncode, 0)
        self.assertEqual(go("areas", "--drop", "Shared").returncode, 0)  # the public one holds your instruction now
        self.assertIn("in use", go("areas", "--drop", "Shared", "--public").stderr)
        self.assertNotEqual(go("tools", "--drop", "unknown", "--public").returncode, 0)
        with self.assertRaisesRegex(ValueError, "unknown must stay"):
            d.check_tools({"values": ["npm"]})

    def test_english_is_the_source_and_the_hebrew_follows_it(self):
        import copy, shutil
        import diskwatch as d
        l = d.lists()
        self.assertEqual(d.untranslated(l), [])
        b = copy.deepcopy(l["book"])
        b["instructions"][0]["why"], path = "Another reason", b["instructions"][0]["path"]
        new = d.lists(book=b)
        self.assertEqual(d.untranslated(new), [(path, "the English changed")])
        self.assertEqual(d.text(new, "instructions", path, b["instructions"][0])["why"], "Another reason")  # an old translation is not shown
        for k in ("name", "why"):
            with self.assertRaisesRegex(ValueError, "in English"):
                d.check_instructions([row("~/.x/y", **{k: "עברית"})], True)
            with self.assertRaisesRegex(ValueError, "is a text"):
                d.check_instructions([row("~/.x/y", **{k: {"en": "a", "he": "b"}})])
        d.check_instructions([row("~/.x/y", name="עברית", why="עברית")])  # yours, in any language
        for bad in ({"path": "~/.x"}, {"of": "1", "name": "א", "why": "א", "if_deleted": "lost"}):  # texts only
            with self.assertRaises(ValueError):
                d.check_hebrew({"about": "x", "areas": {}, "instructions": {"~/.x": bad}, "never": {}})
        tool = self.home / "copy"
        shutil.copytree(ROOT, tool, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        go = lambda *a: subprocess.run([sys.executable, tool / "diskwatch.py", *a], capture_output=True, text=True, env=self.env)
        self.assertIn("in English", go("add", *words("~/.a-tool/b", why="סיבה"), "--public").stderr)
        self.assertNotEqual(go("translate", "~/.a-tool/b", "--name", "א", "--why", "ב").returncode, 0)  # not in the source
        self.assertEqual(go("add", *words("~/.a-tool/b"), "--public").returncode, 0)
        self.assertEqual(go("translate").stdout, "~/.a-tool/b: not translated\n")
        self.assertIn("needed: --name and --why", go("translate", "~/.a-tool/b", "--name", "א").stderr)
        self.assertEqual(go("translate", "~/.a-tool/b", "--name", "שם", "--why", "סיבה").returncode, 0)
        self.assertIn("follows the English", go("translate").stdout)
        self.assertRegex((tool / "docs/rulebook.he.md").read_text(), "a-tool/b.*סיבה")
        self.assertEqual(go("drop", "~/.a-tool/b", "--public").returncode, 0)
        self.assertIn("follows the English", go("translate").stdout)  # it left the translation too

    def test_the_files_and_the_rulebook_are_written_by_the_tool(self):
        import diskwatch as d
        for which in ("area_names", "tool_names", "hebrew", "environments", "book", "devrun", "find"):
            self.assertEqual(d.layout(d.read_list(which)), d.list_file(which).read_text(), which)
        self.assertEqual(d.in_order(d.read_list("book")), d.read_list("book"))
        for lang, p in d.BOOK_PAGES.items():
            self.assertEqual(d.book_page(d.lists(mine=mine(row("~/.x/y"))), lang), p.read_text())  # only the public ones are in it

    def test_find_offers_and_adds_nothing(self):
        subprocess.run(["git", "init", "-q", self.home / "work/site"], check=True)
        (self.home / "work/site/.gitignore").write_text("renders/\nnode_modules/\nios/\n")
        for rel, mb in (("work/site/renders/x", 11), ("work/site/node_modules/x", 11), ("work/site/ios/build/x", 11), ("work/site/ios/other", 12),
                        (".gemini/tmp/x", 11), (".gemini/new/x", 13), (".ssh/x", 11)):
            self.put(rel, mb)
        self.put("work/app/.claude/worktrees/w/big", 20)  # source code, and not offered
        (self.home / "work/app/.git/HEAD").write_text("ref: refs/heads/main")
        c = self.home / ".config/devrun/config.json"
        c.write_text(json.dumps({"projects": ["~/work/app", "~/work/site"]}))
        out = self.tool("find", "--least", "10")
        self.assertEqual(set(re.findall(r"(?:yours|check)  (\S+)", out)), {"~/.undeclared", "~/.gemini/new", "{project}/renders", "{project}/ios"})
        self.assertRegex(out, r"yours  \{project\}/renders")
        self.assertRegex(out, r"check  ~/.gemini/new")
        self.assertRegex(out, r"0\.0 GB .*ios")  # without the build folder in it
        self.assertFalse(self.mine.exists())

    def test_the_projects_are_a_list_and_nothing_looks_for_others(self):
        import shutil
        config = self.home / ".config/devrun/config.json"
        paths = lambda: list(self.go()[-1]["projects"])
        self.put("work/other/target/x", 12)
        (self.home / "work/other/.git").mkdir()
        self.assertEqual(paths(), ["~/work/app"])  # a project that is not in the list is not measured
        shutil.move(self.home / "work/app", self.home / "moved")
        self.assertEqual(paths(), [])
        self.assertEqual(self.catalog().get("{project}/target"), None)
        config.write_text(json.dumps({"projects": ["~/moved"], "exclude": ["~/moved/keys"]}))
        self.assertEqual(paths(), ["~/moved"])  # the base was changed, and the same instructions fit
        self.assertIn("{project}/target", self.catalog())
        config.unlink()
        self.assertEqual(paths(), [])  # without a list there are no projects

    def test_a_scan_offers_projects_and_saves_what_was_approved(self):
        import pty
        (self.home / "work/app/.claude/inner/.git").mkdir(parents=True)  # inside a project, so not one of its own
        (self.home / "work/group/b/.git").mkdir(parents=True)
        self.put("work/group/dist/x", 1)  # a folder that holds a project is not one
        self.put("work/plain/src/build/x", 1)
        self.put("work/plain/src/node_modules/x", 1)
        (self.home / "work/notes").mkdir()
        config = self.home / ".config/devrun/config.json"
        config.write_text(json.dumps({"projects": [], "exclude": [], "at": "03:30"}))
        before = config.read_text()
        out = self.tool("projects", "~/work")
        self.assertEqual(re.findall(r"^ +\d+  (\S+)", out, re.M), ["~/work/app", "~/work/group/b", "~/work/plain/src"])
        self.assertIn("~/work/plain/src  (no git)", out)
        self.assertEqual(config.read_text(), before)  # nobody approved
        for answer, want in (("n", []), ("2", ["~/work/app", "~/work/plain/src"]), ("", ["~/work/app", "~/work/plain/src", "~/work/group/b"])):
            a, b = pty.openpty()
            os.write(a, answer.encode() + b"\n")
            subprocess.run([sys.executable, TOOL, "projects", "~/work"], stdin=b, check=True, capture_output=True, env=self.env)
            os.close(a), os.close(b)
            self.assertEqual(json.loads(config.read_text())["projects"], want)

    def test_every_public_instruction_has_a_source(self):
        """And nothing stays in the sources after its instruction was taken out."""
        import diskwatch as d
        book = sorted(x["path"] for x in d.read_list("book")["instructions"])
        for f in ("sources.md", "sources.he.md"):
            rows = [x.split(" | ") for x in (ROOT / "docs" / f).read_text().splitlines() if x.startswith("| ") and "`" in x]
            self.assertEqual(sorted(p for r in rows for p in re.findall("`([^`]+)`", r[0])), book, f)
            self.assertTrue(all(re.search(r"\]\(https://|: .*`", r[1]) for r in rows), f)

    def test_an_item_is_never_inside_another(self):
        import diskwatch as d
        rows = [x["path"] for x in d.lists(mine=mine())["rows"]]
        self.assertEqual([(p, q) for p in rows for q in rows if q.startswith(p + "/")], [])

    def test_devrun_points_to_instructions(self):
        import diskwatch as d
        own = d.read_list("devrun")
        self.assertLessEqual({x["path"] for x in own["shared"] + own["removable"]}, {x["path"] for x in d.declared(d.lists(mine=mine()))})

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

            def measured():
                """The page's data, once the measurement that runs now has ended."""
                for _ in range(300):
                    d = json.loads(ask("/data")[1])
                    if not d["measuring"]:
                        return d
                    time.sleep(.1)
                self.fail("still measuring after 30 seconds")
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
            self.assertIn(("~/.cache/uv", "uv"), [(x["path"], x["tool"]) for x in d["covers"]["found"]])
            self.assertEqual(ask("/data", Host="evil.example")[0], 403)
            self.assertEqual(ask("/../devrun.py")[0], 404)
            self.assertEqual(ask("/measure", "POST")[0], 403)
            self.assertEqual(ask("/measure", "POST", **{"X-Diskwatch": "1"})[0], 202)
            d = measured()
            self.assertEqual((d["measuring"], d["error"]), (False, ""))

            self.put("more/site/node_modules/x", 11)
            send = lambda **c: ask("/config", "POST", json.dumps({"exclude": [], "at": "04:15", "times": 2, **c}).encode(), **{"X-Diskwatch": "1"})[0]
            self.assertEqual(ask("/config", "POST", b"{}")[0], 403)
            scan = lambda path: ask("/scan", "POST", json.dumps({"path": path}).encode(), **{"X-Diskwatch": "1"})
            self.assertEqual(json.loads(scan("~/more")[1]), {"projects": ["~/more/site"]})
            self.assertEqual((scan("~/missing")[0], scan("/")[0], ask("/scan", "POST", b"{}", **{"X-Diskwatch": "1"})[0]), (400, 400, 400))
            self.assertEqual(json.loads((self.home / ".config/devrun/config.json").read_text())["projects"], ["~/work/app"])  # a scan saves nothing
            for bad in (["~/missing"], ["/"], [str(self.home)], ["relative"], ["~/work"]):
                self.assertEqual(send(projects=bad), 400, bad)
            self.assertEqual(send(projects=["~/work/app"], at="25:00"), 400)
            for bad in (0, 3, "2", True, None):
                self.assertEqual(send(projects=["~/work/app"], times=bad), 400, bad)
            self.assertEqual(send(projects=["~/work/app", "~/more/site", "~/work/app/", "~/more/site/node_modules"], exclude=["~/work/app/keys"]), 200)
            c = json.loads((self.home / ".config/devrun/config.json").read_text())
            self.assertEqual(c, {"projects": ["~/work/app", "~/more/site"], "exclude": ["~/work/app/keys"], "port": PORT, "at": "04:15", "times": 2})
            d = measured()
            self.assertEqual((d["at"], d["times"], d["hours"]), ("04:15", 2, ["04:15", "16:15"]))
            self.assertEqual(set(d["now"]["projects"]), {"~/work/app", "~/more/site"})

            self.put("tools/x", 11)
            self.assertEqual(send(projects=["~/work/app"]), 200)
            change = lambda **c: ask("/instructions", "POST", json.dumps(c).encode(), **{"X-Diskwatch": "1"})[0]
            self.assertEqual(ask("/instructions", "POST", b"{}")[0], 403)
            for bad in (row("~/.cache/uv"), row("~/tools", if_deleted="z"), row("~/tools", why=""), row(None), row("~/.claude/projects/a"), row("~/work/app"), row("~/missing"), row("~"), "~/tools"):
                self.assertEqual(change(add=bad), 400, bad)
            for bad in ({}, {"drop": "~/tools"}, {"off": 3}, {"off": "~/nothing"}, {"on": "~/.cache/uv"}, {"off": "~/.cache/uv", "on": "~/.cache/uv"}, {"instead": "~/tools"},
                        {"add": row("~/tools"), "instead": "~/nothing"}, {"add": row("~/tools"), "keep": []}):
                self.assertEqual(change(**bad), 400, bad)
            self.assertFalse(self.mine.exists())
            self.assertEqual((change(add=row("~/tools")), change(off="~/.cache/uv"), change(off="{project}/target")), (200, 200, 200))
            self.assertEqual(change(add=row("~/tools")), 400)  # it is there already
            self.assertEqual(change(add=row("~/tools", why=""), instead="~/tools"), 400)  # an edit that is refused changes nothing
            self.assertEqual(change(add=row("~/tools", why="Made again"), instead="~/tools"), 200)
            self.assertEqual((change(area={"add": "Mine"}), change(area={"add": "npm"}), change(area={"drop": "npm"}), change(tool={"put": "x"}), change(tool="x")), (200, 400, 400, 400, 400))
            self.assertEqual((change(add=row("~/tools", area="Mine", why="Made again"), instead="~/tools"), change(area={"drop": "Mine"})), (200, 400))
            self.put("other/x", 11)
            self.assertEqual((change(add=row("~/other")), change(drop="~/other"), change(on="{project}/target")), (200, 200, 200))
            self.assertTrue((self.home / "other/x").exists())
            self.assertEqual(send(projects=["~/work/app"]), 200)  # the settings do not touch the instructions
            m = json.loads(self.mine.read_text())
            self.assertEqual(([(x["path"], x["why"]) for x in m["instructions"]], m["off"]), ([("~/tools", "Made again")], ["~/.cache/uv"]))
            d = measured()
            self.assertEqual({x["path"]: x["tool"] for x in d["covers"]["found"]}, {"~/tools": "npm", "~/.claude/projects": "Claude Code"})
            self.assertEqual(set(d["now"]["items"]), {"~/tools", "~/.claude/projects"})
        finally:
            p.terminate()
            p.wait()
            p.stdout.close()

    def test_the_docs_name_every_file_word_and_command(self):
        """The docs explain the format; what is declared is read in the rulebook."""
        import diskwatch as d
        l = d.lists()
        fields = {*d.FIELDS, "instructions", "never", "keep", "remove_with", "off"}
        for name in ("docs/instructions.md", "docs/instructions.he.md"):
            text = (ROOT / name).read_text()
            for w in [*d.LISTS.values(), *d.YOURS.values(), *(v["id"] for v in l["if_deleted"]["values"]), *fields]:
                self.assertTrue(re.search(r"(?<![\w.])" + re.escape(w) + r"\b", text), f"{w} is missing from {name}")
            for c in ("projects", "find", "add", "drop", "off", "on", "share", "accept", "areas", "tools", "translate"):
                self.assertIn(f"diskwatch {c}", text, name)
        for name in ("README.md", "README.he.md"):
            text = (ROOT / name).read_text()
            for c in ("install", "uninstall", "open", "find"):
                self.assertIn(f"diskwatch {c}", text, name)
            self.assertIn("docs/instructions", text)
        for f in ROOT.glob("**/*.md"):  # no link to a file that is not there
            for link in re.findall(r"\]\((?!http|#)([^)#]+)", f.read_text()):
                self.assertTrue((f.parent / link).exists(), f"{link} in {f.name}")

    def test_the_lists_are_read_from_the_files(self):
        import shutil
        tool = self.home / "copy"
        shutil.copytree(ROOT, tool, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        own = tool / "instructions"
        go = lambda *a: subprocess.run([sys.executable, tool / "diskwatch.py", *(a or ["measure"])], capture_output=True, text=True, env=self.env)

        def put(name, value):
            (own / name).write_text(value if isinstance(value, str) else json.dumps(value))

        def one(*rows, **k):
            return {"about": "x", "instructions": list(rows), "never": [{"path": "~/.keys", "why": "x"}], **k}
        self.put("work/app/my-output/x", 15)
        self.put("work/app/deep/my/output/x", 16)
        self.put("work/app/output/x", 16)
        self.put(".tool/data-a/x", 11)
        self.put(".tool/data-b/x", 12)
        self.put(".tool/unlisted/x", 11)
        go()
        a = json.loads(self.hist.read_text())
        self.assertFalse([p for p in a["items"] if "tool" in p])
        put("1-instructions.json", one(row("{project}/my-output"), row("{project}/my/output"), row("~/.tool/data-a"), row("~/.tool/data-b", tool="Cargo"), row("~/.cache/uv")))
        devrun = json.loads((own / "2-devrun.json").read_text())
        put("2-devrun.json", {**devrun, "removable": [], "shared": []})
        self.assertIn("not accepted yet", go().stderr)
        self.assertEqual(go("accept").returncode, 0)
        go()
        s = json.loads(self.hist.read_text())
        self.assertEqual(set(s["items"]), {"~/.tool/data-a", "~/.tool/data-b", "~/.cache/uv"})
        self.assertEqual(set(s["projects"]["~/work/app"]["items"]), {"my-output", "deep/my/output"})
        self.assertEqual({p: x["environment"] for p, x in self.catalog().items()}, {"{project}/my-output": "projects", "{project}/my/output": "projects",
                                                                                  "~/.tool/data-a": "tools", "~/.tool/data-b": "tools", "~/.cache/uv": "system"})
        self.assertTrue(s["lists"]["projects"] != a["lists"]["projects"] and s["lists"]["items"] != a["lists"]["items"])
        y = row("~/.tool/b")
        bads = [one({**y, "path": p}) for p in ("~/a/*", "~/a/data-*", "~/a/./b", "~/a/../b", "~/a/", "~", "", "Library", "{project}", "{project}/a*", "{project}/../x", "{other}/x", "~/{other}/x", "~/{project}/x", "{project}/{other}", "{project}/{project}/x", "/x/{user_cache}/y", "~/a{", None, "~/.keys/a")]
        bads += [one({**y, k: v}) for k in ("area", "name", "tool", "why") for v in ("", None, {"en": "x"})] + [one({k: v for k, v in y.items() if k != w}) for w in y]
        for bad in ("{", "{}", one(y, y), one({**y, "extra": 1}), one({**y, "if_deleted": "z"}), one(y, never=[{"path": "~/.keys"}]), one(y, instructions="x"), one(y, row("~/.tool/c", tool="JS")), *bads):
            put("1-instructions.json", bad)
            r = go()
            self.assertIn("ValueError: ~/copy/instructions/1-instructions.json: ", r.stderr.splitlines()[-1], bad)
        self.assertEqual(json.loads(self.hist.read_text().splitlines()[-1])["items"], s["items"])  # the last good one stays

    def test_a_mistake_in_your_instructions_names_the_file(self):
        for bad in ("{", "{}", *(json.dumps(x) for x in (mine(row("~/a/b", tool="NPM")), mine(row("~/a/b", if_deleted="")), mine(row("~/*/b")), {**mine(), "off": "x"}, mine(off=["x"]),
                                                          mine(row("~/a/.")), mine(row("{project}/../b")), {**mine(), "areas": []}))):
            self.mine.write_text(bad)
            self.assertIn("ValueError: ~/.config/devrun/my-instructions.json: ", self.tool("measure", ok=False), bad)

    def test_every_instruction_has_one_format(self):
        """The same fields, in the same order, in the public ones and in the example of yours."""
        import diskwatch as d
        example = json.loads((ROOT / "my-instructions.example.json").read_text())
        d.check_mine(example)
        for x in d.read_list("book")["instructions"] + example["instructions"]:
            self.assertEqual(tuple(x), d.FIELDS)

    def test_the_code_names_nothing_it_looks_for(self):
        """What is looked for is written only in instructions/."""
        import diskwatch as d
        l = d.lists()
        own = d.read_list("devrun")
        words = {x["path"] for x in d.declared(l) + own["shared"] + own["removable"]} - {"{user_cache}/clang"}
        words |= {n for n in d.build_names(l) if n not in ("build", "dist", "out", "target", "release")} | set(l["projects"]["worktrees"])
        for f in ("diskwatch.py", "space.py", "devrun.py", "page.html"):
            text = (ROOT / f).read_text()
            for w in words:
                self.assertFalse(re.search(r"['\"/~]" + re.escape(w.lstrip("~/")) + r"['\"/ ]", text), f"{w} is written in {f}")

    def test_due(self):
        import diskwatch as d
        self.assertEqual((d.hours("03:30", 1), d.hours("22:15", 4)), (["03:30"], ["04:15", "10:15", "16:15", "22:15"]))
        keep, w = (d.history, d.config), d.Watch()
        try:
            for last, now, times, want in ((None, "02 09:00", 1, True), ("01 03:31", "02 09:00", 1, True), ("01 03:31", "02 02:00", 1, False), ("02 03:30", "02 23:00", 1, False),
                                           ("02 03:31", "02 15:29", 2, False), ("02 03:31", "02 15:30", 2, True), ("02 15:31", "03 03:29", 2, False),
                                           ("02 03:31", "02 09:30", 4, True), ("01 21:31", "02 03:00", 4, False), ("01 15:31", "02 01:00", 4, True)):  # slept through 21:30
                d.history = lambda: [{"date": f"2026-05-{last[:2]}", "time": last[3:]}] if last else []
                d.config = lambda: {"hours": d.hours("03:30", times)}
                self.assertEqual(w.due(datetime.fromisoformat(f"2026-05-{now}")), want, (last, now, times))
        finally:
            d.history, d.config = keep


if __name__ == "__main__":
    unittest.main()
