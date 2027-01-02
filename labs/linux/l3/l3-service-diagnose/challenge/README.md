# The demo-crashloop service

## The situation

Since last night's deployment, the `demo-crashloop` service has been
restarting in a loop. The program is deliberately simple: it reads its
configuration, then keeps running without doing anything else. No code
change was shipped.

Find out why it stops, fix the cause, and make sure it also runs after the
machine reboots.

## What you have to do

### Mission

Open a session on the lab machine, as in the course:

```bash
dsoxlab ssh alma-rhcsa-1
```

On Ubuntu (`--target ubuntu`), the machine is called `ubuntu-lfcs-1`.
Diagnose and fix directly on the machine: there is no script to write.

### Goal (expected state)

- `demo-crashloop` is active, and stable: it no longer restarts in a loop.
- It starts with the machine.
- Its configuration file belongs to root, and only root can change it.

### Constraints

- Change neither the program nor its systemd unit: the fault is not there.
- Do not disable SELinux or the firewall to silence a problem.

## Check your work

From your workstation, not from the lab machine:

```bash
dsoxlab check l3-service-diagnose
```

On Ubuntu, add `--target ubuntu`. Six tests look at the machine:

| Test | What it checks |
|---|---|
| configuration found | the program no longer stops for lack of configuration |
| owner and permissions | it belongs to root, with no write access for the group or others |
| content | it holds the setting the program requires |
| active | the service is active |
| stable | its detailed state (`SubState`) is `running`, not `auto-restart` or `failed` |
| at boot | `systemctl is-enabled` answers `enabled` |

## Start over

```bash
dsoxlab reset l3-service-diagnose
```

The machine goes back to the initial fault.
