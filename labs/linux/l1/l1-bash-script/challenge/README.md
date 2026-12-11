# Write a first Bash script: variables, a loop and a condition

## The situation

A monitoring file lists hosts and their state, one per line: `name up` or
`name down`. The team wants a script that draws a summary from it, and an exit
code another program can read to know whether everything is fine.

Validation runs your script, reads its output and its exit code, then runs it
again on another file.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/shell-efficiency/first-script/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-bash-script
```

This folder holds `serveurs.txt`. Write in it a script `rapport.sh` that,
run as `./rapport.sh serveurs.txt`:

1. reads the file it receives as first argument, whatever its name;
2. prints exactly two lines, and nothing else: `UP=<n>`, then `DOWN=<n>`,
   with the number of hosts in each state;
3. exits with an error code (other than 0) when at least one host is `down`,
   and with code 0 otherwise.

The script runs directly with `./rapport.sh`.

## Constraints

- Do not change `serveurs.txt`.
- Validation runs the script again on a file where every host is `up`: the
  count and the exit code must depend on the file read.

`dsoxlab reset l1-bash-script` gives you the starting folder back.

## Validation

```bash
dsoxlab check l1-bash-script
```

Stuck? `dsoxlab hint l1-bash-script` gives a hint, which costs points.
