# Redirect streams and chain commands with pipes

A command writes on two channels: standard output (channel 1) and the error
output (channel 2). Redirections send one or the other to a file, and the pipe
`|` passes a command's output to the next one. The shell makes these
connections, not the command.

Companion page: [Redirections and pipes](https://www.stephane-robert.info/en/docs/linux/fundamentals/files-and-text/redirections-pipes/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-redirections-pipes
```

Print the path of the work folder with `pwd` and keep it in sight: you will
come back to it for the challenge.

## 📚 1. Create a file with `>`, add to it with `>>`

Work in a practice folder:

```bash
mkdir -p ~/demo-flux
cd ~/demo-flux
```

`>` writes a command's output to a file:

```bash
echo "2026-07-20 OK sauvegarde quotidienne" > releve.txt
echo "2026-07-20 WARN espace disque faible" > releve.txt
```

Before printing the file, predict: how many lines does it hold?

**Answer:**

```text
student@ubuntu-vm:~/demo-flux$ cat releve.txt
2026-07-20 WARN espace disque faible
```

Only one: `>` replaces the file's content every time.

Your turn: fill the file up to five lines, two of them `WARN`, without losing
anything. `>>` appends to the end of the file instead of replacing it.

**Answer:**

With `>>` on each line. For instance:

```text
2026-07-20 WARN espace disque faible
2026-07-20 OK sauvegarde quotidienne
2026-07-21 OK rotation des journaux
2026-07-21 WARN certificat bientot expire
2026-07-22 OK sauvegarde quotidienne
```

## 📚 2. Write a number to a file

```bash
wc -l releve.txt
```

```text
5 releve.txt
```

```bash
wc -l < releve.txt
```

```text
5
```

`<` gives the file as the command's input: `wc` then does not know its name.

Question: which of the two forms puts only the number in a file?

**Answer:**

The second one. Your turn: write the number of lines of `releve.txt` to
`nombre.txt`. `wc -l < releve.txt > nombre.txt` does it.

## 📚 3. Watch `>` empty a file

```bash
echo "ligne A" > important.txt
cat important.txt
```

`grep WARN file` prints the lines of the file that contain the word `WARN`.
Here, the file `absent.txt` does not exist. Before running the next line,
predict: what will `important.txt` hold afterwards?

```bash
grep WARN absent.txt > important.txt
cat important.txt
```

**Answer:**

```text
grep: absent.txt: No such file or directory
```

`cat` prints nothing any more: `important.txt` is empty. The shell opens and
empties the file **before** running `grep`, and `grep` failed. Never redirect
to a file you want to keep, nor to the one you are reading.

## 📚 4. Send the error output to a file

```bash
ls releve.txt absent.txt
```

```text
ls: cannot access 'absent.txt': No such file or directory
releve.txt
```

One error line, one result line. Predict what the screen shows with this
command:

```bash
ls releve.txt absent.txt > ok.txt
```

**Answer:**

```text
ls: cannot access 'absent.txt': No such file or directory
```

The error stays on the screen: `>` only takes channel 1. For channel 2, you
write `2>`:

```bash
ls releve.txt absent.txt > ok.txt 2> ko.txt
```

The screen stays empty. `ok.txt` holds `releve.txt`, and `ko.txt` the error
message.

Your turn: make `head absent.txt` fail and keep only its message in
`message.txt`.

**Answer:**

`head absent.txt 2> message.txt`, then `cat message.txt`:

```text
head: cannot open 'absent.txt' for reading: No such file or directory
```

## 📚 5. Merge both outputs, in the right order

Complete the command so that the screen stays empty and both lines go to the
file:

```text
ls releve.txt absent.txt > tout-ls.txt ____
```

**Answer:**

`2>&1`: "send channel 2 to the same place as channel 1". The file then holds
both lines:

```text
ls: cannot access 'absent.txt': No such file or directory
releve.txt
```

Now, this version leaves the error on the screen:

```bash
ls releve.txt absent.txt 2>&1 > tout-ls.txt
```

```text
ls: cannot access 'absent.txt': No such file or directory
```

Question: what must change?

**Answer:**

The order. `2>&1` copies where channel 1 goes at the moment it is read.
Written before `> tout-ls.txt`, it sends the error to the screen, where channel
1 still was. Always write `> file` first, then `2>&1`.

## 📚 6. Chain two commands with a pipe

The pipe `|` passes a command's output to the input of the next one, with no
file in between. `grep` keeps the lines that contain a word:

```bash
grep WARN releve.txt | wc -l
```

```text
2
```

Your turn: write the number of `OK` lines to `nb-ok.txt`, in a single command.

**Answer:**

`grep OK releve.txt | wc -l > nb-ok.txt`. The file holds `3`.

## 📚 7. The pipe ignores the error output

Before running this command, predict: will `wc` print `1` or `2`?

```bash
ls releve.txt absent.txt | wc -l
```

**Answer:**

```text
ls: cannot access 'absent.txt': No such file or directory
1
```

The pipe only carries channel 1. The error shows on the screen, and `wc` only
counts the `releve.txt` line.

Your turn: get both lines counted, with what you saw in exercise 5.

**Answer:**

`ls releve.txt absent.txt 2>&1 | wc -l` prints `2`: `2>&1`, written before the
`|`, sends the error into the pipe too.

## 🧹 Cleanup

```bash
cd
rm -r ~/demo-flux
```

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at the
start with `pwd`. Print the challenge file without changing it:

```bash
cat journal.log
```

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-redirections-pipes`. If an unlucky `>` emptied
`journal.log`, `dsoxlab reset l1-redirections-pipes` puts it back.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| an empty file after `>` | the command failed, or it was reading that same file | redirect to another file |
| the error stays on the screen | `>` alone only takes channel 1 | `2>` for the error, `> file 2>&1` for both |
| the error stays on the screen with `2>&1` | `2>&1` is written before `> file` | `> file` first, then `2>&1` |
| `wc -l file` also prints the name | `wc` knows the file's name | `wc -l < file`, or a pipe |
| a count at the end of a pipe misses the error | the pipe only carries channel 1 | `2>&1` before the pipe |
