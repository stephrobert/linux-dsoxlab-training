# Create hard and symbolic links and tell them apart

## The situation

A team shares a work folder. The file `original.txt` must be reachable under
several names, and the team wants a shortcut to a data folder. Depending on
the need, the added name must survive the removal of the original, or on the
contrary follow a path.

Validation reads the inode, the link count and the real target of each link:
a copy does not pass.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/navigate-filesystem/hard-symbolic-links/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-links-hard-sym
```

This folder holds `original.txt`. Set up:

1. `copie-dure.txt`: a second name for the data of `original.txt`, without a
   copy. If someone removes `original.txt`, `copie-dure.txt` must keep the
   data.
2. `original.txt` must carry only these two names: its own and
   `copie-dure.txt`.
3. `raccourci.txt`: a shortcut that leads to `original.txt` by following its
   path, and that works.
4. `data`: a real folder, and `lien-data`, a shortcut that leads to that
   folder.

## Constraints

- Do not change the content of `original.txt`.
- Everything happens in the lab's work folder.

`dsoxlab reset l1-links-hard-sym` gives you the starting folder back.

## Validation

```bash
dsoxlab check l1-links-hard-sym
```

Stuck? `dsoxlab hint l1-links-hard-sym` gives a hint, which costs points.
