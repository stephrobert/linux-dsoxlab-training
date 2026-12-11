# Set exact file permissions with chmod

Each file carries three sets of permissions, called triplets: one for its
owner (`u`), one for its group (`g`), one for the others (`o`). Each triplet
says who can read (`r`), change (`w`) and run (`x`). `chmod` sets these
permissions, with letters or digits. Every exercise runs under your own
account, on your own files: you do not need `sudo`.

Related page: [Change permissions](https://www.stephane-robert.info/en/docs/linux/fundamentals/users-permissions-processes/change-permissions/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-permissions-ugo
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Build the practice files

Create a practice folder and go into it:

```bash
mkdir -p ~/atelier-droits
cd ~/atelier-droits
```

The first file is given:

```bash
echo 'liste des courses' > carnet.txt
```

Your turn: create `equipe.txt`, which holds `reunion lundi`, then `outil.sh`,
which holds the line `echo bonjour`, then a folder `coffre` with a file
`plan.txt` in it that holds `trajet`.

**Answer:**

```bash
echo 'reunion lundi' > equipe.txt
echo 'echo bonjour' > outil.sh
mkdir coffre
echo 'trajet' > coffre/plan.txt
```

Question: are your new files executable?

**Answer:**

No. A file never gets the `x` permission when it is created. Its other
permissions depend on a setting of your machine, the mask (`umask`): the
lesson [Linux permissions](https://www.stephane-robert.info/en/docs/linux/fundamentals/users-permissions-processes/linux-permissions/)
explains it.

## 📚 2. Read a mode

```bash
ls -l
```

The first column has ten characters. The first one gives the type: `-` for a
file, `d` for a folder. The next nine are the three triplets, in the order
owner, group, others. On a machine where SELinux is active, a dot follows
these ten characters: it marks an SELinux label, unrelated to permissions.

Each triplet can also be written as one digit: `r` counts 4, `w` counts 2,
`x` counts 1, added up. `rw-` is 6, `r--` is 4, `rwx` is 7. `stat` prints that
number directly:

```bash
stat -c '%a %n' carnet.txt
```

`%a` prints the mode in digits, `%n` the file name. Read the first column of
`ls -l` for `outil.sh`, and predict: which number will `stat` print?

**Answer:**

If `ls -l` shows `-rw-r--r--`, `stat -c '%a %n' outil.sh` prints
`644 outil.sh`. If it shows `-rw-rw-r--`, it prints `664 outil.sh`. `stat`
reads the same permissions as the lab's validation.

## 📚 3. Make a script executable with letters

```bash
./outil.sh
```

The command answers `Permission denied`. Question: which triplet, and which
letter, are missing?

**Answer:**

The owner triplet, the one that applies to you, has no `x`. Add it:

```bash
chmod u+x outil.sh
./outil.sh
```

```text
bonjour
```

`u+x` adds `x` for the owner only. Predict: which number does
`stat -c '%a %n' outil.sh` print now?

**Answer:**

The first digit gains 1: `744` if you started from `644`, `764` if you
started from `664`. The other two digits do not move.

Note: `bash outil.sh` prints `bonjour` even without `x`, because `bash` is the
one reading the file. The `x` permission counts when you run the file itself,
with `./outil.sh`.

## 📚 4. `+` adds, `=` replaces

Give everyone read and write access to `equipe.txt`:

```bash
chmod 666 equipe.txt
```

Predict: after `chmod o+r equipe.txt`, does the mode change?

**Answer:**

No, `stat` still prints `666`. `o+r` adds read for the others, who already
had it. The others' `w` stays.

Your turn: complete the command so that the others only keep read.

```text
chmod o_r equipe.txt
```

**Answer:**

`chmod o=r equipe.txt`: `=` replaces the whole triplet. `stat` prints `664`.
When you are asked for an exact mode, use `=` or digits, never `+` alone.

## 📚 5. From the need to three digits

For each file, turn the need into three triplets, then into three digits. Run
`chmod ___ <file>`, then check with `stat`.

- `carnet.txt`: only you read it, nobody changes it;
- `outil.sh`: you read, change and run it; the group and the others read and
  run it;
- `equipe.txt`: you and your group read and change it; the others get
  nothing.

**Answer:**

```bash
chmod 400 carnet.txt
chmod 755 outil.sh
chmod 660 equipe.txt
```

`carnet.txt`: `r--`, `---`, `---`, that is `400`. `outil.sh`: `rwx`, `r-x`,
`r-x`, that is `755`. `equipe.txt`: `rw-`, `rw-`, `---`, that is `660`. This
is the reasoning of the challenge.

## 📚 6. The permissions of a folder

On a folder, `r` lets you list the names, `w` add or remove files, and `x`
enter it and reach its files. Remove your `x` on `coffre`:

```bash
chmod 600 coffre
```

Predict for each of these three commands: does it work?

```bash
ls coffre
cat coffre/plan.txt
cd coffre
```

**Answer:**

`ls coffre` prints `plan.txt`: `r` is enough to read the names. `cat` answers
`cat: coffre/plan.txt: Permission denied`, and `cd` also answers
`Permission denied`: without `x`, you can neither enter nor reach a file.

Your turn: give yourself every permission on `coffre`, and only the right to
enter to the group and the others.

**Answer:**

`chmod 711 coffre`: `rwx` for you, `--x` for the group and the others.
`cat coffre/plan.txt` prints `trajet` again.

## 📚 7. Only one triplet applies

Give the group and the others more permissions than yourself:

```bash
chmod 466 carnet.txt
```

Predict: the group and the others can change `carnet.txt`. What about you,
the owner?

```bash
echo ajout >> carnet.txt
```

**Answer:**

No, the command answers `Permission denied`. Linux takes the first triplet
that applies to you: owner, otherwise group, otherwise others. It does not add
triplets up. You are the owner, so only `r--` counts for you.

Put normal permissions back before going on:

```bash
chmod 644 carnet.txt
```

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-droits
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. Look at the files and their permissions:

```bash
ls -l
```

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-permissions-ugo`. `dsoxlab reset l1-permissions-ugo` puts
the files back in their starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `./script` answers `Permission denied` | your triplet has no `x` | `chmod u+x script` |
| the mode did not change after `chmod o+r` | `+` adds a permission already there | `=` or three digits for an exact mode |
| extra permissions for the group or the others | `+x` without a letter in front applies to the three triplets | give `u`, `g` or `o`, or the three digits |
| `cd` or `cat` refused in your own folder | the folder has no `x` for you | add `x` to your triplet |
| the owner cannot write although the group can | only the first triplet that applies to you counts | give the wanted permissions in the owner triplet |
