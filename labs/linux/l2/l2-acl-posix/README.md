# Grant fine-grained access with POSIX ACLs

The `ugo` permissions only know three boxes: the owner, the owning group and
everyone else. An ACL (access control list) adds entries for a named user or
group, without touching those three boxes. `setfacl` sets the entries,
`getfacl` reads them.

The course works in `/srv/atelier`, with the `hugo` and `ines` accounts and the
`lecteurs` group. The challenge is about `/srv/projet`: do not touch it during
the course.

Related page: [POSIX ACLs](https://www.stephane-robert.info/docs/admin-serveurs/linux/securiser/acl/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-acl-posix
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

First write down the name of your computer:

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

## 📚 2. Read an ACL

`getfacl` and `setfacl` come from the `acl` package. On the AlmaLinux 10 image
of the lab, it is not installed out of the box: the lab preparation installed
it. Read the ACL of an ordinary file:

```bash
getfacl /etc/hostname
```

```text
getfacl: Removing leading '/' from absolute path names
# file: etc/hostname
# owner: root
# group: root
user::rw-
group::r--
other::r--
```

The first line is a mere warning. Without a named entry, the ACL only holds
the three `ugo` boxes: `user::` for the owner, `group::` for the owning group,
`other::` for everyone else.

## 📚 3. The setting

Create a directory and a file closed to the rest of the world, then the course
accounts:

```bash
sudo mkdir /srv/atelier
echo "note du cours" | sudo tee /srv/atelier/note.txt
sudo chmod 750 /srv/atelier
sudo chmod 640 /srv/atelier/note.txt
sudo useradd -m hugo
sudo groupadd lecteurs
sudo useradd -m -G lecteurs ines
```

`hugo` and `ines` are neither owners nor in the `root` group: for them, it is
the `other` box, empty.

## 📚 4. A user ACL, and the first surprise

Give `hugo` read and write on the note. `-m` adds or changes an entry;
`u:hugo:rw` means "user hugo, rw permissions":

```bash
sudo setfacl -m u:hugo:rw /srv/atelier/note.txt
sudo getfacl /srv/atelier/note.txt
```

Excerpt:

```text
user::rw-
user:hugo:rw-
group::r--
mask::rw-
other::---
```

The `user:hugo:rw-` entry is there. `sudo -u hugo` runs a command as `hugo`.
Predict: can he read the note?

```bash
sudo -u hugo cat /srv/atelier/note.txt
```

**Answer:**

```text
cat: /srv/atelier/note.txt: Permission denied
```

No. To reach a file, you must also be able to **traverse** each directory of
the path, that is the `x` permission. `/srv/atelier` is `750`, and `hugo` is in
the `other` box.

Your turn: give `hugo` only the right to traverse `/srv/atelier`, without
letting him list its content, then read the note again.

**Answer:**

```bash
sudo setfacl -m u:hugo:x /srv/atelier
sudo -u hugo cat /srv/atelier/note.txt
```

```text
note du cours
```

`test -w` checks that an account can write, without writing anything: a code
0 means yes.

```bash
sudo -u hugo test -w /srv/atelier/note.txt
echo $?
```

```text
0
```

## 📚 5. A group ACL on a directory

Give the `lecteurs` group the right to list the directory and traverse it.
`g:` marks a group:

```bash
sudo setfacl -m g:lecteurs:rx /srv/atelier
sudo -u ines ls /srv/atelier
```

```text
note.txt
```

Predict: can `ines`, a member of `lecteurs`, read the note?

```bash
sudo -u ines cat /srv/atelier/note.txt
```

**Answer:**

```text
cat: /srv/atelier/note.txt: Permission denied
```

No. The ACL of the directory only applies to the directory. The note has its
own ACL, which does not name `lecteurs`.

## 📚 6. The mask: a ceiling that `chmod` moves

Remove write from the group with an ordinary `chmod`, then read the ACL again:

```bash
sudo chmod g-w /srv/atelier/note.txt
sudo getfacl /srv/atelier/note.txt
```

Excerpt:

```text
user::rw-
user:hugo:rw-	#effective:r--
group::r--
mask::r--
other::---
```

Question: can `hugo` still write?

**Answer:** no. On a file that has an ACL, the group bits of `chmod` set the
**mask** (`mask::`), and the mask caps every named entry. `#effective:r--`
says it: `hugo` only has read left. `sudo -u hugo test -w` now returns `1`.

Your turn: raise the mask back to `rw`, without `chmod`, then check that
`hugo` can write again. The mask is named `m::`.

**Answer:**

```bash
sudo setfacl -m m::rw /srv/atelier/note.txt
sudo -u hugo test -w /srv/atelier/note.txt
echo $?
```

```text
0
```

## 📚 7. The default ACL, so that new files inherit

A **default** ACL, set on a directory, is copied onto every file created later
in that directory. It is set with `d:` in front of the entry:

```bash
sudo setfacl -m d:g:lecteurs:r /srv/atelier
sudo getfacl /srv/atelier
```

Excerpt:

```text
group:lecteurs:r-x
default:group:lecteurs:r--
```

Create a file, then read it as `ines`:

```bash
sudo touch /srv/atelier/nouveau.txt
sudo getfacl /srv/atelier/nouveau.txt
sudo -u ines cat /srv/atelier/nouveau.txt
```

Excerpt:

```text
group:lecteurs:r--
mask::r--
```

The new file got the `group:lecteurs:r--` entry, and `ines` reads it without
error. Predict: can she now read `note.txt`, created before?

```bash
sudo -u ines cat /srv/atelier/note.txt
```

**Answer:**

```text
cat: /srv/atelier/note.txt: Permission denied
```

No. The default ACL only applies to files created **after** it. Your turn:
give `lecteurs` read on `note.txt`, then read it again as `ines`.

**Answer:**

```bash
sudo setfacl -m g:lecteurs:r /srv/atelier/note.txt
sudo -u ines cat /srv/atelier/note.txt
```

```text
note du cours
```

## 📚 8. Remove an entry, or the whole ACL

`-x` removes an entry, `-b` removes the whole ACL and only keeps the `ugo`
permissions:

```bash
sudo setfacl -x u:hugo /srv/atelier/note.txt
sudo -u hugo test -w /srv/atelier/note.txt
echo $?
sudo setfacl -b /srv/atelier/note.txt
sudo getfacl /srv/atelier/note.txt
```

```text
1
```

Excerpt:

```text
user::rw-
group::r--
other::---
```

## 📚 9. Clean up and open the challenge

Remove the directory, the accounts and the group of the course:

```bash
sudo rm -r /srv/atelier
sudo userdel -r hugo
sudo userdel -r ines
sudo groupdel lecteurs
```

Go back to your computer, then reset the lab:

```bash
exit
dsoxlab clean l2-acl-posix
dsoxlab run l2-acl-posix
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you are
done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-acl-posix`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `getfacl: command not found` | the `acl` package is not installed | install the `acl` package |
| `Permission denied` despite an ACL on the file | a directory of the path cannot be traversed | give `x` on the directory |
| `#effective:` weaker than the entry | the mask caps named entries, often after a `chmod` | `setfacl -m m::<permissions>` |
| an existing file does not follow the default ACL | the default ACL only applies to files created afterwards | set the entry on the file itself |
