# Get help from the command line

## The situation

Nobody knows every command. What matters is knowing how to find the right one
with `apropos`, then its option with `--help` or `man`, and then using it.

Validation compares the files you produce with the starting file.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/getting-help/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-get-help
```

This folder holds `donnees.txt`, a small log file. From it, produce three
files:

1. `fin.txt`: the last three lines of `donnees.txt`.
2. `compte.txt`: the number of lines of `donnees.txt`.
3. `erreurs.txt`: only the lines of `donnees.txt` that contain `ERROR`.

For each need, find the command with `apropos`, then its option with `--help`
or `man`.

## Constraints

- Do not modify `donnees.txt`.
- Each file is produced by a command, not typed by hand.

If you damage `donnees.txt`, `dsoxlab reset l1-get-help` gives you the starting
file back.

## Validation

```bash
dsoxlab check l1-get-help
```

Stuck? `dsoxlab hint l1-get-help` gives a hint, which costs points.
