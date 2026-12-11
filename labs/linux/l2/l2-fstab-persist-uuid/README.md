# Mount a filesystem persistently by UUID

A `mount` typed by hand is gone after a reboot. For a mount to come back on its
own, it is declared in `/etc/fstab`, one line per mount. The disk is named
there by its UUID, an identifier written in the filesystem, and not by its
name `/dev/vdb1`, which the kernel can change from one boot to the next. A
faulty line only shows at the next boot, unless you check it beforehand with
`findmnt --verify`.

The course works on a test XFS partition, mounted on `/mnt/essai`. The
challenge will ask you for another partition, of another type, somewhere else.

Related page: [Mount a file system and make it persistent](https://www.stephane-robert.info/en/docs/linux/storage/mount-persistence/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-fstab-persist-uuid
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

`dsoxlab` runs on your computer, but the mounts happen on the lab machine.
First note the name of your computer:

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

Two precautions before touching `/etc/fstab`:

- the second disk of this machine is also used by the other storage labs:
  you only touch the test partition;
- this course never reboots the machine. At boot, a faulty line without the
  `nofail` option stops the machine in emergency mode: it waits for the root
  password on its console, and `ssh` no longer answers. If that happens,
  rebuild it from your computer with
  `dsoxlab destroy --host alma-rhcsa-1.lab --yes`, then `dsoxlab provision`.

## 📚 2. Look before you act

Predict: how many partitions does the second disk carry, and of what types?

```bash
lsblk -f
```

**Answer:**

```text
NAME   FSTYPE  FSVER LABEL  UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vda
├─vda1
├─vda2 vfat    FAT16        7263-4762                             190.7M     5% /boot/efi
├─vda3 xfs                  ab46fcd6-1cda-4850-bf82-1d72888f7f20  820.5M    15% /boot
└─vda4 xfs                  128f6b47-dbb9-4656-bf00-21d3d9cfb2c4   17.5G     6% /
vdb
├─vdb1 xfs           essai  ddadb8e5-716a-46c2-9ba4-96ca105b0a7e
└─vdb2 ext4    1.0          d748d697-02ac-4381-aed0-457aa906757a
```

`vda` carries the system. The second disk, `vdb`, has two partitions mounted
nowhere: `vdb1` in XFS, labelled `essai`, for this course, and `vdb2` in
ext4, kept for the challenge. Your UUIDs differ: they change from one machine
to the next.

Now read the mount file:

```bash
cat /etc/fstab
```

Questions: how is the root `/` named? What are its last two fields?

**Answer:**

By `UUID=`, followed by the UUID of `vda4`. The last two fields are `0 0`.
The fifth is no longer used. The sixth is the pass: the order in which
`fsck`, the tool that checks a filesystem at boot, checks it. `0` means
"never". XFS is repaired with its own tools, hence the `0`.

Keep a copy of the file before changing it:

```bash
sudo cp -a /etc/fstab /etc/fstab.bak
```

## 📚 3. Read the UUID

```bash
sudo blkid /dev/vdb1
```

```text
/dev/vdb1: LABEL="essai" UUID="ddadb8e5-716a-46c2-9ba4-96ca105b0a7e" BLOCK_SIZE="512" TYPE="xfs" PARTLABEL="essai" PARTUUID="eca0692f-b02c-4ce6-b6cd-93e6389c205a"
```

Four identifiers come out, and they do not name the same thing:

| Field | What it identifies | Set by |
|---|---|---|
| `UUID` | the **filesystem** | `mkfs` |
| `LABEL` | the filesystem, by a chosen name | `mkfs -L` |
| `PARTUUID` | the **partition** in the partition table | `parted` |
| `PARTLABEL` | the partition, by a chosen name | `parted` |

Question: which one changes if you reformat the partition?

**Answer:**

`UUID`, since `mkfs` sets it. `PARTUUID` only changes when the partition is
recreated.

Your turn: find in `blkid --help` the two options that print only the value of
the UUID, without the rest.

**Answer:**

`-s` picks the field, `-o value` prints only its value:

```bash
sudo blkid -s UUID -o value /dev/vdb1
```

```text
ddadb8e5-716a-46c2-9ba4-96ca105b0a7e
```

## 📚 4. Mount by hand, and the `target is busy` failure

Create the mount point, then mount the partition by its UUID. Replace the UUID
with yours:

```bash
sudo mkdir -p /mnt/essai
sudo mount UUID=ddadb8e5-716a-46c2-9ba4-96ca105b0a7e /mnt/essai
findmnt /mnt/essai
```

```text
TARGET     SOURCE    FSTYPE OPTIONS
/mnt/essai /dev/vdb1 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

Go into the mount, then try to unmount it:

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
bash    8133 ansible  cwd    DIR 252,17        6  128 /mnt/essai
sudo    8183    root  cwd    DIR 252,17        6  128 /mnt/essai
lsof    8185    root  cwd    DIR 252,17        6  128 /mnt/essai
lsof    8186    root  cwd    DIR 252,17        6  128 /mnt/essai
```

It is your own `bash`: `cwd` means its current directory is inside the mount.
`sudo` and `lsof` are only there because you started them from it. Leave the
directory, then unmount:

```bash
cd
sudo umount /mnt/essai
```

`findmnt /mnt/essai` no longer prints anything.

## 📚 5. Write the line in `/etc/fstab`

An `fstab` line has six fields, separated by spaces: what, where, type,
options, `0`, pass. Open the file:

```bash
sudo vi /etc/fstab
```

Add this line at the end of the file, filling the blanks:

```text
UUID=________  /mnt/essai  ____  defaults,nofail  0 _
```

`nofail` tells the boot to go on if the partition is missing, instead of
stopping in emergency mode. Question: which pass for XFS? And for an ext4
that is not the root?

**Answer:**

The UUID read in step 3, the type `xfs`, and the pass `0`, like the root. An
ext4 outside the root takes `2`: `fsck` checks it after the root.

Save. Now run the check, before any other command:

```bash
sudo findmnt --verify
```

```text
   [W] your fstab has been modified, but systemd still uses the old version;
       use 'systemctl daemon-reload' to reload

0 parse errors, 0 errors, 1 warning
```

At boot, systemd does not read `fstab` directly: it builds one mount unit per
line, and only rebuilds them on `systemctl daemon-reload`. The order to keep
is therefore: reload, check, mount. Predict what each of these commands
prints:

```bash
sudo systemctl daemon-reload
sudo findmnt --verify
sudo mount -a
findmnt /mnt/essai
```

**Answer:**

`findmnt --verify` prints `Success, no errors or warnings detected`.
`mount -a` mounts what `fstab` declares and prints nothing. `findmnt` shows
the partition on `/mnt/essai`.

## 📚 6. The wrong type that `mount -a` does not see

The partition is mounted. In `/etc/fstab`, replace `xfs` with `ext4` on your
line, then reload:

```bash
sudo vi /etc/fstab
sudo systemctl daemon-reload
```

Predict: what will `sudo mount -a` say? Run it, then the check:

```bash
sudo mount -a
sudo findmnt --verify
```

**Answer:**

`mount -a` prints nothing: it leaves an already mounted point alone. The
check sees the gap:

```text
/mnt/essai
   [W] ext4 does not match with on-disk xfs

0 parse errors, 0 errors, 1 warning
```

At the next boot, this mount would fail. Put `xfs` back, then
`sudo systemctl daemon-reload` and `sudo findmnt --verify`.

## 📚 7. Reformat: the UUID changes, and `nofail` stays silent

Unmount, then reformat the test partition:

```bash
sudo umount /mnt/essai
sudo mkfs.xfs -f -L essai /dev/vdb1
```

Predict: is the `fstab` line still right? Check:

```bash
sudo mount -a
findmnt /mnt/essai
sudo findmnt --verify
```

**Answer:**

`mount -a` prints nothing, and neither does `findmnt /mnt/essai`: nothing is
mounted. Without `nofail`, `mount -a` would have reported the missing
partition. With it, it stays silent. The check gives the cause:

```text
/mnt/essai
   [E] unreachable on boot required source: UUID=ddadb8e5-716a-46c2-9ba4-96ca105b0a7e

0 parse errors, 1 error, 0 warnings
```

`mkfs` set a new UUID, and no partition carries the old one anymore.

Your turn: read the new UUID, fix the line, then reload, check and mount.

**Answer:**

`sudo blkid -s UUID -o value /dev/vdb1` gives the new UUID. After the fix,
`sudo systemctl daemon-reload`, then `sudo findmnt --verify`, which prints
`Success, no errors or warnings detected`, then `sudo mount -a`. Keep the
order: format first, read the UUID next, write the line last.

## 📚 8. What `fstab` declares, what is mounted

Compare the two:

```bash
findmnt --fstab /mnt/essai
lsblk -f /dev/vdb
```

```text
TARGET     SOURCE                                    FSTYPE OPTIONS
/mnt/essai UUID=b5bce284-2a59-44d3-beb0-73601e4e64f3 xfs    defaults,nofail
```

```text
NAME   FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb
├─vdb1 xfs          essai b5bce284-2a59-44d3-beb0-73601e4e64f3  908.3M     5% /mnt/essai
└─vdb2 ext4   1.0         d748d697-02ac-4381-aed0-457aa906757a
```

Question: are the two UUIDs the same? What would happen at boot if they
differed?

**Answer:**

They are identical. If they differed, the current mount would come from a
`mount` typed by hand, and it would not come back at boot.

## 📚 9. Why a UUID

```bash
ls -l /dev/disk/by-uuid/
```

Excerpt:

```text
lrwxrwxrwx. 1 root root 10 Dec 11 16:21 b5bce284-2a59-44d3-beb0-73601e4e64f3 -> ../../vdb1
lrwxrwxrwx. 1 root root 10 Dec 11 16:20 d748d697-02ac-4381-aed0-457aa906757a -> ../../vdb2
```

Question: if the kernel named this disk `vdc` at the next boot, which line
would keep working, the one written with `/dev/vdb1` or the one written with
`UUID=`?

**Answer:**

The one with `UUID=`. These links are rebuilt at every boot, from what is
written on each partition: the UUID follows the disk, whatever its name. The
line with `/dev/vdb1` would mount another partition, or nothing.

## 📚 10. Clean up

Remove what the course created, then check that no faulty line is left:

```bash
sudo umount /mnt/essai
sudo cp -a /etc/fstab.bak /etc/fstab
sudo rm /etc/fstab.bak
sudo systemctl daemon-reload
sudo findmnt --verify
sudo rmdir /mnt/essai
```

`findmnt --verify` must print `Success, no errors or warnings detected`. The
challenge partition, `vdb2`, has not moved.

## 🎯 The challenge

Stay on `alma-rhcsa-1.lab` and follow the challenge statement
(`dsoxlab challenge`, run from your computer). When you are done, go back to
your computer with `exit`, then click **4 Check** in the learning workspace,
or run `dsoxlab check l2-fstab-persist-uuid`.
`dsoxlab reset l2-fstab-persist-uuid` puts the machine back in its starting
state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| commands find nothing, or change your computer | they were typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `umount: ... target is busy.` | a process has its current directory or an open file in the mount | `sudo lsof <point>`, then leave the directory |
| `[W] your fstab has been modified, but systemd still uses the old version` | `fstab` changed without a reload | `sudo systemctl daemon-reload` |
| `[W] ... does not match with on-disk ...` | the declared type is wrong, but the mount already exists, so `mount -a` stays silent | fix the third field |
| `mount -a` says nothing, yet nothing is mounted | `nofail` on a line whose source cannot be found | `sudo findmnt --verify` prints `[E] unreachable`: read the UUID again |
| `parse error at line N` | a field is missing on a line | six fields, separated by spaces |
| the mount is gone after a reboot | no line in `/etc/fstab` | add the line, then reload, check, mount |
