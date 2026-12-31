# devrun

Two small tools for macOS that answer "what is development doing to my disk?"

- **devrun** runs a build or a test, writes down what it left on the disk, and removes exactly that.
- **diskwatch** is a local server that measures, once a day, every place development tools write
  to, and shows on one page what holds the disk and what grew.

Python 3.9 or later (the one in Apple's Command Line Tools is enough), no other dependencies.
Nothing leaves your computer.

## Install

```bash
git clone <this repo> devrun && cd devrun && ./install.sh
```

The page is at <http://127.0.0.1:7321/>, in English or Hebrew. The first measurement takes a few
minutes. To stop and remove the server: `diskwatch uninstall`.

The server is a macOS LaunchAgent: it runs in the background, starts at every login and comes back
if it stops. No window or terminal has to stay open.

## devrun

```bash
devrun run -- xcodebuild -scheme MyApp build   # runs as usual, same exit code
devrun list                                    # every run and what it still holds
devrun show 20261231-201237                    # item by item
devrun clean 20261231-201237                   # what would go
devrun clean 20261231-201237 --yes             # remove it
```

`~/DevRuns/ledger.md` is the table of all runs; one JSON file per run is in `~/DevRuns/runs`.

**Removable:** what did not exist before the run and is rebuilt on demand: new folders in
Xcode's DerivedData, new simulators, new Playwright browsers, and build folders in the project
(`node_modules`, `target`, `.build`…) that git ignores.

**Never removed:** source files, `.env`, anything git tracks, a folder that was replaced since,
and a folder a later run used (unless `--used`). Outside a git repo nothing in the project is
removable.

**Only reported:** growth in caches all projects share (npm, pnpm, Gradle, Cargo, SwiftPM…). It
is measured in the background after the run, and a file that grew in place is not seen. What
another program wrote during the run is counted too. Docker images and emulator disks are not
covered.

## diskwatch

It measures build folders inside your projects (and how much of that sits in Claude Code
worktrees), and the fixed places: Xcode and simulators, Android, JavaScript, Rust, Python,
Homebrew, containers, Claude Code and other AI tools. Every hidden folder in your home folder and
every folder in `~/Library/Caches` is listed from the disk, so a new tool shows up by itself.

Every row opens to what is inside it: the build folders of a project, and which project or device
stands behind a DerivedData folder, a simulator or a Claude Code history. The page's last section
lists exactly what is measured, and what is not.

- It only measures. It never removes anything.
- The page answers on `127.0.0.1` only, not to other computers.
- A measurement runs at low priority. If the computer slept through the hour, it runs on waking.
- Files shared between folders (hard links, APFS clones) can be counted twice.
- Folders macOS protects cannot be read; the page says how many.

Open **Settings** on the page to choose the projects folders (as many as you like), the folders to
leave out and the hour. The same settings are in `~/.config/devrun/config.json`; the format is in
`config.example.json`, and the port can be changed only there. Without settings, diskwatch looks
in the usual folders (`~/Developer`, `~/Projects`, `~/code`…).

A project is the outermost folder with `.git` above a build folder; without git, the first two
folder levels.

## Your data

Settings and measurements hold your folder and project names, so they live outside this repo:
`~/.config/devrun` and `~/DevRuns` (readable only by you; recorded commands may hold secrets).

## Tests

`python3 -m unittest discover -s tests`

MIT licence.
