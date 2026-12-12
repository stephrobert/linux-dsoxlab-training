# Encrypt a disk with LUKS

LUKS encrypts a whole partition. On the disk, it writes a header that
describes the encryption and keeps the encryption key, itself protected by one
or more passphrases or key files. While the volume is closed, the partition
only holds unreadable bytes. Once open, it shows up as a new device,
`/dev/mapper/<name>`, on which you put a filesystem as on any disk.

The course encrypts partition 2 of the spare disk, labelled `essai`, and mounts
it on `/mnt/essai`. The challenge is about partition 1, labelled `coffre`: do
not touch it during the course.

Related page: [Encrypt a disk with LUKS](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/chiffrement-luks/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-luks-encryption
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

Encrypting a partition wipes what it holds: identify the disk before touching
it. First write down the name of your computer:

```bash
hostname
```

Then enter the lab machine and read its name:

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
```

Question: which disk holds `/`? Which partitions are free?

**Answer:**

```text
vda    252:0    0   20G  0 disk
├─vda1 252:1    0    1M  0 part
├─vda2 252:2    0  200M  0 part /boot/efi
├─vda3 252:3    0    1G  0 part /boot
└─vda4 252:4    0 18.8G  0 part /
vdb    252:16   0   10G  0 disk
├─vdb1 252:17   0    1G  0 part
└─vdb2 252:18   0    1G  0 part
```

`vda` holds the system. `vdb1` and `vdb2` are free: `vdb1` is for the
challenge, `vdb2` for the course.

## 📚 2. Encrypt the partition

`cryptsetup luksFormat` writes the LUKS header and cuts access to everything
the partition held. `--type luks2` picks version 2 of the format. Choose a
passphrase, and remember it for the rest of the course:

```bash
sudo cryptsetup luksFormat --type luks2 /dev/vdb2
```

```text
WARNING!
========
This will overwrite data on /dev/vdb2 irrevocably.

Are you sure? (Type 'yes' in capital letters): YES
Enter passphrase for /dev/vdb2:
Verify passphrase:
```

The confirmation requires `YES` in capital letters: a lowercase `yes` cancels.
The passphrase is not shown while you type it.

## 📚 3. Read the header

`luksDump` shows the header. Questions: which LUKS version? How many key slots
are used?

```bash
sudo cryptsetup luksDump /dev/vdb2
```

**Answer:**

Excerpt:

```text
LUKS header information
Version:       	2
UUID:          	95eafb9b-5ab8-4337-8fab-f39bad3b62ed

Data segments:
  0: crypt
	offset: 16777216 [bytes]
	cipher: aes-xts-plain64

Keyslots:
  0: luks2
```

LUKS2, a single slot in use, slot 0: the one of your passphrase. Data starts
16 MiB from the start of the partition: the header takes what comes before.
Your UUID differs.

Predict what `blkid` will say about the type of the partition:

```bash
sudo blkid /dev/vdb2
```

**Answer:**

```text
/dev/vdb2: UUID="95eafb9b-5ab8-4337-8fab-f39bad3b62ed" TYPE="crypto_LUKS" PARTLABEL="essai" PARTUUID="78befc8a-5d36-4f41-9ca3-04e0b21b6afb"
```

`crypto_LUKS`, with the UUID of the header. There is no filesystem yet: it
goes on the open volume, not on the partition.

## 📚 4. Open, format, mount

`cryptsetup open` decrypts the partition and presents it under the chosen
name:

```bash
sudo cryptsetup open /dev/vdb2 essai
lsblk /dev/vdb
```

```text
NAME      MAJ:MIN RM  SIZE RO TYPE  MOUNTPOINTS
vdb       252:16   0   10G  0 disk
├─vdb1    252:17   0    1G  0 part
└─vdb2    252:18   0    1G  0 part
  └─essai 253:0    0 1008M  0 crypt
```

Question: why is `essai` 1008 MiB and not 1 GiB?

**Answer:** the 16 MiB of the header are not available for data.

Your turn: put an XFS filesystem on the open volume, mount it on `/mnt/essai`,
then write with `vi` a file `/mnt/essai/temoin.txt` holding the line
`ligne témoin du cours`.

**Answer:**

```bash
sudo mkfs.xfs /dev/mapper/essai
sudo mkdir /mnt/essai
sudo mount /dev/mapper/essai /mnt/essai
sudo vi /mnt/essai/temoin.txt
```

The filesystem goes on `/dev/mapper/essai`, never on `/dev/vdb2`: formatting
the partition would destroy the LUKS header.

## 📚 5. Check that encryption protects

`grep -a` also searches a binary file, and `-c` counts the matching lines.
First write to disk what is still in memory, then search for the witness line
in the open volume:

```bash
sync
sudo grep -a -c "ligne témoin" /dev/mapper/essai
```

```text
1
```

Predict: how many times will it be found when reading the partition directly?

```bash
sudo grep -a -c "ligne témoin" /dev/vdb2
```

**Answer:**

```text
0
```

The same byte is written twice: in clear in the open volume, encrypted on the
partition. Someone who takes the disk away only has the partition.

## 📚 6. Add a key file

At boot, nobody will type the passphrase. A key file replaces it: a file of
random data, readable by root only, added in a second slot of the header. `dd`
copies 4 blocks of 512 bytes from the random generator into the file:

```bash
sudo dd if=/dev/urandom of=/root/essai.key bs=512 count=4
sudo chmod 0400 /root/essai.key
```

`luksAddKey` adds a key. It first asks for a key that is already valid, your
passphrase:

```bash
sudo cryptsetup luksAddKey /dev/vdb2 /root/essai.key
```

```text
Enter any existing passphrase:
```

Read the key slots again with `luksDump`. Question: how many are used now?

**Answer:**

Excerpt:

```text
Keyslots:
  0: luks2
  1: luks2
```

Two: slot 0 for the passphrase, slot 1 for the key file. Either one opens the
volume.

`--test-passphrase` checks that a key opens the volume, without opening
anything. Predict the answer for the course key file, then for the challenge
one:

```bash
sudo cryptsetup open --test-passphrase --key-file /root/essai.key /dev/vdb2
echo $?
sudo cryptsetup open --test-passphrase --key-file /root/coffre.key /dev/vdb2
echo $?
```

**Answer:**

```text
0
```

```text
No key available with this passphrase.
```

```text
2
```

The course file is in a slot, the challenge file in none.

## 📚 7. Back up the header

The encryption key only exists in the header. If its first megabytes are
overwritten, by a `mkfs` or a `dd` on the wrong partition, no passphrase will
ever open the volume again. A header backup is made once, stored off the
machine, and protected like a key:

```bash
sudo cryptsetup luksHeaderBackup /dev/vdb2 --header-backup-file /root/essai-entete.img
sudo stat -c %s /root/essai-entete.img
```

```text
16777216
```

16 MiB, the size of the header. `cryptsetup` creates the file readable by root
only. Predict: which UUID will `luksDump` show on this file?

```bash
sudo cryptsetup luksDump /root/essai-entete.img
```

**Answer:** the same as the partition's:

```text
UUID:          	95eafb9b-5ab8-4337-8fab-f39bad3b62ed
```

`luksDump` reads a backup like a partition. The backup also keeps the key
slots of that moment: a key removed later still opens the volume with an old
backup.

## 📚 8. Unlock and mount at boot

Two files come into play at boot, in this order. `/etc/crypttab` says which
volumes to open, and with which key; `/etc/fstab` says what to mount. A
`crypttab` line holds the volume name, the partition, the key and options.

Read the LUKS UUID of the partition:

```bash
sudo cryptsetup luksUUID /dev/vdb2
```

Your turn: with `sudo vi /etc/crypttab`, add the line that opens `essai` with
the key file, filling the blanks:

```text
essai UUID=_____ _____ luks
```

Then, with `sudo vi /etc/fstab`, add the line that mounts the open volume:

```text
/dev/mapper/essai /mnt/essai xfs defaults 0 0
```

**Answer:**

```text
essai UUID=95eafb9b-5ab8-4337-8fab-f39bad3b62ed /root/essai.key luks
```

With your UUID. According to `man crypttab`, with `none` instead of the key
file, systemd looks for a file `essai.key` in `/etc/cryptsetup-keys.d/`; if
there is none, the passphrase is typed at the console during boot, and nobody
would answer.

systemd reads both files to generate its units. Make it read them again, then
check `fstab` and the unit generated for `essai`:

```bash
sudo systemctl daemon-reload
sudo findmnt --verify
systemctl status systemd-cryptsetup@essai
```

```text
Success, no errors or warnings detected
```

```text
○ systemd-cryptsetup@essai.service - Cryptography Setup for essai
     Loaded: loaded (/etc/crypttab; generated)
     Active: inactive (dead)
```

The unit exists, generated from `/etc/crypttab`. Question: why is it
`inactive` while the volume is open?

**Answer:** you opened the volume by hand, in step 4. The unit will only be
used at the next boot.

Reboot the machine. The connection drops:

```bash
sudo systemctl reboot
```

Wait about twenty seconds, then enter the machine again and check, without
opening anything by hand:

```bash
dsoxlab ssh alma-rhcsa-1
findmnt /mnt/essai
cat /mnt/essai/temoin.txt
systemctl status systemd-cryptsetup@essai
```

```text
TARGET     SOURCE            FSTYPE OPTIONS
/mnt/essai /dev/mapper/essai xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
ligne témoin du cours
```

Excerpt:

```text
● systemd-cryptsetup@essai.service - Cryptography Setup for essai
     Loaded: loaded (/etc/crypttab; generated)
```

The `Active` line now shows `active (exited)`. The volume was opened by the key
file and mounted, without typing anything.

## 📚 9. What LUKS does not protect

LUKS protects the data while the volume is **closed**: a disk taken away on
its own, a machine switched off. Once open, `/dev/mapper/essai` reads like any
disk, for any user who has rights on the files.

The key file is stored on `/`, a disk that is not encrypted here. Whoever
takes the whole machine takes the key with the disk. Automatic unlocking
therefore protects the spare disk stolen on its own, not the whole machine
stolen.

## 📚 10. Clean up and open the challenge

With `sudo vi`, remove the `essai` line from `/etc/crypttab` and the
`/mnt/essai` line from `/etc/fstab`. Then make systemd read them again, close
the volume and erase the header:

```bash
sudo systemctl daemon-reload
sudo umount /mnt/essai
sudo cryptsetup close essai
sudo wipefs -a /dev/vdb2
sudo rm /root/essai.key /root/essai-entete.img
sudo rmdir /mnt/essai
```

`wipefs -a` erases the LUKS signatures of the partition:

```text
/dev/vdb2: 6 bytes were erased at offset 0x00000000 (crypto_LUKS): 4c 55 4b 53 ba be
/dev/vdb2: 6 bytes were erased at offset 0x00004000 (crypto_LUKS): 53 4b 55 4c ba be
```

Go back to your computer, then reset the lab:

```bash
exit
dsoxlab clean l2-luks-encryption
dsoxlab run l2-luks-encryption
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you are
done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-luks-encryption`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `lsblk` does not show `vdb` | the commands are typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `Operation aborted.` after `luksFormat` | the confirmation was not `YES` in capitals | run it again and type `YES` |
| `No key available with this passphrase.` | the key is in no slot | read the slots with `luksDump`, add the key with `luksAddKey` |
| `Unit systemd-cryptsetup@<name>.service could not be found.` | systemd has not read `/etc/crypttab` again, or the name differs | `sudo systemctl daemon-reload`, then check the first column of `crypttab` |
| `/dev/mapper/<name>` is missing after boot | wrong `crypttab` line: UUID, key path | compare the UUID with `cryptsetup luksUUID` |
