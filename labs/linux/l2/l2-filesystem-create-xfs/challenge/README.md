# Put an XFS filesystem on a partition

## The situation

The spare disk of `alma-rhcsa-1.lab` carries a blank partition, with no
filesystem. The team wants to store data on it under `/srv/xfs`, and to
recognize it at a glance by its label.

## What is asked

1. The prepared partition carries an **XFS** filesystem.
2. Its label is `DATA`.
3. It is the one mounted on `/srv/xfs`.
4. The mount on `/srv/xfs` is of type **xfs**.

## Constraints

- Find the partition prepared for you, without touching the system disk.
- The check reads the state of the machine: the type, the label and the
  mount, not the commands typed.

## Check

From your computer:

```bash
dsoxlab check l2-filesystem-create-xfs
```
