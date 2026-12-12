# Add a persistent kernel parameter

At boot, the kernel receives a line of parameters: where to find the root
filesystem, which console to write to, what to do on failure. This line is not
written in a single place. This course has you find what produces it, change
it in three different ways, and see which one really counts.

The course works with `audit=1`, which turns kernel auditing on from the start,
and `rd.timeout=30`, the delay in seconds the boot waits for its disks. The
challenge is about `panic=10`: do not touch it during the course.

Related page: [Kernel boot parameters](https://www.stephane-robert.info/en/docs/linux/operate/kernel-boot-parameters/).

> **One mistake can make the machine unbootable.** A parameter line without
> `root=` or without `ro` leaves the kernel without a root filesystem. The
> course has you read the line again before every reboot: never skip that
> step.

## 🔧 Before you start

The course starts from a machine whose command line nobody has touched. If the
lab is already started, in the learning workspace for instance, bring it back
to that state from your workstation:

```bash
dsoxlab clean l3-grub-kernel-args
```

The terminal stays on your workstation.

## 📚 1. Where to type, and how to come back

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
**there**: a `sudo grubby` typed on your workstation would change its own boot.

Keep a way back. Copy the current boot line to a file in your folder, and back
up the file you are going to change:

```bash
cat /proc/cmdline > ~/cmdline-depart.txt
sudo cp /etc/default/grub /root/grub.bak
```

`/proc/cmdline` is the line the kernel received at this boot. You read it, you
never edit it. Now read what the next boot will use:

```bash
sudo grubby --info=DEFAULT
```

```text
index=0
kernel="/boot/vmlinuz-6.12.0-264.24.1.el10_3.x86_64"
args="ro console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0"
root="UUID=128f6b47-dbb9-4656-bf00-21d3d9cfb2c4"
initrd="/boot/initramfs-6.12.0-264.24.1.el10_3.x86_64.img $tuned_initrd"
title="AlmaLinux (6.12.0-264.24.1.el10_3.x86_64) 10.3 (Mauve Lion)"
id="1a5f28aa79404928bb278ba8e6c59184-6.12.0-264.24.1.el10_3.x86_64"
```

Your kernel and your `UUID` will have other values. Is `panic=10` in `args`?

**Answer:** no. The challenge will ask you to set it; the course does not touch
it.

## 📚 2. What produces /proc/cmdline

Each installed kernel has its **boot entry**, a small file in
`/boot/loader/entries`. The folder is only readable by root:

```bash
sudo ls /boot/loader/entries/
```

```text
1a5f28aa79404928bb278ba8e6c59184-6.12.0-264.24.1.el10_3.x86_64.conf
```

How many kernels are installed? Print this file with `sudo cat`, copying its
name from your output, then look for the line that looks like `/proc/cmdline`.

**Answer:** a single kernel, a single entry. The `options` line becomes
`/proc/cmdline`:

```text
options root=UUID=128f6b47-dbb9-4656-bf00-21d3d9cfb2c4 ro console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0
```

The `initrd` line carries `$tuned_initrd`, a variable that the `tuned` service
fills: do not remove it.

The boot menu itself lives in a `grub.cfg` file. Predict: how many will the
following command find?

```bash
sudo find /boot -name grub.cfg
```

```text
/boot/efi/EFI/almalinux/grub.cfg
/boot/grub2/grub.cfg
```

Two. The machine boots in UEFI: `ls -d /sys/firmware/efi` answers
`/sys/firmware/efi`. The file in `/boot/efi` only loads the real one,
`/boot/grub2/grub.cfg`. Remember the rule: locate `grub.cfg` with `find` before
you regenerate it, do not guess its path.

## 📚 3. Change /etc/default/grub alone

`/etc/default/grub` holds `GRUB_CMDLINE_LINUX`, the list of parameters to put
in the menu. Open it in `vi`:

```bash
sudo vi /etc/default/grub
```

On the `GRUB_CMDLINE_LINUX` line, add ` audit=1` just before the closing
quote, then save. Read it again:

```bash
grep GRUB_CMDLINE_LINUX /etc/default/grub
```

```text
GRUB_CMDLINE_LINUX="console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0 audit=1"
```

**Before you reboot, always check** that the boot entry carries `root=` and
`ro`. Read `args` and `root` in `sudo grubby --info=ALL`.

Predict: will `audit=1` be in `/proc/cmdline` after the reboot? Then reboot.
The session closes, and you are back on your workstation:

```bash
sudo systemctl reboot
```

```text
Connection to 10.10.30.11 closed by remote host.
```

Wait about thirty seconds, then enter the machine again and read the line it
received:

```bash
dsoxlab ssh alma-rhcsa-1
cat /proc/cmdline
```

```text
BOOT_IMAGE=(hd0,gpt3)/vmlinuz-6.12.0-264.24.1.el10_3.x86_64 root=UUID=128f6b47-dbb9-4656-bf00-21d3d9cfb2c4 ro console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0
```

**Answer:** no. Nobody reads `/etc/default/grub` at boot: it is an input file,
for a tool you have to run.

## 📚 4. Regenerating the menu is not enough

The tool that reads `/etc/default/grub` is `grub2-mkconfig`. Run it on the real
`grub.cfg`, the one of exercise 2:

```bash
sudo grub2-mkconfig -o /boot/grub2/grub.cfg
```

```text
Generating grub configuration file ...
Adding boot menu entry for UEFI Firmware Settings ...
done
```

Predict: is `audit=1` now in the boot entry? Check without rebooting, with
`sudo grubby --info=DEFAULT`, then read a third file:

```bash
cat /etc/kernel/cmdline
```

```text
root=UUID=128f6b47-dbb9-4656-bf00-21d3d9cfb2c4 ro console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0
```

**Answer:** no, neither in the entry nor in `/etc/kernel/cmdline`. On this
system, each entry keeps its own `options` line, and that is what GRUB reads:
regenerating the menu does not rewrite it. `/etc/kernel/cmdline` is the
template that kernels installed later receive. No reboot is needed to see it:
the `options` line is exactly what the next boot will use.

## 📚 5. grubby on every kernel

`grubby` changes the boot entries. The `ALL` target aims at every installed
kernel:

```bash
sudo grubby --update-kernel=ALL --args=audit=1
```

`audit=1` is already in `GRUB_CMDLINE_LINUX` since exercise 3. Will it appear
twice? Read the line again with `grep`, then `/etc/kernel/cmdline` with `cat`.

**Answer:** no duplicate. And `/etc/kernel/cmdline` now carries `audit=1`: with
the `ALL` target, `grubby` writes the three places, the entry,
`GRUB_CMDLINE_LINUX` and `/etc/kernel/cmdline`.

Before you reboot, run the check of exercise 3 yourself. Then reboot, wait,
enter the machine again and read `/proc/cmdline`: `audit=1` is at the end of
the line. Finally read what the kernel said about its command line at this
boot:

```bash
sudo journalctl -k -b -o cat --grep="Unknown kernel"
```

```text
Unknown kernel command line parameters "BOOT_IMAGE=(hd0,gpt3)/vmlinuz-6.12.0-264.24.1.el10_3.x86_64 biosdevname=0", will be passed to user space.
```

Is `audit=1` in this line?

**Answer:** no. The kernel recognised and consumed it. A misspelled parameter
would end up in this list: it is the first place to look when a setting seems
ignored.

## 📚 6. A single kernel

Add `rd.timeout=30` to the default kernel only. The `DEFAULT` target replaces
`ALL`: compose the command.

Predict: will `GRUB_CMDLINE_LINUX` change? Check with `grep`, then read
`sudo grubby --info=DEFAULT`.

**Answer:** `sudo grubby --update-kernel=DEFAULT --args=rd.timeout=30`.
`GRUB_CMDLINE_LINUX` does not change, and `args` ends with
`audit=1 rd.timeout=30`. Only the targeted entry changes, and neither the
template of `/etc/default/grub` nor the one of future kernels. Hence the rule:
after a `grubby`, always read the three places again.

A target that matches no kernel is refused, and nothing is changed:

```text
The param /boot/vmlinuz-0.0.0-absent is incorrect
```

## 📚 7. Remove everywhere

Remove `rd.timeout=30` from the default kernel, then `audit=1` from every
kernel. The option that removes has the opposite name of `--args`: find it in
`grubby --help`, and keep the same target as for adding. Then read both
templates again:

```bash
grep -c audit=1 /etc/default/grub /etc/kernel/cmdline
```

```text
/etc/default/grub:0
/etc/kernel/cmdline:0
```

**Answer:** `--remove-args`, with `DEFAULT` for `rd.timeout=30` and `ALL` for
`audit=1`. Both counts are 0, and `sudo grubby --info=ALL` shows an `args`
line back to the one of exercise 1.

## 📚 8. Go back to the start and open the challenge

Put back the file you saved in exercise 1, run the pre-reboot check, then
reboot:

```bash
sudo cp /root/grub.bak /etc/default/grub
sudo grubby --info=ALL
sudo systemctl reboot
```

Enter the machine again, then compare the starting line with the line received
at this boot:

```bash
dsoxlab ssh alma-rhcsa-1
cat ~/cmdline-depart.txt
cat /proc/cmdline
```

Are both lines identical?

**Answer:** yes. If they differed, `sudo grubby --info=ALL` would show the
entry that stayed changed.

Remove both backups, go back to your workstation, then reset the lab:

```bash
rm ~/cmdline-depart.txt
sudo rm /root/grub.bak
exit
dsoxlab clean l3-grub-kernel-args
dsoxlab run l3-grub-kernel-args
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, to run from your workstation). When
you are done, go back to your workstation with `exit`, then click **4 Validate**
in the learning workspace, or run `dsoxlab check l3-grub-kernel-args`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| The parameter is not in `/proc/cmdline` after a reboot | only `/etc/default/grub` was changed | `sudo grubby --info=ALL`: does the entry carry the parameter? |
| `The param … is incorrect` | the `--update-kernel` target matches no kernel | aim at `ALL` or `DEFAULT`, or read the path in `sudo grubby --info=ALL` |
| `grep: /boot/loader/entries/*.conf: No such file or directory` | the wildcard is expanded by your shell, which cannot read the folder | `sudo grubby --info=ALL` reads the entries for you |
| The kernel seems to ignore the setting | misspelled parameter | `sudo journalctl -k -b -o cat --grep="Unknown kernel"` lists it |
| The machine does not come back after two minutes | an entry lost `root=` or `ro` | only the VM console can repair it: always read before rebooting |
