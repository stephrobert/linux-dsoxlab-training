# Initialize a Git repo: commit, history and a branch

## The situation

You start a small project and want to keep the history of each version. The
project must be recorded in Git, in at least two steps, with a branch open for
a future feature, and nothing left pending.

Validation queries the state of the repository itself: commits, tracked
files, branches, pending changes.

Related lesson:
https://www.stephane-robert.info/en/docs/developper/version/git/record-changes/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-git-basics
```

This folder is empty. Reach this state:

1. `monprojet` is a Git repository, created directly in the work folder.
2. The repository holds at least two commits.
3. The files `README.md` and `app.sh` are tracked by Git. Their content is up
   to you.
4. A branch named `feature` exists.
5. Nothing is pending: no new, changed or uncommitted file.

The main branch may be called `master` or `main`.

## Constraints

- No remote repository: everything stays local.
- If Git asks for an identity, set it for this repository only.

`dsoxlab reset l1-git-basics` gives you the starting folder back.

## Validation

```bash
dsoxlab check l1-git-basics
```

Stuck? `dsoxlab hint l1-git-basics` gives a hint, which costs points.
