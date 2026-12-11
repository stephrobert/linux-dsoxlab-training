# Create hard and symbolic links and tell them apart

A file name is only a label put on an **inode**, the record that describes the
file: where its data is, its permissions, its owner. A **hard link** adds a
second label on the same inode. A **symbolic link** is a small separate file
that holds a path, which the system follows to its target. `ln` creates both.

Related page: [Hard and symbolic links](https://www.stephane-robert.info/en/docs/linux/fundamentals/navigate-filesystem/hard-symbolic-links/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-links-hard-sym
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Read the inode and the link count

Create a practice folder and go into it:

```bash
mkdir -p ~/atelier-liens
cd ~/atelier-liens
```

The first file is given:

```bash
echo 'pain, lait' > courses.txt
```

Your turn: create a folder `carnets` that holds a file `janvier.txt` with one
line of text.

**Answer:**

```bash
mkdir carnets
echo 'rendez-vous dentiste' > carnets/janvier.txt
```

Now print the folder with `ls -li`:

```bash
ls -li
```

`-i` adds a first column: the inode number. The number after the permissions
is the **link count**: the number of names that point to that inode. Inode
numbers change from one machine to another.

Question: what is the count of `courses.txt`? And that of `carnets`?

**Answer:**

`1` for `courses.txt`: one name. `2` for `carnets`: its name here, plus the
`.` entry it holds, which points to itself.

## 📚 2. Create a hard link

`ln` without an option creates a hard link: the target first, the new name
next.

```bash
ln courses.txt liste.txt
```

Predict before running `ls -li`: will the inode of `liste.txt` be the same as
that of `courses.txt`? What will the count be?

**Answer:**

The same inode number on both lines, and a count of `2` on both. There is one
file and two names.

Write into `liste.txt`:

```bash
echo 'oeufs' > liste.txt
```

Predict: what will `cat courses.txt` print?

**Answer:**

```text
oeufs
```

Both names lead to the same data.

## 📚 3. Remove a name: the data stays

Predict before running these commands: after `rm courses.txt`, is the data
lost? What will the count of `liste.txt` be?

```bash
rm courses.txt
ls -li
cat liste.txt
```

**Answer:**

The data stays: `cat liste.txt` prints `oeufs`, and the count of `liste.txt`
goes back to `1`. `rm` removes a name. The data only goes away with the last
name.

Your turn: give the name `courses.txt` back to the same inode, without a copy.
Check with `ls -li`.

**Answer:**

`ln liste.txt courses.txt`. The count goes back to `2`, and both lines show
the same inode. Neither name is "the original".

## 📚 4. Create a symbolic link to a file

`ln -s target name` creates a symbolic link: a file `name` that holds the path
`target`. Your turn: create a symbolic link `memo.txt` to `courses.txt`.

**Answer:**

`ln -s courses.txt memo.txt`.

`courses.txt` now weighs 6 bytes: `oeufs` and the line break. Predict: which
size will `ls -li` show for `memo.txt`?

**Answer:**

`11`: the length of the text `courses.txt`. The link holds only that path,
not the data.

Question: in `ls -li`, what are the three differences between the line of
`memo.txt` and that of `liste.txt`?

**Answer:**

`memo.txt` has its own inode number. Its line starts with `l` instead of `-`.
It ends with `memo.txt -> courses.txt`, the arrow to the target.

`readlink` prints the path stored in a link:

```bash
readlink memo.txt
```

```text
courses.txt
```

## 📚 5. The dangling link

Rename the target:

```bash
mv courses.txt achats.txt
```

Predict: does `ls -l` report a problem on `memo.txt`? What does
`cat memo.txt` answer?

**Answer:**

`ls -l` still shows `memo.txt -> courses.txt`. Depending on your terminal, it
may show it in a warning colour. `cat` answers:

```text
cat: memo.txt: No such file or directory
```

The link still exists, its target is what is missing. The link is said to be
dangling.

Your turn: make `memo.txt` work again without touching the link.

**Answer:**

Give the target its name back: `mv achats.txt courses.txt`. `cat memo.txt`
prints `oeufs` again. Meanwhile, `liste.txt`, a hard link, lost nothing: it
points to the inode, not to a path.

## 📚 6. A relative target is read from the folder of the link

Create a link in the `carnets` subfolder:

```bash
ln -s courses.txt carnets/memo.txt
```

Predict: will `cat carnets/memo.txt` print `oeufs`?

**Answer:**

No:

```text
cat: carnets/memo.txt: No such file or directory
```

The link holds `courses.txt`, and the system looks for that name in
`carnets`, the folder of the link, not in the folder you were in when you
created it.

Your turn: remove that link and create it again so that it works, keeping a
relative path.

**Answer:**

`rm carnets/memo.txt`, then `ln -s ../courses.txt carnets/memo.txt`. From
`carnets`, `..` goes up to the practice folder, where `courses.txt` lives.

## 📚 7. A symbolic link to a folder

Your turn: create a symbolic link `actuel` to the `carnets` folder.

**Answer:**

`ln -s carnets actuel`.

Predict: which of these two commands describes the link, and which one lists
`janvier.txt`?

```bash
ls -l actuel
ls -l actuel/
```

**Answer:**

Without a slash, `ls -l actuel` describes the link: `actuel -> carnets`. With
the slash, `ls -l actuel/` goes through the link and lists the folder at the
end: `janvier.txt` and `memo.txt`.

Go in through the link, then compare:

```bash
cd actuel
pwd
pwd -P
```

**Answer:**

`pwd` prints the path you followed, which ends with `atelier-liens/actuel`.
`pwd -P` prints the real folder, which ends with `atelier-liens/carnets`. A
`cd ..` takes you back to `atelier-liens`.

A hard link to a folder is refused: `ln carnets dur-carnets` answers
`ln: carnets: hard link not allowed for directory`.

## 📚 8. Remove a link without losing the target

Go back to the practice folder with `cd ..` if needed. Predict: does
`rm actuel` remove the content of `carnets`?

```bash
rm actuel
ls carnets
```

**Answer:**

No. `rm actuel` removes the link only, and `ls carnets` still prints
`janvier.txt` and `memo.txt`.

Question: the lesson quotes a form of `rm` that empties the target folder
instead of removing the link. Which one, and because of which character?

**Answer:**

`rm -r actuel/`: the trailing slash makes `rm` go through the link, into the
folder. Do not run it. To remove a link, write its name without a slash.

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-liens
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. Look at the starting file:

```bash
ls -li
```

`original.txt` has a count of `1`. Now follow the challenge statement
(`dsoxlab challenge`). When you are done, click **4 Check** in the learning
workspace, or run `dsoxlab check l1-links-hard-sym`.
`dsoxlab reset l1-links-hard-sym` puts the folder back in its starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| two names, two different inodes | it is a copy, not a hard link | remove the copy and create a link without an option |
| `No such file or directory` on a link that shows in `ls` | the target was renamed or moved | give the target its name back, or create the link again |
| a link in a subfolder does not work | a relative target is read from the folder of the link | add `../` in front of the target |
| `hard link not allowed for directory` | a hard link to a folder is forbidden | use a symbolic link |
| the count is above 2 | one name too many points to the same inode | remove the extra name with `rm` |
