# Map Linux: kernel, distribution and key directories

## The situation

You are discovering a Linux machine. Before touching it, you record four
facts: the version of the running kernel, the distribution identifier, a
configuration file and a log file.

Validation compares your answers with the real state of the machine. For the
kernel version, a value copied from a tutorial fails.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/linux-basics/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-discover-linux-map
```

This folder holds the file `notions.md`. Open it in an editor and replace each
`<value>`:

1. `KERNEL`: the version of the running kernel.
2. `DISTRO_ID`: the distribution identifier, that is the value of the `ID=`
   line of the `/etc/os-release` file, without `ID=`.
3. `ETC_FILE`: the name of **a regular file** found in `/etc`: its line in
   `ls -l` starts with `-`. A folder or a link does not count.
4. `LOG_FILE`: the name of **a regular file** found in `/var/log`: its line in
   `ls -l` starts with `-`. A folder or a link does not count.

## Constraints

- Each value comes from your machine, not from an example.
- Keep the lines that start with `#`.
- No `<value>` may be left.

If you damage the file, `dsoxlab reset l1-discover-linux-map` gives you the
starting file back.

## Validation

```bash
dsoxlab check l1-discover-linux-map
```

Stuck? `dsoxlab hint l1-discover-linux-map` gives a hint, which costs points.
