*English · [עברית](README.he.md)*

<img src="icon.svg" width="88" height="88" alt="">

# devrun

Two small tools for macOS that answer "what is development doing to my disk?"

| Tool | What it does |
|---|---|
| **diskwatch** | Runs in the background, measures every day what development leaves on the disk and may be deleted, and shows on one page what holds the disk and what grew. It never removes anything. |
| **devrun** | Runs a build or a test, writes down what it left on the disk, and can remove exactly that. |

Nothing leaves your computer.

## Install

You need macOS and Apple's Command Line Tools (`xcode-select --install`). There is nothing else to
install.

```bash
git clone https://github.com/yybd/devrun.git
cd devrun
./install.sh
```

Then open <http://127.0.0.1:7321/>. The first measurement takes a few minutes. The page is in
English and Hebrew.

`install.sh` does two things: it links the commands `devrun` and `diskwatch` into `~/.local/bin`, and
it starts the diskwatch server. Keep the folder you cloned, because the commands run from it.

| To | Run |
|---|---|
| Open the page | `diskwatch open` |
| Keep the page in the Dock | in Safari, **File › Add to Dock**; in Chrome, **⋮ › Cast, save, and share › Install page as app** |
| Measure now | the button on the page |
| Choose the projects to measure | `diskwatch projects ~/your-folder`, or Settings on the page |
| Find large folders that have no instruction, to write one | `diskwatch find` |
| Update | `git pull && ./install.sh` |
| Stop it and remove it from login | `diskwatch uninstall` |
| Install it again | `diskwatch install` |
| Remove everything | `diskwatch uninstall; rm ~/.local/bin/devrun ~/.local/bin/diskwatch`, then delete the folder you cloned, `~/DevRuns` and `~/.config/devrun` |

The same commands are on the page, under **Settings**, with the place where it is installed.

The server is a macOS LaunchAgent: it starts at every login and comes back if it stops. No window or
terminal has to stay open.

## The principles

1. **Only what may be deleted is measured.** Caches, builds, sessions, versions, models and virtual machines
   that development leaves behind. Programs, settings, sign-ins and source code are not.
2. **Only what has an instruction is measured and shown.** Nothing is guessed, and there is no "everything else".
3. **The instructions are JSON files**, and the only source. The public ones come with the project and suit everyone. Yours are on
   your computer only, are added to them, and can turn items off.
4. **One format**: an instruction is one item, at one exact path, with six fields, all needed. An item is measured and deleted
   whole, and is never inside another item.
5. **The catalog is made by a script**, from the instructions and the disk. Nobody writes it, and no model is needed.
6. **diskwatch only measures.** Only `devrun clean --yes` deletes, and only what a recorded run created.

This is the short form. The full list, which binds every change: **[docs/principles.md](docs/principles.md)**.

## The instructions and the catalog

| Word | What it is | For example |
|---|---|---|
| **Principles** | what may be declared, and in what form | [`docs/principles.md`](docs/principles.md) |
| **Instructions** | which items enter the catalog, with all their fields: the public ones, and yours | [the rulebook](docs/rulebook.md) |
| **Catalog** | what of them is on this computer. A script makes it | `~/DevRuns/catalog.json` |
| **Environment** | where the files are: inside projects, in a tool's own folder, or in folders all apps share | system |
| **Area** | a tool or a subject; a name, not a folder | npm |
| **Item** | a file or a folder at one exact path. It has a size and can be deleted | `~/.npm/_cacache` |

The three environments are the three tabs of the page:

| Environment | What is in it |
|---|---|
| **1. Projects** | folders that builds create, such as `node_modules` and `target`, at any depth |
| **2. Tools** | what each tool keeps in a folder of its own, such as `~/.claude` and the simulators |
| **3. System** | what tools leave in shared folders, such as `~/Library/Caches` |

To fit it to your computer:

```bash
diskwatch find                       # a helper: large folders that have no instruction
diskwatch areas --add "My tool"; diskwatch tools --add "My tool"    # a new name enters its list first
diskwatch add ~/.my-tool/cache --area "My tool" --name Cache --tool "My tool" --if-deleted rebuilt --why "The tool fills it again"
diskwatch off "Claude Code"          # leave an area, or one path, out of the catalog
```

The format, and how the catalog is made: **[docs/instructions.md](docs/instructions.md)**.

Not measured: `~/Library/Containers`, where sandboxed apps (Docker Desktop too) keep their data, folders you
left out, and folders macOS protects. The page says how many could not be read.

Some items hold work of yours: conversations, archives, simulators, virtual machines. The page says of
every item what happens if it is deleted.

## The page

An overview, with the whole disk in one bar (each environment, the rest of what is full, and what is free) and how much comes back after deleting, and a tab for each environment with its size. At the top of a tab, "What is measured here"
shows its part of the catalog.

- There are two levels: a row is an area, or a project, and a click shows its items: name, path, why it is here, tool, and what
  happens if each is deleted.
- What is smaller than 100 MB is gathered in one row at the end. Under 10 MB, the size is not shown.
- "What grew" appears after the second daily measurement. "—" means there is nothing to compare with, for
  example because the instructions changed.
- A project is a folder in your list of projects. Claude Code worktrees count under their project and are also shown
  separately. A folder of your own source with the name of a build folder is counted too.
- A size is what comes back to the disk if exactly that is deleted. Files can share one place on the disk (APFS clones, hard links), as
  pnpm and uv often make them, and it comes back only when all of them are deleted. So a sum can be larger than its parts, and a size
  can be much smaller than what `du` or Finder say.
- To know who shares, a measurement passes over the files of the whole disk, and takes about two minutes for 8 million files. It looks at where they lie, not at
  what is in them, and keeps nothing of them. The folders it does not enter, such as Documents, are in
  [`4-disk.json`](instructions/4-disk.json); what shares with a file there can come out too large.

**Settings**, on the page:

- **Projects**: the list of project folders. Only these are measured. Add them one by one, or scan a parent folder, check what
  was found, and save. If a project moves, change its path here. Folders can also be left out.
- **When to measure**: the hour, 03:30 unless you change it, and how many times a day: once, twice or 4 times, at equal distances from
  that hour. If the computer slept through it, it measures on waking. The last measurement of each day is kept for comparing.

**Instructions**, a tab on the page: add, edit or remove your own instructions, one form with the six fields, and turn items off or
back on. The areas and the tools are two closed
lists, and are changed there too. Each change is checked by all the rules and saved at once. Nothing is deleted from the disk.

The port can be changed only in the file, `~/.config/devrun/config.json`; see `config.example.json`.
Run `diskwatch install` after changing it.

## devrun

Put `devrun run --` before a build or a test:

```bash
devrun run -- npm install        # runs as usual, same exit code
devrun list                      # every run and what it still holds
devrun show 20260102-101500      # one run, item by item
devrun clean 20260102-101500     # what would be removed
devrun clean 20260102-101500 --yes   # remove it
```

| | |
|---|---|
| **Can be removed** | What did not exist before the run and can be built again: new DerivedData folders, simulators, Playwright browsers, and build folders in the project that git ignores |
| **Never removed** | Source files, `.env`, anything git tracks, a folder that was replaced since. Outside a git repo, nothing in the project |
| **Kept unless you add `--used`** | A folder something used after the run |
| **Only reported** | What was written to caches all projects share: npm, pnpm, Gradle, Cargo and others |

What it may remove outside the project, and the caches it reports, are listed in
[`2-devrun.json`](instructions/2-devrun.json).

It does not see Docker images or emulator disks. What another program wrote to a shared cache during
the run is counted too, and a file there that grew in place is not seen.

## Projects without git

Both tools work without git, with one difference.

- **diskwatch** measures them all the same, because it finds build folders by name, in the projects of your list.
  A scan finds a project without git by a build folder in it.
- **devrun** runs and records as usual, and can remove what was made outside the project, such as
  DerivedData or a simulator. What was made inside the project is not recorded and not removed:
  without git there is no safe way to tell a build folder from one of yours that has the same name.

To let devrun handle such a project fully, run `git init` in it and list its build folders in
`.gitignore`. GitHub is not needed.

## Where your data is kept

These files hold your folder and project names, so they are outside this repo and stay on your
computer. `~/DevRuns` can be read only by you, because recorded commands may hold secrets.

| File | What is in it |
|---|---|
| `~/.config/devrun/config.json` | your settings |
| `~/.config/devrun/my-instructions.json` | your instructions: what you added, and what you turned off |
| `~/.config/devrun/my-areas.json`, `my-tools.json` | the areas and tools you added |
| `~/DevRuns/catalog.json` | the catalog, made by the script |
| `~/DevRuns/disk-history.jsonl` | the measurements, one for each day |
| `~/DevRuns/runs`, `~/DevRuns/ledger.md` | the recorded runs, and a table of them |
| `~/Library/Logs/diskwatch.log` | the server's log |

## Security

The page answers only on `127.0.0.1`: other computers on the network cannot open it, and other sites
in your browser cannot read it or change its settings.

## Tests

```bash
python3 -m unittest discover -s tests
```

MIT licence.
