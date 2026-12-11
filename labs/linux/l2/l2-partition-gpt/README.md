# Create GPT partitions on a disk with parted

A new disk has no partition table. This table is the disk's table of
contents: it says where each partition starts and ends. Without it, no
filesystem, no LVM volume, no RAID. `parted` writes the table (`mklabel`),
then cuts partitions between two boundaries (`mkpart`).

The course cuts partitions `essai1`, `essai2` and `essai3`, of 300, 700 and
500 MiB. The challenge will ask you for other sizes.

Related page: [Manage partitions on Linux](https://www.stephane-robert.info/en/docs/linux/storage/partitions/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-partition-gpt
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

`dsoxlab` runs on your computer, but the partitions are created on the lab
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
**there**, never on your computer: the commands of this course erase a disk
without asking. On your computer, they would erase yours.

Now find the disk to partition:

```bash
lsblk -o NAME,SIZE,TYPE,MOUNTPOINTS
```

Question: which disk carries the system? Which one has neither partition nor
mount point?

**Answer:**

```text
NAME    SIZE TYPE MOUNTPOINTS
sr0      48K rom
vda      20G disk
├─vda1    1M part
├─vda2  200M part /boot/efi
├─vda3    1G part /boot
└─vda4 18.8G part /
vdb      10G disk
```

`vda` carries `/`, `/boot` and `/boot/efi`: leave it alone. `vdb`, 10 GiB,
with no partition, is the spare disk. It is the one, and the only one, you
will partition and erase. The other storage labs use it too, and reset it
when they start. On another machine it may be called `sdb`: read the output,
do not assume.

## 📚 2. Read a blank disk

Predict: what will `parted` say about a disk with no table?

```bash
sudo parted -s /dev/vdb print
```

**Answer:**

```text
Error: /dev/vdb: unrecognised disk label
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 10.7GB
Sector size (logical/physical): 512B/512B
Partition Table: unknown
Disk Flags:
```

`unrecognised disk label`: no table. Find the `Partition Table:` line. You
will read it again at each step: `unknown`, then `msdos`, then `gpt`. The
`-s` option makes `parted` work without asking questions.

## 📚 3. The MBR limit

MBR, the old table format, is called `msdos` in `parted`. Write one, then
create a first partition of 100 MiB:

```bash
sudo parted -s /dev/vdb mklabel msdos
sudo parted -s /dev/vdb mkpart primary 1MiB 101MiB
```

In `msdos`, the word after `mkpart` is the partition type: `primary`, a
primary partition. The partition goes from the start boundary to the end
boundary, and it starts at `1MiB` to align the data well on the disk.

Your turn: create three more partitions of 100 MiB, one after the other.
Write their boundaries.

**Answer:**

```bash
sudo parted -s /dev/vdb mkpart primary 101MiB 201MiB
sudo parted -s /dev/vdb mkpart primary 201MiB 301MiB
sudo parted -s /dev/vdb mkpart primary 301MiB 401MiB
```

Predict: does `parted` accept a fifth partition, from `401MiB` to `501MiB`?

**Answer:**

```text
Error: Can't create any more partitions.
```

An MBR only describes four primary partitions. Its second limit is size. On
a 3 TiB disk, `parted` refuses a partition that takes the whole disk:

```text
Error: partition length of 6442448896 sectors exceeds the
msdos-partition-table-imposed maximum of 4294967295
```

Question: knowing that a sector is 512 bytes, what is the largest partition
an MBR can describe?

**Answer:**

4,294,967,295 × 512 bytes, about 2,199 billion bytes: 2 TiB. GPT has neither
of these limits.

## 📚 4. `mklabel gpt` erases everything

Predict: after the next command, what will remain of the four partitions?
Will `parted` ask for a confirmation?

```bash
sudo parted -s /dev/vdb mklabel gpt
sudo parted -s /dev/vdb print
```

**Answer:**

```text
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 10.7GB
Sector size (logical/physical): 512B/512B
Partition Table: gpt
Disk Flags:

Number  Start  End  Size  File system  Name  Flags
```

No partition left, and no question: `mklabel` writes a new table over the
old one. That is why you read `lsblk` first, every time.

## 📚 5. Two partitions in a row

In GPT, the word after `mkpart` changes role: it is the partition **name**.
Its size is the gap between its two boundaries.

Your turn: create `essai1` of 300 MiB, starting at `1MiB`, then `essai2` of
700 MiB right after, with no gap. Then check with `print`, then with
`lsblk /dev/vdb`.

**Answer:**

```bash
sudo parted -s /dev/vdb mkpart essai1 1MiB 301MiB
sudo parted -s /dev/vdb mkpart essai2 301MiB 1001MiB
sudo parted -s /dev/vdb print
```

```text
Number  Start   End     Size   File system  Name    Flags
 1      1049kB  316MB   315MB               essai1
 2      316MB   1050MB  734MB               essai2
```

```text
NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vdb    252:16   0   10G  0 disk
├─vdb1 252:17   0  300M  0 part
└─vdb2 252:18   0  700M  0 part
```

Both give the same size in two units. `parted` shows megabytes
(1 MB = 1,000,000 bytes), `lsblk` mebibytes (1 MiB = 1,048,576 bytes):
300 MiB is 315 MB.

## 📚 6. The kernel and `/dev`

Right after `mkpart`, look at what the kernel knows, then at the files in
`/dev`:

```bash
grep vdb /proc/partitions
ls -l /dev/vdb1 /dev/vdb2
```

```text
 252       16   10485760 vdb
 252       17     307200 vdb1
 252       18     716800 vdb2
```

```text
brw-rw----. 1 root disk 252, 17 Dec 11 16:48 /dev/vdb1
brw-rw----. 1 root disk 252, 18 Dec 11 16:48 /dev/vdb2
```

Question: does the kernel already see the partitions?

**Answer:**

Yes: `parted` told it. The files `/dev/vdb1` and `/dev/vdb2` are created by
udev, the service that manages `/dev`, sometimes with a slight delay: right
after `mkpart`, `/dev/vdb1` may not exist yet. Two commands deal with these
cases:

```bash
sudo partprobe /dev/vdb
sudo udevadm settle
```

`partprobe` asks the kernel to read the table again, useful when another tool
changed it without telling the kernel. `udevadm settle` waits until udev is
done. Before formatting a brand new partition, run the second one.

## 📚 7. Overlapping boundaries

Create a third partition starting at 900 MiB:

```bash
sudo parted -s /dev/vdb mkpart essai3 900MiB 1400MiB
```

```text
Error: You requested a partition from 944MB to 1468MB (sectors 1843200..2867199).
The closest location we can manage is 1050MB to 1468MB (sectors 2050048..2867199).
```

Your turn: find where the free space starts with
`sudo parted -s /dev/vdb print free`, then create `essai3` of 500 MiB there.

**Answer:**

```text
Number  Start   End     Size    File system  Name    Flags
        17.4kB  1049kB  1031kB  Free Space
 1      1049kB  316MB   315MB                essai1
 2      316MB   1050MB  734MB                essai2
        1050MB  10.7GB  9688MB  Free Space
```

900 MiB falls in the middle of `essai2`. The free space starts at the end of
`essai2`, `1001MiB`:

```bash
sudo parted -s /dev/vdb mkpart essai3 1001MiB 1501MiB
```

## 📚 8. The type of a partition

A partition also carries a type, which says what it is for. A partition meant
for LVM is marked with the `lvm` flag:

```bash
sudo parted -s /dev/vdb set 1 lvm on
sudo parted -s /dev/vdb print
```

Question: where do you see the change?

**Answer:**

```text
Number  Start   End     Size   File system  Name    Flags
 1      1049kB  316MB   315MB               essai1  lvm
 2      316MB   1050MB  734MB               essai2
 3      1050MB  1574MB  524MB               essai3
```

In the `Flags` column of partition 1. The number after `set` is the partition
number.

## 📚 9. Back up and restore the table

A table erased by mistake can be restored, provided you have a copy.
`sfdisk --dump` writes it as text. Save it in your directory:

```bash
sudo sfdisk --dump /dev/vdb > ~/table-vdb.txt
cat ~/table-vdb.txt
```

```text
label: gpt
label-id: 335D050E-293F-4A62-B282-1139F9DC0224
device: /dev/vdb
unit: sectors
first-lba: 34
last-lba: 20971486
sector-size: 512

/dev/vdb1 : start=        2048, size=      614400, type=E6D6D379-F507-44C2-A23C-238F2A3DF928, uuid=AEE550BF-7068-4026-8153-ED84120A212A, name="essai1"
/dev/vdb2 : start=      616448, size=     1433600, type=0FC63DAF-8483-4772-8E79-3D69D8477DE4, uuid=6EA6F85D-0BBC-49D5-9F6E-FBD736EC4FFD, name="essai2"
/dev/vdb3 : start=     2050048, size=     1024000, type=0FC63DAF-8483-4772-8E79-3D69D8477DE4, uuid=7E9C4479-625D-45B0-AB29-A9405A5D9CF5, name="essai3"
```

Each partition is there with its start, size, type and name. The type of
`essai1` differs from the other two: that is the `lvm` flag.

Erase the table, then look:

```bash
sudo wipefs -a /dev/vdb
lsblk /dev/vdb
```

```text
/dev/vdb: 8 bytes were erased at offset 0x00000200 (gpt): 45 46 49 20 50 41 52 54
/dev/vdb: 8 bytes were erased at offset 0x27ffffe00 (gpt): 45 46 49 20 50 41 52 54
/dev/vdb: 2 bytes were erased at offset 0x000001fe (PMBR): 55 aa
/dev/vdb: calling ioctl to re-read partition table: Success
```

`wipefs` erases signatures, the few bytes that say what is on a disk: the GPT
table at the start of the disk, its backup copy at the end (the offset is the
position, counted from the start of the disk), and the protective MBR.
`lsblk` now shows only `vdb`.

Your turn: restore the table with `sfdisk`, which reads the file on its
input, then check with `print`.

**Answer:**

```bash
sudo sfdisk /dev/vdb < ~/table-vdb.txt
sudo parted -s /dev/vdb print
```

`sfdisk` ends with `The partition table has been altered.`, and `print` shows
the three partitions, with their names and the `lvm` flag.

## 📚 10. The signature that comes back, then the cleanup

Format `essai1`, then erase only the disk's table and create a partition at
the same place again:

```bash
sudo mkfs.xfs -f /dev/vdb1
sudo wipefs -a /dev/vdb
sudo parted -s /dev/vdb mklabel gpt
sudo parted -s /dev/vdb mkpart essai1 1MiB 301MiB
```

Predict: is the new partition blank? Check:

```bash
sudo lsblk -f /dev/vdb
```

**Answer:**

```text
NAME   FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb
└─vdb1 xfs                d6320494-df02-475f-bfec-9bfadedd8054
```

No: the XFS filesystem is back. Erasing the disk's table did not touch the
XFS signature, written at the start of the partition. As soon as a partition
covers that place again, it shows up. Hence the cleanup order: partitions
first, disk next.

Clean up:

```bash
sudo wipefs -a /dev/vdb1
sudo wipefs -a /dev/vdb
sudo lsblk -f /dev/vdb
rm ~/table-vdb.txt
```

`lsblk -f` shows only `vdb`, with no partition and no signature: the disk is
in the starting state of the challenge.

## 🎯 The challenge

Stay on `alma-rhcsa-1.lab` and follow the challenge statement
(`dsoxlab challenge`, run from your computer). When you are done, go back to
your computer with `exit`, then click **4 Check** in the learning workspace,
or run `dsoxlab check l2-partition-gpt`. `dsoxlab reset l2-partition-gpt`
puts the disk back in its starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `lsblk` shows disks other than `vda` and `vdb` | the commands are typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `unrecognised disk label` | the disk has no table | `mklabel gpt` |
| `Can't create any more partitions.` | `msdos` table with four primary partitions | switch to `gpt` |
| `The closest location we can manage is ...` | the boundaries overlap an existing partition | `print free`, then start from the end of the last partition |
| a partition has an unexpected size | boundaries computed wrong | size = end boundary minus start boundary |
| `/dev/vdb1` does not exist right after `mkpart` | udev is not done | `sudo udevadm settle` |
| an old filesystem shows up again | a signature left in a partition | `wipefs -a` on the partitions, then on the disk |
