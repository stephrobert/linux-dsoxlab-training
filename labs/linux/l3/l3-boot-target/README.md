# The default boot target

systemd starts the system in a **target**, a set of units to activate. Two
settings live side by side: the target of the **next boot**, written on disk,
and the **current** target, the one running now. This course has you read
both, change the first one, switch the second one, then prove the setting with
a reboot.

Related page: [Boot and reboot](https://www.stephane-robert.info/en/docs/linux/operate/reboot-shutdown/).

## 🔧 Before you start

This course changes the boot target of the lab machine, then reboots it. It
starts from a machine in `multi-user.target`. If the lab is already started,
in the learning workspace for instance, bring it back to that state from your
workstation:

```bash
dsoxlab clean l3-boot-target
```

The terminal stays on your workstation.

## 📚 1. Where to type

First note the name of your workstation:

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
**there**, never on your workstation: a `sudo systemctl reboot` typed in the
wrong place reboots your own machine.

Read the target of the next boot, then ask whether the graphical target is
running:

```bash
systemctl get-default
systemctl is-active graphical.target
```

```text
multi-user.target
inactive
```

Is the machine running in its default target?

**Answer:** yes, here both settings agree. They can differ: a new default
target only applies at the next boot, and a live switch does not touch the
default target. Exercises 4 and 5 show it.

## 📚 2. Runlevels are only links

**Runlevels** come from SysVinit: levels numbered from `0` to `6`. systemd no
longer uses them, but it keeps a compatibility layer. List the
`runlevel*.target` files:

```bash
ls -l /usr/lib/systemd/system/runlevel*.target
```

The end of each line says where the link points:

```text
runlevel0.target -> poweroff.target
runlevel1.target -> rescue.target
runlevel2.target -> multi-user.target
runlevel3.target -> multi-user.target
runlevel4.target -> multi-user.target
runlevel5.target -> graphical.target
runlevel6.target -> reboot.target
```

How many different targets hide behind these seven links?

**Answer:** five. Levels `2`, `3` and `4` all land on `multi-user.target`: the
mapping is historical, not one to one.

The `runlevel` command still answers. It prints two values, the **previous**
level, then the **current** one:

```bash
runlevel
```

```text
N 3
```

`N` means "no previous level since boot". Do not reason on this number: it is
a rough translation of systemd's state, not the source of truth.

## 📚 3. The default target is a link

`systemctl get-default` reads a link: `/etc/systemd/system/default.target`.
Before you print it, predict which file it points to.

```bash
ls -l /etc/systemd/system/default.target
```

The end of the line:

```text
/etc/systemd/system/default.target -> /usr/lib/systemd/system/multi-user.target
```

Find the same answer with `readlink`, which prints the target of a link. Look
in `readlink --help` for the option that follows links down to the final file,
then run it on `default.target`.

**Answer:** the `-f` option. `readlink -f /etc/systemd/system/default.target`
prints `/usr/lib/systemd/system/multi-user.target`. `get-default` does nothing
more than read this link.

## 📚 4. Change the default target

You want the machine to boot in graphical mode. Type this command, with a
deliberate typo in the name:

```bash
sudo systemctl set-default graphic.target
```

```text
Failed to set default target: Unit graphic.target does not exist
```

Nothing was changed. Find the exact name in the list of known targets, which
is long: look for the line that starts with `graphical`.

```bash
systemctl list-unit-files --type=target
```

**Answer:** `graphical.target`. Set it, then run exactly the same command
again:

```bash
sudo systemctl set-default graphical.target
sudo systemctl set-default graphical.target
```

```text
Removed '/etc/systemd/system/default.target'.
Created symlink '/etc/systemd/system/default.target' → '/usr/lib/systemd/system/graphical.target'.
```

The first time, `systemctl` replaces the link and says so. The second time, it
prints nothing: the link already points to the right place. Check with
`systemctl get-default`, which now answers `graphical.target`.

The link lives in `/etc`, not in `/usr/lib`: it survives package updates, which
only rewrite `/usr/lib`.

## 📚 5. Switch now

> **Careful on a remote machine.** A live switch stops the units that are not
> part of the target you aim at. Switching to a poorer target than the current
> one can cut the network, and so your own SSH session, with no way back. On a
> machine whose console you do not have, only switch to a target that contains
> everything you depend on.

`set-default` changes nothing to the current target: `graphical.target` is
still inactive. `isolate` switches now, without writing anything on disk:

```bash
sudo systemctl isolate graphical.target
systemctl is-active graphical.target
runlevel
```

```text
active
3 5
```

What do the two values of `runlevel` mean?

**Answer:** the previous level is `3`, the current one `5`: a switch happened
since boot. After a reboot, the first value would be `N` again.

Not every target accepts being switched to. Try:

```bash
sudo systemctl isolate basic.target
```

```text
Failed to start basic.target: Operation refused, unit may not be isolated.
See system logs and 'systemctl status basic.target' for details.
```

A property of the unit allows or refuses the switch. Its name starts like the
subcommand. Read it with `systemctl show -p <property> basic.target`.

**Answer:** `AllowIsolate`. `systemctl show -p AllowIsolate basic.target`
answers `AllowIsolate=no`.

## 📚 6. Why the graphical target runs without a screen

The lab machine has neither a screen nor a graphical interface, and yet
`graphical.target` is active. Read its dependencies:

```bash
systemctl show -p Requires -p Wants graphical.target
systemctl status display-manager.service
```

```text
Requires=multi-user.target
Wants=systemd-update-utmp-runlevel.service display-manager.service
Unit display-manager.service could not be found.
```

Two different relations:

- **`Requires=`**: a **strong** dependency. If the required unit fails, the
  target fails with it.
- **`Wants=`**: a **weak** dependency. The unit starts if it exists; its absence
  or its failure does not stop the target from being reached.

Why is the graphical target reached without a display manager?

**Answer:** `display-manager.service` is a `Wants=`. Its absence stops nothing.
A graphical default target on a server is therefore not a loud failure: it is
a silently useless setting, that only `get-default` reveals.

## 📚 7. Prove it with a reboot

Setting the link proves nothing: only a real boot proves it is read. Before you
reboot, note the failed units. A service that already failed will still be
failed after the reboot, and you will no longer know what caused it.

```bash
systemctl list-units --failed
```

```text
  UNIT LOAD ACTIVE SUB DESCRIPTION

0 loaded units listed.
```

The reboot cuts your SSH session: you are back on your workstation. First
predict what `runlevel` will answer after the reboot, then run it:

```bash
sudo systemctl reboot
```

```text
The system will reboot now!

Connection to 10.10.30.11 closed by remote host.
Connection to 10.10.30.11 closed.
```

Wait about fifteen seconds, then, from your workstation, enter the machine
again. If the connection is refused, wait a little longer:

```bash
dsoxlab ssh alma-rhcsa-1
runlevel
systemctl is-system-running
```

```text
N 5
running
```

**Answer:** `N 5`. No previous level: this is a boot, not a switch, and the
machine booted straight into the graphical target, the one of exercise 4.
`running` says that no unit failed.

## 📚 8. Rescue and emergency, without triggering them

Two troubleshooting targets exist:

| Target | What it requires | State reached |
|---|---|---|
| `rescue.target` | `rescue.service` and `sysinit.target` | initialisation done, local filesystems mounted, a root shell, no application services and no network |
| `emergency.target` | `emergency.service` | a root shell, no other filesystem mounted, no service; the root filesystem may be read-only |

Read the unit of the rescue shell. In the `[Service]` section, one line decides
where keystrokes come from:

```bash
systemctl cat rescue.service
```

```text
[Service]
Environment=HOME=/root
WorkingDirectory=-/root
ExecStartPre=-plymouth --wait quit
ExecStart=-/usr/lib/systemd/systemd-sulogin-shell rescue
Type=idle
StandardInput=tty-force
```

Which line ties the rescue shell to a terminal, and why would a switch to
`rescue.target` started over SSH lock you out?

**Answer:** `StandardInput=tty-force`: the shell waits for a physical console.
And the target has neither network nor `sshd`: the switch would cut your
session, and the shell would wait for you on a console where nobody sits.

Both shells go through `sulogin` (the `ExecStart` line), which asks for the
root password. If the root account is locked, which is common on a cloud
image, it refuses the shell with the message
`Cannot open access to console, the root account is locked.`

You reach these targets through the boot loader: at the GRUB menu, press `e`,
add `systemd.unit=rescue.target` at the end of the `linux` line, then
`Ctrl+X`. This parameter only applies to that boot: it does not touch the
`default.target` link. Never set `rescue.target`, `emergency.target` or
`poweroff.target` as the **default** target of a remote machine: you would not
see it again.

## 📚 9. Clean up and open the challenge

Go back to your workstation, then reset the lab:

```bash
exit
dsoxlab clean l3-boot-target
dsoxlab run l3-boot-target
```

The machine starts again in the state the challenge describes.

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, to run from your workstation). When
you are done, go back to your workstation with `exit`, then click **4 Check**
in the learning workspace, or run `dsoxlab check l3-boot-target`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `Unit … does not exist` | misspelled name, or missing `.target` suffix | `systemctl list-unit-files --type=target` gives the exact name |
| `Operation refused, unit may not be isolated` | the target does not allow the switch | read `AllowIsolate` with `systemctl show -p` |
| `dsoxlab ssh` refused right after a reboot | the machine has not finished booting | wait a few seconds, then try again |
| The session drops after a switch | the target has neither network nor `sshd` | only the console brings you back: avoid it remotely |
| The target changes at boot without you doing anything | a `systemd.unit=` lingers in the kernel parameters | `cat /proc/cmdline`, then the GRUB configuration |
