# Turn a program into a managed service

## The situation

On `alma-rhcsa-1.lab`, a developer has just copied their program
`/usr/local/bin/labapp.sh` over from their workstation. Today someone starts
it by hand in a terminal, and it stops as soon as it crashes or the machine
reboots. It has to become a real systemd service.

Related lesson:
https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/systemd/services/

## What you have to do

On `alma-rhcsa-1.lab`, a `labapp.service` service that:

1. is running, and its main process runs `/usr/local/bin/labapp.sh`;
2. is enabled at machine boot;
3. gets back up on its own when its main process dies. The check kills it to
   make sure;
4. has run since a **reboot** of the machine done after the lab was prepared.

## Constraints

- Do not change the content of `/usr/local/bin/labapp.sh`.
- The reboot cuts your SSH session. Wait about thirty seconds, then reconnect
  from your workstation with `dsoxlab ssh alma-rhcsa-1`.
- The check reads the state of the machine, not the commands you typed.

## Check

From your workstation:

```bash
dsoxlab check l3-service-create-unit
```

Stuck? `dsoxlab hint l3-service-create-unit` gives a hint, which costs points.
