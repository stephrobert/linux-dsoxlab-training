# The disk is full

## The situation

An alert comes in on `alma-rhcsa-1.lab`: writes to `/srv/data` fail. The
filesystem is almost full. The `collecteur` service writes to this
directory, and the team needs it to keep running. The file
`/srv/data/app.log` holds production data.

## What is asked

1. `/srv/data` is still mounted.
2. Its usage, as `df` counts it, is under 50%.
3. `/srv/data/app.log` is kept, with its content intact.
4. The `collecteur` service is still active.
5. No process holds a deleted file on `/srv/data` anymore.

## Constraints

- Do not unmount `/srv/data` and do not reformat it.
- The check reads the state of the machine, not the commands typed.

## Check

From your computer:

```bash
dsoxlab check l2-disk-space-troubleshoot
```
