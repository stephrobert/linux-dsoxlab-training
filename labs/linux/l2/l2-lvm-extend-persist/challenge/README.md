# /data is running out of space

## The situation

On `alma-rhcsa-1.lab`, an application writes to `/data`, a 1 GiB XFS
filesystem carried by the logical volume `vgdata/lvdata`. The volume group
still has free space. `/data` is mounted, but nobody declared it for boot.

## What is asked

1. The filesystem of `/data` offers the space of a 3 GiB volume: `df` must
   show it.
2. `/etc/fstab` declares `/data` by the UUID of its filesystem, as `xfs`.
3. Unmounted then mounted again by its mount point alone, `/data` comes back
   on `vgdata/lvdata`.
4. `vgdata/lvdata` is at least 3 GiB, and still carries the filesystem and
   the data it started with: do not reformat it.

## Constraints

- Grow `/data` without unmounting it.
- Do not reboot the machine.
- The check reads the state of the machine, not the commands typed.

## Check

From your computer:

```bash
dsoxlab check l2-lvm-extend-persist
```
