# Set up a collaborative directory with the set-GID bit

A directory shared by a team raises three questions, and each one has its own
answer:

| Question | Answer |
|---|---|
| Which group does a new file belong to? | the **set-GID** bit of the directory |
| Can the group write it? | the **umask** of whoever creates it |
| Who can delete it? | the **sticky bit** of the directory |

The course works in `/srv/chantier`, with the `redaction` group and its
members `nadia` and `pierre`. The challenge is about `/srv/partage` and the
`devteam` group: do not touch them during the course.

Related page: [File permissions and ownership](https://www.stephane-robert.info/docs/securiser/durcissement/permissions-ownership/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-collaborative-setgid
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

## 📚 2. The setting

Create the group, its two members, and a directory that belongs to the group
and gives it every right:

```bash
sudo groupadd redaction
sudo useradd -m -G redaction nadia
sudo useradd -m -G redaction pierre
sudo mkdir /srv/chantier
sudo chgrp redaction /srv/chantier
sudo chmod 770 /srv/chantier
stat -c %A /srv/chantier
```

```text
drwxrwx---
```

`stat -c %A` shows the permissions the way `ls -l` does.

## 📚 3. The problem: each file keeps the group of its author

`sudo -u nadia` runs a command as `nadia`. Make her create a file, then ask
for its group with `stat -c %G`:

```bash
sudo -u nadia touch /srv/chantier/note.md
sudo stat -c %G /srv/chantier/note.md
```

```text
nadia
```

Question: why not `redaction`?

**Answer:** a new file takes the **primary** group of its author. The one of
`nadia` is `nadia`, her personal group. The `redaction` group is only a
supplementary group.

## 📚 4. Set the set-GID bit

On a directory, the set-GID bit makes every new file take the group of the
**directory**. Set it, then read the permissions again:

```bash
sudo chmod g+s /srv/chantier
stat -c %A /srv/chantier
```

```text
drwxrws---
```

The `x` of the group became `s`. Predict the group of a file created now by
`nadia`:

```bash
sudo -u nadia touch /srv/chantier/agenda.md
sudo stat -c %G /srv/chantier/agenda.md
```

**Answer:**

```text
redaction
```

`note.md`, created before, keeps the `nadia` group: the bit only acts at
creation.

## 📚 5. The uppercase `S`

Remove from the group the right to traverse the directory, then read again:

```bash
sudo chmod g-x /srv/chantier
stat -c %A /srv/chantier
```

```text
drwxrwS---
```

An uppercase `S` means: set-GID bit set, **without** the `x` underneath.
Members can no longer enter the directory, the bit is useless. Put the `x`
back:

```bash
sudo chmod g+x /srv/chantier
```

## 📚 6. The right group is not enough: the umask

`agenda.md` belongs to the `redaction` group. `test -w` says whether an
account can write, without writing anything: a code 0 means yes. Predict the
answer for `pierre`:

```bash
sudo -u pierre test -w /srv/chantier/agenda.md
echo $?
sudo stat -c %A /srv/chantier/agenda.md
```

**Answer:**

```text
1
```

```text
-rw-r--r--
```

No: the group can read, not write. The set-GID gives the group, no right. The
permissions of a new file come from the **umask** of its author, the list of
permissions removed at creation.

Open a login shell as `nadia`, and read her umask:

```bash
sudo -iu nadia
umask
```

```text
0022
```

`022` removes write from the group and from others. `007` removes nothing from
the group and everything from others. Still in the shell of `nadia`, change
the umask, create a file, then go back to your account:

```bash
umask 007
touch /srv/chantier/compte-rendu.md
exit
```

Your turn: read the permissions of `compte-rendu.md`, then check that
`pierre` can write it.

**Answer:**

```bash
sudo stat -c %A /srv/chantier/compte-rendu.md
sudo -u pierre test -w /srv/chantier/compte-rendu.md
echo $?
```

```text
-rw-rw----
```

```text
0
```

A `umask` typed in a shell disappears with it. For it to come back at each
login of `nadia`, add it to her `~/.bashrc`, read by each shell:

```bash
sudo -iu nadia
echo umask 007 >> ~/.bashrc
exit
```

Open a new shell of `nadia` and read her umask: it is `0007`.

## 📚 7. Catch up what already existed

`note.md` predates the set-GID: it belongs to the `nadia` group, with
`-rw-r--r--`. Your turn: give it to the `redaction` group, with write for the
group, then check that `pierre` can write it.

**Answer:**

```bash
sudo chgrp redaction /srv/chantier/note.md
sudo chmod g+w /srv/chantier/note.md
sudo -u pierre test -w /srv/chantier/note.md
echo $?
```

```text
0
```

## 📚 8. Prevent cross deletions: the sticky bit

`pierre` cannot write `agenda.md`, which is `-rw-r--r--`. Predict: can he
delete it?

```bash
sudo -u pierre rm /srv/chantier/agenda.md
sudo ls /srv/chantier
```

**Answer:**

```text
compte-rendu.md
note.md
```

Yes, he deleted it. Deleting a file means changing the **directory** that
lists it, and the group can write the directory. The **sticky bit** only lets
a file be deleted by its owner, the owner of the directory and root. Set it:

```bash
sudo chmod +t /srv/chantier
stat -c %A /srv/chantier
```

```text
drwxrws--T
```

The `T` in last position is the sticky bit. It is uppercase because others do
not have `x`, which is intended here. Your turn: make `nadia` create
`agenda.md` again, then try again to delete it as `pierre`.

**Answer:**

```bash
sudo -u nadia touch /srv/chantier/agenda.md
sudo -u pierre rm /srv/chantier/agenda.md
```

```text
rm: cannot remove '/srv/chantier/agenda.md': Operation not permitted
```

## 📚 9. Clean up and open the challenge

Remove the directory, the accounts and the group of the course:

```bash
sudo rm -r /srv/chantier
sudo userdel -r nadia
sudo userdel -r pierre
sudo groupdel redaction
```

Go back to your computer, then reset the lab:

```bash
exit
dsoxlab clean l2-collaborative-setgid
dsoxlab run l2-collaborative-setgid
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you are
done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-collaborative-setgid`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| a new file keeps the group of its author | no set-GID bit on the directory | `chmod g+s` on the directory |
| uppercase `S` in the group permissions | set-GID without the right to traverse | `chmod g+x` on the directory |
| the right group, but a member cannot write | the umask of the author removes write from the group | `umask 007` in the `~/.bashrc` of the members |
| a member deletes the files of others | no sticky bit | `chmod +t` on the directory |
| `Operation not permitted` on `rm` | the sticky bit protects this file | only its owner, the owner of the directory or root deletes it |
