*English · [עברית](README.he.md)*

<img src="icon.svg" width="88" height="88" alt="">

# devrun

Two small tools for macOS that answer "what is development doing to my disk?"

| Tool | What it does |
|---|---|
| **diskwatch** | Runs in the background, measures once a day the places development tools write to, and shows on one page what holds the disk and what grew. It never removes anything. |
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
| Update | `git pull && ./install.sh` |
| Stop it and remove it from login | `diskwatch uninstall` |
| Install it again | `diskwatch install` |
| Remove everything | `diskwatch uninstall; rm ~/.local/bin/devrun ~/.local/bin/diskwatch`, then delete the folder you cloned, `~/DevRuns` and `~/.config/devrun` |

The same commands are on the page, under **Settings**, with the place where it is installed.

The server is a macOS LaunchAgent: it starts at every login and comes back if it stops. No window or
terminal has to stay open.

## What diskwatch looks at

It does not scan the whole computer. It looks in three areas, and all of them are written in
files you can read and change: see [The lists](#the-lists).

### 1. Your projects folders

`~/Developer`, `~/Projects`, `~/code` and similar, or the folders you choose under **Settings** on the
page. Inside them, at any depth, it looks for folders that builds create:

| Folder | Made by |
|---|---|
| `node_modules`, `.next`, `.turbo` | JavaScript |
| `target` | Rust, Maven |
| `.build`, `DerivedData`, `Pods` | Swift, Xcode, CocoaPods |
| `.gradle` | Android, Gradle |
| `.venv`, `venv` | Python |
| `build`, `dist`, `out` | many tools |

Each one is counted under its project: the outermost folder above it that has `.git`. Without git,
the first two folder levels are used. Claude Code worktrees count under their project and are also
shown separately.

### 2. Fixed places

| Kind | Where | Description |
|---|---|---|
| Apple | `~/Library/Developer`, `/Library/Developer` | simulators, DerivedData, archives, device support, Command Line Tools |
| | `~/Library/Caches/CocoaPods`, `~/Library/Caches/org.swift.swiftpm`, `~/.swiftpm` | downloaded packages |
| Android | `~/Library/Android`, `~/.android`, `~/.gradle`, `~/.m2` | SDK, emulators, downloaded packages |
| JavaScript | `~/.npm`, `~/Library/pnpm`, `~/.bun`, `~/.nvm`, `~/.yarn` | packages and Node versions |
| | `~/Library/Caches/`: `ms-playwright`, `pnpm`, `Yarn`, `electron`, `node-gyp` | test browsers, downloads |
| Rust | `~/.cargo`, `~/.rustup`, `~/Library/Caches/cargo-xwin` | packages and toolchains |
| Python | `~/.pyenv`, `~/.conda`, `~/.local/share/uv`, `~/Library/Caches/pip` | Python versions and packages |
| Homebrew | `/opt/homebrew`, `/usr/local/Cellar`, `~/Library/Caches/Homebrew` | installed tools, downloads |
| Containers | `~/.colima`, `~/.docker`, `~/.orbstack`, `~/.lima`, and `colima`, `lima` in `~/Library/Caches` | virtual machine disks and images |
| Claude | `~/.claude`, `~/.local/share/claude`, `~/Library/Application Support/Claude`, `~/Library/Logs/Claude`, its folders in `~/Library/Caches`, `/private/tmp/claude-<user id>` | conversation history, the app's data, temporary files |
| Other AI tools | `~/.ollama`, `~/.lmstudio`, `~/.codex`, `~/.gemini`, `~/.antigravity`, `~/.antigravity-ide`, and their folders in `~/Library/Caches` | models, history |

### 3. Everything else, in case a tool is not listed

Not a list of chosen folders: **everything** found in these places, with all that is inside it.

- every hidden folder in your home folder (`~/.something`), except the Trash
- `~/.local` and `~/.local/share`
- `~/Library/Caches`

A folder the tool knows is listed under "Fixed places"; any other is listed here, so a new tool shows
up by itself. The caches of ordinary apps are there too. Links to other folders are skipped. A tool
that keeps its data elsewhere, such as `~/Library/Application Support`, is not found.

### What it does not look at

- Documents, photos, applications and your source code.
- `~/Library/Containers`, where sandboxed apps (Docker Desktop too) keep their data.
- Folders you left out under **Settings**.
- Folders macOS protects. The page says how many could not be read.

## The lists

The program holds no list of its own: both tools look for what these files say, and the page shows them
as they are, under "What is measured here".

| File | What is in it |
|---|---|
| [`places/0-if-deleted.json`](places/0-if-deleted.json) | the values `if_deleted` can have, and what each means |
| [`places/1-projects.json`](places/1-projects.json) | where projects are looked for, and the build folders measured inside them |
| [`places/2-fixed.json`](places/2-fixed.json) | the known tools, by kind |
| [`places/3-everything-else.json`](places/3-everything-else.json) | the wide places where an unknown tool shows up, and what to skip and what is not measured |
| [`places/4-devrun.json`](places/4-devrun.json) | for devrun: what it can remove, and the caches it only reports |

### Kind, place and path

| Word | What it is | For example |
|---|---|---|
| **Kind** | a group of places | Python |
| **Place** | a tool or a subject. It is a name, not a folder | pip |
| **Path** | a folder or a file on the disk. It has a size, and it can be deleted | `~/Library/Caches/pip` |

Every place has one path or more. What happens after deleting is said of a path, never of a place.

```json
{
  "name": "npm",
  "path": "~/.npm",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "paths": [
    {"name": {"en": "Packages", "he": "חבילות"}, "path": "_cacache", "if_deleted": "downloaded"},
    {"name": {"en": "Logs", "he": "יומנים"}, "path": "_logs", "if_deleted": "lost"}
  ]
},
{
  "name": "pip",
  "path": "~/Library/Caches/pip",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "paths": [
    {"path": ".", "if_deleted": "downloaded"}
  ]
}
```

Of a **place**:

- `name`: how it is called.
- `path`: where its paths are.
- `description`: optional, what it holds.
- `paths`: the list of its paths, at least one.

Of a **path**, in `paths`:

- `path`: one name, under the `path` of the place. `.` means that folder itself, and is then the only one.
- `name` and `description`: `name` is required, except for `.`.
- `if_deleted`: optional, what happens if you delete it yourself: `rebuilt`, `downloaded`, `reinstall`,
  `partly` or `lost`. Without it the page says "Not known". It is information only: diskwatch deletes
  nothing, and devrun does not use it.
- `item_names`: optional, shows readable names for what it holds: `xcode-projects`,
  `simulators` or `claude-projects`.

And in general:

- A text can be plain, or given in English and Hebrew as above. A build folder has `made_by` instead of `path`.
- The paths of a place are measured one by one. What is there and you did not name is shown under
  "Everything else", so nothing is lost from the sum.
- The wide places in `3-everything-else.json` have no `paths`: everything found there is shown.
- The kind is the group the place is written in. You can add a group, with an `id` and
  a `name`. What is in no group goes to "Everything else".
- `*` may stand only in the last part of a path. `/` at the end (`~/.*/`) means folders only, and
  `{uid}` is your user number.
- A place inside another one is counted once, with the outer one.

**To change them**, copy the file to `~/.config/devrun/places/` and edit the copy. It is read instead of
the original, so `git pull` does not touch it, and it does not receive later additions to the original.
Changes show on the page at the next refresh and are counted from the next measurement. A mistake in a
file is shown on the page with the name of the file, and nothing is measured until it is fixed.

**Take care with `4-devrun.json`**: `devrun clean` deletes what a run created in the places under
`removable`, and the build folders it created that git ignores. A place under `removable` must be inside
`~/Library` or a hidden folder.

To add or remove a single place, Settings is enough.

## Reading the page

The page has four tabs: an overview, and one for each area above, with its size in the title.
At the top of each area's tab, "What is measured here" lists where it looks.

- It reads sizes, not your files. The only files it opens are the two small ones in which Xcode writes
  a project's path and a simulator's name.
- The list shows places: name, path and description. Click a place to see its paths, in the same form, and
  there also what happens if a path is deleted. A project opens the same way, to its build folders.
- A folder that is in no list goes by its own name, and its description says which wide place found it.
- Some paths open too, for example DerivedData to its projects and the simulators to their devices.
- What is smaller than 100 MB is gathered in one row at the end. Under 10 MB, only the name is shown.
- "What grew" appears after the second daily measurement.
- Files shared between folders (hard links, APFS clones) can be counted twice, so sums are estimates.

## Settings

Open **Settings** on the page to choose:

- **Projects**: the projects folders, as many as you like, and folders inside them to leave out.
- **Fixed places**: folders to add, for a tool the list does not know, and places to remove from the
  measurement. Removing a place deletes nothing from the disk. An added folder is shown under "Added
  by you"; what is already measured inside it stays under its own kind and is not counted twice.
- **Daily measurement**: the hour, 03:30 unless you change it. If the computer slept through it, it
  measures on waking.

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

It does not see Docker images or emulator disks. What another program wrote to a shared cache during
the run is counted too, and a file there that grew in place is not seen.

## Projects without git

Both tools work without git, with one difference.

- **diskwatch** measures them all the same, because it finds build folders by name. Git only tells it
  which project a folder belongs to; without it, the first two folder levels are used.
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
| `~/.config/devrun/places` | your own copies of the lists, if you made any |
| `~/DevRuns/disk-history.jsonl` | the daily measurements |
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
