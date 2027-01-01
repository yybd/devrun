*English · [עברית](instructions.he.md)*

# The instructions and the catalog

- **The instructions** say which items may enter the catalog, and every field of them. To read them all: **[the rulebook](rulebook.md)**.
  Where each public one was verified: **[the sources](sources.md)**.
- **The catalog** is what of them is on this computer. A script makes it, and nobody writes it.

The binding rules, and what may be declared at all: **[the principles](principles.md)**.

## Environment, area, item

- An **environment** is where the files are. There are three: projects, tools, system. It follows from the path.
- An **area** is a tool or a subject, such as pip or the simulators. It is a name that groups items, not a folder.
- An **item** is a file or a folder at one exact path. Only an item has a size, and only an item can be deleted.

## The format

An instruction is one item. There is one format, and all six fields are needed:

```json
{
  "path": "~/.ollama/models",
  "area": "Ollama",
  "name": "Models",
  "tool": "Ollama",
  "if_deleted": "downloaded",
  "why": "Each model can be downloaded again"
}
```

| Field | What it says |
|---|---|
| `path` | one exact path. It is also what the instruction is known by |
| `area` | the tool or subject it belongs to: a name from [the list of areas](#the-two-closed-lists-areas-and-tools) |
| `name` | what it is |
| `tool` | who made it: a name from [the list of tools](#the-two-closed-lists-areas-and-tools), in English. When the path does not tell: only what is certain, or `unknown` |
| `if_deleted` | what happens if you delete it: an `id` from `0-if-deleted.json`. Information only; no tool acts on it |
| `why` | why it enters: why it may be deleted, or why it grows |

The values of `if_deleted`:

| Value | What happens |
|---|---|
| `rebuilt` | the tool makes it again by itself |
| `downloaded` | comes back from the internet |
| `partly` | some of it comes back and some does not |
| `lost` | exists only here |
| `unknown` | depends on the project or the app; look inside first |

And in general:

- Each field is one text. The public files are in English; see [the languages](#the-languages). In yours, `area`, `name` and `why` can be
  in any language.
- A path starts with `~/`, `/` or `{project}/`, without `*`. `{project}` is each
  [project folder](#the-project-folders) in your settings, and any folder inside it. `{uid}` is your
  user number, and `{user_cache}` the folder macOS gives each user for caches. There are no
  other variables and no conditions. Links are skipped.
- `{project}` is projects; a path inside one of the `shared_folders` of `0-environments.json` is system; anything else is tools.
- A mistake is shown on the page with the name of the file, and nothing is measured until it is fixed.

## The two closed lists: areas and tools

An instruction can name only an area and a tool that are in the lists. Each list is a file of its own, and its `values` are names.
The instruction writes the name as it is in the list. The tools are in English, in yours too; your areas can be in any language.

| | Public | Yours |
|---|---|---|
| Areas | [`0-areas.json`](../instructions/0-areas.json) | `~/.config/devrun/my-areas.json` |
| Tools | [`0-tools.json`](../instructions/0-tools.json) | `~/.config/devrun/my-tools.json` |

```bash
diskwatch areas                                # the whole list, and how many instructions use each name
diskwatch areas --add Videos                   # put a name in your list
diskwatch areas --drop Videos                  # take it out; refused while an instruction uses it
diskwatch tools --add "My tool"                # the same, for the tools
```

With `--public` they change the public list. A public instruction can name only what is in the public lists; yours can use both. The same
lists are in the Instructions tab on the page.

## The languages

English is the source. It is in `1-instructions.json` and in the two lists, it is what is verified, and only it decides what enters the
catalog. The Hebrew version is [`1-instructions.he.json`](../instructions/1-instructions.he.json), and holds texts only: the areas, and the
`name` and `why` of each instruction. The button on the page chooses the language.

Each translation keeps in `of` the mark of the English text it was made from. When the English changes, the page shows the English until
it is translated again. What is taken out of the source is taken out of the translation too.

```bash
diskwatch translate                                          # what does not follow the English
diskwatch translate ~/.ollama/models --name מודלים --why "כל מודל אפשר להוריד שוב"
diskwatch translate Simulators --name סימולטורים              # an area
```

The tools are not translated. Your own instructions are not translated either: they are shown as you wrote them.

## The project folders

The list of projects is in Settings, and in `~/.config/devrun/config.json`. Each line is one project, by its exact path, and it is what
`{project}` stands for. Only these are measured.

```bash
diskwatch projects ~/work          # look for projects in a folder, and choose which to add
```

The same scan is on the page, in Settings. It stops at the outermost folder that has `.git`. Without git, it offers a folder with a
build folder right in it, unless another project is inside. It only offers: you approve or change the list, and only then is it saved.
Without a folder, it looks in the usual ones, such as `~/Developer` and `~/code`.

- **A new project** is not measured until it is in the list. Scan again, or add it by hand.
- **A project that moved**: change its path in the list. The catalog is made again, and the instructions stay as they are. Until
  then it is shown as not found.

## How the catalog is made

With every measurement, and with every change to the instructions, the script:

1. goes over the instructions, the public ones and yours;
2. checks whether the path is on this computer, and passes over the ones that are not, or that you turned off;
3. copies the fields of the others, as they are, into `~/DevRuns/catalog.json`, grouped by environment and area.

What has no instruction is not in the catalog, and is not shown on the page. An item that was deleted from the computer leaves the
catalog the next time it is made. Its instruction stays, so if the item is made again, it comes back.

## Adding and taking out

```bash
diskwatch areas --add "My tool"; diskwatch areas --add Videos; diskwatch tools --add "My tool"    # new names first
diskwatch add ~/.my-tool/cache --area "My tool" --name Cache --tool "My tool" --if-deleted rebuilt --why "The tool fills it again"
diskwatch add "{project}/renders" --area Videos --name Renders --tool unknown --if-deleted rebuilt --why "Rendered again from the project"
diskwatch drop ~/.my-tool/cache   # take an instruction out
diskwatch off ~/.npm/_logs        # leave one item out of the catalog
diskwatch off "Claude Code"       # leave out a whole area
diskwatch on "Claude Code"        # put it back
```

A name inside `{project}` catches every folder with that name, in all your projects. Choose one that only builds use.

`add` refuses an instruction with a missing field and says which, a name that is not in the lists, a path that has an instruction already, one inside another, and what is
under `never`. Nothing is filled in for you. The **Instructions** tab on the page has the same six fields, for your own instructions,
and the same checks. `add` and `drop` work on your instructions, and with `--public` on the public ones.
None of these commands deletes anything from the disk.

**Editing by hand is not recommended.** Every command, and the page, save through one function that checks all the rules in all the
files together. A file that was edited in another way is refused, and nothing is measured, until you run:

```bash
diskwatch accept                  # check the edited files, and say exactly what is wrong in them
```

What was accepted is kept in `0-accepted.json`, and for yours in `my-instructions.accepted.json`. The tool writes both.

## `diskwatch find`: a helper for writing instructions

The catalog shows only what has an instruction, so it cannot tell you what the instructions miss. `find` can: run it after
installing, after you start using a new tool, or when free space drops and the page does not say why. It has no part in making the
catalog, and nothing it finds is shown on the page.

```bash
diskwatch find                    # shows them, and asks whether to write an instruction; --least 100 shows folders from 100 MB
diskwatch share ~/.my-tool/cache  # print an instruction of yours, for the public ones
```

It shows a folder when all of these are true:

1. It is in one of the places under `look_in` in [`3-find.json`](../instructions/3-find.json): hidden folders in the home folder, caches, logs
   and data of apps, and temporary files. Inside projects: a folder that git ignores.
2. It has no instruction. When only something in it has one, the other folders in it are shown.
3. It is not under `never`, and not under `leave_out` in `3-find.json`.
4. It holds 300 MB or more, unless `--least` says otherwise. Folders with the same name in several projects are counted together.

| Mark | When |
|---|---|
| `yours` | its path has your user name or the name of a project of yours, or it is in one project only |
| `check` | any other. It may be a tool others have too |
| `holds a git repo` | there is a repo in it, so take special care |

It cannot tell whether a folder belongs to development or may be deleted, so it also shows data of other apps. Look inside, and then decide.
It does not see a single large file, or a tool that keeps its files in another place.

## Public and yours

| | Public | Yours |
|---|---|---|
| Where | `instructions/1-instructions.json`, in the project | `~/.config/devrun/my-instructions.json`, on your computer only |
| What belongs there | a tool others have too, that writes to the same path on every Mac, with [a source](sources.md) that says so | your apps, outputs of one project, a folder that exists only here |
| Names in it | of tools only, never of a person or a project | anything |
| How it changes | `git pull`, or a pull request made with `--public` | The Instructions tab on the page, or the commands above |

Yours are **added to** the public ones, so updates keep arriving. When an update adds an instruction for a path that yours already has,
nothing is measured until you take yours out with `diskwatch drop`. `my-instructions.json` has two lists: `instructions`, in the
format above, and `off`, the paths left out of the catalog. See [the example](../my-instructions.example.json); it uses names from `my-areas.json` and `my-tools.json`.

## The files

| File | What is in it |
|---|---|
| [`0-environments.json`](../instructions/0-environments.json) | the three environments, and where projects are looked for |
| [`0-areas.json`](../instructions/0-areas.json), [`0-tools.json`](../instructions/0-tools.json) | the closed lists of areas and of tools |
| [`0-if-deleted.json`](../instructions/0-if-deleted.json) | what can happen after deleting |
| [`0-not-measured.json`](../instructions/0-not-measured.json) | what is not measured, as the page shows it |
| [`1-instructions.json`](../instructions/1-instructions.json) | the public instructions, and under `never` what no instruction may name |
| [`1-instructions.he.json`](../instructions/1-instructions.he.json) | the Hebrew version of them: texts only, following the English |
| [`2-devrun.json`](../instructions/2-devrun.json) | what `devrun clean` may remove, and the caches it only reports |
| [`3-find.json`](../instructions/3-find.json) | where `diskwatch find` looks |
| [`4-disk.json`](../instructions/4-disk.json) | the folders a measurement does not enter when it looks for who shares a place on the disk |

**Take care with `2-devrun.json`**: `devrun clean` deletes what a run created in the items under `removable`, and
the build folders it created that git ignores. It declares nothing: each entry is the `path` of an instruction, and under `removable`
also `keep` (names in it that are never removed) or `remove_with` (the command that removes them). An item under `removable` must be
inside `~/Library` or a hidden folder.
