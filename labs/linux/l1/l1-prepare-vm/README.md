# Identify your Linux machine

A study machine breaks and gets rebuilt. Before working on it, you record what
it has. This course teaches you to find one precise piece of information in
the output of an inventory command, to read a file in `/proc`, and to tell a
disk from its partitions.

Companion page: [Install Linux in a virtual machine](https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/install-vm/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-prepare-vm
```

Print the path of the work folder with `pwd` and keep it in sight: you will
come back to it for the challenge.

No command in the course changes the machine or needs `sudo`. The values on
your machine will differ from the examples.

## 📚 1. Find one precise line in the output of `lscpu`

An inventory command prints twenty lines, and you are often looking for just
one. `lscpu` describes the processor:

```bash
lscpu
```

```text
Architecture:                            x86_64
CPU op-mode(s):                          32-bit, 64-bit
Address sizes:                           39 bits physical, 48 bits virtual
Byte Order:                              Little Endian
CPU(s):                                  2
On-line CPU(s) list:                     0,1
Vendor ID:                               GenuineIntel
Model name:                              12th Gen Intel(R) Core(TM) i7-12650H
...
```

Each line has the form `Name: value`. The output goes on for about twenty
lines: the first ones are enough.

Question: what is the model of your processor?

**Answer:**

It is the `Model name` line. Here: `12th Gen Intel(R) Core(TM) i7-12650H`.

In a virtual machine, this line often shows the processor of the computer that
hosts it. The neighbouring lines give the number of processors and the
architecture: you will record them in the challenge.

## 📚 2. Read a file in `/proc`

Some information is not read with a command, but in a file. `/proc` is a
folder where the kernel publishes the state of the machine as files. Nothing
in it is written on the disk: the content is computed when you read it.

`/proc/meminfo` describes the memory. It is more than fifty lines long. `head`
prints the start of a file, and `-n 3` keeps three lines of it:

```bash
head -n 3 /proc/meminfo
```

```text
MemTotal:        1874512 kB
MemFree:         1325584 kB
MemAvailable:    1623036 kB
```

The values are in `kB`, kilobytes. `MemAvailable` is the memory still
available to start new programs.

Your turn: fill in `MemAvailable is: ____ kB` with your value, without the
unit. Is it more or less than 1 GB? 1 GB is about 1,000,000 kB.

**Answer:**

Here, `MemAvailable` is `1623036`, a little more than 1.6 GB. The value
changes at every read, since the memory in use moves all the time.

`MemAvailable` is always smaller than `MemTotal`, the top line, which is the
total memory of the machine.

## 📚 3. Tell a disk from its partitions

A disk is cut into partitions, pieces that each serve one purpose. `lsblk`
lists the disks and their partitions. Before running the command, predict how
many partitions your machine's disk has.

```bash
lsblk
```

```text
NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
sda      8:0    0   10G  0 disk
├─sda1   8:1    0  100M  0 part /boot/efi
└─sda2   8:2    0  9.9G  0 part /
```

Look at the `TYPE` column:

| `TYPE` | What it is |
|---|---|
| `disk` | a whole disk |
| `part` | a partition of a disk |
| `rom` | a CD or DVD drive |
| `loop` | a file shown as a disk, not a real disk |

The `├─` and `└─` marks show which disk each partition belongs to.

Question: which line is a partition, and what is its size?

**Answer:**

Here, `sda1` (100 MB) and `sda2` (9.9 GB) are partitions, of type `part`.
They belong to the disk `sda`, of type `disk`. The `MOUNTPOINTS` column tells
where each partition sits in the directory tree: `/` is the root.

## 📚 4. Check that a name is really a disk

The kernel lists the disks in the `/sys/block` folder. Your turn, with no
command given: print the content of this folder.

Question before the answer: is the partition from exercise 3 in it?

**Answer:**

```text
student@ubuntu-vm:~$ ls /sys/block
loop0  loop1  loop2  loop3  loop4  loop5  loop6  loop7  sda
```

No. `/sys/block` only lists whole disks and devices such as `loop`. You find
`sda` in it, but neither `sda1` nor `sda2`.

The `loop` entries are listed, but they are not disks. To name a disk, take a
line of type `disk` in `lsblk`, and write its name without `/dev/` in front.

## 📚 5. Write your findings into a file

The challenge is handed in as a file to fill in. You know the move: here, you
do it on your own.

Create `/tmp/inventaire.txt` with your editor, with these three lines:

```text
MODELE_CPU:
MEM_DISPO_KB:
PARTITION:
```

Fill them in with your findings from exercises 1, 2 and 3. Save, quit, then
print the file.

**Answer:**

```text
student@ubuntu-vm:~$ cat /tmp/inventaire.txt
MODELE_CPU: 12th Gen Intel(R) Core(TM) i7-12650H
MEM_DISPO_KB: 1623036
PARTITION: sda2
```

The number is written without `kB`, and the partition without `/dev/`. If
`cat` shows empty values, the file was not saved: open it again, then Ctrl+O
and Enter in nano before Ctrl+X.

## 🧹 Cleanup

Delete the practice file:

```bash
rm /tmp/inventaire.txt
```

## 🎯 The challenge

If you left the lab's work folder, go back to it: `cd`, a space, then the path
you noted at the start with `pwd`.

Print the challenge file without changing it:

```bash
cat vm-info.txt
```

You see four fields waiting for their value. Now follow the challenge
statement (`dsoxlab challenge`). If you damage the file,
`dsoxlab reset l1-prepare-vm` gives you the starting file back.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `lsblk` shows `loop` entries | they are files shown as disks | ignore them, take a line of type `disk` |
| validation refuses the disk name | it is a partition, or `/dev/` is left | the name of the `disk` line in `lsblk`, alone |
| validation refuses the memory | `kB` is left, or it is another line | the number on the `MemTotal` line, alone |
| `lscpu` shows names in another language | the system is not in English | same lines, other names |
