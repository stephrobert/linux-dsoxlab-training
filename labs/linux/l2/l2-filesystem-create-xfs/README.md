# Create and label an XFS filesystem, then mount it

A partition is only reserved space. To store files on it, you create a
filesystem on it: that is the job of `mkfs.xfs`. XFS is the default
filesystem of RHEL and AlmaLinux. A label gives it a readable name. Mounting
then attaches it to a directory of the tree.

The course creates its own partitions in the free space of the disk, labels
them `archives` then `depot`, and mounts them on `/mnt/essai`. The challenge
will ask you for another label, somewhere else, on the partition the lab has
prepared.

Related page: [Administer an XFS file system](https://www.stephane-robert.info/en/docs/linux/storage/xfs/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-filesystem-create-xfs
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

`dsoxlab` runs on your computer, but the disk to format is on the lab
machine. First note the name of your computer:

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
**there**, never on your computer.

Find the disk and the free space. The `free` option of `parted` also shows
the space that belongs to no partition:

```bash
lsblk -f
sudo parted -s /dev/vdb print free
```

Questions: which disk carries `/`? Which partition has no filesystem? Where
does the free space start?

**Answer:**

```text
vdb
└─vdb1
```

```text
Number  Start   End     Size    File system  Name     Flags
        17.4kB  1049kB  1031kB  Free Space
 1      1049kB  2149MB  2147MB               primary
        2149MB  10.7GB  8589MB  Free Space
```

`vda` carries `/`: never touch it. `vdb1`, 2 GiB, with nothing in the
`FSTYPE` column, is the challenge partition: the course does not touch it.
The free space starts at 2149 MB, that is `2049MiB`: `parted` shows decimal
megabytes, the partition ends at 2049 MiB. This disk is used by all the
storage labs, and each lab resets it when it starts.

## 📚 2. Create two test partitions

This is the gesture of the previous lab. Your turn: create `petite`, of
200 MiB, right after `vdb1`, then `essai`, of 1 GiB, right after. Wait until
udev creates the files in `/dev`, then check:

```bash
sudo udevadm settle
lsblk /dev/vdb
```

**Answer:**

```bash
sudo parted -s /dev/vdb mkpart petite 2049MiB 2249MiB
sudo parted -s /dev/vdb mkpart essai 2249MiB 3273MiB
```

```text
NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vdb    252:16   0   10G  0 disk
├─vdb1 252:17   0    2G  0 part
├─vdb2 252:18   0  200M  0 part
└─vdb3 252:19   0    1G  0 part
```

## 📚 3. Format: two refusals

Predict: does `mkfs.xfs` agree to format the small partition?

```bash
sudo mkfs.xfs -L archives /dev/vdb2
```

**Answer:**

```text
Filesystem must be larger than 300MB.
```

Followed by a reminder of the options. XFS refuses a partition under 300 MB.
Format the large one, with the same command:

```bash
sudo mkfs.xfs -L archives /dev/vdb3
```

Excerpt of the output:

```text
meta-data=/dev/vdb3              isize=512    agcount=4, agsize=65536 blks
data     =                       bsize=4096   blocks=262144, imaxpct=25
log      =internal log           bsize=4096   blocks=16384, version=2
```

`agcount=4`: XFS splits the partition into four allocation groups, areas it
manages in parallel. `bsize=4096`: it stores data in blocks of 4096 bytes.
`internal log`: its journal is inside the partition.

Run exactly the same command on `/dev/vdb3` again. What happens, and which
option lifts the refusal?

**Answer:**

```text
mkfs.xfs: /dev/vdb3 appears to contain an existing filesystem (xfs).
mkfs.xfs: Use the -f option to force overwrite.
```

`mkfs.xfs` does not format over an existing filesystem without the `-f`
option, which forces it. This safeguard protects a partition already
formatted. There is a second one, which you will see in step 6.

## 📚 4. The label

Your turn: find in `man mkfs.xfs` the maximum length of a label (type `/-L`
to search, `q` to quit). Then predict: does `archives-projet` pass?

```bash
sudo mkfs.xfs -f -L archives-projet /dev/vdb3
```

**Answer:**

```text
Invalid value archives-projet for -L option
```

Twelve characters at most, and `archives-projet` has fifteen. Format again
with a valid label, then read it with `xfs_admin`, the tool that changes an
existing XFS:

```bash
sudo mkfs.xfs -f -L archives /dev/vdb3
sudo xfs_admin -l /dev/vdb3
```

```text
label = "archives"
```

Your turn: change the label to `depot` without formatting again. The option
is in the summary that `xfs_admin` prints when started without an argument.

**Answer:**

```bash
sudo xfs_admin -L depot /dev/vdb3
```

```text
writing all SBs
new label = "depot"
```

Now compare what `blkid` and `lsblk` read:

```bash
sudo blkid /dev/vdb3
lsblk -f /dev/vdb3
```

```text
/dev/vdb3: LABEL="depot" UUID="6fef0329-de11-4e4f-9af6-3851558e5747" BLOCK_SIZE="512" TYPE="xfs" PARTLABEL="essai" PARTUUID="253d831f-59bb-4747-9bce-2da855a7f739"
```

```text
NAME FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb3 xfs          depot 6fef0329-de11-4e4f-9af6-3851558e5747
```

Question: `essai` and `depot` are two names for the same partition. Which one
belongs to what?

**Answer:**

`LABEL` (`depot`) and `UUID` belong to the filesystem: `mkfs.xfs` and
`xfs_admin` set them. `PARTLABEL` (`essai`) and `PARTUUID` belong to the
partition table: `parted` sets them. Formatting changes the first ones, not
the second ones.

## 📚 5. Mount, unmount, mount again

Create the mount point, mount, then look:

```bash
sudo mkdir -p /mnt/essai
sudo mount /dev/vdb3 /mnt/essai
findmnt /mnt/essai
df -h /mnt/essai
```

```text
TARGET     SOURCE    FSTYPE OPTIONS
/mnt/essai /dev/vdb3 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb3       960M   51M  910M   6% /mnt/essai
```

Question: you have written nothing. Why are 51 MB already used?

**Answer:**

The internal journal and the XFS structures take that space as soon as the
partition is formatted.

Write a witness file, unmount, then look at the directory:

```bash
sudo touch /mnt/essai/temoin.txt
sudo umount /mnt/essai
ls -A /mnt/essai
```

The directory is empty: the file stayed on the partition, and the directory
is only an access point. Your turn: mount the partition again by its UUID,
read with `blkid`, by completing the command, then check that the witness is
back:

```text
sudo mount UUID=________ /mnt/essai
```

**Answer:**

```bash
sudo mount UUID=6fef0329-de11-4e4f-9af6-3851558e5747 /mnt/essai
ls -A /mnt/essai
```

```text
temoin.txt
```

With your UUID, which differs from this one.

## 📚 6. The two safeguards

The partition is mounted. Predict: does `mkfs.xfs` format it, this time with
`-f`?

```bash
sudo mkfs.xfs -f -L autre /dev/vdb3
```

**Answer:**

```text
mkfs.xfs: /dev/vdb3 contains a mounted filesystem
```

`-f` lifts the refusal of an existing signature, never the refusal of a
mounted filesystem. Now go into the mount, then try to unmount:

```bash
cd /mnt/essai
sudo umount /mnt/essai
```

```text
umount: /mnt/essai: target is busy.
```

Your turn: find what holds the mount with `sudo lsof /mnt/essai`, then
unmount.

**Answer:**

```text
COMMAND  PID    USER   FD   TYPE DEVICE SIZE/OFF NODE NAME
bash    3396 ansible  cwd    DIR 252,19       24  128 /mnt/essai
sudo    3524    root  cwd    DIR 252,19       24  128 /mnt/essai
lsof    3526    root  cwd    DIR 252,19       24  128 /mnt/essai
lsof    3527    root  cwd    DIR 252,19       24  128 /mnt/essai
```

Your own `bash` has its current directory (`cwd`) inside the mount. Leave,
then unmount:

```bash
cd
sudo umount /mnt/essai
```

## 📚 7. Format again: the UUID changes

Note the current UUID:

```bash
sudo blkid -s UUID -o value /dev/vdb3
```

Predict: after a new format, will the UUID be the same?

```bash
sudo mkfs.xfs -f -L depot /dev/vdb3
sudo blkid -s UUID -o value /dev/vdb3
```

**Answer:**

No, the UUID is new: it belongs to the filesystem, and `mkfs` creates a new
one. An `/etc/fstab` line written with the old UUID would no longer mount
anything. Hence the order you will follow in the next lab: format, read the
UUID again, write `/etc/fstab` last.

## 📚 8. Grow it live

XFS grows while mounted, in two steps: first the partition, then the
filesystem. Mount the partition, then try to grow it up to 3785 MiB:

```bash
sudo mount /dev/vdb3 /mnt/essai
sudo parted -s /dev/vdb resizepart 3 3785MiB
```

```text
Warning: Partition /dev/vdb3 is being used. Are you sure you want to continue?
```

With `-s`, `parted` does not ask: it answers no, and the partition keeps its
size. Unmount, grow it, then mount again:

```bash
sudo umount /mnt/essai
sudo parted -s /dev/vdb resizepart 3 3785MiB
sudo mount /dev/vdb3 /mnt/essai
df -h /mnt/essai
```

Predict: does `df` show 1.5 GiB?

**Answer:**

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb3       960M   51M  910M   6% /mnt/essai
```

No: `lsblk` shows a 1.5 GiB partition, but the filesystem has not moved.
Grow it, live:

```bash
sudo xfs_growfs /mnt/essai
df -h /mnt/essai
```

```text
data blocks changed from 262144 to 393216
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb3       1.5G   61M  1.4G   5% /mnt/essai
```

Your turn: with `sudo xfs_info /mnt/essai`, note the number of allocation
groups. How many were there in step 3?

**Answer:**

`agcount=6`, against 4 at format time. XFS added two groups of the same size
to cover the space gained. The reverse does not exist: an XFS cannot shrink.

## 📚 9. Check with `xfs_repair -n`

`xfs_repair` checks and repairs an XFS. With `-n`, it only checks, without
writing anything. Run it on the mounted partition:

```bash
sudo xfs_repair -n /dev/vdb3
```

```text
xfs_repair: /dev/vdb3 contains a mounted and writable filesystem

fatal error -- couldn't initialize XFS library
```

Your turn: fix it, in two commands. Also try with the mount point instead of
the partition: what does the command expect?

**Answer:**

```bash
sudo umount /mnt/essai
sudo xfs_repair -n /dev/vdb3
```

The output goes through its phases and ends with:

```text
No modify flag set, skipping filesystem flush and exiting.
```

With `/mnt/essai`, it answers `can't determine device size`: `xfs_repair`
works on an unmounted partition, never on a directory.

## 📚 10. Clean up and open the challenge

Check that nothing is mounted, remove the mount point, then delete your two
partitions. `parted rm` removes a partition by its number:

```bash
findmnt /mnt/essai
sudo rmdir /mnt/essai
sudo parted -s /dev/vdb rm 3
```

Your turn: delete the second test partition, then check.

**Answer:**

```bash
sudo parted -s /dev/vdb rm 2
lsblk -f /dev/vdb
```

```text
NAME   FSTYPE FSVER LABEL UUID FSAVAIL FSUSE% MOUNTPOINTS
vdb
└─vdb1
```

Only `vdb1` is left, with no filesystem. Go back to your computer, then reset
the lab:

```bash
exit
dsoxlab clean l2-filesystem-create-xfs
dsoxlab run l2-filesystem-create-xfs
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you
are done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-filesystem-create-xfs`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `lsblk` shows disks other than `vda` and `vdb` | the commands are typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `Filesystem must be larger than 300MB.` | the partition is too small for XFS | a partition over 300 MB |
| `appears to contain an existing filesystem` | the partition is already formatted | `-f`, if you are sure of the partition |
| `contains a mounted filesystem` | the partition is mounted | unmount first |
| `Invalid value ... for -L option` | label over 12 characters | a shorter label |
| `umount: ... target is busy.` | a process is inside the mount | `sudo lsof <point>`, then leave the directory |
| `df` has not grown after `resizepart` | only the partition grew | `sudo xfs_growfs <point>` |
| `resizepart` changes nothing | the partition was mounted, `parted -s` answered no | unmount, then run it again |
| `contains a mounted and writable filesystem` | `xfs_repair` on a mounted XFS | unmount first |
