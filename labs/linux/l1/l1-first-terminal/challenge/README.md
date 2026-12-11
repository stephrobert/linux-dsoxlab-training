# First steps in the terminal

## The situation

You have just opened your first terminal. Before going further, you record
four facts about your session: who you are, the name of the machine, your home
directory and the system date.

Validation compares your answers with the real state of the machine. A value
you invent or copy from an example fails.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/terminal-prompt/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is already
started and the terminal opens in this folder. On the command line, start the
lab, it puts you there:

```bash
dsoxlab run l1-first-terminal
```

This folder already holds the file
`premiers-pas.txt`, with four lines to fill in:

```text
USER: <value>
MACHINE: <value>
HOME: <value>
DATE: <value>
```

Open this file in an editor and replace each `<value>` with the real value:

- `USER`: your user name;
- `MACHINE`: the name of the machine;
- `HOME`: the full path of your home directory. It is stored in the `HOME`
  variable;
- `DATE`: the output of the `date` command, run now.

## Constraints

- Edit the file in an editor. Do not recreate it.
- Keep the header lines that start with `#`.
- No `<value>` may be left.
- Copy the values as the system prints them, without guessing.

If you damage the file, `dsoxlab reset l1-first-terminal` gives you the
starting file back.

## Validation

```bash
dsoxlab check l1-first-terminal
```
