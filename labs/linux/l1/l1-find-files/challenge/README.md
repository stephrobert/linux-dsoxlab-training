# Locate files with find by name, size and permissions

## The situation

`find` walks a whole tree, at every depth, and filters on more than the name:
the type, the size, the permissions. This lab has you draw up four lists of
paths in a small project, without opening the folders one by one.

Validation reads the content of the files you produce.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/files-and-text/find-files/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-find-files
```

This folder holds `projet/`, a tree of folders and files. From the work
folder, produce four files. Each one holds one path per line, and every path
starts with `projet/`. The order of the lines does not matter.

1. `logs.txt`: the files whose name ends with `.log`, at every depth of
   `projet/`.
2. `dossiers.txt`: every folder of `projet/`, `projet` included, and no file.
3. `gros.txt`: the regular files larger than 1000 bytes.
4. `prives.txt`: the regular files whose mode is exactly `600`
   (`-rw-------` in `ls -l`).

## Constraints

- Change nothing in `projet/`: no file moved, no permission changed.
- The lists come from `find` and a redirection, not typed by hand.

If you damage `projet/`, `dsoxlab reset l1-find-files` gives you the starting
tree back.

## Validation

```bash
dsoxlab check l1-find-files
```

Stuck? `dsoxlab hint l1-find-files` gives a hint, which costs points.
