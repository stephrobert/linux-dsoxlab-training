# Mount a filesystem on demand with autofs

autofs mounts a filesystem when someone accesses it, and unmounts it after a
period without activity. Two files drive it. The master map says which
directory autofs watches. The mount map says, for each name in that
directory, what to mount and how. As long as nobody accesses the name,
nothing is mounted.

The course works on `alma-rhcsa-1`: a test partition mounted under
`/mnt/auto`, and two NFS shares served by `alma-rhcsa-2`. The challenge will
ask you for another partition, under another directory.

Related page: [Mount file systems on demand with autofs](https://www.stephane-robert.info/en/docs/linux/storage/autofs/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-autofs-ondemand
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

This whole lab is typed on `alma-rhcsa-1`, never on your computer. First note
the name of your computer:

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

The course will create `/etc/auto.master.d/essai.autofs` and the maps
`/etc/auto.essai`, `/etc/auto.tardif` and `/etc/auto.partages`, then remove
them. Touch neither `/autofs`, nor `/etc/auto.lab`, nor the challenge
partition.

## 📚 2. Where the machine stands

```bash
systemctl is-active autofs
grep -v '^#' /etc/auto.master
```

```text
active
```

```text
/misc	/etc/auto.misc
/net	-hosts
+dir:/etc/auto.master.d
+auto.master
```

`grep -v '^#'` hides the comment lines. Question: which directories does autofs
already watch, and where can you declare your own?

**Answer:**

`/misc` and `/net`, shipped with the package. The `+dir:/etc/auto.master.d`
line also reads each `.autofs` file in that directory: that is where you add
your own declarations, without touching the shipped file.

Now look at the partitions of the spare disk, and at the file that says which
one belongs to the challenge:

```bash
lsblk -f /dev/vdb
sudo cat /root/autofs-disk.env
```

```text
NAME   FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb
├─vdb1 xfs          defi  6e960c0e-bd96-4f0b-975a-400766d14299
└─vdb2 xfs          essai 4e4d3313-0e1f-4191-9c4f-14615a4c58a8
```

```text
DISK=/dev/vdb
PART=/dev/vdb1
PART_COURS=/dev/vdb2
```

`vdb1` belongs to the challenge. `vdb2`, labelled `essai`, belongs to the
course. Neither is mounted. `/root` can only be read with `sudo`.

## 📚 3. The master map

Declare the `/mnt/auto` directory, driven by the `/etc/auto.essai` map, with a
30-second delay before unmounting:

```bash
sudo vi /etc/auto.master.d/essai.autofs
```

```text
/mnt/auto  /etc/auto.essai  --timeout=30
```

Have autofs read its configuration again. Predict: will `mount` show
`/mnt/auto` as `autofs` or as `xfs`?

```bash
sudo systemctl reload autofs
mount | grep /mnt/auto
```

**Answer:**

```text
/etc/auto.essai on /mnt/auto type autofs (rw,relatime,fd=11,pgrp=6481,timeout=30,minproto=5,maxproto=5,indirect,pipe_ino=38830)
```

As `autofs`: autofs created `/mnt/auto` and set its trigger there,
`timeout=30`. Nothing is mounted yet. `indirect` means the mounts will happen
in subdirectories of `/mnt/auto`.

## 📚 4. The mount map, to a partition

Open the mount map, and complete the line with the type and the partition
noted in step 2:

```bash
sudo vi /etc/auto.essai
```

```text
archives  -fstype=____  :__________
```

**Answer:**

```text
archives  -fstype=xfs  :/dev/vdb2
```

`archives` is the key: the name of the subdirectory. The `:` before the path
says the source is local, with no server.

Predict: does `ls /mnt/auto` show `archives`?

```bash
ls /mnt/auto
ls /mnt/auto/archives
mount | grep /mnt/auto
```

**Answer:**

`ls /mnt/auto` shows nothing: the directory stays empty as long as you do not
name the key. `ls /mnt/auto/archives` shows `bienvenue.txt`, and `mount` shows
a second line:

```text
/dev/vdb2 on /mnt/auto/archives type xfs (rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota)
```

Accessing the name triggered the mount.

## 📚 5. Watch without triggering

Wait one minute without touching the directory. Predict: will `findmnt` say
that `/mnt/auto/archives` is mounted?

```bash
findmnt /mnt/auto/archives
grep /mnt/auto/archives /proc/self/mounts
```

**Answer:**

`findmnt` prints nothing, then `grep` shows the mount:

```text
/dev/vdb2 /mnt/auto/archives xfs rw,seclabel,relatime,attr2,inode64,logbufs=8,logbsize=32k,noquota 0 0
```

The mount had been removed, between 30 and 35 seconds after the last access.
By naming the path, `findmnt` triggered it again. To watch without
triggering, read the mount table, `mount` or `/proc/self/mounts`, without
naming the key.

## 📚 6. When do you need to reload?

Add a second key to `/etc/auto.essai`, to an NFS share of the server:

```text
partage  -fstype=nfs  alma-rhcsa-2.lab:/srv/essai
```

Here the source is `server:path`. Without reloading autofs, predict: is the new
key served?

```bash
cat /mnt/auto/partage/bienvenue.txt
```

**Answer:**

```text
partage d'essai du cours
```

Yes: autofs reads the mount map again at each access to an unknown key.
`mount | grep partage` shows an `nfs4` mount.

Now declare a second directory. Add this line to
`/etc/auto.master.d/essai.autofs`:

```text
/mnt/tardif  /etc/auto.tardif
```

and create `/etc/auto.tardif` with one key:

```text
k  -fstype=nfs  alma-rhcsa-2.lab:/srv/archives
```

Then:

```bash
ls /mnt/tardif/k
```

```text
ls: cannot access '/mnt/tardif/k': No such file or directory
```

Your turn: which command fixes the error?

**Answer:**

`sudo systemctl reload autofs`. A new key is read on its own, but a new
directory in the master map is only taken into account on reload. After the
`reload`, `ls /mnt/tardif/k` shows `2025.txt`. `reload` keeps the current
mounts. `restart` cuts them all: `/mnt/auto/archives` would be unmounted.

## 📚 7. One line for every key

Declare a third directory, `/mnt/partages`, driven by `/etc/auto.partages`. In
this map, a single line must mount `/srv/essai` under the `essai` key and
`/srv/archives` under the `archives` key, without naming them. Your turn to
complete:

```text
____  -fstype=nfs  alma-rhcsa-2.lab:/srv/__
```

Reload autofs, then read one file from each share.

**Answer:**

```text
*  -fstype=nfs  alma-rhcsa-2.lab:/srv/&
```

`*` accepts any key, and `&` repeats it in the source:

```bash
sudo systemctl reload autofs
cat /mnt/partages/essai/bienvenue.txt
cat /mnt/partages/archives/2025.txt
```

```text
partage d'essai du cours
archives en lecture seule
```

And `ls /mnt/partages/1999` answers `No such file or directory`: the server
does not export `/srv/1999`.

## 📚 8. The mount that does not happen

In `/etc/auto.essai`, replace `xfs` with `ext4` on the `archives` line. Wait
for the unmount, then:

```bash
ls /mnt/auto/archives
sudo journalctl -u autofs -n 8
```

`ls` answers `No such file or directory`, and the journal says nothing about
the failure. The verbose mode of autofs gives the cause. Open a second session
on the same machine, with `dsoxlab ssh alma-rhcsa-1` from another terminal on
your computer. In the first session, stop the service, then run autofs in the
foreground, in verbose mode:

```bash
sudo systemctl stop autofs
sudo automount -f -v
```

In the second session, trigger the mount:

```bash
ls /mnt/auto/archives
```

Your turn: in the first session, which line gives the cause?

**Answer:**

```text
attempting to mount entry /mnt/auto/archives
mount(ext2): failed to mount /dev/vdb2 (type ext4) on /mnt/auto/archives
failed to mount /mnt/auto/archives
```

The partition is not ext4. Put `xfs` back in the map, stop `automount` with
Ctrl+C, then start the service again. Without this `start`, nothing mounts
anymore:

```bash
sudo systemctl start autofs
```

Close the second session with `exit`.

## 📚 9. Clean up and open the challenge

Remove the course files, then reload:

```bash
sudo rm /etc/auto.master.d/essai.autofs
sudo rm /etc/auto.essai /etc/auto.tardif /etc/auto.partages
sudo systemctl reload autofs
mount | grep autofs
systemctl is-active autofs
```

`mount` now only shows `/misc`, `/net` and one systemd line on
`/proc/sys/fs/binfmt_misc`. The service answers `active`.

## 🎯 The challenge

Stay on `alma-rhcsa-1.lab` and follow the challenge statement
(`dsoxlab challenge`, run from your computer). When you are done, go back to
your computer with `exit`, then click **4 Check** in the learning workspace,
or run `dsoxlab check l2-autofs-ondemand`.
`dsoxlab reset l2-autofs-ondemand` puts both machines back in their starting
state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `lsblk` does not show `vdb` | the commands are typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| the declared directory does not exist | the master map was not read again | `sudo systemctl reload autofs` |
| `ls` of the parent directory shows nothing | normal: only accessing a key triggers | name the key |
| `No such file or directory` on a key | wrong map, or source not found | verbose mode: `sudo automount -f -v`, service stopped |
| `findmnt` shows a mount that should be gone | `findmnt` triggered the mount by naming the path | read `mount` or `/proc/self/mounts` |
| nothing mounts anymore | the service is stopped | `sudo systemctl start autofs` |
