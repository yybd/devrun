*English · [עברית](catalog.he.md)*

# The catalog

The catalog is the JSON files with the lists of items that may be deleted. It says what diskwatch measures and what devrun may touch. Both tools look only for what is
written in it, and the page shows it as it is.

## Catalog, environment, area, item

- The **catalog** is all the lists together: the public one, which comes with the project, and yours, on your computer only.
- An **environment** is where the files are. There are three, each in a file of its own: projects, tools, system.
- An **area** is a tool or a subject, such as pip or the simulators. It is a name, not a folder. Its path only says
  where its items are; it is not measured.
- An **item** is a file or a folder of that area, at a path of its own. Only an item has a size, and only an
  item can be deleted. An area has one item or more.

The binding rules, and what may be declared at all: **[the principles](principles.md)**. A file that breaks the format is not
read, and the page says which.

## The format

There is one format, in every file:

```json
{
  "name": "npm",
  "path": "~/.npm",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "items": [
    {"name": {"en": "Packages", "he": "חבילות"}, "path": "_cacache", "tool": "npm", "if_deleted": "downloaded"},
    {"name": {"en": "Logs", "he": "יומנים"}, "path": "_logs", "tool": "npm", "if_deleted": "lost"}
  ]
},
{
  "name": "pip",
  "path": "~/Library/Caches",
  "description": "Downloaded packages",
  "items": [
    {"name": "Downloaded packages", "path": "pip", "tool": "pip", "if_deleted": "downloaded"}
  ]
},
{
  "name": "Next.js",
  "path": "{project}",
  "description": "Build output and cache",
  "items": [
    {"name": "Build output and cache", "path": ".next", "tool": "Next.js", "if_deleted": "rebuilt"}
  ]
}
```

Of an **area**:

| Field | What it says |
|---|---|
| `name` | how it is called |
| `path` | where its items are: the folder above them. `{project}` stands for any folder inside a project, at any depth |
| `description` | what it holds |
| `items` | its items, at least one |

Of an **item**:

| Field | What it says |
|---|---|
| `name` | what it is |
| `path` | the exact name of one file or folder, added to the `path` of the area |
| `tool` | who made it, by exact name, the same in every file. `unknown` when the path does not tell |
| `if_deleted` | what happens if you delete it: an `id` from `0-if-deleted.json`. Information only; no tool acts on it |
| `description` | optional, when the name does not say enough |

The values of `if_deleted`:

| Value | What happens |
|---|---|
| `rebuilt` | the tool makes it again by itself |
| `downloaded` | comes back from the internet |
| `partly` | some of it comes back and some does not |
| `lost` | exists only here |
| `unknown` | depends on the project or the app; look inside first |

And in general:

- A text is plain, or given in English and Hebrew: `{"en": "…", "he": "…"}`.
- The path of an area is `~`, or starts with `~/`, `/` or `{project}`. `{uid}` is your user number, and
  `{user_cache}` the folder macOS gives each user for caches. Links are skipped.
- The environment follows from the path: `{project}` is projects; inside one of the `shared_folders` of
  `3-system.json` is system; anything else is tools. An item in the wrong file is an error.
- A mistake is shown on the page with the name of the file, and nothing is measured until it is fixed.

## The files

| File | What is in it |
|---|---|
| [`0-if-deleted.json`](../catalog/0-if-deleted.json) | what can happen after deleting |
| [`0-not-measured.json`](../catalog/0-not-measured.json) | what is not measured, as the page shows it |
| [`1-projects.json`](../catalog/1-projects.json) | build folders inside projects, and where projects are looked for |
| [`2-tools.json`](../catalog/2-tools.json) | what tools keep in folders of their own |
| [`3-system.json`](../catalog/3-system.json) | what is in the shared folders |
| [`4-devrun.json`](../catalog/4-devrun.json) | what `devrun clean` may remove, and the caches it only reports |
| [`5-find.json`](../catalog/5-find.json) | where `diskwatch find` looks, and what it never offers |
| `~/.config/devrun/my-catalog.json` | yours; see [the example](../my-catalog.example.json) |

**Take care with `4-devrun.json`**: `devrun clean` deletes what a run created in the items under `removable`, and
the build folders it created that git ignores. It declares nothing: each entry is the `path` of an item in
the catalog, and under `removable` also `keep` (names in it that are never removed) or `remove_with` (the command that removes them). An item under `removable` must be inside `~/Library` or a hidden folder.

## Public and yours

| | Public | Yours |
|---|---|---|
| Where | `catalog/`, in the project | `my-catalog.json`, on your computer only |
| What belongs there | a tool others have too, that writes to the same path on every Mac | your apps, outputs of one project, a folder that exists only here |
| Names in it | of tools only, never of a person or a project | anything |
| How it changes | `git pull`, or a pull request made with `diskwatch add --public` | Settings on the page, or the commands below |

Yours is **added to** the public one, so updates of the public one keep arriving. A file is declared in one
place only: when the public one already declares it, or declares something inside it or above it, nothing is measured until you take yours out with
`diskwatch drop`. This can also happen after an update that adds your tool to the public one.
An area that is not on your computer is not shown, so the public catalog can hold tools you do not have.

`my-catalog.json` has two lists: `areas`, in the format above, and `off`, the paths that are not measured.

## How a catalog is built

1. **Installing** gives you the public catalog. Most tools are already in it.
2. **`diskwatch find`** looks once for large folders that no catalog declares: in the home folder's hidden folders, app
   data, temporary files, and what git ignores in your projects. Run it after installing, and after you start using a new tool.
3. **You choose** what to add, after looking inside. It adds nothing by itself, and skips known programs and sign-ins.
4. Each folder is marked. `yours` carries a name of yours or is in one project only. `check` may be a tool others have
   too, and you decide. Both go to your catalog.
5. **`diskwatch share`** prints an item of yours ready for the public catalog, to send in a pull request.

```bash
diskwatch find                    # offers, and asks what to add; --least 100 shows folders from 100 MB
diskwatch add ~/.my-tool/cache --area "My tool" --name Cache --tool "My tool" --if-deleted rebuilt
diskwatch add "{project}/renders" # a folder with this name, inside any project
diskwatch add ~/.my-tool/logs --area "My tool" --name Logs --tool "My tool" --if-deleted lost   # one more item in that area
diskwatch drop ~/.my-tool/cache   # take it out of your catalog
diskwatch off ~/.npm/_logs        # do not measure one item
diskwatch off "Claude Code"       # do not measure a whole area
diskwatch on "Claude Code"        # measure it again
diskwatch share ~/.my-tool/cache  # print it as it should be written in the public catalog
```

**Editing by hand is not recommended.** Every command, and the page, save through one function that checks all the rules in all the
files together. A file that was edited in another way is refused, and nothing is measured, until you run:

```bash
diskwatch accept                  # check the edited files, and say exactly what is wrong in them
```

What was accepted is kept in `0-accepted.json`, and for yours in `my-catalog.accepted.json`. The tool writes both.

Changes are counted from the next measurement. None of these commands deletes anything from the disk.
