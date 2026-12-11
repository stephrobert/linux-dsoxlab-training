# Recognise your distribution's family

## The situation

Two big families share Linux servers, Debian and Red Hat. They do not install
software with the same command. A procedure written for the other family fails
on its first line, with "command not found".

Before installing anything, you record on your machine its family, its package
manager and the command that installs a package. Validation compares your
answers with what the machine exposes.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/server-distributions/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-choose-distro
```

This folder holds the file `choix-distro.txt`. Open it in an editor and
replace each `<value>`:

1. `FAMILY`: the family of your distribution, in lowercase. The possible values
   are `debian`, `rhel`, `suse`, `arch` and `alpine`.
2. `PACKAGE_MANAGER`: the name of the installed package manager, without its
   path.
3. `INSTALL_CMD`: the command that installs a package with this manager, for
   instance for the `tree` package. Write it, do not run it.

## Constraints

- Each value comes from your machine, not from a guess.
- Keep the lines that start with `#`.
- No `<value>` may be left.

If you damage the file, `dsoxlab reset l1-choose-distro` gives you the starting
file back.

## Validation

```bash
dsoxlab check l1-choose-distro
```

Stuck? `dsoxlab hint l1-choose-distro` gives a hint, which costs points.

Choosing a distribution for your goal is covered in the lesson and its quiz.
