# Working in this project

**Read [docs/principles.md](docs/principles.md) before any change, and follow it.** It binds the code, the instructions, the catalog, the page,
the docs and the tests. Do not add a field, a word, a level on the page or an exception that is not in it. If a request
seems to need one, say which principle it breaks and ask before writing it.

- The instructions (`instructions/1-instructions.json`) say which items enter. The catalog is made from them by the script, on each
  computer: never write it. The format of both is in [docs/instructions.md](docs/instructions.md).
- The areas and the tools are closed lists, `instructions/0-areas.json` and `0-tools.json`. A new name enters first, with
  `diskwatch areas --add NAME --public`, or `diskwatch tools`.
- English is the source of every public text. After adding or changing one, translate it: `diskwatch translate PATH --name … --why …`, in
  Hebrew. `diskwatch translate` alone shows what does not follow the English, and must show nothing before a commit.
- Add an instruction with `diskwatch add PATH --area … --name … --tool … --if-deleted … --why …`, take one out with `diskwatch drop PATH`,
  and `--public` for the public ones. `docs/rulebook.md` and its Hebrew version are written by it; commit them together. A public one also needs a
  row in `docs/sources.md` and its Hebrew version, with a source that anyone can check. After
  editing a file by hand, run `diskwatch accept`, and commit `instructions/0-accepted.json` with it. Never write that file yourself.
- This repo is public. No name of a person, a project or an app of the owner goes into a file, a test or a commit message.
  What only one computer has goes to `~/.config/devrun/my-instructions.json`.
- Every doc has an English and a Hebrew version. Change both in the same commit.
- Tests: `python3 -m unittest discover -s tests`. They never read the instructions or the catalog of this computer.
- The running server loads `diskwatch.py` and `space.py` once: after editing them, run `/usr/bin/python3 diskwatch.py install`. The page and the
  instructions are read again every time.
- macOS only, Python's standard library only, `/usr/bin/python3` must be able to run it.
