# Filter a log with grep and regular expressions

`grep` reads a file line by line and keeps the lines that contain a pattern.
A regular expression makes that pattern precise: "at the end of the line",
"a 5 followed by two digits", "anything but a semicolon". With four options,
the same tool selects lines, excludes some, extracts a piece of them, or
counts them.

Related page: [Basic regular expressions](https://www.stephane-robert.info/en/docs/linux/operate/regex-basics/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-grep-regex
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Build the practice file and see all of it

The exercises work on an inventory of machines, in the format
`name;service;port;state`. Create a practice folder:

```bash
mkdir ~/atelier-grep
cd ~/atelier-grep
```

The first two lines are given:

```bash
echo '# parc de l atelier' > parc.csv
echo 'web-01;frontal;8080;actif' >> parc.csv
```

Your turn: add these five lines with `>>`. Watch the `db-01` line: it ends
with a space after `actif`.

```text
web-02;frontal;8080;arrete
db-01;base;5432;actif 
cache-01;cache;6379;Actif
bastion-01;acces;22;maintenance
web-01;frontal;8443;actif
```

`cat -A` prints the file with its invisible characters: a `$` marks the end of
each line.

```bash
cat -A parc.csv
```

**Answer:**

```text
# parc de l atelier$
web-01;frontal;8080;actif$
web-02;frontal;8080;arrete$
db-01;base;5432;actif $
cache-01;cache;6379;Actif$
bastion-01;acces;22;maintenance$
web-01;frontal;8443;actif$
```

The space of `db-01` shows just before the `$`. If your file differs, start
it again with `>` on the first line.

## 📚 2. Search for a word, then ignore case

Before you run this command, predict: how many lines will it print?

```bash
grep actif parc.csv
```

**Answer:**

```text
web-01;frontal;8080;actif
db-01;base;5432;actif 
web-01;frontal;8443;actif
```

Three. `grep` tells upper case from lower case: `Actif`, on the `cache-01`
line, is not `actif`.

Your turn: find the `cache-01` line too. The option that ignores case is in
`grep --help`.

**Answer:**

`grep -i actif parc.csv` prints four lines. `-i` stands for *ignore case*.

## 📚 3. Anchor at the start and at the end of the line

`^` stands for the start of the line:

```bash
grep '^web' parc.csv
```

```text
web-01;frontal;8080;actif
web-02;frontal;8080;arrete
web-01;frontal;8443;actif
```

`$` stands for the end of the line. A pattern that holds `$` or `^` goes
between single quotes: the shell leaves it alone.

Predict: does `grep 'actif$' parc.csv` print the same three lines as in
exercise 2?

**Answer:**

```text
web-01;frontal;8080;actif
web-01;frontal;8443;actif
```

No, `db-01` is gone. Question: why? Read the output of `cat -A` again.

**Answer:**

Its line ends with a space, not with `actif`. `$` forgives nothing: the
character just before the end of the line must be the last one of the
pattern.

## 📚 4. Describe a number with a class and `{n}`

`[0-9]` is a class: it stands for one digit, any digit. `{4}` repeats what
comes before it four times. Braces belong to **extended** regular
expressions: they need the `-E` option.

```bash
grep -E ';[0-9]{4};' parc.csv
```

```text
web-01;frontal;8080;actif
web-02;frontal;8080;arrete
db-01;base;5432;actif 
cache-01;cache;6379;Actif
web-01;frontal;8443;actif
```

`bastion-01`, port `22`, does not show: it has only two digits between its
semicolons.

Your turn: complete the pattern to keep only the four-digit ports that start
with 8.

```text
grep -E ';8______;' parc.csv
```

**Answer:**

`grep -E ';8[0-9]{3};' parc.csv`: an 8, then three digits. The three `web`
lines remain.

## 📚 5. Exclude with `-v` and write the result to a file

`-v` inverts the selection: `grep` keeps the lines that do **not** contain
the pattern.

Your turn: write to `sans-commentaire.txt` every line of `parc.csv` except the
comment line, the one that starts with `#`.

**Answer:**

`grep -v '^#' parc.csv > sans-commentaire.txt`. The file holds the six machine
lines.

Run the same command again with `-n` added, then print the file with `cat`.
What changed?

**Answer:**

```text
2:web-01;frontal;8080;actif
3:web-02;frontal;8080;arrete
4:db-01;base;5432;actif 
5:cache-01;cache;6379;Actif
6:bastion-01;acces;22;maintenance
7:web-01;frontal;8443;actif
```

`-n` writes the line number **into** the file. It helps on screen, but a
result file must keep the lines as they are.

## 📚 6. Extract with `-o`, then remove duplicates with `sort -u`

`-o` prints only the part of the line that matches the pattern, instead of the
whole line. `[a-z]+` means "one lower-case letter or more":

```bash
grep -oE '^[a-z]+-[0-9]+' parc.csv
```

Before you run the command, predict: how many lines?

**Answer:**

```text
web-01
web-02
db-01
cache-01
bastion-01
web-01
```

Six, with `web-01` twice. The comment line does not start with a letter
followed by a dash: it gives nothing.

`sort -u` sorts the lines it receives and keeps each one once. Your turn:
write the list of names, without duplicates, to `machines.txt`.

**Answer:**

`grep -oE '^[a-z]+-[0-9]+' parc.csv | sort -u > machines.txt`:

```text
bastion-01
cache-01
db-01
web-01
web-02
```

## 📚 7. Count with `-c`

`-c` prints the number of matching lines instead of the lines.

Your turn: write to `nb-frontal.txt` the number of lines about the `frontal`
service.

**Answer:**

`grep -c frontal parc.csv > nb-frontal.txt`. The file holds `3`.

Add a machine whose line holds the word twice:

```bash
echo 'proxy-01;frontal;443;frontal-secours' >> parc.csv
```

Predict: will `grep -c frontal parc.csv` print `4` or `5`?

**Answer:**

`4`. `-c` counts **lines**, not words: a line that holds the pattern twice
counts once.

## 📚 8. Fix an extended pattern run without `-E`

In an extended expression, `|` means "or". This command should print the
stopped machines and those under maintenance:

```bash
grep 'arrete|maintenance' parc.csv
```

It prints nothing, and no error message. Question: what is missing?

**Answer:**

The `-E` option. Without it, `|`, `+` and `{4}` are plain characters: `grep`
looks for the text `arrete|maintenance`, which does not exist. With `-E`:

```text
web-02;frontal;8080;arrete
bastion-01;acces;22;maintenance
```

When a pattern with `+`, `|` or braces finds nothing, check the `-E` first.

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-grep
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. Print the challenge file without changing it:

```bash
cat acces.log
```

`acces.log` is read, never modified: your results go into new files. A `>`
redirection to `acces.log` would empty it.

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-grep-regex`. If `acces.log` got damaged,
`dsoxlab reset l1-grep-regex` puts it back.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| an expected line is missing with `$` | an invisible character, often a space, before the end of the line | look at the line with `cat -A` |
| a pattern with `+`, `\|` or `{n}` finds nothing | the `-E` option is missing | add `-E` |
| the shell changes the pattern | the pattern is not quoted | single quotes around the pattern |
| numbers at the start of the lines in the file | `-n` in the command | remove `-n` |
| the whole line instead of a piece | `-o` is missing | add `-o` |
| duplicates in a list | the list did not go through `sort -u` | add `\| sort -u` |
| an empty file after `>` | the command failed, or it was reading that same file | redirect to another file |
