# Absolute and relative paths

An absolute path starts from the root `/`: it works from anywhere. A relative
path starts from the folder you are in, and `..` goes up one level. This course
has you work out paths in your head, then check them in the terminal.

Companion page: [Absolute and relative paths on Linux](https://www.stephane-robert.info/en/docs/linux/fundamentals/navigate-filesystem/absolute-relative-paths/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-paths-absolute-relative
```

Print the path of the work folder with `pwd` and keep it in sight: you will
come back to it for the challenge.

## 📚 1. Build the setting

Paths are worked out on a known tree. Create the course's tree:

```bash
mkdir -p /tmp/cours-chemins/atelier/notes
```

Your turn: create `outils` and `archives/2019` next to `notes`, in `atelier`.
Then create two files with `echo` and `>`:

```bash
echo "Memo du mardi." > /tmp/cours-chemins/atelier/notes/memo.txt
echo "Bilan 2019." > /tmp/cours-chemins/atelier/archives/2019/bilan.md
```

Check with `ls -R /tmp/cours-chemins`:

```text
/tmp/cours-chemins:
atelier

/tmp/cours-chemins/atelier:
archives  notes  outils

/tmp/cours-chemins/atelier/archives:
2019

/tmp/cours-chemins/atelier/archives/2019:
bilan.md

/tmp/cours-chemins/atelier/notes:
memo.txt

/tmp/cours-chemins/atelier/outils:
```

Draw this tree on a sheet of paper: it serves until the end of the course.

```text
atelier/
├── archives/
│   └── 2019/
│       └── bilan.md
├── notes/
│   └── memo.txt
└── outils/
```

## 📚 2. Read the same file from two places

```bash
cd /tmp/cours-chemins/atelier/notes
cat memo.txt
```

```text
Memo du mardi.
```

Before running the next lines, predict: what will `cat memo.txt` answer from
`outils`?

```bash
cd /tmp/cours-chemins/atelier/outils
cat memo.txt
```

**Answer:**

```text
cat: memo.txt: No such file or directory
```

`memo.txt` is a relative path: it is looked up in the folder you are in, and
`outils` has none.

Your turn: read `memo.txt` without changing folder.

**Answer:**

With its absolute path, which works from anywhere:
`cat /tmp/cours-chemins/atelier/notes/memo.txt`.

## 📚 3. Write the absolute path of a file

```bash
cd /tmp/cours-chemins/atelier/archives/2019
pwd
```

```text
/tmp/cours-chemins/atelier/archives/2019
```

Your turn: fill in "the absolute path of `bilan.md` is ____". Then go back to
your home directory with `cd`, and check your answer with `ls -l` followed by
the path.

**Answer:**

`/tmp/cours-chemins/atelier/archives/2019/bilan.md`: the output of `pwd`, plus
`/bilan.md`.

```text
-rw-rw-r-- 1 student student 12 Dec 11 13:04 /tmp/cours-chemins/atelier/archives/2019/bilan.md
```

## 📚 4. Copy with absolute paths, then relative ones

Your turn: from your home directory, copy `memo.txt` into `archives/2019`
writing only absolute paths. Then go into `atelier` and copy `bilan.md` into
`notes` writing only relative paths.

Question: how many files will `notes` then hold?

**Answer:**

`cp /tmp/cours-chemins/atelier/notes/memo.txt /tmp/cours-chemins/atelier/archives/2019/`,
then `cd /tmp/cours-chemins/atelier` and `cp archives/2019/bilan.md notes/`.

```text
student@ubuntu-vm:/tmp/cours-chemins/atelier$ ls notes archives/2019
archives/2019:
bilan.md  memo.txt

notes:
bilan.md  memo.txt
```

Two files in `notes`.

Now, copy to a folder that does not exist:

```bash
cp notes/memo.txt brouillons/
```

```text
cp: cannot create regular file 'brouillons/': Not a directory
```

`cp` does not create folders. Create it first with `mkdir`.

## 📚 5. Go up several levels

Go into `archives/2019`. Predict: where does `cd ../..` lead?

**Answer:**

```text
student@ubuntu-vm:/tmp/cours-chemins/atelier/archives/2019$ cd ../..
student@ubuntu-vm:/tmp/cours-chemins/atelier$ pwd
/tmp/cours-chemins/atelier
```

Each `..` goes up one level: from `2019` to `archives`, then to `atelier`.

Question: what does `cd ..` do from the root `/`?

**Answer:**

Nothing: `pwd` still prints `/`. The root has no parent, and there is no error
message.

## 📚 6. Work out a path from one branch to another

Work out in your head, on your sheet, the relative path from `notes/` to
`archives/2019/bilan.md`. The method: go up to the folder both share, then go
down to the target.

Only then, check:

```bash
cd /tmp/cours-chemins/atelier/notes
```

and `cat` followed by your answer.

**Answer:**

The shared folder is `atelier`, one level above `notes`. Go up one level, then
down: `../archives/2019/bilan.md`.

```text
Bilan 2019.
```

Your turn, in your head: the relative path from `archives/2019/` to `outils/`.

**Answer:**

`../../outils`: two levels up to `atelier`, then one level down.

## 📚 7. Choose the shortest path

From `notes/`, run these two commands:

```bash
cat ../archives/2019/bilan.md
cat ../../atelier/archives/2019/bilan.md
```

Both print `Bilan 2019.`.

Question: which one is shorter, and why does the other take a detour?

**Answer:**

The first. The second goes up to `cours-chemins`, higher than the shared
folder, then comes down into `atelier` again: a useless detour. Only go up to
the shared folder.

Your turn, in your head: from `atelier/`, the path to `archives/2019/bilan.md`.

**Answer:**

`archives/2019/bilan.md`, with no `..` at all: the target is under the start.
A leading `./` (`./archives/2019/bilan.md`) points to the same file.

## 📚 8. Fix a wrong path

From `archives/2019`, this command fails:

```bash
cat ../notes/memo.txt
```

```text
cat: ../notes/memo.txt: No such file or directory
```

Question: how many `..` are missing? Check your answer with `cat`.

**Answer:**

One. `..` leads to `archives`, which has no `notes`. You must go up to
`atelier`: `../../notes/memo.txt` prints `Memo du mardi.`.

## 🧹 Cleanup

```bash
cd
rm -r /tmp/cours-chemins
```

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at the
start with `pwd`. List its content with `ls`, then open `puzzles.txt` in an
editor to see where to write the answers.

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-paths-absolute-relative`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `No such file or directory` with a relative path | one `..` is missing, or one too many | `pwd`, then count the levels on the tree |
| `cp: cannot create regular file … Not a directory` | the destination folder does not exist | `mkdir` first |
| a correct path refused by the challenge | it is not the shortest | only go up to the shared folder |
| `cd ..` changes nothing | you are at the root `/` | normal, the root has no parent |
