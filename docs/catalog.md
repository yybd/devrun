*English · [עברית](catalog.he.md)*

# The catalog

The catalog says what diskwatch measures and what devrun may touch. Both tools look only for what is
written in it, and the page shows it as it is.

## Environment, area, item

- An **environment** is where the files are. There are three, each in a file of its own: projects, tools, system.
- An **area** is a tool or a subject, such as pip or the simulators. It is a name, not a folder.
- An **item** is a file or a folder of that area, at a path of its own. Only an item has a size, and only an
  item can be deleted. An area has one item or more.

## What is declared

Declare everything that belongs to development **and may be deleted**, also when it is part of a tool:
caches, builds, sessions, downloaded versions, models, virtual machines.

Do not declare what is not a candidate for deletion: the program itself, settings, sign-ins, source code, git history.

An item is measured with everything inside it. When something inside an item is an item too, it is counted by
itself and not twice.

## The format

There is one format, in every file:

```json
{
  "name": "npm",
  "path": "~/.npm",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "items": [
    {"name": {"en": "Packages", "he": "חבילות"}, "path": "_cacache", "kind": "js", "if_deleted": "downloaded"},
    {"name": {"en": "Logs", "he": "יומנים"}, "path": "_logs", "kind": "js", "if_deleted": "lost"}
  ]
},
{
  "name": "pip",
  "path": "~/Library/Caches/pip",
  "description": "Downloaded packages",
  "items": [
    {"name": "Downloaded packages", "path": ".", "kind": "python", "if_deleted": "downloaded"}
  ]
},
{
  "name": "Next.js",
  "path": "{project}",
  "description": "Build output and cache",
  "items": [
    {"name": "Build output and cache", "path": ".next", "kind": "js", "if_deleted": "rebuilt"}
  ]
}
```

Of an **area**:

| Field | What it says |
|---|---|
| `name` | how it is called |
| `path` | where its items are. `{project}` stands for any folder inside a project, at any depth |
| `description` | what it holds |
| `items` | its items, at least one |

Of an **item**:

| Field | What it says |
|---|---|
| `name` | what it is |
| `path` | one name, under the `path` of the area. `.` is that folder itself, and is then the only item |
| `kind` | which tools use it: an `id` from `0-kinds.json` |
| `if_deleted` | what happens if you delete it: an `id` from `0-if-deleted.json`. Information only; no tool acts on it |
| `description` | optional, when the name does not say enough |
| `item_names` | optional, shows readable names for what it holds: `xcode-projects`, `simulators`, `simulator-systems` or `claude-projects` |
| `keep`, `remove_with` | optional, only in `4-devrun.json`: names that are never removed, and the command that removes it |

The values of `if_deleted`:

| Value | What happens |
|---|---|
| `rebuilt` | the tool makes it again by itself |
| `downloaded` | comes back from the internet |
| `reinstall` | programs stop working until you install them again |
| `partly` | some of it comes back and some does not |
| `lost` | exists only here |
| `unknown` | depends on the project or the app; look inside first |

And in general:

- A text is plain, or given in English and Hebrew: `{"en": "…", "he": "…"}`.
- A path starts with `~/`, `/` or `{project}`. `*` may stand only in its last part. `{uid}` is your user number, and
  `{user_cache}` the folder macOS gives each user for caches. Links are skipped.
- The environment follows from the path: `{project}` is projects; inside one of the `shared_folders` of
  `3-system.json` is system; anything else is tools. An item in the wrong file is an error.
- A mistake is shown on the page with the name of the file, and nothing is measured until it is fixed.

## The files

| File | What is in it |
|---|---|
| [`0-kinds.json`](../catalog/0-kinds.json) | the kinds |
| [`0-if-deleted.json`](../catalog/0-if-deleted.json) | what can happen after deleting |
| [`0-not-measured.json`](../catalog/0-not-measured.json) | what is not measured, as the page shows it |
| [`1-projects.json`](../catalog/1-projects.json) | build folders inside projects, and where projects are looked for |
| [`2-tools.json`](../catalog/2-tools.json) | what tools keep in folders of their own |
| [`3-system.json`](../catalog/3-system.json) | what is in the shared folders |
| [`4-devrun.json`](../catalog/4-devrun.json) | what `devrun clean` may remove, and the caches it only reports |
| [`5-find.json`](../catalog/5-find.json) | where `diskwatch find` looks, and what it never offers |
| `~/.config/devrun/my-catalog.json` | yours; see [the example](../my-catalog.example.json) |

**Take care with `4-devrun.json`**: `devrun clean` deletes what a run created in the areas under `removable`, and
the build folders it created that git ignores. An area under `removable` must be inside `~/Library` or a hidden folder.

## Public and yours

| | Public | Yours |
|---|---|---|
| Where | `catalog/`, in the project | `my-catalog.json`, on your computer only |
| What belongs there | a tool others have too, that writes to the same path on every Mac | your apps, outputs of one project, a folder that exists only here |
| Names in it | of tools only, never of a person or a project | anything |
| How it changes | `git pull`, or a pull request | Settings, the commands below, or editing the file |

Yours is **added to** the public one, so updates of the public one keep arriving. When both declare the same path, yours counts.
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
diskwatch add ~/.my-tool/cache --name "My tool" --kind general --if-deleted rebuilt
diskwatch add "{project}/renders" # a folder with this name, inside any project
diskwatch drop ~/.my-tool/cache   # take it out of your catalog
diskwatch off ~/.npm/_logs        # do not measure one item
diskwatch off "Claude Code"       # do not measure a whole area
diskwatch on "Claude Code"        # measure it again
diskwatch share ~/.my-tool/cache  # print it as it should be written in the public catalog
```

Changes are counted from the next measurement. None of these commands deletes anything from the disk.
