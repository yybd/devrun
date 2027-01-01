*English · [עברית](README.he.md)*

<img src="icon.svg" width="88" height="88" alt="">

# devrun

Two small tools for macOS that answer "what is development doing to my disk?"

| Tool | What it does |
|---|---|
| **diskwatch** | Runs in the background, measures once a day what development leaves on the disk and may be deleted, and shows on one page what holds the disk and what grew. It never removes anything. |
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

Only what development leaves behind and **may be deleted**, in three environments,
by where the file is. All of it is declared in files you
can read and change: see [The lists](#the-lists). What is declared is measured with everything inside it;
what is not declared is not measured.

### 1. Projects: what was created inside them

`~/Developer`, `~/Projects`, `~/code` and similar, or the folders you choose under **Settings** on the
page. Inside them, at any depth, it looks for folders that builds create:

| Place | Folders | Kind |
|---|---|---|
| npm, pnpm, Yarn, Bun | `node_modules` | JavaScript |
| Next.js | `.next` | JavaScript |
| Turborepo | `.turbo` | JavaScript |
| Rust, Maven | `target` | Rust |
| Swift | `.build` | Apple |
| Xcode | `DerivedData`, `build-device`, `build-sim` | Apple |
| CocoaPods | `Pods` | Apple |
| Gradle | `.gradle` | Android |
| Python | `.venv`, `venv` | Python |
| Many tools | `build`, `dist`, `out`, `dist-web` | General |
| Release scripts | `release`, `releases` | General |
| Packaging scripts, Ruby Bundler | `.bundle` | General |
| Tauri | `gen/apple/Externals` | Apple |
| Dart, Flutter | `.dart_tool` | Dart |
| Cloudflare Wrangler | `.wrangler` | JavaScript |

Each one is counted under its project: the outermost folder above it that has `.git`. Without git,
the first two folder levels are used. Claude Code worktrees count under their project and are also
shown separately. A folder with one of these names that holds your own source is counted too.

### 2. Tools: what each tool keeps in a folder of its own

| Kind | Place |
|---|---|
| Claude | Claude Code (`~/.claude`), Claude desktop app (`~/Library/Application Support/Claude`) |
| Other AI tools | OpenCode app (`~/Library/Application Support/ai.opencode.desktop`), Codex app (`~/Library/Application Support/Codex`), Codex (`~/.codex`), Gemini CLI (`~/.gemini`), Antigravity conversations (`~/.gemini/antigravity`), Antigravity IDE conversations (`~/.gemini/antigravity-ide`), Antigravity CLI conversations (`~/.gemini/antigravity-cli`), Antigravity backup (`~/.gemini/antigravity-backup`), LM Studio (`~/.lmstudio`), Ollama (`~/.ollama`) |
| Code editors | Visual Studio Code (`~/Library/Application Support/Code`), Cursor (`~/Library/Application Support/Cursor`), Antigravity (`~/Library/Application Support/Antigravity`), Antigravity IDE (`~/Library/Application Support/Antigravity IDE`) |
| Apple | Xcode (`~/Library/Developer/Xcode`), Simulators (`~/Library/Developer/CoreSimulator`), Simulator systems (`/System/Library/AssetsV2`), Other Apple tools (`~/Library/Developer`), Simulator system caches (`/Library/Developer/CoreSimulator`) |
| Android | Android SDK (`~/Library/Android/sdk`), Android emulators (`~/.android`), Gradle (`~/.gradle`) |
| JavaScript | npm (`~/.npm`), pnpm (`~/Library/pnpm`), pkg (`~/.pkg-cache`), Yarn (`~/.yarn/berry`), Bun (`~/.bun/install`), Expo (`~/.expo`) |
| Rust | Cargo (`~/.cargo`) |
| Java | Maven (`~/.m2`) |
| Go | Go packages (`~/go`) |
| Dart | Dart analysis (`~/.dartServer`), pub (`~/.pub-cache`) |
| Containers | Colima (`~/.colima`), OrbStack (`~/.orbstack`), Lima (`~/.lima`) |
| General | NuGet (`~/.nuget`), PlatformIO (`~/.platformio`) |

### 3. System: what was left in the folders all apps share

- `~/Library/Caches`: Caches of all apps
- `~/Library/Logs`: Logs of all apps
- `~/.cache`: Caches of command-line tools
- `/private/tmp`: Temporary files
- `{user_cache}`: Caches macOS makes for each user

| Kind | Place |
|---|---|
| Claude | Claude logs (`~/Library/Logs/Claude`), Claude Code cache (`~/Library/Caches/claude-cli-nodejs`), Claude app caches (`~/Library/Caches/com.anthropic.*`), Claude Code temporary files (`/private/tmp/claude-<user id>`) |
| Other AI tools | Codex cache (`~/Library/Caches/Codex`), Antigravity cache (`~/Library/Caches/com.google.antigravity`), Antigravity updates (`~/Library/Caches/antigravity-updater`), OpenCode updates (`~/Library/Caches/@opencode*`) |
| Apple | CocoaPods (`~/Library/Caches/CocoaPods`), Swift Package Manager (`~/Library/Caches/org.swift.swiftpm`), Clang compiler (`{user_cache}`), Sparkle (`~/Library/Caches/Sparkle_generate_appcast`) |
| JavaScript | Playwright (`~/Library/Caches/ms-playwright`), pnpm cache (`~/Library/Caches/pnpm`), Yarn cache (`~/Library/Caches/Yarn`), node-gyp (`~/Library/Caches/node-gyp`), Electron (`~/Library/Caches/electron`), TypeScript (`~/Library/Caches/typescript`) |
| Rust | cargo-xwin (`~/Library/Caches/cargo-xwin`) |
| Python | pip (`~/Library/Caches/pip`) |
| Go | Go build cache (`~/Library/Caches/go-build`), Playwright for Go (`~/Library/Caches/ms-playwright-go`) |
| Homebrew | Homebrew downloads (`~/Library/Caches/Homebrew`) |
| Containers | Colima cache (`~/Library/Caches/colima`), Lima cache (`~/Library/Caches/lima`) |
| General | Shared cache of tools (`~/.cache`), Other caches (`~/Library/Caches`) |

Some of these hold work of yours: conversations, archives, simulators, virtual machines. The page says
of every path what happens if it is deleted.

### What it does not measure

- **Development tools** you installed: Xcode, Homebrew, languages such as Node and Rust, editor extensions. They are not meant to be deleted.
- Settings, sign-ins, documents, photos, and your source code with its git history.
- `~/Library/Containers`, where sandboxed apps (Docker Desktop too) keep their data.
- A new tool that is in no list. Add its folder under **Settings**, or declare it in the file.
- Folders you left out under **Settings**, and folders macOS protects. The page says how many could not be read.

## The lists

The program holds no list of its own: both tools look for what these files say, and the page shows them
as they are, under "What is measured here".

| File | What is in it |
|---|---|
| [`places/0-if-deleted.json`](places/0-if-deleted.json) | the values `if_deleted` can have, and what each means |
| [`places/0-kinds.json`](places/0-kinds.json) | the kinds a path can have |
| [`places/0-not-measured.json`](places/0-not-measured.json) | what is not measured, as the page shows it |
| [`places/1-projects.json`](places/1-projects.json) | where projects are looked for, and the build folders measured inside them |
| [`places/2-tools.json`](places/2-tools.json) | the tools: their places and paths |
| [`places/3-system.json`](places/3-system.json) | the system: the shared folders, and the places and paths in them |
| [`places/4-devrun.json`](places/4-devrun.json) | for devrun: what it can remove, and the caches it only reports |

### Environment, place, path and kind

| Word | What it is | For example |
|---|---|---|
| **Environment** | where the file is: in a project, in a folder of a tool, or in a folder all apps share. Each one is a file | system |
| **Place** | a tool or a subject. It is a name, not a folder | pip |
| **Path** | a folder or a file on the disk. It has a size, and it can be deleted | `~/Library/Caches/pip` |
| **Kind** | the field a path belongs to | Python |

Every place has one path or more. The kind, and what happens after deleting, are said of a path and never
of a place.

```json
{
  "name": "npm",
  "path": "~/.npm",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "paths": [
    {"name": {"en": "Packages", "he": "חבילות"}, "path": "_cacache", "kind": "js", "if_deleted": "downloaded"},
    {"name": {"en": "Logs", "he": "יומנים"}, "path": "_logs", "kind": "js", "if_deleted": "lost"}
  ]
},
{
  "name": "pip",
  "path": "~/Library/Caches/pip",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "paths": [
    {"name": {"en": "Downloaded packages", "he": "חבילות שהורדו"}, "path": ".", "kind": "python", "if_deleted": "downloaded"}
  ]
},
{
  "name": "Next.js",
  "path": "{project}",
  "description": {"en": "Build output and cache", "he": "תוצרי בנייה ומטמון"},
  "paths": [
    {"name": {"en": "Build output and cache", "he": "תוצרי בנייה ומטמון"}, "path": ".next", "kind": "js", "if_deleted": "rebuilt"}
  ]
}
```

This is the only format, in every file. Of a **place**:

- `name`: how it is called.
- `path`: where its paths are. `{project}` stands for any folder inside a project, at any depth.
- `description`: what it holds.
- `paths`: the list of its paths, at least one.

Of a **path**, in `paths`:

- `path`: one name, under the `path` of the place. `.` means that folder itself, and is then the only one.
- `name`: what it is. `description` is optional, when the name does not say enough.
- `kind`: an `id` from `0-kinds.json`.
- `if_deleted`: what happens if you delete it yourself: `rebuilt`, `downloaded`, `reinstall`, `partly`, `lost`
  or `unknown`. It is information only: diskwatch deletes nothing, and devrun does not use it.
- `item_names`: optional, shows readable names for what it holds: `xcode-projects`,
  `simulators`, `simulator-systems` or `claude-projects`.

And in general:

- A text can be plain, or given in English and Hebrew as above.
- In `4-devrun.json` a path may also have `keep`, names that are never removed, and `remove_with`.
- Declare only what may be deleted: the caches, sessions, versions, models and machines of a tool, and not the program or its settings.
- A path is measured with everything inside it. If a path inside it is declared too, that one is counted by
  itself, and not twice.
- The environment follows from the path: inside one of the `shared_folders` of `3-system.json` it is the
  system, anywhere else it is a tool's. A path in the wrong file is an error.
- `*` may stand only in the last part of a path. `{uid}` is your user number, and `{user_cache}` is the
  folder macOS gives each user for caches. Links are skipped.

**To change them**, copy the file to `~/.config/devrun/places/` and edit the copy. It is read instead of
the original, so `git pull` does not touch it, and it does not receive later additions to the original.
Changes show on the page at the next refresh and are counted from the next measurement. A mistake in a
file is shown on the page with the name of the file, and nothing is measured until it is fixed.

**Take care with `4-devrun.json`**: `devrun clean` deletes what a run created in the places under
`removable`, and the build folders it created that git ignores. A place under `removable` must be inside
`~/Library` or a hidden folder.

`release` and `releases` are listed there under `never_remove`: they are measured, and devrun never removes them.

To add or remove a single path, Settings is enough.

## Reading the page

The page has four tabs: an overview, and one for each environment, with its size in the title. The overview
also sums each kind, from all of them together. At the top of an environment's tab, "What is measured here"
shows its declarations.

- It reads sizes, not your files. The only files it opens are the two small ones in which Xcode writes
  a project's path and a simulator's name.
- The list shows places: name, path and description. Click a place to see its paths, in the same form, and
  there also its kind and what happens if it is deleted. A project opens the same way, to its build folders.
- Some paths open too, for example DerivedData to its projects and the simulators to their devices.
- What is smaller than 100 MB is gathered in one row at the end. Under 10 MB, only the name is shown.
- "What grew" appears after the second daily measurement.
- Files shared between folders (hard links, APFS clones) can be counted twice, so sums are estimates.

## Settings

Open **Settings** on the page to choose:

- **Projects**: the projects folders, as many as you like, and folders inside them to leave out.
- **Tools and system**: folders to add, each with its kind, and paths to remove from the measurement.
  Removing a path deletes nothing from the disk. What is already declared inside an added folder is
  counted by itself and not twice.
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
