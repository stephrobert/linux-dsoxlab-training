# An encrypted vault that opens on its own at boot

## The situation

On `alma-rhcsa-1.lab`, sensitive exports will be stored on partition 1 of the
spare disk, labelled `coffre`. If the disk leaves the room, its content must
stay unreadable. The machine reboots with nobody in front of the screen: the
volume must unlock and mount on its own.

A key file is already on the machine: `/root/coffre.key`, readable by root
only.

## What is asked

1. The `coffre` partition is encrypted with **LUKS2**, and `/root/coffre.key`
   opens it.
2. The volume is open under the name `coffre`, holds an XFS filesystem, and
   that filesystem is mounted on `/mnt/coffre`.
3. At boot, the volume unlocks with `/root/coffre.key`, without asking for a
   passphrase, and is mounted again on `/mnt/coffre`. systemd has taken your
   changes into account.
4. The LUKS header of the partition is backed up in `/root/coffre-entete.img`.

## Constraints

- Do not touch partition 2 of the disk, labelled `essai`: it is used by the
  course.
- Do not reboot the machine: grading reads the files the boot will use.
- Grading reads the state of the machine, not the commands typed.

## Grading

From your computer:

```bash
dsoxlab check l2-luks-encryption
```
