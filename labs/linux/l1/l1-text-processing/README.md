# Transform and aggregate text with cut, sort, uniq, sed and awk

A text data file is lines cut into fields by a separator. The shell tools draw
facts from it without a spreadsheet: `cut` isolates a column, `sort` sorts,
`uniq -c` counts, `awk` computes, `tr` and `sed` replace. Each one does one
thing; the work is picking the right one.

Related page: [Filtering and transforming text](https://www.stephane-robert.info/en/docs/linux/fundamentals/files-and-text/filter-text/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-text-processing
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Build the practice file

The exercises work on a log of interventions, in the format
`agent:minutes:service:date`. Create a practice folder:

```bash
mkdir ~/atelier-texte
cd ~/atelier-texte
```

The first two lines are given:

```bash
echo 'adrien:35:reseau:2026-03-02' > releve.txt
echo 'elodie:120:stockage:2026-03-02' >> releve.txt
```

`>` sends the output of `echo` into the file and replaces everything it held.
`>>` adds it at the end, without erasing anything. With `>` on the second
line, `releve.txt` would only keep elodie's line.

Your turn: add these six lines with `>>`, then print the file with `cat`.

```text
bruno:9:sauvegarde:2026-03-03
adrien:10:sauvegarde:2026-03-03
zoe:5:messagerie:2026-03-04
elodie:12:stockage:2026-03-04
bruno:90:reseau:2026-03-05
zoe:30:reseau:2026-03-06
```

Each line has four fields separated by `:`: the agent, the minutes spent, the
service, the date. `cat releve.txt` must print eight lines.

## 📚 2. Slice a column with `cut`

`-d` gives the separator, `-f` the field number:

```bash
cut -d: -f1 releve.txt
```

```text
adrien
elodie
bruno
adrien
zoe
elodie
bruno
zoe
```

Your turn: print the service column. Before you run the command, predict: how
many lines?

**Answer:**

`cut -d: -f3 releve.txt` prints eight lines, duplicates included. `cut` slices
each line, it sorts nothing and removes nothing.

## 📚 3. Keep each value once with `sort -u`

`sort -u` sorts the lines it receives and keeps each one once. The pipe `|`
hands it the output of `cut`:

```bash
cut -d: -f1 releve.txt | sort -u
```

Predict: how many agents?

**Answer:**

```text
adrien
bruno
elodie
zoe
```

Four. Your turn: write the list of services, without duplicates, to
`services.txt`.

**Answer:**

`cut -d: -f3 releve.txt | sort -u > services.txt`:

```text
messagerie
reseau
sauvegarde
stockage
```

## 📚 4. Count with `uniq -c`, first without sorting

`uniq -c` writes each line preceded by its number of repeats. First put the
service column into a file:

```bash
cut -d: -f3 releve.txt > colonne.txt
```

Before you run `uniq -c colonne.txt`, predict: which number will show in front
of `reseau`?

**Answer:**

```text
      1 reseau
      1 stockage
      2 sauvegarde
      1 messagerie
      1 stockage
      2 reseau
```

`reseau` shows twice, with 1 then 2, although there are three `reseau` lines.
`uniq` only compares a line with the one just before: it only groups lines
that follow each other.

Your turn: write the right count to `par-service.txt`, without changing
`colonne.txt`.

**Answer:**

Sort first, so that identical lines follow each other:
`sort colonne.txt | uniq -c > par-service.txt`.

```text
      1 messagerie
      3 reseau
      2 sauvegarde
      2 stockage
```

Going through `colonne.txt` avoids a long chain of pipes: working in two
commands is allowed.

## 📚 5. Add up a column with `awk`

`cut` can slice, not compute. `awk` reads the file line by line and cuts each
line into fields: `-F` sets the separator, and `$2` is the second field. The
block between braces runs on every line.

```bash
awk -F: '{print $2}' releve.txt
```

```text
35
120
9
10
5
12
90
30
```

A block preceded by `END` runs only once, after the last line. `total += x`
adds `x` to the variable `total`, which starts at zero. Your turn: complete
the command so that it prints the sum of the minutes.

```text
awk -F: '{total += __} END {print total}' releve.txt
```

**Answer:**

`awk -F: '{total += $2} END {print total}' releve.txt` prints `311`. Add
`> minutes.txt` at the end to write it to a file.

A condition placed before the braces picks the lines: the block only runs
when it is true. `$1 == "bruno"` compares the first field with the text
`bruno`, with two equal signs.

```bash
awk -F: '$1 == "bruno" {total += $2} END {print total}' releve.txt
```

This command prints `99`, that is 9 + 90. Your turn: print elodie's minutes.

**Answer:**

`awk -F: '$1 == "elodie" {total += $2} END {print total}' releve.txt` prints
`132`. With a single equal sign, `$1 = "elodie"` no longer compares anything:
it replaces the first field, the condition is always true, and you get
everyone's total again, `311`.

## 📚 6. Change the separator with `tr`, then `sed`

`tr` replaces characters one for one. It does not read a file name: you send
it the content with `<`.

```bash
tr ':' '|' < releve.txt
```

```text
adrien|35|reseau|2026-03-02
elodie|120|stockage|2026-03-02
...
```

`sed 's/old/new/'` replaces text on each line. Before you run this command,
predict: how many `:` will be replaced on each line?

```bash
sed 's/:/|/' releve.txt
```

**Answer:**

```text
adrien|35:reseau:2026-03-02
elodie|120:stockage:2026-03-02
...
```

Only one, the first. Without an option, `sed` stops after the first
replacement on each line. Your turn: write to `releve-barres.txt` the version
with `|` everywhere. The option to add after the last `/` is `g`, for
*global*.

**Answer:**

`sed 's/:/|/g' releve.txt > releve-barres.txt`.

So far, `sed` has only printed. With `-i`, it changes the file itself, and
`-i.bak` first keeps the old version under the same name followed by `.bak`.
Work on a copy:

```bash
cp releve.txt copie.txt
sed -i.bak 's/reseau/lan/' copie.txt
ls copie.txt*
```

`sed` prints nothing, and `ls` shows two files: `copie.txt` and
`copie.txt.bak`. Your turn: show the changed lines with `diff`, the old file
first. Predict: how many lines?

**Answer:**

`diff copie.txt.bak copie.txt` shows lines 1, 7 and 8, the three `reseau`
lines: `<` gives the old line, `>` the new one.

```text
1c1
< adrien:35:reseau:2026-03-02
---
> adrien:35:lan:2026-03-02
7,8c7,8
< bruno:90:reseau:2026-03-05
< zoe:30:reseau:2026-03-06
---
> bruno:90:lan:2026-03-05
> zoe:30:lan:2026-03-06
```

To go back, put the backup in its place: `mv copie.txt.bak copie.txt`.
`diff releve.txt copie.txt` then prints nothing: the two files are identical.
A second `sed -i.bak` on the same file would have replaced the backup: go back
before you correct again.

## 📚 7. Protect a separator the shell interprets

This command should print the service column of `releve-barres.txt`:

```bash
cut -d| -f3 releve-barres.txt
```

It prints two error messages, in an order that can vary. The start of the
`command not found` line changes with the distribution:

```text
cut: option requires an argument -- 'd'
Try 'cut --help' for more information.
-f3: command not found
```

Question: what did the shell do with the `|`?

**Answer:**

It read it as a pipe, before `cut` could see it. It ran `cut -d` without a
separator, and tried to hand its output to a command named `-f3`. Between
single quotes, the `|` reaches `cut` as it is:

```bash
cut -d'|' -f3 releve-barres.txt
```

Remember the rule: `|`, `;`, `&` and the space go between single quotes, in
`cut -d` as in `awk -F`.

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-texte
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. Print the challenge file without changing it:

```bash
cat ventes.csv
```

`ventes.csv` is read, never modified: your results go into new files. A `>`
redirection to `ventes.csv` would empty it.

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-text-processing`. If `ventes.csv` got damaged,
`dsoxlab reset l1-text-processing` puts it back.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `command not found` after a `cut -d` or an `awk -F` | the separator is not quoted and the shell interpreted it | single quotes around the separator |
| the same value counted on two lines by `uniq -c` | the lines were not sorted | `sort` before `uniq -c` |
| duplicates in a list | the list did not go through `sort -u` | add `sort -u` |
| `awk` prints a wrong sum or `0` | wrong separator or wrong field number | check `-F` and count the fields of a line |
| `sed` only replaces the first character | the `g` option is missing | `s/old/new/g` |
| `tr: extra operand` | `tr` does not read a file name | send the file with `<` |
