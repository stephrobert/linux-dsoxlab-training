# Redirect streams and chain commands with pipes

## The situation

A command writes on two channels: its normal output and its error output. This
lab has you send each one to a file, merge them, and pass the result of one
command to another through a pipe.

Validation reads the content of the files you produce.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/files-and-text/redirections-pipes/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-redirections-pipes
```

This folder holds `journal.log`, a small log. Produce four files:

1. `nb-erreurs.txt`: the number of lines of `journal.log` that contain
   `ERROR`, obtained with a pipe.
2. `erreurs.txt`: only the lines of `journal.log` that contain `ERROR`.
3. `stderr.txt`: the error message of a command that tries to read the missing
   file `inexistant.txt`.
4. `tout.txt`: the output and the error of the same command, merged. List
   `journal.log`, which exists, and `inexistant.txt`, which does not: `tout.txt`
   must hold both names.

The name `inexistant.txt` matters: validation looks for it in the error
message, whose other words change with the system language.

## Constraints

- Do not modify `journal.log`.
- No editor: only redirections (`>`, `2>`, `2>&1`) and pipes (`|`).

If you damage `journal.log`, `dsoxlab reset l1-redirections-pipes` gives you the
starting file back.

## Validation

```bash
dsoxlab check l1-redirections-pipes
```

Stuck? `dsoxlab hint l1-redirections-pipes` gives a hint, which costs points.
