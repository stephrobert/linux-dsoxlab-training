# Archive, compress and selectively extract with tar, gzip and xz

`tar` groups several files and folders into a single file, the archive. It can
also list what the archive holds and take all or part of it back out. It does
not compress by itself: it calls a compression program, `gzip` or `xz`,
depending on the letter you give it.

Related page: [Archives and compression](https://www.stephane-robert.info/en/docs/linux/fundamentals/files-and-text/archive-compress/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-tar-archives
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Check that the tools are installed

`command -v` prints the path of a program if it is installed, and nothing
otherwise:

```bash
command -v tar
command -v xz
```

If both commands print a path, such as `/usr/bin/tar`, go to exercise 2. A
minimal install may lack one of them: `xz` is often missing on Debian and
Ubuntu, `tar` on AlmaLinux. Install what is missing with your distribution's
package manager. `sudo` asks for your password.

On Debian or Ubuntu:

```bash
sudo apt install xz-utils
```

On RHEL or AlmaLinux:

```bash
sudo dnf install tar xz
```

Then run `command -v xz` again: it must print `/usr/bin/xz`.

## 📚 2. Build the practice files

Create a practice folder and go into it:

```bash
mkdir -p ~/atelier-tar
cd ~/atelier-tar
```

The first file is given:

```bash
echo 'vis;120' > stock.csv
```

Your turn: create `fournisseurs.txt`, which holds `quincaillerie martin`, and
`historique.log`, which holds `2026-03-02 inventaire fait`. Then create an
`inventaire` folder and copy `stock.csv` into it.

**Answer:**

```bash
echo 'quincaillerie martin' > fournisseurs.txt
echo '2026-03-02 inventaire fait' > historique.log
mkdir inventaire
cp stock.csv inventaire/
```

`wc -c` prints the size of a file in bytes:

```bash
wc -c stock.csv fournisseurs.txt historique.log
```

```text
 8 stock.csv
21 fournisseurs.txt
27 historique.log
56 total
```

## 📚 3. Create an archive

`tar` takes its actions as letters. `c` creates an archive, `f` announces its
name, which comes right after. Then come the files to store:

```bash
tar cf stock.tar stock.csv fournisseurs.txt historique.log
```

`tar cf` and `tar -cf` do the same thing: the lesson uses the second form.

Predict: is the archive heavier or lighter than the 56 bytes of the three
files?

**Answer:**

```bash
wc -c stock.tar
```

```text
10240 stock.tar
```

Much heavier. `tar` adds a header to each file and fills the archive up in
blocks: it groups, it does not compress.

## 📚 4. List an archive, and keep the listing

`t` lists the content of an archive:

```bash
tar tf stock.tar
```

```text
stock.csv
fournisseurs.txt
historique.log
```

Each line is a **member**: a file stored in the archive, under the exact name
`tar tf` prints.

Question: did this command create or change a file? Check with `ls`.

**Answer:**

No. Listing does not touch the disk. Add `v` (`tar tvf stock.tar`) for a long
form: each line then shows the permissions, the owner, the size and the date,
like `ls -l`, then the member name.

Your turn: write the short listing of `stock.tar` to `contenu.txt`, then print
that file.

**Answer:**

`tar tf stock.tar > contenu.txt`, then `cat contenu.txt` prints the three
names. The listing is ordinary text: it is redirected like the output of any
command.

## 📚 5. Compress with gzip, and the name that lies

`z` tells `tar` to pass the archive through `gzip`. Your turn: create
`stock.tar.gz`, a compressed archive of the same three files.

**Answer:**

`tar czf stock.tar.gz stock.csv fournisseurs.txt historique.log`.

Predict: will `stock.tar.gz` be smaller than `stock.tar`?

**Answer:**

```bash
wc -c stock.tar stock.tar.gz
```

```text
10240 stock.tar
  229 stock.tar.gz
```

Yes: the filling blocks of `tar` compress very well.

Now create an archive with a `.gz` name, but without `z`:

```bash
tar cf menteuse.tar.gz stock.csv fournisseurs.txt historique.log
```

`gzip -l` prints the sizes of a file compressed with gzip. Compare:

```bash
gzip -l stock.tar.gz
gzip -l menteuse.tar.gz
```

```text
         compressed        uncompressed  ratio uncompressed_name
                229               10240  97.9% stock.tar

gzip: menteuse.tar.gz: not in gzip format
```

Question: why is `menteuse.tar.gz` not compressed?

**Answer:**

`tar` does not look at the extension when it creates an archive: only the `z`
letter starts the compression. The `.tar.gz` name is only a convention.

## 📚 6. Extract a single member into a folder

`x` extracts. `-C` gives the folder to extract into, and a member name after
the archive limits the extraction to that member. Run this command without
creating the `restauration` folder:

```bash
tar xzf stock.tar.gz -C restauration stock.csv
```

```text
tar: restauration: Cannot open: No such file or directory
tar: Error is not recoverable: exiting now
```

Your turn: add the missing step, run the same command again, then print the
content of `restauration`.

**Answer:**

`tar` does not create the `-C` folder. `mkdir restauration`, then the same
`tar xzf` command. `ls restauration` prints `stock.csv`, and only that.

Now ask for a member that does not exist under that name:

```bash
tar xzf stock.tar.gz -C restauration stock
```

```text
tar: stock: Not found in archive
tar: Exiting with failure status due to previous errors
```

A member is named exactly as `tar tf` prints it, extension included.

Now archive the `inventaire` folder:

```bash
tar czf inventaire.tar.gz inventaire
tar tzf inventaire.tar.gz
```

```text
inventaire/
inventaire/stock.csv
```

Create a `retour` folder. Predict: which member name must you give to extract
`stock.csv`, and where will the file land?

**Answer:**

The member is called `inventaire/stock.csv`. With only `stock.csv`, `tar`
answers `Not found in archive`. After
`tar xzf inventaire.tar.gz -C retour inventaire/stock.csv`, the file lands in
`retour/inventaire/stock.csv`: `tar` rebuilds the member's path under the
`-C` folder.

## 📚 7. Compress with xz

The `xz` letter is an upper-case `J`. Your turn: create `stock.tar.xz`, an
archive of the three files compressed with xz.

**Answer:**

`tar cJf stock.tar.xz stock.csv fournisseurs.txt historique.log`.

If `xz` is missing, `tar` answers `xz: not found` and leaves an empty archive
of 0 bytes: go back to exercise 1.

Predict: will `stock.tar.xz` be smaller than `stock.tar.gz`?

**Answer:**

```bash
wc -c stock.tar.gz stock.tar.xz
```

No: around 230 bytes for gzip, around 290 for xz. On three files of a few
bytes, the headers of xz weigh more than what it saves. On large files, xz
usually compresses better than gzip, but more slowly. `xz -l stock.tar.xz`
confirms that the file is indeed compressed with xz.

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-tar
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. Look at what it holds:

```bash
ls
```

The three challenge files are there, at the root of the folder. Create your
archives here, naming the files without a folder in front.

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-tar-archives`. `dsoxlab reset l1-tar-archives` puts the
folder back in its starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `xz: not found`, 0-byte archive | the `xz` program is not installed | install it (exercise 1), then create the archive again |
| `tar: command not found` | `tar` is not installed | install it (exercise 1) |
| `gzip -l` answers `not in gzip format` | the archive was created without `z` | create it again with `z` |
| `Cannot open: No such file or directory` with `-C` | the target folder does not exist | create it with `mkdir` |
| `Not found in archive` | the member name does not match | copy the exact name printed by `tar tf` |
| the extracted file lands in a subfolder | the member carries a path in the archive | this is expected: `tar` rebuilds the path under `-C` |
