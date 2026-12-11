# Get help from the command line

Nobody remembers every command or every option. This course has you practise
the challenge's loop: start from a need, find the command, find its option, run
it and write the result to a file.

Companion page: [Getting help from the command line](https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/getting-help/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-get-help
```

Print the path of the work folder with `pwd` and keep it in sight: you will
come back to it for the challenge.

## 📚 1. Check that the help tools are there

On a minimal install, the documentation may be missing. `command -v` prints
the path of each command it finds, and nothing for the missing ones:

```bash
command -v man apropos whatis
```

Question: how many lines do you expect if everything is installed?

**Answer:**

Three, one per command:

```text
/usr/bin/man
/usr/bin/apropos
/usr/bin/whatis
```

If some are missing, the `man-db` package is not installed. That is often the
case on a minimal image or in a container. Installing it needs administrator
rights: the lesson gives the command for each distribution.

## 📚 2. Find a command from a need

`apropos` searches for a word in the one-line description of every manual
page. You are looking for the command that prints the lines of a file starting
from the last one:

```bash
apropos reverse
```

```text
col (1)              - filter reverse line feeds from input
rev (1)              - reverse lines characterwise
tac (1)              - concatenate and print files in reverse
xxd (1)              - make a hex dump or do the reverse.
```

Question: which one meets the need?

**Answer:**

`tac`, which prints files in reverse. `rev` reverses the characters of each
line, which is not the same thing. The `(1)` is the manual section: 1 for
commands. On some distributions, pages from section 3 (programming) show up
too: ignore them.

Your turn: find the command that sorts the lines of a text file, then confirm
with `whatis`, which prints the description of a command whose name you know.

**Answer:**

`apropos sort` finds it, and `whatis sort` confirms:

```text
sort (1)             - sort lines of text files
```

## 📚 3. Rephrase a search that fails

```bash
apropos trier
```

```text
trier: nothing appropriate.
```

Question: why nothing?

**Answer:**

The descriptions are in English, and `apropos` only searches their words.
"trier" is French and is not in them; "sort" is.

Your turn: find the command that compares two files line by line.

**Answer:**

`apropos compare` gives several answers:

```text
cmp (1)              - compare two files byte by byte
comm (1)             - compare two sorted files line by line
diff (1)             - compare files line by line
```

The description decides: `diff` compares line by line, `cmp` byte by byte,
and `comm` wants two files already sorted.

## 📚 4. Find an option, then run the command

Once the command is found, its option remains. Run `sort --help`: the first
line is the synopsis, and the list of options follows.

Your turn: find the option that sorts in reverse, then sort `/etc/shells` in
reverse. This file lists the machine's shells.

**Answer:**

```text
  -r, --reverse               reverse the result of comparisons
```

```text
/usr/bin/sh
/usr/bin/rbash
/usr/bin/dash
/usr/bin/bash
# /etc/shells: valid login shells
/bin/sh
/bin/rbash
/bin/dash
/bin/bash
```

`sort --help` is 72 lines long. If you prefer to search: `man sort`, then type
`/reverse` and Enter, `n` for the next match, `q` to quit.

Question: what does `tac /etc/shells` do differently?

**Answer:**

`tac` turns the file's order around, from the last line to the first. `sort -r`
sorts the lines in reverse alphabetical order. The two outputs are not the
same.

## 📚 5. Write the output to a file

The challenge is handed in as files. `>` writes a command's output to a file
instead of the screen, and replaces its content.

Work in a practice folder:

```bash
mkdir /tmp/cours-aide
cd /tmp/cours-aide
```

Your turn: write `/etc/shells` sorted in reverse to `shells.txt`, then check
with `cat`.

Question: what does the terminal show when you run the command with `>`?

**Answer:**

Nothing: the output goes to the file. `sort -r /etc/shells > shells.txt`, then
`cat shells.txt` prints the sorted list.

Never point `>` at the file you are reading: it would be emptied before being
read.

## 📚 6. Know which command the shell runs

Before running this command, predict: does `echo --help` print some help?

```bash
echo --help
```

```text
--help
```

`echo` just printed the word. `type -a` says which command the shell runs when
you type a name:

```bash
type -a echo
```

```text
echo is a shell builtin
echo is /usr/bin/echo
echo is /bin/echo
```

Your turn: do the same for `pwd`, then say which version the shell runs.

**Answer:**

```text
pwd is a shell builtin
pwd is /usr/bin/pwd
pwd is /bin/pwd
```

The first line wins: the shell runs its builtin. Yet `man pwd` describes the
`/usr/bin/pwd` program. A builtin is documented with `help`: `help pwd`.

## 🧹 Cleanup

```bash
cd
rm -r /tmp/cours-aide
```

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at the
start with `pwd`.

Print the challenge file without changing it:

```bash
cat donnees.txt
```

It holds a few log lines. Now follow the challenge statement
(`dsoxlab challenge`). When you are done, click **4 Check** in the learning
workspace, or run `dsoxlab check l1-get-help`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `apropos: command not found` | `man-db` is not installed | see the lesson to install it |
| `nothing appropriate` | the word is not in the English descriptions | try another English word |
| too many results | the word is common | add a second word, keep section `(1)` |
| `--help` prints the word as is | it is a shell builtin | `help <command>` |
| an empty file after `>` | the destination was also the file being read | write to another file |
