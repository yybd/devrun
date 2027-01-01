import json, os, shutil, subprocess, sys, tempfile, time, unittest
from pathlib import Path

TOOL = Path(__file__).resolve().parents[1] / "devrun.py"


class T(unittest.TestCase):
    def setUp(self):
        self.t, self.tool = tempfile.TemporaryDirectory(), TOOL
        self.home = Path(self.t.name).resolve() / "home"
        self.repo = Path(self.t.name).resolve() / "app"
        self.dd = self.home / "Library/Developer/Xcode/DerivedData"
        (self.dd / "Old-abc").mkdir(parents=True)
        (self.home / ".npm/_cacache").mkdir(parents=True)
        self.repo.mkdir()
        self.sh("git init -q && printf 'build/\\nnode_modules/\\n.env\\n' > .gitignore && echo x > main.c && mkdir node_modules && echo keep > node_modules/old")

    def tearDown(self):
        self.t.cleanup()

    def sh(self, c):
        subprocess.run(c, shell=True, check=True, cwd=self.repo)

    def dr(self, *a):
        return subprocess.run([sys.executable, self.tool, *a], cwd=self.repo, capture_output=True, text=True,
                              env={**os.environ, "DEVRUN_HOME": str(self.home), "DEVRUN_WAIT": "1"})

    def run_(self, script):
        r = self.dr("run", "--", "sh", "-c", script)
        f = sorted((self.home / "DevRuns/runs").glob("*.json"))[-1]
        return r, json.loads(f.read_text())

    def test_the_lists_are_read_from_the_files(self):
        self.tool = self.home / "copy/devrun.py"  # a copy whose instructions can be changed
        shutil.copytree(TOOL.parent, self.tool.parent, ignore=shutil.ignore_patterns(".git", "__pycache__"))
        own = self.tool.parent / "instructions"
        l = json.loads((TOOL.parent / "instructions/2-devrun.json").read_text())
        l["removable"] = [{"path": "~/.mine", "keep": ["stay*"]}]
        (self.home / ".mine").mkdir()
        (own / "2-devrun.json").write_text(json.dumps(l))
        accept = lambda: subprocess.run([sys.executable, self.tool.parent / "diskwatch.py", "accept"], check=True, capture_output=True, env={**os.environ, "DEVRUN_HOME": str(self.home)})
        r = self.dr("run", "--", "touch", "ran")  # it only points to instructions, so there must be one
        self.assertIn("~/.mine has no instruction", r.stderr)
        mine = self.home / ".config/devrun/my-instructions.json"
        mine.parent.mkdir(parents=True)
        mine.write_text(json.dumps({"instructions": [{"path": "~/.mine", "area": "npm", "name": "x", "tool": "unknown", "if_deleted": "rebuilt", "why": "x"}], "off": []}))
        self.assertIn("not accepted yet", self.dr("run", "--", "touch", "ran").stderr)
        accept()
        _, run = self.run_(f"mkdir '{self.home}/.mine/new' '{self.home}/.mine/stay1' '{self.dd}/New-xyz'")
        self.assertEqual([Path(x["path"]).name for x in run["items"]], ["new"])
        for path, name in (("~", "Documents"), ("~", "Library"), ("/tmp", "x")):
            l["removable"][0]["path"] = f"{path}/{name}"
            (own / "2-devrun.json").write_text(json.dumps(l))
            r = self.dr("run", "--", "touch", "ran")
            self.assertIn("2-devrun.json: removable must be", r.stderr, path)
            self.assertFalse((self.repo / "ran").exists())

    def test_records_and_removes_only_what_is_new(self):
        r, run = self.run_(f"mkdir build && head -c 300000 /dev/urandom > build/o; echo S=1 > .env; echo n > new.c; echo y > node_modules/added;"
                           f"mkdir '{self.dd}/New-xyz' && echo a > '{self.dd}/New-xyz/f'; echo b > '{self.dd}/Old-abc/f'; echo c > '{self.home}/.npm/_cacache/c'; exit 3")
        self.assertEqual(r.returncode, 3)
        self.assertEqual({Path(x["path"]).name for x in run["items"]}, {"build", "New-xyz"})
        self.assertEqual([Path(x["path"]).name for x in run["other"]], [".env"])
        self.assertEqual({Path(x["path"]).name for x in run["shared"]}, {"_cacache", "Old-abc"})
        self.assertGreaterEqual(run["items"][1]["bytes"], 300000)
        self.dr("clean", run["id"])
        self.assertTrue((self.repo / "build").exists())
        out = self.dr("clean", run["id"], "--yes").stdout
        self.assertIn("Removed", out)
        self.assertFalse((self.repo / "build").exists() or (self.dd / "New-xyz").exists())
        for p in (self.repo / ".env", self.repo / "new.c", self.repo / "main.c", self.repo / "node_modules/old",
                  self.repo / "node_modules/added", self.dd / "Old-abc/f", self.home / ".npm/_cacache/c"):
            self.assertTrue(p.exists(), p)

    def test_your_build_folders_count_and_releases_stay(self):
        mine = self.home / ".config/devrun/my-instructions.json"
        mine.parent.mkdir(parents=True)
        mine.write_text(json.dumps({"instructions": [{"path": "{project}/" + n, "area": "npm", "name": n, "tool": "unknown", "if_deleted": "rebuilt", "why": "x"}
                                                     for n in ("renders", "releases")], "off": []}))
        subprocess.run([sys.executable, TOOL.parent / "diskwatch.py", "accept"], check=True, capture_output=True, env={**os.environ, "DEVRUN_HOME": str(self.home)})
        self.sh("printf 'renders/\\nrelease/\\nreleases/\\nunknown/\\n' >> .gitignore")
        _, run = self.run_("for d in renders release releases unknown; do mkdir $d; echo x > $d/f; done")
        self.assertEqual([Path(x["path"]).name for x in run["items"]], ["renders"])
        self.assertEqual({Path(x["path"]).name for x in run["other"]}, {"release", "releases", "unknown"})

    def test_what_something_else_removed_is_not_counted_as_left(self):
        _, run = self.run_("mkdir build && head -c 3000000 /dev/urandom > build/o")
        self.assertIn("3 MB", self.dr("list").stdout)
        shutil.rmtree(self.repo / "build")
        self.assertIn(" 0 B ", self.dr("list").stdout)

    def test_keeps_what_was_replaced(self):
        _, run = self.run_("mkdir build && echo 1 > build/o")
        self.sh("mv build moved && mkdir build && echo mine > build/mine")
        self.assertIn("replaced", self.dr("clean", run["id"], "--yes", "--used").stdout)
        self.assertTrue((self.repo / "build/mine").exists())

    def test_keeps_what_is_tracked_now(self):
        _, run = self.run_("mkdir build && echo 1 > build/o")
        self.sh("git add -f build/o")
        self.assertIn("keep", self.dr("clean", run["id"], "--yes", "--used").stdout)
        self.assertTrue((self.repo / "build/o").exists())

    def test_keeps_what_was_used_later(self):
        _, run = self.run_("mkdir build && echo 1 > build/o")
        f = self.home / f"DevRuns/runs/{run['id']}.json"
        run["end"] -= 60
        f.write_text(json.dumps(run))
        self.assertIn("used after", self.dr("clean", run["id"], "--yes").stdout)
        self.assertTrue((self.repo / "build/o").exists())
        self.dr("clean", run["id"], "--yes", "--used")
        self.assertFalse((self.repo / "build").exists())

    def test_outside_git_nothing_of_the_project_is_removable(self):
        d = Path(self.t.name) / "plain"
        d.mkdir()
        subprocess.run([sys.executable, TOOL, "run", "--", "mkdir", "build"], cwd=d, capture_output=True,
                       env={**os.environ, "DEVRUN_HOME": str(self.home), "DEVRUN_WAIT": "1"})
        run = json.loads(sorted((self.home / "DevRuns/runs").glob("*.json"))[-1].read_text())
        self.assertEqual(run["items"], [])

    def test_xcode_caches_for_all_projects_stay(self):
        _, run = self.run_(f"mkdir '{self.dd}/ModuleCache.noindex' && echo a > '{self.dd}/ModuleCache.noindex/f'")
        self.assertEqual(run["items"], [])
        self.assertEqual([Path(x["path"]).name for x in run["shared"]], ["ModuleCache.noindex"])

    def test_runs_that_start_together_each_keep_their_record(self):
        env = {**os.environ, "DEVRUN_HOME": str(self.home), "DEVRUN_WAIT": "1"}
        all_ = [subprocess.Popen([sys.executable, self.tool, "run", "--", "sh", "-c", f"sleep 0.5; exit {n}"], cwd=self.repo,
                                 env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True) for n in range(8)]
        for n, p in enumerate(all_):
            err = p.communicate()[1]
            self.assertEqual(p.returncode, n, err)
        kept = list((self.home / "DevRuns/runs").iterdir())
        runs = [json.loads(f.read_text()) for f in kept]
        self.assertEqual(sorted(r["exit"] for r in runs), list(range(8)))
        self.assertEqual(sorted(r["id"] for r in runs), sorted(f.stem for f in kept))
        self.assertTrue(all(r["shared"] is not None for r in runs))
        self.assertEqual(self.dr("list").returncode, 0)

    def test_missing_command(self):
        self.assertEqual(self.dr("run", "--", "no-such-cmd").returncode, 127)


if __name__ == "__main__":
    unittest.main()
