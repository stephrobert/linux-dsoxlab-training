# Tune a mount with noatime, persistently

On each read, Linux can record in the file the date of the last access, the
atime. Recording a date means writing to the disk: on a server that reads many
small files, reads end up costing writes. The `noatime` mount option removes
these writes. It is applied live with a remount, and declared in `/etc/fstab`
to come back at boot.

The course works on `/mnt/essai`, an XFS prepared by the lab with 3000 small
files. The challenge is about `/srv/data`: do not touch it during the course.

Related page: [Analyse disk performance on Linux](https://www.stephane-robert.info/en/docs/linux/storage/disk-performance/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-storage-performance
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

`dsoxlab` runs on your computer, but the mounts are on the lab machine. First
note the name of your computer:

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

Look at the two mounts:

```bash
findmnt /srv/data
findmnt /mnt/essai
```

```text
TARGET    SOURCE    FSTYPE OPTIONS
/srv/data /dev/vdb1 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
TARGET     SOURCE    FSTYPE OPTIONS
/mnt/essai /dev/vdb2 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`/srv/data` belongs to the challenge. `/mnt/essai` is yours. You are going to
change `/etc/fstab`: keep a copy of it.

```bash
sudo cp -a /etc/fstab /etc/fstab.bak
```

A faulty `fstab` line can block the boot. After each change, check it with
`sudo findmnt --verify`, as in the `l2-fstab-persist-uuid` lab.

## 📚 2. Read the options of a mount

```bash
findmnt -no OPTIONS /mnt/essai
grep essai /etc/fstab
```

```text
rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
UUID=a50f217e-7131-43b1-a7ca-665187d8d041 /mnt/essai xfs defaults,nofail 0 0
```

Question: which of these options sets the access date? Nobody wrote it in
`fstab`: where does it come from?

**Answer:**

`relatime`. The kernel applies it by default when nothing else is asked. With
`relatime`, the atime is only updated if it is older than the modification
date, or more than 24 hours old. That is already fewer writes than with
`atime`, which records every read, but it is not zero.

## 📚 3. Watch the atime

`stat -c %x` prints the date of the last access, `stat -c %y` the modification
date. Pick a file:

```bash
stat -c %x /mnt/essai/petits/f42.txt
stat -c %y /mnt/essai/petits/f42.txt
```

```text
2026-12-11 17:30:47.632686223 +0000
2026-12-11 17:30:47.632686223 +0000
```

Both dates are equal. Read the file. Predict: will the atime change?

```bash
cat /mnt/essai/petits/f42.txt
stat -c %x /mnt/essai/petits/f42.txt
```

**Answer:**

```text
2026-12-11 17:30:58.740492203 +0000
```

Yes: the atime was not more recent than the modification date, so `relatime`
updated it. Read the file a second time, then run `stat -c %x` again: the date
no longer moves. Each file costs one write on its first read.

## 📚 4. Measure the writes caused by a read

`iostat -d` shows what a disk does. The `kB_wrtn` column counts the kilobytes
written since boot. For the read to really reach the disk, first empty the
page cache, where the kernel keeps what it has already read. `sync` first
writes what was waiting in memory. Emptying the cache destroys nothing, but
you do not do it on a production server:

```bash
sync
sudo sysctl vm.drop_caches=3
iostat -d vdb2
```

```text
Device             tps    kB_read/s    kB_wrtn/s    kB_dscd/s    kB_read    kB_wrtn    kB_dscd
vdb2              0.55         6.71       128.40      1622.38       4336      82985    1048576
```

Note `kB_wrtn`. Now read the 3000 small files. Predict: will the writes column
move?

```bash
cat /mnt/essai/petits/* > /dev/null
sync
iostat -d vdb2
```

**Answer:**

```text
Device             tps    kB_read/s    kB_wrtn/s    kB_dscd/s    kB_read    kB_wrtn    kB_dscd
vdb2              5.41        27.77       131.87      1622.00      17952      85251    1048576
```

Yes: from 82985 to 85251, about 2.2 MB written for a mere read. These are the
atimes. Your figures will differ, the gap will be of the same order.

## 📚 5. Apply `noatime` live

Your turn: look in `man mount` for the option that changes the options of a
mount without unmounting it (`/remount` to search). Apply `noatime` to
`/mnt/essai` with it, then check the options.

**Answer:**

```bash
sudo mount -o remount,noatime /mnt/essai
findmnt -no OPTIONS /mnt/essai
```

```text
rw,noatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`noatime` replaced `relatime`. Predict: if you repeat the measure of step 4,
how many kilobytes will the read write?

```bash
sync
sudo sysctl vm.drop_caches=3
iostat -d vdb2
cat /mnt/essai/petits/* > /dev/null
sync
iostat -d vdb2
```

**Answer:**

Zero: `kB_wrtn` stays at 85251 before and after the read, while `kB_read`
grows. The read no longer costs any write.

## 📚 6. The lost setting

Unmount then mount `/mnt/essai` again, and read the options:

```bash
sudo umount /mnt/essai
sudo mount /mnt/essai
findmnt -no OPTIONS /mnt/essai
```

Question: where did `noatime` go? What did `mount` read to mount again?

**Answer:**

```text
rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`relatime` is back. `mount /mnt/essai`, with nothing else, reads the
`/etc/fstab` line, which says nothing about `noatime`. A remount only changes
the current mount: a reboot would lose the setting the same way.

## 📚 7. Make the setting persistent

Open `/etc/fstab` and complete the fourth field of the `/mnt/essai` line:

```bash
sudo vi /etc/fstab
```

```text
UUID=a50f217e-7131-43b1-a7ca-665187d8d041 /mnt/essai xfs defaults,nofail,________ 0 0
```

Reload and check in the order seen in the `l2-fstab-persist-uuid` lab:

```bash
sudo systemctl daemon-reload
sudo findmnt --verify
```

The current mount does not have the option yet. Your turn: apply it with a
remount **without** writing the option, then check that it stays after an
unmount and a mount.

**Answer:**

The field becomes `defaults,nofail,noatime`. `findmnt --verify` prints
`Success, no errors or warnings detected`. Without an option, `remount` reads
those of `fstab`:

```bash
sudo mount -o remount /mnt/essai
findmnt -no OPTIONS /mnt/essai
sudo umount /mnt/essai
sudo mount /mnt/essai
findmnt -no OPTIONS /mnt/essai
```

Both `findmnt` show `noatime`: the setting now survives a mount, so a boot.

## 📚 8. Remove `noatime`

Remove `,noatime` from the `/etc/fstab` line, then reload:

```bash
sudo vi /etc/fstab
sudo systemctl daemon-reload
```

Predict: after the next command, which access date option will the mount
have?

```bash
sudo mount -o remount,relatime /mnt/essai
findmnt -no OPTIONS /mnt/essai
```

**Answer:**

```text
rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`relatime` replaces `noatime`. Also try `remount,atime`: `findmnt` still shows
`relatime`. The kernel does not go back to strict `atime` through a remount.
Do not guess the effect of a remount: read it with `findmnt`.

## 📚 9. Clean up and open the challenge

Restore `fstab`, reload, check, then mount `/mnt/essai` again with its
original options:

```bash
sudo cp -a /etc/fstab.bak /etc/fstab
sudo rm /etc/fstab.bak
sudo systemctl daemon-reload
sudo findmnt --verify
sudo umount /mnt/essai
sudo mount /mnt/essai
```

`findmnt --verify` prints `Success, no errors or warnings detected`, and
`findmnt -no OPTIONS /mnt/essai` shows `relatime` again.

## 🎯 The challenge

Stay on `alma-rhcsa-1.lab` and follow the challenge statement
(`dsoxlab challenge`, run from your computer). When you are done, go back to
your computer with `exit`, then click **4 Check** in the learning workspace,
or run `dsoxlab check l2-storage-performance`.
`dsoxlab reset l2-storage-performance` puts the machine back in its starting
state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `findmnt /mnt/essai` prints nothing | the commands are typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `noatime` disappears after a mount or a reboot | the option is not in `/etc/fstab` | add it to the fourth field, then `daemon-reload` |
| `noatime` is in `fstab` but not in `findmnt` | the current mount has not read `fstab` | `sudo mount -o remount <point>` |
| `findmnt --verify` reports an error | badly written `fstab` line | fix it before any reboot |
| an unrealistic read speed | the data came from the cache | `sync`, then `sudo sysctl vm.drop_caches=3` before measuring |
