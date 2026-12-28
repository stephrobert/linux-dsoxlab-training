# Run the nightly report with cron

## The situation

On `alma-rhcsa-1.lab`, the monitoring team delivered
`/usr/local/bin/report.sh`. It appends a line to `/var/log/rapport/report.log`
with the space used on `/`, measured by the `/usr/local/bin/collecte` tool.
The team tried it from its own session, where it works. Nobody has
scheduled it yet.

## What you have to do

1. `/usr/local/bin/report.sh` runs **every day at 02:30**.
2. It runs as the `rapport` account, from a file in `/etc/cron.d`.
3. crond actually reads that file.
4. The job succeeds when **cron** runs it, not only when you run it
   yourself: it writes its line in the report.
5. After the machine reboots, the job still starts.

## Constraints

- `report.sh` and `collecte` belong to the monitoring team: do not change
  them. Whatever needs fixing is fixed in your cron file.
- You cannot wait until 02:30 to check. The course shows how to know in
  advance whether a job will succeed under cron.
- Validation reads the cron files, runs the command the way cron would, and
  reads the state of crond. It does not read the commands you typed.

## Validation

From your workstation:

```bash
dsoxlab check l3-scheduling-cron
```
