# Read and decode a command

A command does not receive a sentence: it receives a list of words. The first
one is the command, those starting with `-` are options, the others are
arguments. This course has you read that split, then write commands that copy,
cut and redirect.

Companion page: [Anatomy of a Linux command](https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/command-anatomy/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-read-a-command
```

Print the path of the work folder with `pwd` and keep it in sight: you will
come back to it for the challenge.

The course works in a practice folder, `/tmp/cours-commande`. `mkdir` creates a
folder, `cd` goes into it:

```bash
mkdir /tmp/cours-commande
cd /tmp/cours-commande
```

## 📚 1. Split a line into command, options and arguments

Before running anything, look at this line:

```text
head -n 3 /etc/os-release
```

Spot the command, the option, the option's value and the argument.

**Answer:**

`head` is the command: it prints the start of a file. `-n` is the option: it
sets the number of lines. `3` is the value of that option. `/etc/os-release` is
the argument: the file to read.

Run it:

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
```

Three lines, as asked.

## 📚 2. Copy a file

`cp` copies a file. It takes two arguments: the source first, the destination
second.

```bash
cp /etc/os-release identite.txt
```

Check with `ls`, then print the copy with `cat`.

Question: what does `cp identite.txt` answer, with a single argument? Predict,
then run it.

**Answer:**

```text
cp: missing destination file operand after 'identite.txt'
Try 'cp --help' for more information.
```

The destination is missing, a required argument. `cp` says so and does nothing.

## 📚 3. The order of the arguments matters

You wanted a backup of `identite.txt` named `sauvegarde.txt`, and you typed the
following line. Run it:

```bash
cp sauvegarde.txt identite.txt
```

Question: what does `cp` say, and why?

**Answer:**

```text
cp: cannot stat 'sauvegarde.txt': No such file or directory
```

`cp` reads its arguments in order: it looks for a source named
`sauvegarde.txt`, which does not exist. Had it existed, `cp` would have
overwritten `identite.txt` without asking.

Your turn: fix the command with the Up arrow, without typing it all again, to
create `sauvegarde.txt`.

## 📚 4. Give an option its value

An option that takes a value takes the word that follows it, whatever it is.

```bash
head -n 2 identite.txt
```

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
```

Your turn: print the first four lines with the long form of the option,
`--lines=`.

**Answer:**

`head --lines=4 identite.txt` prints four lines. The long form joins the value
to the option with a `=`.

Now run this line, where the value was forgotten:

```bash
head -n identite.txt
```

```text
head: invalid number of lines: ‘identite.txt’
```

`-n` took the next word as its value, even though it was the file name.

Question: which of these two lines works, `head -vn2 identite.txt` or
`head -n2v identite.txt`? `-v` prints the file name first.

**Answer:**

The first one. In a group of short options, an option that takes a value ends
the group: `-vn2` reads as `-v -n 2`. In `-n2v`, the value of `-n` becomes
`2v`:

```text
head: invalid number of lines: ‘2v’
```

## 📚 5. Find an option in a `--help`

Nobody remembers every option. Each command describes them when you pass it
`--help`.

```bash
cp --help
```

The output is 93 lines long: scroll with the mouse wheel. The first line is the
synopsis, the summary of the command's form:

```text
Usage: cp [OPTION]... [-T] SOURCE DEST
```

| Notation | Meaning |
|---|---|
| `[OPTION]` | optional |
| `...` | may repeat |
| `SOURCE DEST` | required, in this order |

Your turn: find the `cp` option that asks before overwriting a file. Then copy
`identite.txt` to `sauvegarde.txt` with that option, and answer `n`.

**Answer:**

```text
  -i, --interactive            prompt before overwrite (overrides a previous -n
```

```text
cp: overwrite 'sauvegarde.txt'?
```

With `n`, `cp` copies nothing.

## 📚 6. Write the output to a file

`>` sends what a command prints to a file, instead of the screen.

Your turn: write the first two lines of `identite.txt` to `debut.txt`, then
print `debut.txt`.

**Answer:**

`head -n 2 identite.txt > debut.txt`, then `cat debut.txt`:

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
```

Now, a deliberate mistake, on the copy only:

```bash
head -n 2 identite.txt > identite.txt
cat identite.txt
```

Question: where did the content go?

**Answer:**

`cat` prints nothing: `identite.txt` is empty. The shell empties the
destination file **before** running `head`, which then reads an empty file.
That is why the challenge asks you not to touch `source.txt`.

Repair it with the move from exercise 2.

## 📚 7. A file whose name starts with a dash

`touch` creates an empty file. Create one whose name starts with a dash:

```bash
touch ./-liste.txt
head -n 1 -liste.txt
```

```text
head: invalid option -- 'l'
Try 'head --help' for more information.
```

Question: what does `head` understand?

**Answer:**

It takes `-liste.txt` as options, and `l` is not an option of `head`.

Your turn: print this file without an error, in two ways.

**Answer:**

`head -n 1 -- -liste.txt`: `--` says the options are over.
`head -n 1 ./-liste.txt`: with `./`, the name no longer starts with a dash.

## 🧹 Cleanup

Go back to your home directory, then delete the practice folder. `rm -r`
deletes a folder and everything in it, without asking:

```bash
cd
rm -r /tmp/cours-commande
```

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at the
start with `pwd`.

Print the challenge file without changing it:

```bash
cat source.txt
```

It has five lines. Now follow the challenge statement (`dsoxlab challenge`).
When you are done, click **4 Check** in the learning workspace, or run
`dsoxlab check l1-read-a-command`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `missing destination file operand` | `cp` is missing an argument | the source, then the destination |
| `cannot stat` | the source does not exist | check the name with `ls`, complete it with Tab |
| `invalid number of lines` | the value of `-n` is missing or misplaced | `-n` followed by the number, right after |
| an empty file after `>` | the destination was also the file being read | write to another file |
| `invalid option` on a file name | the name starts with a dash | `--` before the name, or `./` in front |
