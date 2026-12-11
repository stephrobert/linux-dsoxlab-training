# Extend a logical volume and check the mount survives a reboot

LVM stacks three layers. The physical volume (PV) is a partition given to LVM.
The volume group (VG) gathers one or more PVs into a pool of space. The
logical volume (LV) is cut from this pool, and it carries the filesystem.
Growing an LV is not enough: the filesystem on top must follow, otherwise the
added space stays invisible.

The course builds its own stack, `vgessai` and `lvessai`, on two test
partitions, and mounts it on `/mnt/essai`. The challenge is about `vgdata` and
`/data`: do not touch them during the course.

Related page: [Manage logical storage with LVM](https://www.stephane-robert.info/en/docs/linux/storage/lvm/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-lvm-extend-persist
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

An LVM command does not always ask for confirmation: identify the disk before
touching it. First note the name of your computer:

```bash
hostname
```

Then enter the lab machine, and note its name:

```bash
dsoxlab ssh alma-rhcsa-1
hostname
```

```text
alma-rhcsa-1.lab
```

The prompt now shows `alma-rhcsa-1`. Everything that follows is typed
**there**.

```bash
lsblk
sudo pvs
```

Questions: which disk carries `/`? Which partition is already a physical
volume, and in which VG? Which partitions are free?

**Answer:**

```text
vdb               252:16   0   10G  0 disk
├─vdb1            252:17   0    4G  0 part
│ └─vgdata-lvdata 253:0    0    1G  0 lvm  /data
├─vdb2            252:18   0    2G  0 part
└─vdb3            252:19   0    1G  0 part
```

```text
  PV         VG     Fmt  Attr PSize  PFree
  /dev/vdb1  vgdata lvm2 a--  <4.00g <3.00g
```

`vda` carries `/`. `vdb1` is the PV of `vgdata`, whose LV `lvdata` is mounted
on `/data`: that is the challenge, leave it alone. `vdb2` and `vdb3` are free:
they are the course partitions.

## 📚 2. Build the stack

The three layers are created in order: the PV, the VG, then the LV.

```bash
sudo pvcreate /dev/vdb2
sudo vgcreate vgessai /dev/vdb2
sudo lvcreate -L 512M -n lvessai vgessai
sudo vgs vgessai
```

`-L` gives the LV size, `-n` its name. Question: how much space is left in the
pool?

**Answer:**

```text
  VG      #PV #LV #SN Attr    VSize  VFree
  vgessai   1   1   0 wz--n-- <2.00g <1.50g
```

`VFree`, a bit under 1.5 GiB: the margin to grow the LV without adding a
disk.

## 📚 3. Format, mount, drop a witness file

Format the LV as XFS, mount it, then write a line in a witness file:

```bash
sudo mkfs.xfs /dev/vgessai/lvessai
sudo mkdir -p /mnt/essai
sudo mount /dev/vgessai/lvessai /mnt/essai
sudo vi /mnt/essai/temoin.txt
```

Also note the filesystem UUID, you will need it in step 7:

```bash
sudo blkid /dev/vgessai/lvessai
```

Predict: `sudo lvs vgessai` says 512 MiB. What will `df -h /mnt/essai` say?

**Answer:**

```text
  LV      VG      Attr       LSize   Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  lvessai vgessai -wi-ao---- 512.00m
```

```text
Filesystem                   Size  Used Avail Use% Mounted on
/dev/mapper/vgessai-lvessai  448M   35M  414M   8% /mnt/essai
```

448M: XFS keeps part of the volume for its structures, including its journal.
`lvs` measures the container, `df` what is left for files.

## 📚 4. The trap: `lvextend` alone

Grow the LV to 768 MiB:

```bash
sudo lvextend -L 768M /dev/vgessai/lvessai
```

```text
  Size of logical volume vgessai/lvessai changed from 512.00 MiB (128 extents) to 768.00 MiB (192 extents).
  Logical volume vgessai/lvessai successfully resized.
```

Predict: what will `df -h /mnt/essai` show? Check with `sudo lvs vgessai`
then `df`.

**Answer:**

`lvs` says 768 MiB, `df` still shows 448M. The filesystem ignores the space
added under it.

Your turn: find in `man xfs_growfs` what to give it, and fix it.

**Answer:**

The mount point, with no size: `xfs_growfs` takes all the available space.

```bash
sudo xfs_growfs /mnt/essai
df -h /mnt/essai
```

```text
data blocks changed from 131072 to 196608
```

```text
Filesystem                   Size  Used Avail Use% Mounted on
/dev/mapper/vgessai-lvessai  704M   40M  665M   6% /mnt/essai
```

An LV grown under a filesystem that did not follow: that is exactly the state
the challenge refuses.

## 📚 5. Both gestures in one command

Your turn: grow `lvessai` by 128 MiB more, volume and filesystem in a single
command. One `lvextend` option also resizes the filesystem, and a sign tells
an added size from a target size.

**Answer:**

```bash
sudo lvextend -r -L +128M /dev/vgessai/lvessai
```

```text
  File system xfs found on vgessai/lvessai mounted at /mnt/essai.
  Size of logical volume vgessai/lvessai changed from 768.00 MiB (192 extents) to 896.00 MiB (224 extents).
  Extending file system xfs to 896.00 MiB (939524096 bytes) on vgessai/lvessai...
xfs_growfs /dev/vgessai/lvessai
```

`-r` runs `xfs_growfs` itself, as the output shows. `-L 768M` targets a size,
`-L +128M` adds one. `df` now shows 832M.

## 📚 6. Ask for too much, then grow the pool

Ask for 4 GiB for `lvessai`:

```bash
sudo lvextend -r -L 4G /dev/vgessai/lvessai
```

```text
  Insufficient free space: 800 extents needed, but only 287 available
```

LVM cuts space into extents, blocks of fixed size. Your turn: with
`sudo vgdisplay vgessai`, lines `PE Size` and `Free PE / Size`, convert the
287 available extents into MiB.

**Answer:**

```text
  PE Size               4.00 MiB
  Free  PE / Size       287 / 1.12 GiB
```

287 × 4 MiB = 1148 MiB, that is 1.12 GiB, the value of `VFree`. The command
failed before acting: nothing changed.

Add the second test partition to the pool. Your turn: complete the second
command, then read `sudo vgs vgessai` again.

```text
sudo pvcreate /dev/vdb3
sudo vgextend vgessai ________
```

**Answer:**

```bash
sudo vgextend vgessai /dev/vdb3
sudo vgs vgessai
```

```text
  VG      #PV #LV #SN Attr    VSize VFree
  vgessai   2   1   0 wz--n-- 2.99g <2.12g
```

`#PV` is 2, and `VFree` grew by 1 GiB.

## 📚 7. What does not change

Predict: after these extensions, is the UUID noted in step 3 the same? Check,
then read the witness again:

```bash
sudo blkid /dev/vgessai/lvessai
cat /mnt/essai/temoin.txt
```

Question: would an `/etc/fstab` line written when the filesystem was created
still be right?

**Answer:**

The UUID did not change, and the witness file is intact. Growing therefore
needs no change in `/etc/fstab`. Formatting again would: the UUID would
change, as in the `l2-fstab-persist-uuid` lab.

## 📚 8. Shrink an XFS

Predict: what will the next command answer?

```bash
sudo lvreduce -r -L 512M /dev/vgessai/lvessai
```

**Answer:**

```text
  File system size (896.00 MiB) is larger than the requested size (512.00 MiB).
  File system reduce is required and not supported (xfs).
```

XFS does not shrink: growing is a one-way trip. Without `-r`, `lvreduce`
would cut the volume under the filesystem and destroy it: never do that.

## 📚 9. Clean up and open the challenge

Take the stack down in reverse order. `lvremove` asks for a confirmation:
answer `y`.

```bash
cd
sudo umount /mnt/essai
sudo lvremove vgessai/lvessai
sudo vgremove vgessai
sudo pvremove /dev/vdb2 /dev/vdb3
sudo rmdir /mnt/essai
sudo pvs
```

`pvs` now only shows `/dev/vdb1` and `vgdata`. Go back to your computer, then
reset the lab:

```bash
exit
dsoxlab clean l2-lvm-extend-persist
dsoxlab run l2-lvm-extend-persist
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you
are done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-lvm-extend-persist`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `lsblk` does not show `vdb` | the commands are typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `lvs` grew, `df` did not | the filesystem did not follow | `sudo xfs_growfs <mount point>`, or `lvextend -r` next time |
| `Insufficient free space: N extents needed, but only M available` | the VG lacks free space | `vgextend` with a new PV, or a smaller size |
| `File system reduce is required and not supported (xfs)` | XFS cannot shrink | back up, recreate smaller, restore |
| the mount is gone after a reboot | no line in `/etc/fstab` | add it by UUID, then check with `findmnt --verify` |
