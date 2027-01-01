# Schedule a job with cron

cron runs commands at set times, with nobody in front of the screen. The
`crond` daemon reads its tables, and every minute it runs the lines whose
schedule matches. Writing the line is not enough: crond must also read the
file, the command must work with the little environment cron gives it, and
crond must come back when the machine restarts.

The course works with the `veille` account and the
`/usr/local/sbin/inventaire` script, which the lab setup put in place. The
challenge is about the `rapport` account and the `report.sh` script: leave them
alone during the course.

Related page: [Scheduling tasks with cron](https://www.stephane-robert.info/en/docs/linux/operate/scheduling/cron/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your workstation:

```bash
dsoxlab run l3-scheduling-cron
```

Either way, the terminal stays on your workstation.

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

## 📚 2. The daemon first

Without `crond`, a perfect table runs nothing. Two questions: is it running
now, and will it start again with the machine?

```bash
systemctl is-active crond
systemctl is-enabled crond
```

```text
active
disabled
```

`active`: crond is running right now. `disabled`: it will not start at the
next boot. On this machine, jobs would run until the first restart, then none
at all.

Enable crond at boot, then read both states again:

```bash
sudo systemctl enable crond
systemctl is-enabled crond
systemctl is-active crond
```

```text
Created symlink '/etc/systemd/system/multi-user.target.wants/crond.service' → '/usr/lib/systemd/system/crond.service'.
enabled
active
```

`enable` creates a link in `multi-user.target.wants/`. systemd follows that
link at boot. `enable` does not start the service: on a stopped crond,
`is-active` would still answer `inactive`. To start and enable in one go, add
`--now`: `sudo systemctl enable --now crond`.

## 📚 3. Read a cron line

A line starts with five time fields, then comes the command:

| Field | Values | Example `30 6 * * 1-5` |
|---|---|---|
| minute | 0 to 59 | `30` |
| hour | 0 to 23 | `6` |
| day of month | 1 to 31 | `*`: all |
| month | 1 to 12 | `*`: all |
| day of week | 0 to 7 (0 and 7: Sunday) | `1-5`: Monday to Friday |

`*` means "every value". In the minute field, `*/10` means "every ten
minutes". The example reads: at 06:30, Monday to Friday.

Your turn: write the five fields for "every Saturday at 04:15", then for
"every 10 minutes".

**Answer:**

```text
15 4 * * 6
*/10 * * * *
```

The `crontab` command, which installs an account's table, checks the syntax
before installing. Give it a line with four time fields:

```bash
echo "* * * * /bin/true" | crontab -
```

```text
"-":1: bad day-of-week
Invalid crontab file, can't install.
```

A field is missing: `/bin/true` is read as the day of week. Predict the answer
for `0 25 * * * /bin/true`.

**Answer:**

```text
"-":1: bad hour
Invalid crontab file, can't install.
```

A cron line lives in one of two places, and its shape changes from one to the
other:

| Where | Who writes it | Fields before the command |
|---|---|---|
| an account's table (`crontab -e`, file under `/var/spool/cron/`) | the account itself | 5 time fields |
| a file in `/etc/cron.d/` | root | 5 time fields, **then the account** that runs the command |

A file in `/etc/cron.d` therefore states which account runs each line. That is
what you use for a system job. The `veille` account has no table of its own:

```bash
sudo crontab -l -u veille
```

```text
no crontab for veille
```

## 📚 4. The course script

Read the script, and the tool it calls:

```bash
cat /usr/local/sbin/inventaire
cat /usr/local/sbin/horodatage
```

```text
#!/bin/bash
echo "$(horodatage) inventaire lancé" >> /var/tmp/atelier/battement.log
```

```text
#!/bin/bash
date +%H:%M:%S
```

Run it as `veille`, with its login session (`-i`), then read the file it
fills:

```bash
sudo -iu veille /usr/local/sbin/inventaire
cat /var/tmp/atelier/battement.log
```

```text
10:34:07 inventaire lancé
```

Your time will differ. By hand, the script works. Empty the file before moving
on to cron:

```bash
sudo rm /var/tmp/atelier/battement.log
```

## 📚 5. Schedule in /etc/cron.d

Create a file that runs the script **every minute**, as `veille`. Every minute
is only for the time of the check: you put back the real schedule once the
proof is made.

```bash
echo '* * * * * veille /usr/local/sbin/inventaire' | sudo tee /etc/cron.d/atelier
stat -c '%a %U:%G %n' /etc/cron.d/atelier
```

```text
* * * * * veille /usr/local/sbin/inventaire
```

```text
644 root:root /etc/cron.d/atelier
```

Wait two minutes. Predict what `/var/tmp/atelier/battement.log` will contain.

```bash
cat /var/tmp/atelier/battement.log
```

**Answer:**

```text
 inventaire lancé
 inventaire lancé
```

The job did start twice, but the time is missing. The crond journal says why:

```bash
sudo journalctl _COMM=crond -n 3 -o cat
```

```text
(veille) CMD (/usr/local/sbin/inventaire)
(veille) CMDOUT (/usr/local/sbin/inventaire: line 2: horodatage: command not found)
(veille) CMDEND (/usr/local/sbin/inventaire)
```

`CMD`: crond started the command. `CMDOUT`: what it printed, which nobody
reads. `CMDEND`: it has finished. The script ran, but `horodatage` was not
found.

The filter matters. `journalctl -u crond` only shows the daemon's own
messages, such as `RELOAD`; no `CMD` line appears there. Use `_COMM=crond`, or
the `/var/log/cron` file, which holds the same lines.

## 📚 6. The cron environment

Have cron itself write its environment:

```bash
echo '* * * * * veille /usr/bin/env > /var/tmp/atelier/env-cron.txt' | sudo tee /etc/cron.d/atelier-env
```

One minute later, an excerpt:

```bash
cat /var/tmp/atelier/env-cron.txt
```

```text
SHELL=/bin/sh
HOME=/home/veille
USER=veille
PATH=/usr/bin:/bin:/usr/sbin:/sbin
```

Compare with the `PATH` of `veille`'s login session:

```bash
sudo -iu veille printenv PATH
```

```text
/home/veille/.local/bin:/home/veille/bin:/sbin:/bin:/usr/sbin:/usr/bin:/usr/local/sbin
```

The cron `PATH` has neither `/usr/local/sbin` nor `/usr/local/bin`, which is
exactly where home-made scripts go. By hand, `horodatage` was found; under
cron, it is not. Remove the test file:

```bash
sudo rm /etc/cron.d/atelier-env
```

Waiting a minute for each try is slow. You can run the command **the way cron
will run it**: `env -i` starts from an empty environment, and you give it only
the cron `PATH`.

```bash
sudo -u veille env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin /bin/sh -c /usr/local/sbin/inventaire
```

```text
/usr/local/sbin/inventaire: line 2: horodatage: command not found
```

Same error as in the journal, without waiting. Your turn: predict what the
same command gives with the bare name, `inventaire`, instead of the full path.

**Answer:**

```text
/bin/sh: line 1: inventaire: command not found
```

First rule: in a cron line, the command is written with its **full path**.
Here that is not enough, because the script itself calls `horodatage` without
a path. When you cannot change the script, you give the cron file a `PATH`, on
a line of its own, at the top:

```text
PATH=/usr/local/sbin:/usr/bin:/bin
* * * * * veille /usr/local/sbin/inventaire
```

Your turn: first check with `env -i` that this `PATH` is enough, then rewrite
`/etc/cron.d/atelier` with these two lines.

**Answer:**

```bash
sudo -u veille env -i PATH=/usr/local/sbin:/usr/bin:/bin /bin/sh -c /usr/local/sbin/inventaire
echo $?
printf 'PATH=/usr/local/sbin:/usr/bin:/bin\n* * * * * veille /usr/local/sbin/inventaire\n' | sudo tee /etc/cron.d/atelier
```

The test command prints nothing and returns `0`. One minute later:

```bash
tail -3 /var/tmp/atelier/battement.log
sudo journalctl _COMM=crond -n 3 -o cat
```

```text
 inventaire lancé
10:37:06 inventaire lancé
10:38:02 inventaire lancé
```

```text
(*system*) RELOAD (/etc/cron.d/atelier)
(veille) CMD (/usr/local/sbin/inventaire)
(veille) CMDEND (/usr/local/sbin/inventaire)
```

The 10:37:06 line comes from your test, the 10:38:02 one from cron. No more
`CMDOUT`: the script prints no error any more. `RELOAD` shows that crond saw
the file change, without a restart.

## 📚 7. The files crond refuses

A common habit is to make everything you write executable. Do it to the cron
file, then predict what happens to the job:

```bash
sudo chmod 755 /etc/cron.d/atelier
```

Wait two minutes, then:

```bash
tail -2 /var/tmp/atelier/battement.log
sudo journalctl _COMM=crond --since "-3min" -o cat
```

**Answer:** `battement.log` stops growing, and the journal says why. Excerpt:

```text
(root) BAD FILE MODE (/etc/cron.d/atelier)
```

crond ignores a file in `/etc/cron.d` that users other than root could
change, or that is executable. This message also shows with
`journalctl -u crond`. Here is what crond does with each case, tried one by
one:

| File in `/etc/cron.d` | Result |
|---|---|
| owned by root, mode `644`, `640`, `600` or `444` | read and run |
| mode `664`, `646`, `744` or `755` | ignored, `BAD FILE MODE` |
| owned by another account, mode `644` | ignored, `WRONG FILE OWNER` |

Your turn: give the file a mode crond accepts, and check that the job starts
again.

**Answer:**

```bash
sudo chmod 644 /etc/cron.d/atelier
```

Two minutes later, `battement.log` has two more lines, and the journal shows
`CMD` and `CMDEND` pairs again.

## 📚 8. The % sign in a cron line

In a cron line, `%` means "end of the command". What follows goes to standard
input. Compare these two lines, to be placed in `/etc/cron.d/atelier-date`.

Open the file with `sudo vi /etc/cron.d/atelier-date` and write these two lines
in it. Do not use `printf` here: it also interprets the `%` sign.

```text
* * * * * veille /bin/date +%F >> /var/tmp/atelier/brut.log
* * * * * veille /bin/date +\%F >> /var/tmp/atelier/echappe.log
```

One minute later, an excerpt of the journal:

```text
(veille) CMD (/bin/date +%F >> /var/tmp/atelier/echappe.log)
(veille) CMD (/bin/date +)
```

The first command is cut at the `%`: the redirection went with it, and
`brut.log` is never created. The second one, written `\%`, fills
`echappe.log` with today's date. In a cron file, write **every** `%` as `\%`.

## 📚 9. Clean up and open the challenge

Remove the course cron files, then check that only the system one is left:

```bash
sudo rm -f /etc/cron.d/atelier /etc/cron.d/atelier-date
ls /etc/cron.d/
sudo rm /var/tmp/atelier/*
```

```text
0hourly
```

A forgotten job that runs every minute is a bad thing to leave on a server:
do not skip this check.

Go back to your workstation, then reset the lab:

```bash
exit
dsoxlab clean l3-scheduling-cron
dsoxlab run l3-scheduling-cron
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your workstation). When you
are done, go back to your workstation with `exit`, then click **4 Check** in
the learning workspace, or run `dsoxlab check l3-scheduling-cron`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| no `CMD` line in the journal | crond stopped, or file ignored | `systemctl is-active crond`, then look for `BAD FILE MODE` in the journal |
| `journalctl -u crond` shows no `CMD` | wrong filter | `journalctl _COMM=crond`, or `/var/log/cron` |
| `Invalid crontab file, can't install.` | fewer than five time fields, or a value out of range | read the five fields again |
| `command not found` in a `CMDOUT` line | the cron `PATH` is short | full path in the line, or a `PATH=` line at the top of the file |
| the job works by hand, not under cron | different environment | test with `env -i` and the cron `PATH` |
| the command is cut in `CMD (...)` | an unescaped `%` | write `\%` |
| `BAD FILE MODE` or `WRONG FILE OWNER` | mode or owner of the cron file | `chown root:root` and `chmod 644` |
| nothing any more after a reboot | crond is not enabled at boot | `sudo systemctl enable --now crond` |
