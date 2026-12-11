# Read and decode a command

## The situation

Every command follows the same pattern: the command, its options, its
arguments. This lab asks you to write three command lines yourself from a small
file, then to check the result.

Validation compares the files you produce with the starting file, character by
character.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/command-anatomy/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-read-a-command
```

This folder holds `source.txt`, a five-line file. From it, produce three files:

1. `copie.txt`: an exact copy of `source.txt`.
2. `debut.txt`: the first three lines of `source.txt`, and only them.
3. `numerote.txt`: `source.txt` with a number in front of each line, produced
   by the `cat` command.

## Constraints

- Do not modify `source.txt`.
- Every command describes its options in `<command> --help`.

If you damage `source.txt`, `dsoxlab reset l1-read-a-command` gives you the
starting file back.

## Validation

```bash
dsoxlab check l1-read-a-command
```

Stuck? `dsoxlab hint l1-read-a-command` gives a hint, which costs points.
