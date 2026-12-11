# Stop wasting writes on access dates

## The situation

On `alma-rhcsa-1.lab`, `/srv/data` serves a workload that reads many small
files. Each read can cost a write to record the access date. The team wants to
remove these writes, right now and after every reboot.

## What is asked

1. The current mount of `/srv/data` has the `noatime` option.
2. The `/srv/data` line in `/etc/fstab` declares `noatime`.
3. `/srv/data` stays mounted, on the same filesystem: do not reformat it.
4. `sudo findmnt --verify` reports no error and no warning.

## Constraints

- Do not reboot the machine.
- The check reads the state of the machine: the mount options and the content
  of `/etc/fstab`.

## Check

From your computer:

```bash
dsoxlab check l2-storage-performance
```
