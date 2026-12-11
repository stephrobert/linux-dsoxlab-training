# Set exact file permissions with chmod

## The situation

Each file carries three sets of permissions: for its owner, for its group, for
the others. The right setting gives each one exactly what it needs, and
nothing more. This lab has you turn needs written in words into exact
permissions.

Validation reads the real permissions of the files, not the command typed.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/fundamentals/users-permissions-processes/change-permissions/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-permissions-ugo
```

This folder holds three files that belong to you, all in `-rw-r--r--`: you
read and change them, everyone reads them. Set their permissions to these
needs:

1. `secret.txt`: only you read and change it. Your group and the others have
   no permission.
2. `deploy.sh`: you read, change and run it. Your group reads and runs it,
   without changing it. The others have no permission.
3. `notes.txt`: you read and change it. Your group only reads it. The others
   have no permission.
4. `prive`: create this folder. Only you can list it, add files to it and
   enter it. Your group and the others have no permission.

Nobody must have the execute permission on `secret.txt` or `notes.txt`.

## Constraints

- `chmod` and `mkdir` are enough: you own the files, `sudo` is not needed.
- Digits or letters, your choice: only the result counts.

`dsoxlab reset l1-permissions-ugo` gives you the starting files back.

## Validation

```bash
dsoxlab check l1-permissions-ugo
```

Stuck? `dsoxlab hint l1-permissions-ugo` gives a hint, which costs points.
