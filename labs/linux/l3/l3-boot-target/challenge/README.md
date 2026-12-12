# A server boots without a graphical interface

## The situation

On `alma-rhcsa-1.lab`, someone left the **graphical** boot target as the
default, and the machine is running in that target right now. A server without
a screen has no business there: it must boot and run in multi-user mode, with
networking and services, without a graphical interface.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/operate/reboot-shutdown/

## What is asked

On `alma-rhcsa-1.lab`:

1. The next boot happens in `multi-user.target`.
2. The machine no longer runs in the graphical target.
3. The proof is a **reboot**: the machine has rebooted since the lab was
   prepared.
4. After that reboot, it booted straight into `multi-user.target`, and no unit
   has failed.

## Constraints

- The reboot cuts your SSH session. Wait about fifteen seconds, then connect
  again from your workstation with `dsoxlab ssh alma-rhcsa-1`.
- The validation reads the state of the machine, not the commands you typed.

## Validation

From your workstation:

```bash
dsoxlab check l3-boot-target
```

Stuck? `dsoxlab hint l3-boot-target` gives a hint, which costs points.
