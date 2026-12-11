# Archive, compress and selectively extract with tar, gzip and xz

## The situation

`tar` groups files into a single archive. It does not compress by itself: it
hands that job to a program, `gzip` or `xz`, depending on the letter you give
it. This lab has you create two archives, list one of them and take a single
file back out of it.

Validation really opens the archives: a correct name is not enough.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/files-and-text/archive-compress/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-tar-archives
```

This folder holds three files: `rapport.txt`, `config.yaml` and `notes.txt`.
Produce, in this same folder:

1. `docs.tar.gz`: an archive compressed with gzip that holds the three files,
   stored without a folder in front of their name.
2. `liste.txt`: the listing of `docs.tar.gz`, as `tar` prints it (short or
   long form).
3. `extrait/rapport.txt`: `rapport.txt`, and only that file, extracted from
   `docs.tar.gz` into an `extrait` folder.
4. `docs.tar.xz`: an archive compressed with xz that holds the same three
   files.

## Constraints

- Do not change the three starting files.
- `tar` and `mkdir` are enough. If `tar` or `xz` is missing on your machine,
  install it with the package manager, as the course shows.

`dsoxlab reset l1-tar-archives` gives you the starting folder back.

## Validation

```bash
dsoxlab check l1-tar-archives
```

Stuck? `dsoxlab hint l1-tar-archives` gives a hint, which costs points.
