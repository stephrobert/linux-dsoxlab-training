# Build a software RAID 1 with mdadm

A RAID 1 writes each piece of data to two disks at once: if one fails, the
other keeps everything. Without a hardware controller, Linux does it in
software with `mdadm`. The resulting array, `/dev/mdN`, is formatted and
mounted like a disk. For it to come back at boot, two lines matter: one in
`/etc/mdadm.conf`, the other in `/etc/fstab`.

The course builds `/dev/md10` on four small test partitions, mounts it on
`/srv/miroir-demo`, then simulates a failure. The challenge will ask you for
another array, on two other partitions.

Related page: [Software RAID on Linux with mdadm](https://www.stephane-robert.info/en/docs/linux/storage/raid-mdadm/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-raid-mdadm
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

`mdadm --create` overwrites whatever it finds on the partitions you give it:
identify everything before acting. First note the name of your computer:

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

Everything that follows is typed on `alma-rhcsa-1`. Look at the disks, the
existing arrays and the challenge file:

```bash
lsblk
cat /proc/mdstat
sudo cat /root/raid-disks.env
```

Questions: which partitions are kept for the challenge? Which ones are free
for the course? Does an array already exist?

**Answer:**

```text
vdb    252:16   0   10G  0 disk
├─vdb1 252:17   0    1G  0 part
├─vdb2 252:18   0    1G  0 part
├─vdb3 252:19   0  512M  0 part
├─vdb4 252:20   0  512M  0 part
├─vdb5 252:21   0  512M  0 part
└─vdb6 252:22   0  512M  0 part
```

```text
DISK1=/dev/vdb1
DISK2=/dev/vdb2
```

`vdb1` and `vdb2` belong to the challenge: leave them alone. The four 512 MiB
partitions, `vdb3` to `vdb6`, belong to the course. `/proc/mdstat` shows
`unused devices: <none>`: no array.

## 📚 2. Create the mirror

Create a RAID 1 with two members, `vdb3` and `vdb4`, and `vdb5` as a spare, a
reserve disk that automatically replaces a failed member. The command fits on
one line:

```bash
sudo mdadm --create /dev/md10 --level=1 --raid-devices=2 /dev/vdb3 /dev/vdb4 --spare-devices=1 /dev/vdb5
```

`mdadm` asks two questions. The first offers a bitmap, a small journal that
speeds up the rebuild after a power cut: answer `y`. The second warns that the
metadata is at the start of the partitions, which does not suit `/boot`:
answer `y`.

```text
mdadm: array /dev/md10 started.
```

Predict: in `/proc/mdstat`, how many `U` between brackets, and which sign
marks `vdb5`?

```bash
cat /proc/mdstat
```

**Answer:**

```text
md10 : active raid1 vdb5[2](S) vdb4[1] vdb3[0]
      523264 blocks super 1.2 [2/2] [UU]
```

`[2/2] [UU]`: two members expected, two running. `(S)` marks the spare. Right
after creation, a `resync` line may show: it is the first copy of one member
onto the other, not a failure.

Read the details:

```bash
sudo mdadm --detail /dev/md10
```

```text
        Raid Level : raid1
      Raid Devices : 2
             State : clean
    Active Devices : 2
   Working Devices : 3
     Spare Devices : 1
              Name : alma-rhcsa-1.lab:10  (local to host alma-rhcsa-1.lab)
              UUID : 461d28bf:8e299dba:a35273fb:16a605dc
```

Question: why is `Working Devices` 3 while `Raid Devices` is 2?

**Answer:**

`Raid Devices` counts the active members of the mirror, `Working Devices` also
counts the spare. For a mirror without a spare, drop
`--spare-devices=1 /dev/vdb5` from the command.

## 📚 3. Format, mount, drop a witness file

Your turn, with no command given: format `/dev/md10` as XFS, mount it on
`/srv/miroir-demo`, then write a line in `/srv/miroir-demo/temoin.txt` with
`sudo vi`. Check with `findmnt`.

**Answer:**

```bash
sudo mkfs.xfs /dev/md10
sudo mkdir -p /srv/miroir-demo
sudo mount /dev/md10 /srv/miroir-demo
sudo vi /srv/miroir-demo/temoin.txt
findmnt /srv/miroir-demo
```

```text
TARGET           SOURCE    FSTYPE OPTIONS
/srv/miroir-demo /dev/md10 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

An array is formatted and mounted like a disk: these are the gestures of the
`l2-filesystem-create-xfs` lab.

## 📚 4. Declare the array

`mdadm --detail --scan` describes each array in one line:

```bash
sudo mdadm --detail --scan
```

```text
ARRAY /dev/md10 metadata=1.2 spares=1 UUID=461d28bf:8e299dba:a35273fb:16a605dc
```

The line names the array by its UUID. It must go into `/etc/mdadm.conf`. Try
with a redirection:

```bash
sudo mdadm --detail --scan >> /etc/mdadm.conf
```

```text
-bash: /etc/mdadm.conf: Permission denied
```

Question: `sudo` is there, though. Who opens the file?

**Answer:**

Your shell, without root rights: `sudo` only applies to `mdadm`, and the `>>`
redirection is done before, by the shell. `tee`, run by `sudo`, writes the
file itself, and `-a` appends to the end:

```bash
sudo mdadm --detail --scan | sudo tee -a /etc/mdadm.conf
cat /etc/mdadm.conf
```

The `ARRAY` line is now in the file.

At boot, the kernel first loads the initramfs, a small image that prepares the
disks before mounting `/`. It only needs to assemble an array if that array
carries `/`. A data array like this one is assembled later, by the system
itself. Predict anyway: does the image contain what it takes to assemble an
array? The dracut module in charge is called `mdraid`.

```bash
sudo lsinitrd -m | grep mdraid
```

**Answer:**

Nothing shows: the current image was built before the array. Rebuild it, then
check again:

```bash
sudo dracut --force
sudo lsinitrd -m | grep mdraid
```

```text
mdraid
```

`dracut --force` rebuilds the image of the running kernel, and adds `mdraid`
because an array now exists. Remember the gesture: it becomes essential the
day an array carries `/`.

## 📚 5. Where the array's name comes from

Unmount, stop the array, then put the configuration aside:

```bash
sudo umount /srv/miroir-demo
sudo mdadm --stop /dev/md10
sudo mv /etc/mdadm.conf /root/mdadm.conf.save
```

Predict: without `mdadm.conf`, will `mdadm` find the array again, and under
which name?

```bash
sudo mdadm --assemble --scan
cat /proc/mdstat
```

**Answer:**

```text
mdadm: /dev/md/10 has been started with 2 drives and 1 spare.
```

`/proc/mdstat` shows `md10`. `mdadm` reads the superblocks, the few bytes each
member carries to say which array it belongs to. Their name,
`alma-rhcsa-1.lab:10`, is local to this machine: `mdadm` therefore keeps the
number 10. On another machine, that name would no longer be local, and the
number would no longer be guaranteed. The `ARRAY` line pins the name by the
UUID, wherever the array is.

Put the configuration back, assemble again, then mount again:

```bash
sudo mdadm --stop /dev/md10
sudo mv /root/mdadm.conf.save /etc/mdadm.conf
sudo mdadm --assemble --scan
sudo mount /dev/md10 /srv/miroir-demo
```

## 📚 6. A failure, and the rebuild

Slow the copy down to have time to see it. First note the current value:

```bash
sysctl dev.raid.speed_limit_max
sudo sysctl -w dev.raid.speed_limit_max=2000
```

```text
dev.raid.speed_limit_max = 200000
```

Simulate the failure of `vdb3`. Predict: what will `/proc/mdstat` show for
`vdb3`, for `vdb5`, and between brackets?

```bash
sudo mdadm /dev/md10 --fail /dev/vdb3
cat /proc/mdstat
```

**Answer:**

```text
md10 : active raid1 vdb3[0](F) vdb5[2] vdb4[1]
      523264 blocks super 1.2 [2/1] [_U]
      [>....................]  recovery =  1.1% (6144/523264) finish=2.7min speed=3072K/sec
```

`(F)`: `vdb3` has failed. `[_U]`: a single member running. The spare `vdb5`
lost its `(S)`: it is being rebuilt, `recovery` line. Meanwhile, read your
witness file:

```bash
cat /srv/miroir-demo/temoin.txt
```

It is still readable: that is the job of the mirror. But as long as `[_U]`
shows, a second failure would lose everything. Put the original speed back:

```bash
sudo sysctl -w dev.raid.speed_limit_max=200000
```

A few seconds later, `/proc/mdstat` shows `[2/2] [UU]` again.

## 📚 7. Remove, replace, and the superblock that stays

Your turn: remove `vdb3` from the array, then add `vdb6` in its place, by
completing both commands:

```text
sudo mdadm /dev/md10 --______ /dev/vdb3
sudo mdadm /dev/md10 --___ /dev/vdb6
```

**Answer:**

```bash
sudo mdadm /dev/md10 --remove /dev/vdb3
sudo mdadm /dev/md10 --add /dev/vdb6
cat /proc/mdstat
```

```text
md10 : active raid1 vdb6[3](S) vdb5[2] vdb4[1]
      523264 blocks super 1.2 [2/2] [UU]
```

`vdb6` becomes the new spare. Predict: does `vdb3`, out of the array, still
carry a superblock?

```bash
sudo mdadm --examine /dev/vdb3
```

**Answer:**

```text
          Magic : a92b4efc
     Array UUID : 461d28bf:8e299dba:a35273fb:16a605dc
     Raid Level : raid1
```

Yes. Creating another array with `vdb3` would make `mdadm` answer:
`/dev/vdb3 appears to be part of a raid array`. `--zero-superblock` erases
this superblock before reusing the partition.

## 📚 8. Clean up and open the challenge

Unmount, stop the array, erase the superblocks of the four partitions:

```bash
sudo umount /srv/miroir-demo
sudo mdadm --stop /dev/md10
sudo mdadm --zero-superblock /dev/vdb3
sudo mdadm --zero-superblock /dev/vdb4
sudo mdadm --zero-superblock /dev/vdb5
sudo mdadm --zero-superblock /dev/vdb6
```

Remove the `ARRAY /dev/md10` line from `/etc/mdadm.conf` with `sudo vi`, then
rebuild the boot image: a line that describes a vanished array is a trap for
the next boot.

```bash
sudo vi /etc/mdadm.conf
sudo dracut --force
cat /proc/mdstat
sudo mdadm --examine /dev/vdb3
sudo rmdir /srv/miroir-demo
```

`/proc/mdstat` no longer shows an array, and `mdadm --examine` answers
`No md superblock detected on /dev/vdb3.` Go back to your computer, then reset
the lab:

```bash
exit
dsoxlab clean l2-raid-mdadm
dsoxlab run l2-raid-mdadm
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you
are done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-raid-mdadm`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `lsblk` does not show `vdb` | the commands are typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `Permission denied` on `/etc/mdadm.conf` | the `>>` redirection is done by your shell, without root | `sudo tee -a` |
| `[_U]` in `/proc/mdstat` | a member has failed or is missing | `sudo mdadm --detail`, then replace the member |
| `appears to be part of a raid array` | the partition still carries a superblock | `sudo mdadm --zero-superblock` on the partition |
| `mdraid` missing from `lsinitrd -m` | the boot image predates the array | `sudo dracut --force`, essential if the array carries `/` |
| the array does not come back at boot | no `ARRAY` line | `mdadm --detail --scan` into `/etc/mdadm.conf` |
