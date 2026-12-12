# Delegate limited sudo rights with a sudoers drop-in

`sudo` runs a command under another identity, root most of the time, if its
policy allows it. That policy is read from `/etc/sudoers` and from the files
of `/etc/sudoers.d`. A rule says **who** may run **which** command, **as
whom**, and whether a password is asked. Delegating as narrowly as possible
means writing a rule that only gives the useful command.

The course works with the `astreinte` group and the `veilleur` account, which
get `journalctl`. The challenge is about the `operators` group: do not touch it
during the course.

Related page: [Delegate with sudo](https://www.stephane-robert.info/docs/admin-serveurs/linux/securiser/sudo/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-sudo-delegation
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

## 📚 2. The starting point

Create the group and its member, then ask sudo what `veilleur` is allowed to
do. `sudo -l -U` reads the policy of another account:

```bash
sudo groupadd astreinte
sudo useradd -m -G astreinte veilleur
sudo -l -U veilleur
```

```text
User veilleur is not allowed to run sudo on alma-rhcsa-1.
```

No right at all. The `ops` account of the challenge is in the same state.

## 📚 3. Write the rule, and validate it

A sudo file is never edited with an ordinary editor: a syntax error can block
every `sudo` on the machine. `visudo` opens the file in `vi`, and refuses to
save it if the syntax is wrong. `-f` points at a file of `/etc/sudoers.d`:

```bash
sudo visudo -f /etc/sudoers.d/astreinte
```

Write a single line, then save:

```text
%astreinte ALL=(root) /usr/bin/journalctl
```

Read from left to right: the members of the `astreinte` group (the `%` marks a
group), on every machine (`ALL`), may run as `root` the command
`/usr/bin/journalctl`. The path is complete: a name without a path would be
refused.

`visudo -c` reads the whole policy again. Predict its verdict:

```bash
sudo visudo -c
echo $?
```

**Answer:**

```text
/etc/sudoers.d/astreinte: bad permissions, should be mode 0440
/etc/sudoers: parsed OK
/etc/sudoers.d/90-cloud-init-users: parsed OK
```

```text
1
```

The syntax is right, the file permissions are not. Read them:

```bash
sudo stat -c %a /etc/sudoers.d/astreinte
```

```text
640
```

`visudo -f` created the file with `640`. Your turn: give it the permissions
`visudo -c` expects, then run the check again.

**Answer:**

```bash
sudo chmod 0440 /etc/sudoers.d/astreinte
sudo visudo -c
```

```text
/etc/sudoers: parsed OK
/etc/sudoers.d/90-cloud-init-users: parsed OK
/etc/sudoers.d/astreinte: parsed OK
```

## 📚 4. Read the effective policy

Ask again what `veilleur` may do:

```bash
sudo -l -U veilleur
```

Excerpt:

```text
User veilleur may run the following commands on alma-rhcsa-1:
    (root) /usr/bin/journalctl
```

`sudo -l -U` shows what sudo will really apply, all rules and all files
together. It is what you read to check a delegation, not the file you just
wrote.

## 📚 5. The password, and the refusal

`sudo -u veilleur` runs a command as `veilleur`. Make it run `journalctl`
through sudo. `-n` forbids sudo to ask for a password: it fails instead of
waiting.

```bash
sudo -u veilleur sudo -n /usr/bin/journalctl --version
```

```text
sudo: a password is required
```

Question: why, when the rule allows `journalctl`?

**Answer:** the rule allows it **with** the password of `veilleur`. An
automated task or a script would have nobody to type it.

Your turn: with `sudo visudo -f /etc/sudoers.d/astreinte`, change the rule so
that no password is asked, then run the same command again. The word to add
goes just before the command: look for it in `man sudoers`.

**Answer:**

```text
%astreinte ALL=(root) NOPASSWD: /usr/bin/journalctl
```

```bash
sudo -u veilleur sudo -n /usr/bin/journalctl --version
```

Excerpt:

```text
systemd 257 (257-33.el10.alma.2-g6a45444)
```

Predict: can `veilleur` read `/etc/shadow`?

```bash
sudo -u veilleur sudo -n /usr/bin/cat /etc/shadow
```

**Answer:**

```text
sudo: a password is required
```

No. No password-less rule covers `cat`, and `-n` forbids asking for one.
Without `-n`, sudo would ask for the password of `veilleur`, then refuse.

## 📚 6. What delegating a program really gives

A rule gives a command, but everything that command can do comes with it. A
pager like `less` can start another program: `!` followed by a command, in
`less`, runs it. Give `less` to `veilleur`, in a separate file:

```bash
sudo visudo -f /etc/sudoers.d/zz-less
```

```text
veilleur ALL=(root) NOPASSWD: /usr/bin/less
```

Give it the `0440` permissions, then make `veilleur` open a harmless file:

```bash
sudo -u veilleur sudo /usr/bin/less /etc/hostname
```

In `less`, type `!id` then Enter. Predict what `id` will answer.

**Answer:**

```text
uid=0(root) gid=0(root) groups=0(root) context=unconfined_u:unconfined_r:unconfined_t:s0-s0:c0.c1023
```

`id` ran as root: `veilleur` can run anything. Press Enter, then `q` to quit,
and remove that rule:

```bash
sudo rm /etc/sudoers.d/zz-less
```

`journalctl` also opens a pager. Run through sudo, it puts it in secure mode:
the same `!id` answers `Command not available` there. This is not true of
every program. Before delegating, ask whether the command can start another
one: an editor, a pager, an interpreter give root.

## 📚 7. Clean up and open the challenge

Remove the rule, the account and the group of the course, then check that the
policy stays valid:

```bash
sudo rm /etc/sudoers.d/astreinte
sudo userdel -r veilleur
sudo groupdel astreinte
sudo visudo -c
```

```text
/etc/sudoers: parsed OK
/etc/sudoers.d/90-cloud-init-users: parsed OK
```

Go back to your computer, then reset the lab:

```bash
exit
dsoxlab clean l2-sudo-delegation
dsoxlab run l2-sudo-delegation
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you are
done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-sudo-delegation`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `bad permissions, should be mode 0440` | the file does not have the permissions sudo expects | `chmod 0440` on the file |
| `sudo: a password is required` with `-n` | the rule asks for a password, or no rule covers the command | `sudo -l -U <account>` to read what is allowed |
| `User … is not allowed to run sudo` | no rule for this account or its groups | check the `%` in front of a group name, and group membership with `id` |
