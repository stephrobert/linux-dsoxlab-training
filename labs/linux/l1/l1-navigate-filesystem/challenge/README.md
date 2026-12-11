# Build a directory tree

## The situation

You are given the skeleton of a new project to prepare: folders, empty files,
and two files already written that must go to the right place.

Validation compares the tree you build with the target, file by file.

Companion lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/navigate-filesystem/manage-files/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in this folder. On the command line,
start the lab, it puts you there:

```bash
dsoxlab run l1-navigate-filesystem
```

This folder holds two provided files, `brouillon.txt` and `modele.conf`. Build
this tree in the work folder:

```text
projet/
├── src/
│   ├── app.py
│   └── utils.py
├── tests/
│   └── test_app.py
├── docs/
│   └── README.txt
└── config/
    └── settings.conf
```

- `app.py`, `utils.py` and `test_app.py` are empty files.
- `README.txt` is the file `brouillon.txt`, moved and renamed.
- `settings.conf` is a copy of `modele.conf`, which also stays in place.

## Constraints

- Nothing else in `projet/`: no extra file, no extra folder.
- Everything is done with shell commands.

If you make a mistake, `dsoxlab reset l1-navigate-filesystem` gives you the
starting folder back.

## Validation

```bash
dsoxlab check l1-navigate-filesystem
```

Stuck? `dsoxlab hint l1-navigate-filesystem` gives a hint, which costs points.
