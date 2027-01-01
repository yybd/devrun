*English · [עברית](principles.he.md)*

# The principles

These bind everything in this project: the code, the instructions, the catalog, the page, the docs and the tests. A change that
does not fit them is not made. If a principle itself has to change, it is changed here first, and then everywhere else.

## Three parts, each with one question

1. **The principles** (this page) say what may be declared, and in what form.
2. **The instructions** say which items enter the catalog, and every field of them. They are JSON files: the public ones and
   yours. They are the only source: the code names no folder.
3. **The catalog** says what of them is on this computer. A script makes it from the instructions and the disk, and nobody writes
   it. It copies the fields as they are, guesses nothing and needs no model: the same instructions and the same disk always give
   the same catalog.

## What enters

4. **Only what may be deleted.** An item belongs to development and is a candidate for deletion: caches, builds, sessions,
   downloaded versions, models, virtual machines.
5. **Only what has an instruction.** What no instruction names does not enter the catalog, is not measured, and is not shown
   anywhere on the page. There are no patterns and no "everything else".
6. **Some things never enter**: keys, sign-ins, installed programs, source code, git history, and what does not belong to
   development. The ones with a known path are listed under `never`, and no instruction may name one, hold one or be inside one.

## The form of an instruction

7. **One format, with no exceptions.** An instruction is one item, and has six fields, all required: `path`, `area`, `name`,
   `tool`, `if_deleted`, `why`. Each field is one text, in one language.

   **English is the source.** The public instructions, areas and tools are written in English, and only they decide what enters and are
   verified. Another language is a translation in a file of its own, which holds texts only and follows the source: it can add nothing,
   and when the English changes, the old translation is not shown until it is made again. Your own instructions and areas can be in any
   language, and are shown as you wrote them. Three fields are in English everywhere: `path`, `tool` and `if_deleted`.
8. **An item (פריט) is one thing at one exact path.** It is measured whole, and deleting it deletes everything in it.
   Every path has a known base: `~`, `/`, or `{project}`, which stands for each folder in the list of projects in your settings. A scan
   of a parent folder is a separate act that only offers: nothing enters the list until you approve it, and a measurement never looks for
   projects. When a project moves, you change its base, and the catalog is made again from the same instructions.

   **An instruction has no conditions.** Only the path says what enters: what is there enters, unless you turned it off. Three variables
   may be in a path, and no other: `{project}` and `{user_cache}` at its start, and `{uid}`. There is no `*`, and no condition on a size,
   a date or a file nearby.
9. **An area (תחום) is one tool or subject.** It is a name, not a folder, and it groups items. It has no size of its own.
10. **The tool is who made the item.** Whoever writes the instruction sets it, like the name. When one exact tool cannot be known from
    the path, only what is certain is written ("Rust or Java"), or `unknown`. Nothing is guessed, and a measurement never changes it.
11. **The areas and the tools are two closed lists, each in a file of its own.** An instruction names only what is in them, as
    it is written there. A name that is not in the list is refused: it is added first, and then used. A name that is
    in use is not taken out. `unknown` is always in the list of tools. What only one computer needs is in two lists of that computer.
12. **A file or folder is declared in one place only**, in all the instructions together, yours included, also when the same path is
    written another way. An item is never inside another item.
13. **Other lists point, and do not declare again.** What devrun may remove, and what you turned off, are paths of instructions.
14. **One way in.** Everything that is added, taken out or changed goes through one function, which checks all the rules in all the files
    together, and only then saves, in a fixed order: `diskwatch add`, `drop`, `off`, and the page. Editing a file by hand is not
    recommended. A file that was edited by hand is refused, and nothing is measured, until `diskwatch accept` passes it through the
    same rules.

## Where it belongs

15. **Three environments, by where the files are**: inside projects, in a tool's own folder, in folders all apps share.
16. **The public instructions hold only tools others have too.** What only one computer has goes to the instructions of that
    computer, in the same format. They can also turn items off, and then they do not enter the catalog.
17. **The public instructions hold only what can be verified.** Each has a [source](sources.md) that anyone can check: the official
    documentation, the published code, or the program itself. That a folder is on one computer is not a source.
18. **Finding only helps to write instructions.** `diskwatch find` shows large folders that have no instruction, to whoever writes them. It looks
    only when it is run, answers only in Terminal, adds nothing, and has no part in making the catalog or the page.

## What is shown and what is deleted

19. **The page shows the catalog, in two levels**: an area, or a project, and its items. There is no third.
    **A size is what comes back to the disk if exactly that is deleted.** Two files can share one place on the disk, and it comes back only
    when the last of them is deleted. So sizes do not add up: the size of an area, a project or a whole environment is counted from the places
    its files use, not from the sizes of its items. To know who shares, a measurement passes over the other files of the disk too. It looks
    at where a file lies and not at what is in it, and nothing of a file outside the catalog is kept or shown. The folders it does not enter are in a list.
    The size of an item does not say whether it enters, only how it is shown: under 10 MB, its size is not shown.
    The overview also shows the whole disk in one bar: what each environment holds, the rest of what is full, and what is free. The rest is
    one number, the disk's own figure less what the environments hold, and with it what they share. Nothing in it is named.
    It also shows how much of the catalog comes back after deleting: what all the items with the same
    `if_deleted` free together. That sums up
    what is written, and is not advice to delete.
20. **diskwatch only measures.** Only `devrun clean --yes` deletes, and only what a recorded run created.
21. **Nothing private is in this project.** Settings, your instructions, the catalog, measurements and runs are kept outside it.

## Who checks what

The script checks principles 5 to 9 and 11 to 14, and refuses what breaks them. It cannot know whether something belongs to
development, whether it may be deleted, who made it, or whether others have it. Principles 4, 10, 16 and 17 are the responsibility of whoever
writes the instruction, and `why` is where the answer is written.

## Before every change

- Look inside the folder; do not decide by its name.
- Do others have this tool? If not, it belongs in your own instructions.
- Is there a source that says so? A public instruction gets a row in [the sources](sources.md), in both languages.
- Does any word, field or level exist that is not in this page or in [the format](instructions.md)? Remove it.
- Run `python3 -m unittest discover -s tests`.
