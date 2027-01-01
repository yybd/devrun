*English · [עברית](principles.he.md)*

# The principles

These bind everything in this project: the code, the catalog, the page, the docs and the tests. A change that does not fit
them is not made. If a principle itself has to change, it is changed here first, and then everywhere else.

## What is measured

1. **Only what may be deleted.** An item belongs to development and is a candidate for deletion: caches, builds, sessions,
   downloaded versions, models, virtual machines. Programs, settings, sign-ins, source code and git history are not declared.
2. **Only what is declared.** Nothing is guessed: no patterns, no "everything else", no searching in the daily
   measurement or on the page.

## How it is declared

3. **The catalog is the only source.** The catalog is the JSON files with the lists of items that may be deleted: the public ones
   and yours. What is not in it does not exist for the tools. The code names no folder, and the page shows the catalog as it is.
4. **One format in every file**, with no exceptions: an area, and in it items.
5. **An area (תחום) is one tool or subject.** It is a name, not a folder. Its path only says where its items are and is never
   measured. Its name appears once in a file.
6. **An item (פריט) is one thing at one exact path.** It is measured whole, and deleting it deletes everything in it.
   Only an item has a size, a tool, and what happens if it is deleted. Its tool is who made it, by exact name, written the
   same way everywhere. When the path does not tell which tool it was, that is what is written: nothing is guessed.
7. **A file or folder is declared in one place only**, in all the files together, yours included. A second declaration is an
   error that names both places, also when the same path is written another way.
   An item is never inside another item either: parts of a folder that stand alone are separate items of the area.
8. **A path has one way to be written**: the path of the area, and the exact name of the item added to it.
9. **Other lists point, and do not declare again.** What devrun may remove, and what you turned off, are paths of items in the catalog.

10. **One way into the catalog.** Everything that is added or changed goes through one function, which checks all the rules in all
    the files together and only then saves: `diskwatch add`, the page, `diskwatch off`. Editing a file by hand is not recommended. A
    file that was edited by hand is refused, and nothing is measured, until `diskwatch accept` passes it through the same rules.

## Where it belongs

11. **Three environments, by where the files are**: inside projects, in a tool's own folder, in folders all apps share.
12. **The public catalog holds only tools others have too.** What only one computer has goes to the catalog of that
    computer, in the same format. It can also turn items off, and then they are not measured.
13. **Finding is a separate act.** `diskwatch find` looks only when it is run, and adds nothing by itself.

## What is shown and what is deleted

14. **The page has two levels**: an area, or a project, and its items. There is no third.
15. **diskwatch only measures.** Only `devrun clean --yes` deletes, and only what a recorded run created.
16. **Nothing private is in this project.** Settings, your catalog, measurements and runs are kept outside it.

## Before every change

- Does the item pass principle 1? Look inside the folder; do not decide by its name.
- Is it written in the one format, at an exact path, and declared nowhere else?
- Do others have this tool? If not, it belongs in your own catalog.
- Does any word, field or level exist that is not in this page or in [the format](catalog.md)? Remove it.
- Run `python3 -m unittest discover -s tests`. The tests check principles 3 to 10, and part of 2, 11, 12, 13 and 15. The rest is checked by reading.
