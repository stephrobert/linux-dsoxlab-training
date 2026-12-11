# Environment variables: export, PATH and a sourced env file

The shell keeps values in variables. Some of them are **exported**: the shell
passes them on to the programs it starts. `PATH` is one of them: it is the
list of folders where the shell looks for commands. A **sourced** file sets
all of this at once in the current shell.

Every experiment happens in a separate folder. Those that change `PATH` happen
in a child shell, which you leave with `exit`: its settings go away with it,
and your terminal stays intact.

Related page: [Environment variables](https://www.stephane-robert.info/en/docs/linux/fundamentals/shell-efficiency/environment-variables/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-env-profiles
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Create the practice folder

```bash
mkdir -p ~/atelier-env/outils
cd ~/atelier-env
```

## 📚 2. Shell variable, exported variable

```bash
APPLI=facturation
echo $APPLI
```

```text
facturation
```

`printenv APPLI` starts a separate program, which prints the variable if it
receives it. Predict: what does it print?

```bash
printenv APPLI
```

**Answer:**

Nothing. `echo` is part of the shell and sees all its variables. `printenv`
is another program: it only receives exported variables.

Export the variable, then run `printenv APPLI` again:

```bash
export APPLI
printenv APPLI
```

```text
facturation
```

## 📚 3. No spaces around the `=`

Predict the shell's answer to this line:

```bash
PAGE = accueil
```

**Answer:**

`PAGE: command not found`. With spaces, the shell reads a command named
`PAGE`, followed by two arguments. `echo "[$PAGE]"` then prints `[]`: the
variable is empty.

Your turn: fix it so that `echo "[$PAGE]"` prints `[accueil]`.

**Answer:**

`PAGE=accueil`, without spaces.

## 📚 4. Build a variable on another one

Between double quotes, `$APPLI` is replaced by its value:

```bash
export BANNIERE="Session $APPLI ouverte"
echo $BANNIERE
```

```text
Session facturation ouverte
```

Predict: what does `echo $BANNIERE` print if you write the same line between
single quotes?

```bash
export BANNIERE='Session $APPLI ouverte'
echo $BANNIERE
```

**Answer:**

```text
Session $APPLI ouverte
```

Single quotes prevent the replacement.

Put back the double-quoted version, then change `APPLI`:

```bash
export BANNIERE="Session $APPLI ouverte"
export APPLI=paie
```

Predict: what does `echo $BANNIERE` print now?

**Answer:**

Still `Session facturation ouverte`. The replacement happened once, at the
moment `BANNIERE` received its value. Put back `export APPLI=facturation`.

## 📚 5. Add a folder to `PATH`

Copy the `date` command under another name, into the `outils` folder:

```bash
cp /usr/bin/date outils/horloge
```

Predict: does the `horloge` command work?

**Answer:**

No: `horloge: command not found`. The shell only looks for commands in the
folders of `PATH`, and `outils` is not one of them.

Open a child shell, add `outils` at the head of `PATH`, then try again:

```bash
bash
export PATH="$HOME/atelier-env/outils:$PATH"
horloge
command -v horloge
```

`horloge` prints the date, and `command -v` gives the path of the program
found, which ends with `atelier-env/outils/horloge`.

Leave the child shell with `exit`. Predict: does `horloge` still work?

**Answer:**

No, `command not found` again. The changed `PATH` went away with the child
shell.

## 📚 6. At the head or at the end of `PATH`

Copy `date` under the name of a command that already exists, `whoami`:

```bash
cp /usr/bin/date outils/whoami
```

Open a child shell with `bash`. Your turn: complete this to put `outils`
**after** the system folders, then run `whoami`.

```text
export PATH="______"
```

**Answer:**

`export PATH="$PATH:$HOME/atelier-env/outils"`. `whoami` prints your user
name: the real `whoami` is found first.

Leave with `exit`, open a new child shell, and this time put `outils`
**before** the system folders. Predict what `whoami` prints.

**Answer:**

The date. The shell reads `PATH` from left to right and starts the first
program that carries the requested name. That is why a project's tool folder
goes at the head.

Leave with `exit`. Last child shell: type
`export PATH="$HOME/atelier-env/outils"`, without `$PATH`, then `ls`.

**Answer:**

`ls: command not found`: `PATH` now only holds `outils`. `exit`, which is part
of the shell, still works and takes you back to your terminal, intact.

## 📚 7. Source or run a file

Open a child shell with `bash`. Write a settings file of two lines. The second
one is to complete: it creates `ACCUEIL`, which is `Agence de lyon`, from the
`SITE` variable.

```text
echo 'export SITE=lyon' > reglages.sh
echo 'export ACCUEIL=______' >> reglages.sh
```

**Answer:**

`echo 'export ACCUEIL="Agence de $SITE"' >> reglages.sh`. The single quotes
around the line write `$SITE` as is into the file. `cat reglages.sh` checks
it.

`bash reglages.sh` runs the file in a new shell. Predict: what does
`echo "[$SITE]"` print afterwards?

**Answer:**

`[]`. The variables were born and died in the shell started to read the file.

Now source the file:

```bash
source reglages.sh
echo $ACCUEIL
```

```text
Agence de lyon
```

`source` makes the current shell read the file: the settings stay. `.` is a
shortcut for `source`.

## 📚 8. `$PWD` at the moment of `source`

Still in the child shell, add a line to the file:

```bash
echo 'export JOURNAUX="$PWD/journaux"' >> reglages.sh
source reglages.sh
echo $JOURNAUX
```

The value ends with `atelier-env/journaux`. Go somewhere else and source the
same file:

```bash
cd ~
source atelier-env/reglages.sh
```

Predict: what does `echo $JOURNAUX` end with now?

**Answer:**

With your home folder followed by `/journaux`. `$PWD` is the current folder at
the moment of `source`, not the folder where the file is stored. Go back with
`cd ~/atelier-env`, then leave the child shell with `exit`.

## 📚 9. The startup files, without touching them

When a session opens, the shell reads hidden files in your home folder. Look
at which ones exist, without changing anything:

```bash
ls -a ~
```

Question: do you see `.bash_profile`, `.bash_login` or `.profile`?

**Answer:**

On Debian and Ubuntu, usually `.profile` alone; on AlmaLinux,
`.bash_profile`. A login shell reads the first one present in this order:
`.bash_profile`, `.bash_login`, `.profile`. Creating a `.bash_profile` where
there was none would therefore make the shell ignore `.profile`. That is why
this course does not touch these files.

## 📚 10. Remove your variables

Your turn: make `printenv APPLI` and `printenv BANNIERE` print nothing.

**Answer:**

`unset APPLI BANNIERE` removes both variables from the shell. `PATH` never
changed in this terminal: all the `PATH` experiments happened in child shells.

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-env
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. It is empty:

```bash
ls
```

Now follow the challenge statement (`dsoxlab challenge`). To try your file
without damaging your terminal, do as in the course: `bash`, `source env.sh`,
your checks, then `exit`. When you are done, click **4 Check** in the learning
workspace, or run `dsoxlab check l1-env-profiles`.
`dsoxlab reset l1-env-profiles` puts the folder back in its starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `command not found` for a project tool | its folder is not in `PATH` | add the folder at the head of `PATH` |
| a program does not see the variable | the variable is not exported | `export NAME` |
| `NAME: command not found` | spaces around the `=` | `NAME=value`, without spaces |
| the variables are gone after `bash file` | the file was run, not sourced | `source file` |
| the wrong program starts | the folder is at the end of `PATH` | put it at the head |
| no command works any more | `PATH` was replaced without `$PATH` | `exit` to leave the child shell |
