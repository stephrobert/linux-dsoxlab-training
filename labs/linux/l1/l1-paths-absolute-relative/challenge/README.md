# Absolute and relative paths

## The situation

An absolute path starts from the root `/` and works from anywhere. A relative
path starts from the folder you are in. This lab has you copy a file, write the
absolute path of a copy, then work out relative paths in your head.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/navigate-filesystem/absolute-relative-paths/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-paths-absolute-relative
```

This folder holds `source.txt` and `puzzles.txt`.

1. Copy `source.txt` into `backup/absolute/` and into `backup/relative/`, under
   the same name.
2. In `puzzles.txt`, on the `ABSOLUTE` line, write the absolute path of your
   copy `backup/absolute/source.txt`.
3. For each of the five puzzles in `puzzles.txt`, replace `<value>` with the
   shortest relative path from the start to the target. A leading `./` is
   accepted. Upper and lower case matter.

## Constraints

- Keep the lines that start with `#`.
- No `<value>` may be left.

If you make a mistake, `dsoxlab reset l1-paths-absolute-relative` gives you the
starting folder back.

## Validation

```bash
dsoxlab check l1-paths-absolute-relative
```

Stuck? `dsoxlab hint l1-paths-absolute-relative` gives a hint, which costs
points.
