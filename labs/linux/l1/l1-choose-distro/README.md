# Recognise your distribution's family

Two big families share Linux servers: the Debian family (Debian, Ubuntu) and
the Red Hat family (RHEL, Rocky Linux, AlmaLinux). This course teaches you to
recognise a machine's family, to check whether a command is installed, and to
write the install command of each family.

Companion page: [Choosing a Linux server distribution](https://www.stephane-robert.info/en/docs/linux/fundamentals/discover-linux/server-distributions/).

The `/etc/os-release` file was seen in the previous lab,
`l1-discover-linux-map`.

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-choose-distro
```

The course creates no file and installs nothing: you can stay in this folder.
No command needs `sudo`.

## 📚 1. Work out the family from `ID` and `ID_LIKE`

You cannot guess the family from the distribution's name: you read it in
`/etc/os-release`. Two lines matter:

- `ID`: the identifier of the distribution;
- `ID_LIKE`: the family or families it comes from.

Here are these lines on three distributions. For each one, write the family
(`debian`, `rhel` or `suse`) before reading the answer.

Kali Linux:

```text
ID=kali
ID_LIKE=debian
```

Rocky Linux 10:

```text
ID="rocky"
ID_LIKE="rhel centos fedora"
```

openSUSE Tumbleweed:

```text
ID="opensuse-tumbleweed"
ID_LIKE="opensuse suse"
```

**Answer:**

Kali belongs to the `debian` family, Rocky to the `rhel` family, openSUSE to
the `suse` family. `ID_LIKE` gives the family. When it lists several names,
take the first one that is a family: `debian`, `rhel`, `suse`, `arch` or
`alpine`. For Rocky, it is `rhel`. A distribution derived from Ubuntu often
writes `ID_LIKE="ubuntu debian"`: `ubuntu` is not a family, the family is
`debian`. If the `ID_LIKE` line names no family, the family is in the `ID`
line. That is the case of Red Hat Enterprise Linux 10:

```text
ID="rhel"
ID_LIKE="centos fedora"
```

A distribution with no `ID_LIKE` line is itself at the head of its family.
That is the case of Debian: its `/etc/os-release` holds `ID=debian` and no
`ID_LIKE` line.

## 📚 2. Read your own `/etc/os-release`

Your turn, with no command given: print the file that describes your
distribution, with the command seen in the previous lab. Note `PRETTY_NAME`
and `VERSION_ID`.

Question: does your file have an `ID_LIKE` line? Answer yes or no. You will
work out the family in the challenge.

**Answer:**

The command is `cat /etc/os-release`. On Ubuntu 24.04, `PRETTY_NAME` is
`"Ubuntu 24.04.5 LTS"` and `VERSION_ID` is `"24.04"`, and there is an
`ID_LIKE` line. On Debian, there is none.

`PRETTY_NAME` is meant to be read by a human. `ID` is meant to be read by a
script: it is short, in lowercase, and does not change from one version to the
next.

## 📚 3. Check whether a command is installed

Before following a procedure, check that the tool exists on the machine.
`command -v` followed by a name prints the program's path if the command
exists, and nothing at all otherwise:

```bash
command -v vi
```

```text
/usr/bin/vi
```

A path is printed: `vi` is installed.

Your turn: check whether `mc` is installed. `mc` is a text-mode file
manager.

**Answer:**

```text
student@ubuntu-vm:~$ command -v mc
student@ubuntu-vm:~$
```

Nothing is printed: `mc` is not installed on this machine. If you run the
command anyway, the shell answers:

```text
-bash: mc: command not found
```

On an Ubuntu that has the `command-not-found` package, such as Ubuntu Server,
the answer also suggests the package to install:

```text
Command 'mc' not found, but can be installed with:
sudo apt install mc
```

Either way, the command does not exist on the machine.

`mc` may be installed on your machine: a path is then printed.

## 📚 4. A missing command does not tell the family

One tutorial asks for `netplan`, another one for `nmcli`. They are two tools
that configure the network. Check whether each one is installed on your
machine, with the command from exercise 3.

On three machines installed from a minimal image, here is what you get:

| Machine | `netplan` | `nmcli` |
|---|---|---|
| Ubuntu 24.04 | `/usr/sbin/netplan` | nothing |
| Debian 12 | nothing | nothing |
| AlmaLinux 10 | nothing | `/bin/nmcli` |

Question: if `netplan` is missing, does the machine belong to the Red Hat
family?

**Answer:**

There is no way to tell. `command -v netplan` prints nothing on AlmaLinux,
of the Red Hat family, nor on this Debian, of the Debian family. On this
Debian, though, `netplan` is installed. `command -v` only searches the
folders listed in the `PATH` variable, and `/usr/sbin`, where `netplan` lives,
is not in this account's one. An empty answer only says that this account does
not find the command. Whether a tool is there depends on what was installed and
on who looks for it, not on the family. To know
the family, read `/etc/os-release`, as in exercise 1.

## 📚 5. Write the install command of the other family

The install command is the first thing that changes from one family to the
other. A colleague on AlmaLinux types `apt install mc` and gets:

```text
[student@alma-vm ~]$ apt install mc
-bash: apt: command not found
```

Question: what should they have written? And the other way round, for a
colleague on Debian who typed `dnf install mc`?

Only write the two commands, do not run them.

**Answer:**

On AlmaLinux, Red Hat family: `sudo dnf install mc`. On Debian, Debian
family: `sudo apt install mc`.

`sudo` runs a command with administrator rights: installing software needs
them. This lab asks you to **write** the command, not to run it: you install
nothing.

## 📚 6. Match a situation with a distribution

The choice of distribution decides which commands you will type next. Answer
with the help of the "Which distribution to choose?" table of the lesson:

1. You are preparing the RHCSA. Which distribution do you install, and with
   which package manager will you install software?
2. You are setting up a web server at a cloud provider. Same questions.

**Answer:**

1. Rocky Linux or AlmaLinux, compatible with RHEL, on which the exam takes
   place. Red Hat family, so `dnf`.
2. Ubuntu Server LTS or Debian. Debian family, so `apt`.

## 🎯 The challenge

The course created nothing: there is nothing to clean up.

If you left the lab's work folder, go back to it with `cd` followed by its
path. Print the challenge file without changing it:

```bash
cat choix-distro.txt
```

You see three fields waiting for their value. Now follow the challenge
statement (`dsoxlab challenge`). If you damage the file,
`dsoxlab reset l1-choose-distro` gives you the starting file back.

## Landmarks

What changes from one family to the other, and where you will practise it:

| Topic | Debian family | Red Hat family | Lab |
|---|---|---|---|
| Packages | `apt` | `dnf` | `l2-package-management` |
| Network | Netplan (Ubuntu) | NetworkManager | `l4-network-static-persist` |
| Firewall | ufw (Ubuntu) | firewalld | `l4-firewall-persist` |
| Security | AppArmor | SELinux | `l4-selinux-context-fix` |
