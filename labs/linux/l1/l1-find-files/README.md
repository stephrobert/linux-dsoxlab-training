# Locate files with find by name, size and permissions

`find` starts from a folder and goes down into all its subfolders. For each
item it meets, it applies the criteria you give it: the name, the type, the
size, the permissions. It prints the path of what passes every criterion.
Without an action such as `-delete`, `find` only reads: it changes nothing.
This lab uses no action that changes anything.

Related page: [Finding files](https://www.stephane-robert.info/en/docs/linux/fundamentals/files-and-text/find-files/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-find-files
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Build the practice tree

Create a practice folder and go into it:

```bash
mkdir -p ~/atelier-find/config
cd ~/atelier-find
```

The first two files are given:

```bash
echo 'port=80' > config/web.conf
head -c 1500 /etc/services > config/gros.conf
```

`head -c 1500` keeps the first 1500 bytes of a file, as `head -n` keeps the
first lines. `gros.conf` is therefore exactly 1500 bytes.

Your turn: create the rest of the tree.

- `config/app.conf`, which holds `nom=atelier`;
- `config/anciens.conf`, which is a **folder**, despite its name;
- the folders `notes` and `outils`;
- `notes/vide.txt`, an empty file;
- `outils/sauver.sh`, which holds `echo sauvegarde`.

**Answer:**

```bash
echo 'nom=atelier' > config/app.conf
mkdir -p config/anciens.conf notes outils
touch notes/vide.txt
echo 'echo sauvegarde' > outils/sauver.sh
```

Last, this command keeps the script for its owner only:

```bash
chmod 700 outils/sauver.sh
```

Only you can now read, change and run this script. The lab
`l1-permissions-ugo` explains the number `700`.

## 📚 2. `find` without a criterion

Before you run the command, predict: will the starting point `.` be part of
the list? Will the list be sorted?

```bash
find .
```

**Answer:**

```text
.
./config
./config/anciens.conf
./config/app.conf
./config/web.conf
./config/gros.conf
./outils
./outils/sauver.sh
./notes
./notes/vide.txt
```

The starting point comes first, then everything it holds, at every depth. The
list is not sorted: `find` follows the order in which items are stored on
disk. On your machine, the order may differ.

## 📚 3. Search by name with `-name`

`-name` keeps the items whose name matches a pattern. `*` stands for any run
of characters:

```bash
find . -name '*.conf'
```

```text
./config/anciens.conf
./config/app.conf
./config/web.conf
./config/gros.conf
```

Now go into `config` and run the same search without the quotes:

```bash
cd config
find . -name *.conf
```

```text
find: paths must precede expression: `app.conf'
find: possible unquoted pattern after predicate `-name'?
```

Question: who replaced `*.conf` before `find` received it?

**Answer:**

The shell. In `config`, it replaced `*.conf` with the names of the files
there, and `find` received several names instead of a pattern. Between single
quotes, the pattern reaches `find` intact. Go back to the practice folder with
`cd ..`.

## 📚 4. Filter by type with `-type`

In the list of exercise 3, `anciens.conf` is a folder, not a file. `-type f`
keeps only regular files.

Predict: how many lines will `find . -name '*.conf' -type f` print?

**Answer:**

```text
./config/app.conf
./config/web.conf
./config/gros.conf
```

Three: the `anciens.conf` folder is gone. Two criteria written one after the
other must both be true.

`-type d` keeps folders. Your turn: list every folder of the practice tree.

**Answer:**

`find . -type d`:

```text
.
./notes
./config
./config/anciens.conf
./outils
```

The starting point is a folder: it is part of the result.

## 📚 5. Filter by size with `-size`

`-size` compares the size with a number followed by a unit. `c` counts in
bytes. A `+` in front of the number means "strictly more", a `-` "strictly
less".

Predict: will `gros.conf`, which is 1500 bytes, be listed?

```bash
find . -type f -size +1500c
```

**Answer:**

No, the command prints nothing. `+1500c` means "more than 1500 bytes", and
1500 is not more than 1500.

Your turn: list the files larger than 1400 bytes.

**Answer:**

`find . -type f -size +1400c` prints `./config/gros.conf`.

Keep the `c` unit when you mean bytes. The other units, such as `k`, round
each size up to the next block: `find . -type f -size -1k` keeps only
`vide.txt`, and not `web.conf`, which is only 8 bytes.

## 📚 6. Filter by permissions with `-perm`

```bash
ls -l outils config
```

The first column shows the permissions. For `sauver.sh`, it shows
`-rwx------`: read, write and execute for the owner, nothing for the others.
That mode is written `700`. In the same way, `-rw-r--r--` is written `644`
and `-rw-rw-r--` is written `664`. `find -perm` takes that number.

Copy the script and give the copy more permissions:

```bash
cp outils/sauver.sh outils/lancer.sh
chmod 755 outils/lancer.sh
```

Predict: which of these two commands also lists `lancer.sh`?

```bash
find . -type f -perm 700
find . -type f -perm -700
```

**Answer:**

The second one. Without a dash, the mode must be **exactly** `700`: only
`sauver.sh` passes. With a dash, the file must have **at least** these
permissions: `lancer.sh`, in `755`, has them too.

Your turn: list the files that have exactly the same mode as `web.conf`.
First read that mode in `ls -l config`: it depends on the default setting of
your machine, do not guess it.

**Answer:**

If `ls -l` shows `-rw-r--r--` for `web.conf`, the command is
`find . -type f -perm 644`. If it shows `-rw-rw-r--`, it is
`find . -type f -perm 664`. Either way, it lists the three files of `config`
and `notes/vide.txt`.

## 📚 7. Write the list to a file

Each line printed by `find` starts with the starting point you gave it.
Predict: what does each line of these two commands start with?

```bash
find config -type f
find . -type f
```

**Answer:**

With `config/` for the first one, with `./` for the second one.

Your turn: write to `confs.txt` the list of the `.conf` files of `config`,
each line starting with `config/`. Check with `cat confs.txt`.

**Answer:**

`find config -name '*.conf' -type f > confs.txt`:

```text
config/app.conf
config/web.conf
config/gros.conf
```

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-find
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. Look at what it holds:

```bash
ls
```

The `projet/` folder is the tree to explore. Run your searches from the work
folder, on `projet`: every path will then start with `projet/`. Your lists go
into the work folder, not into `projet/`, and nothing must change in
`projet/`.

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-find-files`. If `projet/` got damaged,
`dsoxlab reset l1-find-files` puts it back.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `paths must precede expression` | the `-name` pattern is not quoted and the shell replaced it | single quotes around the pattern |
| a folder in a list of files | `-type f` is missing | add `-type f` |
| a file of the exact size is missing | `+` means strictly more | lower the number, or read the instruction again |
| a size in `k` gives an odd result | units other than `c` round up to the block | count in bytes with `c` |
| files with more permissions in the list | `-perm -MODE` keeps "at least these permissions" | `-perm MODE`, without a dash, for an exact mode |
| the paths start with `./` or `/` | the search does not start from the right place | run `find` on the folder you want, from the folder that holds it |
