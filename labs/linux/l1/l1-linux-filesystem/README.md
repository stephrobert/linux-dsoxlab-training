# Linux filesystem hierarchy (FHS)

On Linux, everything starts from a single point, the root `/`, and each
directory has a role set by a standard, the FHS. This course has you read the
root, find where a program is stored, then spot the configuration, the data
that changes and the special folders.

Companion page: [The Linux filesystem hierarchy (FHS)](https://www.stephane-robert.info/en/docs/linux/fundamentals/navigate-filesystem/filesystem-hierarchy/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-linux-filesystem
```

Print the path of the work folder with `pwd` and keep it in sight: you will
come back to it for the challenge. The course creates and changes nothing.

## 📚 1. Read the root and spot a link

Every absolute path starts with `/`. Before running the command, predict: which
letter starts the line of an entry that is a shortcut to another place?

```bash
ls -l /
```

```text
total 72
lrwxrwxrwx   1 root root     7 Apr 22  2024 bin -> usr/bin
drwxr-xr-x   4 root root  4096 Dec 10 07:46 boot
drwxr-xr-x  20 root root  4000 Dec 11 09:59 dev
drwxr-xr-x  72 root root  4096 Dec 11 12:38 etc
drwxr-xr-x   4 root root  4096 Dec 11 09:53 home
lrwxrwxrwx   1 root root     7 Apr 22  2024 lib -> usr/lib
...
dr-xr-xr-x 131 root root     0 Dec 11 09:59 proc
drwx------   3 root root  4096 Dec 10 07:44 root
lrwxrwxrwx   1 root root     8 Apr 22  2024 sbin -> usr/sbin
drwxrwxrwt  10 root root  4096 Dec 11 12:38 tmp
drwxr-xr-x  12 root root  4096 Dec 10 07:43 usr
drwxr-xr-x  12 root root  4096 Dec 11 09:52 var
```

**Answer:**

With `l`, for link. A link is a shortcut to another file or folder. The arrow
tells where it points.

Your turn: where does `/bin` point?

**Answer:**

`bin -> usr/bin`: `/bin` is a shortcut to `/usr/bin`. Recent distributions have
gathered the programs under `/usr`. The lesson explains why.

## 📚 2. Find where a program is stored

A command such as `cp` is a file, stored in a `bin` directory. `type -P` prints
the path of that file:

```bash
type -P cp
```

```text
/usr/bin/cp
```

Now try `command -v`, another way to ask:

```bash
command -v grep
```

```text
alias grep='grep --color=auto'
```

Question: is that a path?

**Answer:**

No. Here `grep` is an alias, a shortcut the shell replaces with
`grep --color=auto`. `type -a` shows every answer, in order:

```text
grep is aliased to `grep --color=auto'
grep is /usr/bin/grep
grep is /bin/grep
```

Your turn: print only the path of the `grep` file.

**Answer:**

`type -P grep` prints `/usr/bin/grep`. `type -P` ignores aliases and gives only
the file. The `which` command often gives the same result, but it is missing on
some minimal installs, while `type` is built into the shell.

## 📚 3. Find a configuration file in `/etc`

The machine's configuration lives in `/etc`, as text files.

Your turn: find the file that holds your machine's name, then print it. List
`/etc` with `ls` and look for a telling name.

**Answer:**

It is `/etc/hostname`:

```text
student@ubuntu-vm:~$ cat /etc/hostname
ubuntu-vm
```

## 📚 4. What the machine produces, in `/var`

`/var` holds what changes while the system runs:

```bash
ls /var
```

```text
backups  cache  lib  local  lock  log  mail  opt  run  spool  tmp
```

Question: in which subfolder does a service store its durable data? And where
do you put a temporary file that must survive a reboot?

**Answer:**

A service's durable data goes to `/var/lib`. A temporary file that must survive
a reboot goes to `/var/tmp`.

`/tmp`, on the other hand, does not behave the same everywhere: on Ubuntu 24.04
and Debian 12 it is emptied at reboot, not on AlmaLinux 10. Do not rely on it
to keep a file.

## 📚 5. Do not confuse `/root` with `/`

`/root` has a misleading name. Before running the command, predict: will
`ls /root` print its content?

```bash
ls /root
```

```text
ls: cannot open directory '/root': Permission denied
```

Look at its permissions:

```bash
ls -ld /root
```

```text
drwx------ 3 root root 4096 Dec 10 07:44 /root
```

**Answer:**

`/root` is the administrator's home folder, and only they can enter it. It is
not the root `/`. Ordinary accounts have their home folders elsewhere.

## 📚 6. A file that is not on the disk

`/proc` is built by the kernel at the moment you read it.

```bash
ls -l /proc/uptime
```

```text
-r--r--r-- 1 root root 0 Dec 11 09:59 /proc/uptime
```

Question: the file is 0 bytes. What will `cat` print?

```bash
cat /proc/uptime
```

**Answer:**

```text
10576.87 21108.93
```

Two numbers, although the size says 0. The first is the time since boot, in
seconds. The content is computed at each read: nothing is written on the disk,
and these files are not backed up.

## 🎯 The challenge

The course created nothing: there is nothing to clean up.

If you left the lab's work folder, go back to it: `cd`, a space, then the path
you noted at the start with `pwd`. Print the challenge file without changing
it:

```bash
cat fhs.txt
```

You see four fields waiting for an absolute path. Now follow the challenge
statement (`dsoxlab challenge`). When you are done, click **4 Check** in the
learning workspace, or run `dsoxlab check l1-linux-filesystem`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `command -v` prints `alias …` | the command is an alias | `type -P <command>` for the file only |
| `which: command not found` | `which` is not installed | `type -P`, built into the shell |
| `Permission denied` on `/root` | it is the administrator's folder | normal, it is not the root |
| a `/proc` file is 0 bytes | it is computed when read | read it with `cat` |
