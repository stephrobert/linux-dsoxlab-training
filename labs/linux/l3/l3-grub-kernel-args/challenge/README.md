# Finish a change of the kernel command line

## The situation

On `alma-rhcsa-1.lab`, someone was supposed to make the machine reboot ten
seconds after a *kernel panic*, with the kernel parameter `panic=10`. They
stopped halfway: a typo in one file, nothing elsewhere. They also left
`audit=0`, which switches kernel auditing off, and has no business on this
server.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/operate/kernel-boot-parameters/

## What is asked

On `alma-rhcsa-1.lab`, the kernel command line lives in three places. In each
of them:

1. Every boot entry carries `panic=10`, exactly, and keeps `root=` and `ro`.
2. `GRUB_CMDLINE_LINUX`, in `/etc/default/grub`, carries `panic=10`, and no
   other value of `panic`.
3. `/etc/kernel/cmdline`, the template of kernels installed later, carries
   `panic=10`.
4. `audit=0` no longer appears in any of the three.

## Constraints

- A boot entry without `root=` or without `ro` makes the machine unbootable:
  read the three places again before you leave the session.
- No reboot is asked. If you reboot anyway, wait about thirty seconds, then
  connect again from your workstation with `dsoxlab ssh alma-rhcsa-1`.
- The validation reads the three places, not the commands you typed.

## Validation

From your workstation:

```bash
dsoxlab check l3-grub-kernel-args
```

Stuck? `dsoxlab hint l3-grub-kernel-args` gives a hint, which costs points.
