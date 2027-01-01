# Working in this project

**Read [docs/principles.md](docs/principles.md) before any change, and follow it.** It binds the code, the catalog, the page,
the docs and the tests. Do not add a field, a word, a level on the page or an exception that is not in it. If a request
seems to need one, say which principle it breaks and ask before writing it.

- The format of the catalog is in [docs/catalog.md](docs/catalog.md).
- Add an item with `diskwatch add PATH --area … --name … --kind … --if-deleted …`, and `--public` for the public catalog. After
  editing a file by hand, run `diskwatch accept`, and commit `catalog/0-accepted.json` with it. Never write that file yourself.
- This repo is public. No name of a person, a project or an app of the owner goes into a file, a test or a commit message.
  What only one computer has goes to `~/.config/devrun/my-catalog.json`.
- Every doc has an English and a Hebrew version. Change both in the same commit.
- Tests: `python3 -m unittest discover -s tests`. They never read the catalog of this computer.
- The running server loads `diskwatch.py` once: after editing it, run `/usr/bin/python3 diskwatch.py install`. The page and the
  catalog are read again every time.
- macOS only, Python's standard library only, `/usr/bin/python3` must be able to run it.
