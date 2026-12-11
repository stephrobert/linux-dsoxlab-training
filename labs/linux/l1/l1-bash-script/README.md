# Write a first Bash script: variables, a loop and a condition

A Bash script is a text file that holds commands, read and run one after the
other. It can receive arguments, keep values in variables, repeat an action on
each line of a file and decide on its exit code. That code tells other
programs whether the script succeeded.

Related page: [Write a first script](https://www.stephane-robert.info/en/docs/linux/fundamentals/shell-efficiency/first-script/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-bash-script
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Install and get started with the nano editor

A script of several lines is written in a text editor. This course uses
`nano`. Check that it is installed:

```bash
command -v nano
```

If the command prints nothing, `nano` is missing: this is common on a minimal
install. Install it. `sudo` asks for your password.

On Debian or Ubuntu:

```bash
sudo apt install nano
```

On RHEL or AlmaLinux:

```bash
sudo dnf install nano
```

`nano file` opens the file, or creates it if it does not exist. You type your
text directly. At the bottom of the screen, `^` stands for the `Ctrl` key:
`Ctrl+O` then `Enter` saves, `Ctrl+X` quits.

If you cannot install `nano`, `vi` is present on all these distributions: `i`
to write, then `Esc` and `:wq` followed by `Enter` to save and quit.

## 📚 2. Build the practice logs

Create a practice folder and go into it:

```bash
mkdir -p ~/atelier-scripts
cd ~/atelier-scripts
```

The exercises work on a backup log, in the format `date site state`. The
first line is given:

```bash
echo '2026-07-19 comptabilite ok' > journal.txt
```

Your turn: add three lines with `>>`, one of them with the state `echec`.
Then create `journal-propre.txt` with two lines in `ok`.

**Answer:**

For example:

```bash
echo '2026-07-19 messagerie ok' >> journal.txt
echo '2026-07-20 comptabilite echec' >> journal.txt
echo '2026-07-20 messagerie ok' >> journal.txt
echo '2026-07-21 comptabilite ok' > journal-propre.txt
echo '2026-07-21 messagerie ok' >> journal-propre.txt
```

Question: how many `ok` and `echec` lines does `journal.txt` hold?

**Answer:**

Three `ok` and one `echec`, four lines in all. Note these numbers: your
scripts will have to find them.

## 📚 3. Write and run a first script

Open `nano bonjour.sh` and type these two lines, then save and quit:

```bash
#!/usr/bin/env bash
echo "Bonjour $USER"
```

The first line is called the **shebang**: it says which program must read the
file, here `bash`.

Predict: will `./bonjour.sh` run?

```bash
./bonjour.sh
echo $?
```

**Answer:**

No: the shell answers `Permission denied`, and `echo $?` prints `126`. `$?`
holds the exit code of the last command: `126` means "found, but not
executable". A new file never has the `x` permission.

Your turn: make the script executable, then run it again.

**Answer:**

`chmod +x bonjour.sh`, then `./bonjour.sh` prints `Bonjour` followed by your
user name.

Now run it without `./`:

```bash
bonjour.sh
echo $?
```

**Answer:**

The shell answers `command not found`, and `$?` is `127`: "not found". The
shell does not look for commands in the current folder. `./` gives it the
exact path.

## 📚 4. Store a value in a variable

Predict what the shell answers to this line, typed in the terminal:

```bash
nom = alice
```

**Answer:**

`nom: command not found`. With spaces, the shell reads a command `nom`
followed by two arguments. `echo "[$nom]"` then prints `[]`: the variable is
empty.

Your turn: fix the assignment so that `echo "[$nom]"` prints `[alice]`.

**Answer:**

`nom=alice`, without spaces around the `=`. `$nom` then reads the value.

## 📚 5. Receive an argument

Write `args.sh` with `nano`, then make it executable:

```bash
#!/usr/bin/env bash
echo "premier : $1"
echo "nombre : $#"
```

`$1` holds the first argument of the script, `$#` the number of arguments.
Predict what these two runs print:

```bash
./args.sh journal.txt
./args.sh
```

**Answer:**

```text
premier : journal.txt
nombre : 1
premier : 
nombre : 0
```

Without an argument, `$1` is empty and the script goes on without an error. A
script that expects a file must think of that case.

## 📚 6. Read a file line by line

`while read` reads one line per turn of the loop and stores its words in
variables, in order. `< "$1"` after `done` gives the file received as argument
to the whole loop. Write `lire.sh`, completing the third variable name:

```text
#!/usr/bin/env bash
while read -r date site ____; do
  echo "site=$site etat=$etat"
done < "$1"
```

Make it executable. Predict: how many lines will `./lire.sh journal.txt`
print?

**Answer:**

The third name is `etat`, since the `echo` line reads it. The script prints
four lines, one per line of the log:

```text
site=comptabilite etat=ok
site=messagerie etat=ok
site=comptabilite etat=echec
site=messagerie etat=ok
```

## 📚 7. Count with a condition

Copy the script, then open the copy:

```bash
cp lire.sh echecs.sh
nano echecs.sh
```

The script must print `ECHECS=<n>` and `TOTAL=<n>`. Before the loop, add
`echecs=0` and `total=0`. `$(( ))` does integer arithmetic: in the loop,
replace the `echo` line with `total=$((total + 1))`, then complete this
line:

```text
  if [ "$etat" = ____ ]; then echecs=____; fi
```

After `done`, add two `echo` lines that print `ECHECS=` and `TOTAL=` followed
by the counters.

**Answer:**

```bash
#!/usr/bin/env bash
echecs=0
total=0
while read -r date site etat; do
  total=$((total + 1))
  if [ "$etat" = echec ]; then echecs=$((echecs + 1)); fi
done < "$1"
echo "ECHECS=$echecs"
echo "TOTAL=$total"
```

`./echecs.sh journal.txt` prints `ECHECS=1` and `TOTAL=4`, the numbers of
exercise 2. `=` compares the exact word: an upper-case letter or a typo in the
log leaves the counter at 0.

## 📚 8. Choose the exit code

`exit` ends the script with the code you give it. `[ "$echecs" -gt 0 ]` is
true when the counter is greater than 0.

Your turn: finish `echecs.sh` so that it exits with code `1` when there is at
least one failure, and `0` otherwise, with an `exit` in each case.

**Answer:**

Add at the end:

```bash
if [ "$echecs" -gt 0 ]; then
  exit 1
fi
exit 0
```

Predict the exit code of each run, then check:

```bash
./echecs.sh journal.txt
echo $?
./echecs.sh journal-propre.txt
echo $?
```

**Answer:**

`1` for `journal.txt`, `0` for `journal-propre.txt`. Type `echo $?` a second
time: it prints `0`, because `$?` gives the code of the last command, which is
now the first `echo`.

Always test both cases. A script that wrote `exit 1` without a condition
would pass the test on `journal.txt` and fail on `journal-propre.txt`.

Last check: put a `#` at the start of the four lines you added, to turn them
into comments. Predict the exit code on `journal.txt`, which holds a failure.

**Answer:**

`0`. Without `exit`, the script returns the code of its last command, the last
`echo`, which succeeded. It reports a success despite the failure. Remove the
`#`.

## 📚 9. The counter stuck at zero

Write `panne.sh` and make it executable:

```bash
#!/usr/bin/env bash
total=0
cat "$1" | while read -r date site etat; do
  total=$((total + 1))
done
echo "TOTAL=$total"
```

Predict what `./panne.sh journal.txt` prints.

**Answer:**

`TOTAL=0`, although the log has four lines.

`bash -x` prints each command before running it, preceded by a `+`. Run
`bash -x ./panne.sh journal.txt`. Question: does `total` go up in the loop?
What is it on the last line?

**Answer:**

The trace shows `+ total=1` up to `+ total=4`, then `+ echo TOTAL=0`. Behind
a pipe `|`, the loop runs in a copy of the shell. That copy goes away at the
end of the pipe, with its counter.

Your turn: fix the script without changing the inside of the loop.

**Answer:**

Remove `cat "$1" |` and give the file after `done`, as in exercise 6:
`done < "$1"`. The script prints `TOTAL=4`.

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-scripts
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. Print the challenge file without changing it:

```bash
cat serveurs.txt
```

Each line holds a name and a state. Now follow the challenge statement
(`dsoxlab challenge`). When you are done, click **4 Check** in the learning
workspace, or run `dsoxlab check l1-bash-script`.
`dsoxlab reset l1-bash-script` puts the folder back in its starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `Permission denied`, code 126 | the script has no `x` permission | `chmod +x` on the script |
| `command not found`, code 127 | the script is run without `./` | run `./script.sh` |
| `nom: command not found` | spaces around the `=` of an assignment | `name=value`, without spaces |
| a counter stays at 0 | the loop is behind a pipe, or the compared word differs | `done < file`; check the exact word |
| the script exits with 0 despite an error | no `exit` depends on the count | end with a conditional `exit` |
| `nano: command not found` | `nano` is not installed | install it (exercise 1) or use `vi` |
