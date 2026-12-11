# Make a mount survive a reboot

## The situation

The second disk of `alma-rhcsa-1.lab` carries a partition already formatted
as ext4. It is neither mounted nor declared. The team wants to store its data
under `/srv/data`, and this mount must come back after every reboot.

Two traps make this task fail at the RHCSA exam: a mount typed by hand, which
is gone after a reboot, and a partition named by its device name, which can
change from one boot to the next.

## What is asked

1. `/srv/data` is mounted right now.
2. The mounted filesystem is the ext4 already there: do not reformat the
   partition.
3. `/etc/fstab` has a line for `/srv/data` that names the partition by its
   UUID, never by `/dev/...`.
4. This UUID is the one of the partition mounted on `/srv/data`.
5. The type declared in the line is `ext4` (or `auto`).
6. Nothing in the line keeps the partition from mounting at boot.
7. systemd has reloaded `/etc/fstab` since your change.
8. `sudo findmnt --verify` reports no error in `/etc/fstab`.

## Constraints

- Only touch this partition: the other partition of the second disk is used
  by other exercises.
- Do not reboot the machine. `findmnt --verify` is what proves that the line
  will mount again at boot.

## Check

From your computer:

```bash
dsoxlab check l2-fstab-persist-uuid
```
