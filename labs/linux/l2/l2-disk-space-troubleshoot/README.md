# Diagnose a full filesystem and reclaim space

When a disk fills up, writes fail with `No space left on device`. `df` says
which filesystem is full, `du` says which directory takes the space. Three
cases do not show with `df -h` alone: exhausted inodes, a deleted file that a
process keeps open, and the ext4 reserve kept for `root`.

The course works on two small filesystems prepared by the lab, `/mnt/demo`
and `/mnt/demo-inodes`, and on a demo service, `demo-ecrivain`. The challenge
is about `/srv/data`: do not touch it during the course.

Related page: [Control disk capacity and quotas](https://www.stephane-robert.info/en/docs/linux/storage/disk-space/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-disk-space-troubleshoot
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

The commands of this course run with `sudo`: they must go to the lab machine,
never to your computer. First note the name of your computer:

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
findmnt /mnt/demo
```

```text
TARGET    SOURCE    FSTYPE OPTIONS
/srv/data /dev/vdb1 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
TARGET    SOURCE    FSTYPE OPTIONS
/mnt/demo /dev/vdb2 ext4   rw,relatime,seclabel
```

`/srv/data` belongs to the challenge: leave it alone. `/mnt/demo` and
`/mnt/demo-inodes` are yours.

## 📚 2. Read `df`

```bash
df -hT -x tmpfs -x devtmpfs
```

`-h` prints readable sizes, `-T` the type, and `-x` hides the in-memory
filesystems, which clutter the list.

```text
Filesystem     Type      Size  Used Avail Use% Mounted on
/dev/vda4      xfs        19G  1.3G   18G   7% /
efivarfs       efivarfs  256K   26K  226K  11% /sys/firmware/efi/efivars
/dev/vda3      xfs       960M  140M  821M  15% /boot
/dev/vda2      vfat      200M  9.1M  191M   5% /boot/efi
/dev/vdb1      xfs       336M  329M  7.3M  98% /srv/data
/dev/vdb2      ext4       55M   40M   12M  78% /mnt/demo
/dev/vdb3      ext4       15M   15K   14M   1% /mnt/demo-inodes
```

Questions: apart from `/srv/data`, which filesystem is the fullest? Add
`Used` and `Avail` of `/mnt/demo`: do you get `Size`?

**Answer:**

`/mnt/demo`, at 78%. 40M plus 12M is 52M, not 55M. The gap, about 5%, is the
`root` reserve, which you will see in step 9.

## 📚 3. Go down with `du`

`du` adds up file sizes, directory by directory. `--max-depth=1` stops at the
first level, and `sort -h` orders readable sizes from smallest to largest:

```bash
sudo du -h --max-depth=1 /mnt/demo | sort -h
```

```text
1.0K	/mnt/demo/bac-a-sable
12K	/mnt/demo/lost+found
3.1M	/mnt/demo/rapports
6.1M	/mnt/demo/archives
11M	/mnt/demo/journal
21M	/mnt/demo/exports
40M	/mnt/demo
```

The last line is the total. Your turn: go one level down into the heaviest
directory, down to the file that takes the space, then list it with `ls -lh`.

**Answer:**

```bash
sudo du -h --max-depth=1 /mnt/demo/exports
ls -lh /mnt/demo/exports/2026-07
```

```text
-rw-r--r--. 1 root root 20M Dec 11 17:16 extraction.log
```

You do not search at random: you follow the heaviest line. Delete this file,
then read `df` again:

```bash
sudo rm /mnt/demo/exports/2026-07/extraction.log
df -h /mnt/demo
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb2        55M   20M   32M  38% /mnt/demo
```

## 📚 4. `du` without `sudo`

Predict: will `du -sh /var` without `sudo` show more or less than the same
command with `sudo`? `-s` gives the total only.

```bash
du -sh /var
sudo du -sh /var
```

**Answer:**

Less: 63M without `sudo`, 87M with it. Without `sudo`, `du` skips the
directories it cannot read, and says so with lines like this one:

```text
du: cannot read directory '/var/tmp/systemd-private-9aebfdd50e5344e9b6782ab70fca917d-fwupd.service-6fmhvZ': Permission denied
```

A diagnosis without `sudo` can miss the real culprit.

## 📚 5. Full, with space left: inodes

Each file uses an inode, the record that describes the file. Their number is
fixed when an ext4 is created. Try to create a file:

```bash
sudo touch /mnt/demo-inodes/test
```

```text
touch: cannot touch '/mnt/demo-inodes/test': No space left on device
```

Read `df -h /mnt/demo-inodes`: 14M are free, at 1%. Your turn: find in
`df --help` the option that explains the refusal, then the directory that
holds the files at fault.

**Answer:**

`-i` counts inodes instead of bytes:

```bash
df -i /mnt/demo-inodes
```

```text
Filesystem     Inodes IUsed IFree IUse% Mounted on
/dev/vdb3          64    64     0  100% /mnt/demo-inodes
```

Not a single free inode. `du` has the same option, `--inodes`, which counts
files instead of weighing them:

```bash
sudo du --inodes --max-depth=1 /mnt/demo-inodes
```

```text
53	/mnt/demo-inodes/sessions
1	/mnt/demo-inodes/lost+found
55	/mnt/demo-inodes
```

Empty `sessions`, then run the `touch` again:

```bash
sudo rm -r /mnt/demo-inodes/sessions
sudo touch /mnt/demo-inodes/test
df -i /mnt/demo-inodes
```

The `touch` works, and `IUse%` drops to 19%. Also run `df -i /`: the root, in
XFS, announces nearly ten million inodes. XFS creates them as needed.

## 📚 6. Delete an open file

The `demo-ecrivain` service writes to `/mnt/demo/journal/ecrivain.log`. Check
that it runs, then note `df` and `du`:

```bash
systemctl status demo-ecrivain
df -h /mnt/demo
sudo du -sh /mnt/demo
```

`df` and `du` both say 20M. Delete the service's log. Predict: will `df` go
down?

```bash
sudo rm /mnt/demo/journal/ecrivain.log
df -h /mnt/demo
sudo du -sh /mnt/demo
```

**Answer:**

`du` drops to 9.1M, `df` stays at 20M. `rm` removes the file's name, not the
file. The service still holds it through a descriptor, the number the kernel
gave it when it opened the file. As long as a process holds the file, the
kernel keeps its blocks.

## 📚 7. Find who holds the file

`lsof +L1` lists open files that no longer have a name:

```bash
sudo lsof +L1
```

The list also has `memfd` lines, memory areas unrelated to the disk. Your
turn: find in the related page the option that limits the list to
`/mnt/demo`.

**Answer:**

`-a` combines both conditions: no name, and on `/mnt/demo`.

```bash
sudo lsof -a +L1 /mnt/demo
```

```text
COMMAND     PID USER   FD   TYPE DEVICE SIZE/OFF NLINK NODE NAME
demo-ecri 31659 root    1w   REG 252,18 10485805     0   19 /mnt/demo/journal/ecrivain.log (deleted)
demo-ecri 31659 root    2w   REG 252,18 10485805     0   19 /mnt/demo/journal/ecrivain.log (deleted)
sleep     31671 root    1w   REG 252,18 10485805     0   19 /mnt/demo/journal/ecrivain.log (deleted)
sleep     31671 root    2w   REG 252,18 10485805     0   19 /mnt/demo/journal/ecrivain.log (deleted)
```

`NLINK` at 0: no name left. `(deleted)`: deleted. `FD` gives the descriptor,
`1w` being descriptor 1 open for writing. `sleep` is a child of the script:
it inherited its descriptors. Your PIDs differ.

Question: how do you make the service release the file without killing a
process by hand?

**Answer:**

Restart the service: systemd stops all its processes, then starts it again,
and it opens a new log.

```bash
sudo systemctl restart demo-ecrivain
df -h /mnt/demo
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb2        55M  9.1M   42M  18% /mnt/demo
```

`df` matches `du` again, and `sudo lsof -a +L1 /mnt/demo` prints nothing.

## 📚 8. Empty it in an emergency through the descriptor

When you cannot restart the service, you can empty the file through its
descriptor, under `/proc/<PID>/fd/`. Delete the log again, then note the PID
and the descriptor:

```bash
sudo rm /mnt/demo/journal/ecrivain.log
sudo lsof -a +L1 /mnt/demo
```

Your turn: complete the command with the PID of the `demo-ecri` line and the
descriptor number, without its letter. Then check that the service still
runs.

```text
sudo truncate -s 0 /proc/____/fd/__
```

**Answer:**

For example, with a PID of 31817:

```bash
sudo truncate -s 0 /proc/31817/fd/1
systemctl is-active demo-ecrivain
sudo lsof -a +L1 /mnt/demo
```

The service is still `active`, and `SIZE/OFF` is `0` in `lsof`. The blocks
are freed, but the file stays open, and its content is lost. Keep this for a
log you accept to lose. Restart the service to get back to a clean state:

```bash
sudo systemctl restart demo-ecrivain
```

## 📚 9. The ext4 reserve

An ext4 keeps about 5% of its blocks for `root`. Fill the `bac-a-sable`
directory without `sudo`, with your ordinary account. `dd` copies zeros in
blocks of 1 MiB until the disk refuses:

```bash
dd if=/dev/zero of=/mnt/demo/bac-a-sable/plein bs=1M
df -h /mnt/demo
```

```text
dd: error writing '/mnt/demo/bac-a-sable/plein': No space left on device
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb2        55M   51M  1.0K 100% /mnt/demo
```

Predict: can `root` still write? Try:

```bash
sudo dd if=/dev/zero of=/mnt/demo/bac-a-sable/root bs=1M
```

**Answer:**

Yes, about 3 MiB more:

```text
3354624 bytes (3.4 MB, 3.2 MiB) copied, 0.00323788 s, 1.0 GB/s
```

That is the reserve. Read it in the filesystem settings:

```bash
sudo tune2fs -l /dev/vdb2 | grep -i reserved
```

```text
Reserved block count:     3276
Reserved GDT blocks:      256
Reserved blocks uid:      0 (user root)
Reserved blocks gid:      0 (group root)
```

3276 blocks of 1 KiB reserved for user 0, `root`. A service running as `root`
can therefore write on a disk that is "full" for everyone else: this is not
space found again, it is the reserve being used up. XFS has no reserve of
this kind.

## 📚 10. Clean up and open the challenge

Delete the two filler files, then check:

```bash
sudo rm /mnt/demo/bac-a-sable/plein /mnt/demo/bac-a-sable/root
df -h /mnt/demo
```

`/mnt/demo` is back at 18%. The course did not touch `/srv/data`: the
challenge is waiting as it was. If you changed it by mistake, go back to your
computer with `exit`, then run `dsoxlab clean l2-disk-space-troubleshoot` and
`dsoxlab run l2-disk-space-troubleshoot`.

To go further, the related page shows how to grow a filesystem and how to
purge the systemd journals.

## 🎯 The challenge

Stay on `alma-rhcsa-1.lab` and follow the challenge statement
(`dsoxlab challenge`, run from your computer). When you are done, go back to
your computer with `exit`, then click **4 Check** in the learning workspace,
or run `dsoxlab check l2-disk-space-troubleshoot`.
`dsoxlab reset l2-disk-space-troubleshoot` puts the machine back in its
starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `findmnt /mnt/demo` prints nothing | the commands are typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `du` prints `Permission denied` lines | `du` run without `sudo` | run it again with `sudo` |
| `No space left on device` while `df -h` shows space | inodes exhausted | `df -i`, then `du --inodes` |
| `df` does not go down after an `rm` | a process still holds the file | `sudo lsof -a +L1 <point>`, then restart the service |
| `root` writes, other accounts do not | ext4 reserve | this is not free space: free some space |
