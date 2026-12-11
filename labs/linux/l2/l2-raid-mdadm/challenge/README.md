# Storage that survives a disk failure

## The situation

On `alma-rhcsa-1.lab`, a service stores data that must survive a disk
failure. The machine has no RAID controller: you use software RAID. The two
partitions to use are named in `/root/raid-disks.env`, and they are the only
ones you may touch. The array must come back on its own at the next boot.

## What is asked

1. `/dev/md0` is a healthy RAID 1, with two active members.
2. Its two members are the partitions named in `/root/raid-disks.env`.
3. `/dev/md0` is mounted as XFS on `/mnt/raid`.
4. `/etc/mdadm.conf` declares the array by its UUID.
5. `/etc/fstab` mounts `/mnt/raid` by the UUID of its filesystem, and an array
   missing at boot does not block the machine.
6. Stopped then assembled again by `mdadm`, the array comes back under the same
   name, and `/mnt/raid` mounts again from its `/etc/fstab` line.

## Constraints

- Touch no other partition.
- Do not reboot the machine.
- The check reads the state of the machine, not the commands typed.

## Check

From your computer:

```bash
dsoxlab check l2-raid-mdadm
```
