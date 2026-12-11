# Build a directory tree

Preparing a project means creating folders and files, and putting the existing
ones in place. This course has you build a small tree, run into the classic
failures of `mkdir` and `touch`, then move, copy and remove files.

Companion page: [Navigating and managing files](https://www.stephane-robert.info/en/docs/linux/fundamentals/navigate-filesystem/manage-files/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-navigate-filesystem
```

Print the path of the work folder with `pwd` and keep it in sight: you will
come back to it for the challenge.

## 📚 1. Create the practice folder and go into it

`mkdir` and `touch` work in the folder you are in. Knowing where you are
avoids building in the wrong place.

```bash
mkdir /tmp/cours-arbo
cd /tmp/cours-arbo
```

Before running `pwd`, predict what it will print.

**Answer:**

```text
/tmp/cours-arbo
```

## 📚 2. Create a folder in a missing parent

```bash
mkdir site/pages
```

```text
mkdir: cannot create directory ‘site/pages’: No such file or directory
```

Question: why does `mkdir` refuse?

**Answer:**

The parent folder `site` does not exist yet. `mkdir` only creates one folder
at a time, in a parent that exists.

Your turn: find in `mkdir --help` the option that creates the missing parents,
then run the command again with it.

**Answer:**

```text
  -p, --parents     no error if existing, make parent directories as needed,
```

`mkdir -p site/pages` creates `site`, then `site/pages`.

## 📚 3. Create several folders in one command

`mkdir` accepts several paths on the same line.

Your turn: create `site/images` and `site/styles` in a single command, then
list `site`.

**Answer:**

`mkdir site/images site/styles`, then `ls site`:

```text
images  pages  styles
```

## 📚 4. Create empty files

`touch` creates an empty file at the given path:

```bash
touch site/index.html
ls -l site/index.html
```

```text
-rw-rw-r-- 1 student student 0 Dec 11 13:00 site/index.html
```

The size is `0`: the file is empty.

Your turn: create `site/pages/contact.html` and `site/styles/main.css` in a
single command.

Question: what does `touch site/menu/haut.html` do, while `site/menu` does not
exist? Predict, then run it.

**Answer:**

```text
touch: cannot touch 'site/menu/haut.html': No such file or directory
```

`touch` does not create folders, and it has no `-p` option. Create `site/menu`
first, then run `touch` again.

## 📚 5. Check a tree

`mkdir` and `touch` say nothing when they succeed: checking is up to you.
`ls -R` lists a folder and everything inside it:

```bash
ls -R site
```

```text
site:
images  index.html  menu  pages  styles

site/images:

site/menu:
haut.html

site/pages:
contact.html

site/styles:
main.css
```

Question: how many files do you see, and in which folders?

**Answer:**

Four: `index.html` in `site`, `haut.html` in `site/menu`, `contact.html` in
`site/pages`, `main.css` in `site/styles`. Each block starts with a folder
name followed by `:`. The `tree` command draws a tree, but it is not installed
everywhere.

## 📚 6. Put away a file created in the wrong place

```bash
cd site/pages
touch logo.png
```

Question: where is `logo.png`?

**Answer:**

In `site/pages`, the folder you were in: `pwd` confirms it. A file is created
in the current folder.

`mv` moves a file without recreating it:

```bash
cd /tmp/cours-arbo
mv site/pages/logo.png site/images/
```

Your turn: rename `site/pages/contact.html` to `site/pages/nous-contacter.html`.
`mv` also renames.

**Answer:**

`mv site/pages/contact.html site/pages/nous-contacter.html`.

## 📚 7. Copy a file without losing the original

Your turn: make a copy of `site/index.html` named `site/pages/accueil.html`.

Question: how many `index.html` files will remain?

**Answer:**

`cp site/index.html site/pages/accueil.html`. The original `site/index.html`
stays in place: `cp` copies, `mv` moves.

```text
site:
images  index.html  menu  pages  styles

site/images:
logo.png

site/menu:
haut.html

site/pages:
accueil.html  nous-contacter.html

site/styles:
main.css
```

## 📚 8. Remove what is extra

The target of this site has no `menu` folder. It is extra.

```bash
rm site/menu
```

```text
rm: cannot remove 'site/menu': Is a directory
```

Question: how do you remove it?

**Answer:**

Remove the file first, then the empty folder:

```bash
rm site/menu/haut.html
rmdir site/menu
```

`rmdir` only removes an empty folder. `rm -r site/menu` would have removed
everything at once, without asking.

## 🧹 Cleanup

```bash
cd
rm -r /tmp/cours-arbo
```

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at the
start with `pwd`. List its content:

```bash
ls
```

You see the two provided files, `brouillon.txt` and `modele.conf`. Now follow
the challenge statement (`dsoxlab challenge`). When you are done, click
**4 Check** in the learning workspace, or run
`dsoxlab check l1-navigate-filesystem`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `mkdir: cannot create directory … No such file or directory` | the parent does not exist | `mkdir -p` |
| `touch: cannot touch … No such file or directory` | the folder does not exist | create the folder first |
| a file is not where it should be | it was created in the current folder | `pwd`, then `mv` to the right folder |
| `rm: cannot remove … Is a directory` | `rm` alone does not remove a folder | `rmdir` for an empty folder, `rm -r` otherwise |
