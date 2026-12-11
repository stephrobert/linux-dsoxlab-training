# Identify your Linux machine

## The situation

A study machine breaks and gets rebuilt. Before working on it, you record what
it has: how many processors, which architecture, how much memory, and which
disk.

Validation compares your answers with the real state of the machine. A value
copied from an example fails.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/install-vm/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-prepare-vm
```

This folder holds the file `vm-info.txt`. Open it in an editor and replace each
`<value>`:

1. `CPU_COUNT`: the number of processors.
2. `ARCH`: the processor architecture.
3. `MEM_TOTAL_KB`: the total memory, in kilobytes, without the unit.
4. `BLOCK_DEVICE`: the name of a **disk**, without `/dev/`. A partition does
   not count.

## Constraints

- Each value comes from your machine, not from an example.
- Keep the lines that start with `#`.
- No `<value>` may be left.

If you damage the file, `dsoxlab reset l1-prepare-vm` gives you the starting
file back.

## Validation

```bash
dsoxlab check l1-prepare-vm
```

Stuck? `dsoxlab hint l1-prepare-vm` gives a hint, which costs points.
