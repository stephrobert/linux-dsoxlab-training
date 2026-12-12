# Create, change and remove a local account

A local account fits in a few lines: one in `/etc/passwd` (name, UID, primary
group, home directory, shell), one in `/etc/shadow` (password and dates), and
a mention in `/etc/group` for each supplementary group. Creating, changing or
removing an account means changing those lines with `useradd`, `usermod` and
`userdel`, without editing them by hand.

The course works with the `lea` and `tom` accounts and the `labo`, `revue` and
`docs` groups. The challenge is about `alice`, `marc` and `paul`: do not touch
them during the course.

Related page: [Manage users and groups](https://www.stephane-robert.info/docs/admin-serveurs/linux/securiser/utilisateurs-groupes/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-user-lifecycle
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

Accounts are created on the lab machine, not on your computer. First write
down the name of your computer:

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
**there**. `id` shows the UID and the groups of an account. Question: which
groups does the account you are logged in with belong to?

```bash
id student
```

**Answer:**

```text
uid=1000(student) gid=1000(student) groups=1000(student),10(wheel)
```

Its primary group is `student`, and it is a supplementary member of `wheel`,
the group allowed to use `sudo` on AlmaLinux.

## 📚 2. Where the defaults come from

What `useradd` does not get as an option, it takes from its defaults:

```bash
useradd -D
```

```text
GROUP=100
GROUPS=
HOME=/home
INACTIVE=-1
EXPIRE=
SHELL=/bin/bash
SKEL=/etc/skel
USRSKEL=/usr/etc/skel
CREATE_MAIL_SPOOL=yes
LOG_INIT=yes
```

The home directory is created under `/home`, with the content of `/etc/skel`,
and the default shell is `/bin/bash`. The first UID given out comes from
another file:

```bash
grep UID_MIN /etc/login.defs
```

```text
UID_MIN                  1000
SYS_UID_MIN               201
SUB_UID_MIN		   524288
```

Without an option, an account gets the first free UID from 1000 up. When the
UID is imposed, for example so that it is the same on several machines, you
give it to `useradd`.

## 📚 3. Create an account with imposed attributes

Create the groups first, then the account. `-u` sets the UID, `-g` the primary
group, `-G` the supplementary groups, `-s` the shell, `-m` creates the home
directory:

```bash
sudo groupadd labo
sudo groupadd revue
sudo groupadd docs
sudo useradd -u 2001 -g labo -G revue -s /bin/bash -m lea
id lea
getent passwd lea
```

```text
uid=2001(lea) gid=1006(labo) groups=1006(labo),1007(revue)
```

```text
lea:x:2001:1006::/home/lea:/bin/bash
```

Your group numbers differ. Question: in the `getent` line, which fields give
the UID, the primary group, the home directory and the shell?

**Answer:** fields are separated by `:`. The third is the UID (2001), the
fourth the number of the primary group (`labo`), the sixth the home
directory, the seventh the shell. The `x` in the second means the password is
in `/etc/shadow`.

Predict: what does `useradd` answer if the UID is already taken?

```bash
sudo useradd -u 2001 tom
echo $?
```

**Answer:**

```text
useradd: UID 2001 is not unique
```

```text
4
```

The `tom` account is not created.

## 📚 4. `-G` or `-aG`: the detail that wipes groups

`lea` must also join `docs`. Add it with `-G`, then read her groups again:

```bash
sudo usermod -G docs lea
id lea
```

```text
uid=2001(lea) gid=1006(labo) groups=1006(labo),1008(docs)
```

Question: what happened to `revue`?

**Answer:** it is gone. With `usermod`, `-G` **replaces** the list of
supplementary groups with the one it is given. The primary group does not
move.

Your turn: put `lea` back into `revue` without removing her from `docs`. An
option of `usermod` makes it add instead of replace: look for it in
`man usermod`.

**Answer:**

```bash
sudo usermod -aG revue lea
id lea
```

```text
uid=2001(lea) gid=1006(labo) groups=1006(labo),1007(revue),1008(docs)
```

`-a`, for *append*, adds to the list. It is only used with `-G`.

## 📚 5. Make an account unusable

When someone leaves, the account is often disabled rather than deleted: the
files stay, and the UID is not handed out again by mistake. Create `tom` with
an example password. `chpasswd` reads `name:password` on its input:

```bash
sudo useradd -m tom
echo tom:Exemple-tom-2026 | sudo chpasswd
```

`getent shadow` reads the line of `/etc/shadow`; `cut -c1-6` only keeps its
first 6 characters, so as not to show the encrypted password:

```bash
sudo getent shadow tom | cut -c1-6
```

```text
tom:$y
```

The encrypted password starts with `$y`. Lock it, then read it again:

```bash
sudo usermod -L tom
sudo getent shadow tom | cut -c1-6
```

```text
tom:!$
```

`-L` puts a `!` in front of the encrypted password: no password matches it any
more. Question: can `tom` still log in with an SSH key?

**Answer:** yes. An SSH key does not go through the password. The account must
also expire. `chage -E 0` sets the expiry to day 0, January 1st 1970:

```bash
sudo chage -E 0 tom
sudo chage -l tom
```

Excerpt:

```text
Account expires						: Jan 01, 1970
```

An expired account refuses any login, keys included. With an SSH key, the
refusal looks like this:

```text
Your account has expired; please contact your system administrator.
```

One last way in remains: root or an administrator opening a shell in its name.
Your turn: give `tom` the shell `/sbin/nologin`, then try to open a shell in
its name with `sudo su - tom`.

**Answer:**

```bash
sudo usermod -s /sbin/nologin tom
sudo su - tom
```

```text
This account is currently not available.
```

Password locked, account expired, `nologin` shell: three doors closed, and the
account still exists.

## 📚 6. Delete an account, and what remains

Leave a file owned by `tom` outside his home directory, as a program would
have done. `sudo -u tom` runs a command under his identity:

```bash
sudo -u tom touch /tmp/fichier-de-tom
```

Delete the account **without** an option, then ask who owns his former home
directory:

```bash
sudo userdel tom
stat -c %U /home/tom
```

```text
UNKNOWN
```

The directory stayed, and its owner no longer has a name: the files keep a UID
that no longer matches any account. The next account given that UID would
inherit them. `find -nouser` lists these orphan files, and `-xdev` stays on the
filesystem of `/`:

```bash
sudo find / -xdev -nouser
```

```text
/tmp/fichier-de-tom
/var/spool/mail/tom
/home/tom
/home/tom/.bash_logout
/home/tom/.bash_profile
/home/tom/.bashrc
```

Remove them:

```bash
sudo rm -r /home/tom /var/spool/mail/tom /tmp/fichier-de-tom
```

Predict: what remains of `lea` after `userdel -r`?

```bash
sudo userdel -r lea
ls -d /home/lea
```

**Answer:**

```text
ls: cannot access '/home/lea': No such file or directory
```

`-r` also removes the home directory and the mailbox. Files of `lea` elsewhere
on the disk would remain: `find -nouser` would find them.

## 📚 7. Clean up and open the challenge

Remove the course groups:

```bash
sudo groupdel labo
sudo groupdel revue
sudo groupdel docs
```

Go back to your computer, then reset the lab:

```bash
exit
dsoxlab clean l2-user-lifecycle
dsoxlab run l2-user-lifecycle
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you are
done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-user-lifecycle`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `useradd: UID … is not unique` | the UID is already given out | `getent passwd <uid>` to know to whom |
| a supplementary group disappeared after `usermod` | `-G` without `-a` replaces the list | put the lost groups back with `usermod -aG` |
| `This account is currently not available.` | the shell of the account is `nologin` | expected for a disabled account |
| `stat` gives `UNKNOWN` as owner | the account was deleted, its files stayed | `find / -xdev -nouser`, then decide: reassign or delete |
