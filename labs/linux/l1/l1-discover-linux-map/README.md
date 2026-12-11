# Map Linux: kernel, distribution and key directories

Strictly speaking, Linux is a kernel. A distribution puts it together with
everything else: the commands, the installer, the packages. This course has
you record on your machine the version of the kernel and of the distribution,
and read the content of a folder while telling files from folders.

Companion page: [Linux fundamentals](https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/linux-basics/).

Distribution families come in the next lab, `l1-choose-distro`, and the
details of the directory tree in `l1-linux-filesystem`.

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-discover-linux-map
```

Print the path of the work folder with `pwd` and keep it in sight: you will
come back to it for the challenge. Then go to your home directory with `cd`.

The first five exercises read without changing anything. In the sixth, you
write a test file, which you then delete. No command needs `sudo`.

The numbers and file names will differ from the examples on your machine:
that is the point, you record your own machine.

## 📚 1. Print the version of the running kernel

The lesson explains that Linux is a kernel. A command tells you which one runs
on your machine. `uname` prints information about the kernel, and `-r` asks
for its version:

```bash
uname -r
```

```text
6.8.0-155-generic
```

On Debian 12, the answer looks like `6.1.0-58-amd64`. On AlmaLinux or
RHEL 10, like `6.12.0-264.24.1.el10_3.x86_64`.

Question: is this number the version of your Ubuntu, Debian or RHEL? Keep the
question in mind, exercise 3 answers it.

## 📚 2. List a folder and compare with what is running

`ls` prints the content of a folder. `/boot` is the boot folder: it holds the
installed kernels. Before running the command, predict how many files start
with `vmlinuz-`.

```bash
ls /boot
```

```text
config-6.8.0-155-generic      initrd.img.old
efi                           System.map-6.8.0-155-generic
grub                          vmlinuz
initrd.img                    vmlinuz-6.8.0-155-generic
initrd.img-6.8.0-155-generic  vmlinuz.old
```

Your turn: compare the number written after `vmlinuz-` with the answer of
`uname -r` in exercise 1.

**Answer:**

Here, only one file starts with `vmlinuz-`, and its number is the one from
`uname -r`. The installed kernel is the one that is running.

If there are two `vmlinuz-` files and `uname -r` prints the older one, a new
kernel is installed but not used yet: it is waiting for a reboot. Installing a
kernel does not make it run.

On Ubuntu, `vmlinuz` and `vmlinuz.old`, with no number, are shortcuts to a
kernel. Debian keeps this shortcut at the root, `/vmlinuz`, not in `/boot`.
AlmaLinux has none.

## 📚 3. Read the distribution's identity card

The `/etc/os-release` file describes the installed distribution. Print it with
`cat`, which prints the content of a file:

```bash
cat /etc/os-release
```

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
VERSION="24.04.5 LTS (Noble Numbat)"
VERSION_CODENAME=noble
ID=ubuntu
ID_LIKE=debian
HOME_URL="https://www.ubuntu.com/"
...
```

Each line has the form `NAME=value`. The most useful ones:

| Line | What it holds |
|---|---|
| `PRETTY_NAME` | the full name, for a human |
| `NAME` | the name of the distribution |
| `VERSION_ID` | the version number of the distribution |
| `ID` | the short identifier of the distribution, in lowercase |
| `ID_LIKE` | the distributions it is close to |

Question: which line gives the version of your distribution, and what is its
value without the quotes?

**Answer:**

It is `VERSION_ID`. Here, its value is `24.04`. The quotes surround the value,
they are not part of it.

Compare with exercise 1: `24.04` on one side, `6.8.0-155-generic` on the
other. The two numbers are unrelated. The kernel and the distribution are two
projects, each with its own numbering.

On AlmaLinux and RHEL, every value is in quotes, `ID` included:

```text
ID="almalinux"
ID_LIKE="rhel centos fedora"
VERSION_ID="10.3"
```

## 📚 4. Tell a file from a folder

A folder holds files and other folders. `ls` alone does not tell them apart.
The `-l` option prints one detailed line per entry:

```bash
ls -l /boot
```

```text
total 44757
-rw-r--r-- 1 root root   287761 Dec  2 09:58 config-6.8.0-155-generic
drwxr-xr-x 3 root root      512 Jan  1  1970 efi
drwxr-xr-x 5 root root     4096 Dec 10 07:47 grub
lrwxrwxrwx 1 root root       28 Dec 10 07:46 initrd.img -> initrd.img-6.8.0-155-generic
-rw-r--r-- 1 root root 21242339 Dec 10 07:46 initrd.img-6.8.0-155-generic
lrwxrwxrwx 1 root root       28 Dec 10 07:46 initrd.img.old -> initrd.img-6.8.0-155-generic
-rw------- 1 root root  9161713 Dec  2 09:58 System.map-6.8.0-155-generic
lrwxrwxrwx 1 root root       25 Dec 10 07:46 vmlinuz -> vmlinuz-6.8.0-155-generic
-rw------- 1 root root 15124872 Dec  2 11:17 vmlinuz-6.8.0-155-generic
lrwxrwxrwx 1 root root       25 Dec 10 07:46 vmlinuz.old -> vmlinuz-6.8.0-155-generic
```

Only look at the first character of each line:

| First character | Type |
|---|---|
| `-` | a file |
| `d` | a folder (*directory*) |
| `l` | a link, that is a shortcut to another file |

The other columns (permissions, owner, size, date) come later, in
`l1-permissions-ugo`.

Question: which entries of `/boot` are folders?

**Answer:**

`efi` and `grub`, whose line starts with `d`. On AlmaLinux and RHEL, they are
`efi`, `grub2` and `loader`.

Your turn, with no command given: list `/var` with the same option, and find
the folder where the system stores its logs.

**Answer:**

```text
drwxrwxr-x  5 root syslog 4096 Dec 11 09:59 log
```

It is `log`, and its line starts with `d`: it is a folder. Its full path is
`/var/log`.

## 📚 5. Check that a name exists before writing it

Validation compares each of your answers with the real machine. One typo is
enough to fail. Run this command, which holds a deliberate typo (`x` instead
of `z`):

```bash
ls -l /boot/vmlinux
```

```text
ls: cannot access '/boot/vmlinux': No such file or directory
```

The system says this name does not exist. The message may be in another
language on your machine.

Two keys save you from typing everything again. The Up arrow brings back the
previous command. Tab completes a file name you have started. Your turn: fix
the command with these two keys.

**Answer:**

Up arrow to bring the command back, delete the `x`, type `z-`, then Tab. The
shell completes the name:

```text
-rw------- 1 root root 15124872 Dec  2 11:17 /boot/vmlinuz-6.8.0-155-generic
```

A name completed by Tab always exists. It is the safest way to copy a name
without a typo.

## 📚 6. Write your findings into a file

The challenge is handed in as a file to fill in. The welcome lesson of the
course presents the nano editor: here, you use it on your own.

Create `/tmp/carte.txt` with your editor, with these three lines:

```text
NOYAU:
VERSION_DISTRO:
DOSSIER_BOOT:
```

Fill in each one with your findings: the kernel version (exercise 1), the
distribution version without quotes (exercise 3), and the name of a folder in
`/boot` (exercise 4). Save, quit, then print the file.

**Answer:**

```text
student@ubuntu-vm:~$ cat /tmp/carte.txt
NOYAU: 6.8.0-155-generic
VERSION_DISTRO: 24.04
DOSSIER_BOOT: grub
```

Two symptoms tell you a save is missing:

- `cat` answers `No such file or directory`: nothing was saved, the file does
  not exist;
- `cat` shows the labels with no value after the `:`: only a first version was
  saved, before you completed the lines.

Either way, open the file again, complete it, then Ctrl+O and Enter in nano
before Ctrl+X.

## 🧹 Cleanup

Delete the practice file:

```bash
rm /tmp/carte.txt
```

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at the
start with `pwd`. Paste it with Ctrl+Shift+V, or type it with the help of Tab.

Print the challenge file without changing it:

```bash
cat notions.md
```

You see four fields waiting for their value. Now follow the challenge
statement (`dsoxlab challenge`). If you damage the file,
`dsoxlab reset l1-discover-linux-map` gives you the starting file back.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `uname -r` does not give the newest kernel in `/boot` | a new kernel is waiting for a reboot | nothing to do for this lab: record what `uname -r` gives |
| "which Linux version?": two possible numbers | the kernel and the distribution each have their own | kernel: `uname -r`; distribution: `VERSION_ID` in `/etc/os-release` |
| `No such file or directory` | typo in the name | bring the command back with Up and complete the name with Tab |
| `ls` does not show whether it is a file or a folder | `ls` alone does not say | `ls -l`, and read the first character |
