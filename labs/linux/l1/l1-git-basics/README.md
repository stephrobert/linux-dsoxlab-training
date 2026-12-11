# Initialize a Git repo: commit, history and a branch

Git keeps the history of a folder: each **commit** records the state of the
tracked files at a given moment, with a message and an author. A **branch** is
a label put on a commit, which moves forward with each new commit made on it.
Everything happens locally: a repository needs no server.

The course has you practise each step on a practice repository, next to the
lab's work folder. The challenge then asks you to chain them on your own.

Related page: [Record changes](https://www.stephane-robert.info/en/docs/developper/version/git/record-changes/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-git-basics
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Check Git and create the practice folder

```bash
git --version
```

A line such as `git version 2.43.0` must show. If the command does not exist,
install Git with the package manager: `sudo apt install git` on Debian or
Ubuntu, `sudo dnf install git` on RHEL or AlmaLinux. The lesson
[Install and configure Git](https://www.stephane-robert.info/en/docs/developper/version/git/install-and-configure-git/)
covers this step in detail.

Question: the `git switch` command, used later, exists since Git 2.23. Is
your version recent enough?

**Answer:**

Yes if the number shown is 2.23 or more, which is the case for current
distributions.

Then create the practice folder and go into it:

```bash
mkdir -p ~/atelier-git
cd ~/atelier-git
```

## 📚 2. Create a repository and ask for its branch

```bash
git init carnet-demo
cd carnet-demo
ls -a
```

`git init` creates the folder and puts a hidden subfolder in it, `.git`: that
is where Git keeps the whole history. Removing it erases the history. Lines
that start with `hint:` are advice, not errors.

Predict: is the starting branch called `master` or `main`?

```bash
git branch --show-current
```

**Answer:**

`master` if Git was never configured, `main` if you set `init.defaultBranch`
by following the installation lesson. Both work the same way. Keep the habit:
ask for the branch, do not assume it.

## 📚 3. Track a file

```bash
echo "Carnet de bord de l atelier" > notes.txt
```

`git status -s` shows the state of each file in two columns: on the left,
what is ready for the next commit (this area is called the **index**); on the
right, what changed in the folder. Predict the code shown in front of
`notes.txt`:

```bash
git status -s
```

**Answer:**

```text
?? notes.txt
```

`??`: Git sees the file but does not track it yet.

`git add` puts a file in the index. Predict the code after these two
commands:

```bash
git add notes.txt
git status -s
```

**Answer:**

```text
A  notes.txt
```

`A` in the left column: the file is added to the index, ready to be recorded.

## 📚 4. The first commit and the identity

```bash
git commit -m "Ajoute le carnet de bord"
```

Read Git's answer. Question: what is it missing?

**Answer:**

Your identity, the name and email of the commit's author:

```text
Author identity unknown

*** Please tell me who you are.

Run

  git config --global user.email "you@example.com"
  git config --global user.name "Your Name"

to set your account's default identity.
Omit --global to set the identity only in this repository.
```

If the commit goes through at once, an identity is already set on your
machine: go to exercise 5.

Your turn: the last sentence of the message says how to set the identity for
this repository only. Type the two commands accordingly, with your name and an
`example.com` address. Read them back, then run the commit again.

**Answer:**

Without `--global`:

```bash
git config user.name "Camille Martin"
git config user.email "camille@example.com"
git config user.name
git config user.email
git commit -m "Ajoute le carnet de bord"
```

The setting goes into `.git/config` and does not touch the rest of your
machine. The commit answers a line such as `[master (root-commit) 7d91b67]
Ajoute le carnet de bord`. `root-commit` says this commit has no parent. The
seven-character code is its fingerprint, different for everyone.

## 📚 5. Ignore a file, read again before committing

```bash
echo "verifier les sauvegardes" > taches.txt
echo "sortie temporaire" > sortie.log
git status -s
```

```text
?? sortie.log
?? taches.txt
```

`sortie.log` is a temporary file that does not belong in the history. A
`.gitignore` file lists the patterns Git must ignore. Your turn: complete this
command so that `sortie.log` disappears from `git status -s`.

```text
echo '*.___' > .gitignore
```

**Answer:**

`echo '*.log' > .gitignore`. The pattern `*.log` covers every file that ends
with `.log`. `git status -s` now shows only `.gitignore` and `taches.txt`.

Your turn: add `taches.txt` and `.gitignore` to the index, read what is about
to be recorded with `git diff --staged`, then commit with your own message.

**Answer:**

`git add taches.txt .gitignore`, then `git diff --staged` shows the added
lines, preceded by a `+`. `git commit -m "Ajoute les taches et ignore les
journaux"` records it all. Reading before committing keeps you from recording
a password or a key: once in the history, it stays there.

## 📚 6. Read the history

```bash
git log --oneline
git ls-files
```

Questions: how many commits? Which one is the most recent? Is `sortie.log` in
the list of tracked files?

**Answer:**

Two commits, the most recent at the top. `(HEAD -> master)`, or `main`, marks
the branch you are on. `git ls-files` prints `.gitignore`, `notes.txt` and
`taches.txt`: `sortie.log` is on disk, but Git does not track it.

## 📚 7. Open a branch and work on it

```bash
git branch brouillon
git branch
```

Predict: in front of which branch does the asterisk `*` show?

**Answer:**

In front of the main branch. `git branch brouillon` creates the branch
without moving onto it. `git switch brouillon` moves you onto it, and
`git switch -c name` does both at once.

Your turn: move onto `brouillon`, add a line to `notes.txt` with `>>`, and
commit it on that branch.

**Answer:**

```bash
git switch brouillon
echo "une idee a creuser" >> notes.txt
git commit -am "Note une idee"
```

`-a` adds the already tracked files that changed to the index, before the
commit.

`git log --oneline --all` shows `brouillon` one commit ahead of the main
branch. Go back to the main branch with `git switch -`, where the dash stands
for the previous branch. Predict what `cat notes.txt` prints.

**Answer:**

```text
Carnet de bord de l atelier
```

The added line only exists on `brouillon`. Git put the file back in the state
of the main branch's commit.

Now predict: will `git branch -d brouillon` delete the branch?

**Answer:**

No. Git refuses with an error saying that the branch `brouillon` is
`not fully merged`: it carries a commit that exists nowhere else. `-D` would
force the deletion and lose that commit. Do not do it here.

## 📚 8. Make the tree clean

```bash
echo "relire le journal" >> taches.txt
echo "idee" > memo.txt
git status --porcelain
```

```text
 M taches.txt
?? memo.txt
```

Question: what does the space at the start of the first line mean?

**Answer:**

The left column is empty: nothing is in the index. The `M` on the right says
that `taches.txt` changed in the folder.

Run `git commit -am "Complete les taches"`, then `git status --porcelain`.
Your turn: make this last command print nothing.

**Answer:**

After `commit -am`, `?? memo.txt` remains: `-a` only takes files that are
already tracked. `git add memo.txt`, then a commit. `git status --porcelain`
then prints nothing: the working tree is clean. This is what the challenge
checks.

## 🧹 Clean up

```bash
cd
rm -rf ~/atelier-git
```

Git stores its internal data read-only. Without `-f`, `rm -r` would ask for a
confirmation for each of them.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. Look at what it holds:

```bash
ls -a
```

The folder is empty: this is where the challenge's `monprojet` repository
must be created, directly. Careful: this folder lives inside the catalogue
folder, which is itself a Git repository. Until you are in `monprojet`,
`git status` talks about the catalogue.

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-git-basics`. `dsoxlab reset l1-git-basics` puts the folder
back in its starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `not a git repository` | you are outside the repository | go into the repository folder |
| `git status` talks about another repository | you are in the catalogue, not in your repository | go into `monprojet` |
| `Author identity unknown` | no identity is set | `git config user.name` and `git config user.email` in the repository |
| `git add` refuses an ignored file | its name matches a `.gitignore` pattern | change the pattern, or do not track that file |
| `git diff` prints nothing | the changes are already in the index | `git diff --staged` |
| `not fully merged` when deleting a branch | the branch carries a unique commit | keep it, or merge it first |
| `git branch` prints nothing | the repository has no commit yet | make a first commit |
| `Reinitialized existing Git repository` | `git init` run again in an existing repository | no effect on the history, nothing to do |
