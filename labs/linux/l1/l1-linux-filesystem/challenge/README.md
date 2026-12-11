# Linux filesystem hierarchy (FHS)

## The situation

Most Linux distributions store their files according to the same standard, the
FHS. Before administering a machine, you check that you know where to find four
items.

Validation checks that each path exists on your machine, at the place the FHS
sets.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/navigate-filesystem/filesystem-hierarchy/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-linux-filesystem
```

This folder holds the file `fhs.txt`. Open it in an editor and replace each
`<value>` with an absolute path, starting with `/`:

1. `LS_PATH`: the full path of the `ls` program.
2. `USER_DB`: the file that lists the local accounts.
3. `LOG_DIR`: the directory of the system logs.
4. `HOME_PARENT`: the directory that holds the ordinary users' home
   directories.

## Constraints

- Check each path on your machine before writing it.
- Keep the lines that start with `#`.
- No `<value>` may be left.

If you damage the file, `dsoxlab reset l1-linux-filesystem` gives you the
starting file back.

## Validation

```bash
dsoxlab check l1-linux-filesystem
```

Stuck? `dsoxlab hint l1-linux-filesystem` gives a hint, which costs points.
