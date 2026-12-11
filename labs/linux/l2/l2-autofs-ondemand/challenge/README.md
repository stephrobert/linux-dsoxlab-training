# Mount only when it is needed

## The situation

On `alma-rhcsa-1.lab`, the spare disk carries an XFS partition the team rarely
uses. It must not stay mounted all the time: it should mount when someone
opens `/autofs/data`. The partition to use is given in
`/root/autofs-disk.env`.

## What is asked

1. An active master map associates `/autofs` with the mount map
   `/etc/auto.lab`.
2. `/etc/auto.lab` has a line for the `data` key, which describes the
   challenge partition.
3. Accessing `/autofs/data` mounts this partition, through autofs: its
   `marker.txt` file becomes readable.
4. The autofs service runs.

## Constraints

- Do not mount the partition by hand, and do not declare it in `/etc/fstab`.
- The check triggers the access to `/autofs/data` itself and reads the state
  of the machine.

## Check

From your computer:

```bash
dsoxlab check l2-autofs-ondemand
```
