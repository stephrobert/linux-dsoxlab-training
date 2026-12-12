# Create a systemd service

A program started by hand in a terminal stops when it crashes, when the
terminal is closed or when the machine reboots. A systemd **unit** (a
`.service` file) tells systemd how to start that program, what to do if it
dies, and when to start it during boot. This course has you write a unit for a
small program, start it, enable it at boot, bring it down, have it get back up,
then prove it with a reboot.

Related page: [systemd services](https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/systemd/services/).

## 🔧 Before you start

This course creates a `horodateur` service on the lab machine, then reboots
it. If the lab is already running, in the training workspace for example,
reset it from your workstation:

```bash
dsoxlab clean l3-service-create-unit
```

The terminal stays on your workstation.

## 📚 1. Where to type

First note the name of your workstation:

```bash
hostname
```

Then log in to the lab machine and note its name:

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

Ask systemd whether it knows a `horodateur` service:

```bash
systemctl status horodateur
```

```text
Unit horodateur.service could not be found.
```

The name you typed has no suffix. Which one did systemd add?

**Answer:** `.service`. Without a suffix, `systemctl` assumes a service. The
other unit types (`.timer`, `.target`, `.mount`) are named in full.

## 📚 2. The program first

A unit only starts a program. If the program does not start by hand, it will
not start under systemd either. Create the script with `vi`:

```bash
sudo vi /usr/local/bin/horodateur.sh
```

Type this content, then save and quit with `:wq`:

```bash
#!/bin/bash
echo "horodateur demarre, PID $$"
while true; do
  echo "tic $(date +%T)"
  sleep 5
done
```

Run it by its full path:

```bash
/usr/local/bin/horodateur.sh
```

```text
-bash: /usr/local/bin/horodateur.sh: Permission denied
```

The file exists and you are allowed to read it. What is it missing? Check with
`ls -l`.

```text
-rw-r--r--. 1 root root 101 Dec 12 17:34 /usr/local/bin/horodateur.sh
```

**Answer:** the execute bit. There is no `x` in `rw-r--r--`. A file created by
an editor is never executable. The same happens to a script copied from
another workstation. Set mode `0755` with `chmod`, check with `ls -l`, then run
the script again:

```text
-rwxr-xr-x. 1 root root 101 Dec 12 17:34 /usr/local/bin/horodateur.sh
```

```text
horodateur demarre, PID 1972
tic 17:34:30
tic 17:34:35
```

The program stays in the foreground and writes a line every five seconds.
Stop it with `Ctrl+C`.

## 📚 3. Write the unit

Administrator units live in `/etc/systemd/system/`. Those in
`/usr/lib/systemd/system/` belong to packages and are rewritten at every
update: leave them alone. Create the unit:

```bash
sudo vi /etc/systemd/system/horodateur.service
```

```ini
[Unit]
Description=Horodateur de demonstration

[Service]
Type=exec
ExecStart=/usr/local/bin/horodateur.sh

[Install]
WantedBy=multi-user.target
```

Three sections, three questions. `[Unit]` says what the service is.
`[Service]` says which process to start and how systemd knows it has started:
with `Type=exec`, the service counts as started once the program has actually
been executed. `[Install]` says which target to attach it to when it is
enabled at boot.

Before running the next command, predict what it will say on the `Active:`
line.

```bash
systemctl status horodateur
```

```text
○ horodateur.service - Horodateur de demonstration
     Loaded: loaded (/etc/systemd/system/horodateur.service; disabled; preset: disabled)
     Active: inactive (dead)
```

**Answer:** `inactive (dead)`. Writing the file starts nothing. The `Loaded:`
line says two things: which file systemd loaded, and `disabled`, meaning not
enabled at boot.

## 📚 4. Start it, then enable it at boot

Start the service with `sudo systemctl start horodateur`, then ask systemd two
questions:

```bash
systemctl is-active horodateur
systemctl is-enabled horodateur
```

```text
active
disabled
```

The service is running. Will it come back at the next boot?

**Answer:** no. `start` acts on now, `enable` on the next boot. They are two
separate actions. Enable it:

```bash
sudo systemctl enable horodateur
```

```text
Created symlink '/etc/systemd/system/multi-user.target.wants/horodateur.service' → '/etc/systemd/system/horodateur.service'.
```

That link **is** the enablement. `enable` reads `WantedBy=multi-user.target` in
the `[Install]` section, then creates a link in that target's `.wants`
directory. At boot, systemd starts everything in that directory. Check the link
with `ls -l`, then run `systemctl is-enabled horodateur` again: the answer is
now `enabled`.

`sudo systemctl enable --now horodateur` does both at once.

Read the full state:

```text
● horodateur.service - Horodateur de demonstration
     Loaded: loaded (/etc/systemd/system/horodateur.service; enabled; preset: disabled)
     Active: active (running) since Sat 2026-12-12 17:34:38 UTC; 2s ago
   Main PID: 2073 (horodateur.sh)
     CGroup: /system.slice/horodateur.service
             ├─2073 /bin/bash /usr/local/bin/horodateur.sh
             └─2075 sleep 5

Dec 12 17:34:38 alma-rhcsa-1.lab horodateur.sh[2073]: horodateur demarre, PID 2073
Dec 12 17:34:38 alma-rhcsa-1.lab horodateur.sh[2073]: tic 17:34:38
```

Where did the `tic` lines the script used to write in the terminal go?

**Answer:** to the journal. A service has no terminal: systemd sends its output
to the journal, which `status` shows at the bottom and
`journalctl -u horodateur` shows in full.

## 📚 5. Bring the service down

A service that has never been brought down has proved nothing. Note the number
of its main process:

```bash
systemctl show -p MainPID --value horodateur
```

```text
2073
```

Kill that process with `sudo kill -9` followed by the number you noted. Wait
two seconds, then ask for the state with `systemctl is-active horodateur`.

Before looking: did the service come back?

```text
failed
```

**Answer:** no. By default, systemd leaves a dead service on the ground.
`systemctl status horodateur` and `sudo journalctl -u horodateur -n 4` say why:

```text
Dec 12 17:34:41 alma-rhcsa-1.lab systemd[1]: horodateur.service: Main process exited, code=killed, status=9/KILL
Dec 12 17:34:41 alma-rhcsa-1.lab systemd[1]: horodateur.service: Failed with result 'signal'.
```

## 📚 6. Get it back up, and reload systemd

The `Restart=` directive decides what happens when the process dies. Open the
unit with `sudo vi`, then add these two lines to the `[Service]` section:

```ini
Restart=on-failure
RestartSec=2s
```

Then ask systemd which policy it applies:

```bash
systemctl show -p Restart --value horodateur
```

```text
no
```

The file says `on-failure`, and systemd says `no`. Why?

**Answer:** systemd works on a copy of the unit kept in memory. It does not
reread the file on its own. Reload it with `sudo systemctl daemon-reload`, then
ask the same question: the answer becomes `on-failure`. Forgetting this reload
means editing a file "with no effect".

Restart the service with `sudo systemctl restart horodateur`, note its
`MainPID`, then kill it as in exercise 5. Wait four seconds, then note the state
and the `MainPID` again:

```text
active
2536
```

The number changed: systemd started a new process. The journal tells the
story, and the line to recognise is `Scheduled restart job`:

```text
Dec 12 17:34:48 alma-rhcsa-1.lab systemd[1]: horodateur.service: Scheduled restart job, restart counter is at 1.
Dec 12 17:34:48 alma-rhcsa-1.lab systemd[1]: Started horodateur.service - Horodateur de demonstration.
```

`systemctl show -p NRestarts --value horodateur` counts these restarts. It says
`1` here.

`on-failure` restarts after a non-zero exit code, a signal or a timeout.
`always` also restarts after a normal exit, which hides a program that stops on
its own for a good reason.

## 📚 7. Change a setting without touching the file

To change a single setting, you do not rewrite the unit: you add a
**drop-in**, a small file that only holds the lines to change. It is the only
clean way to change a unit shipped by a package. `systemctl edit` creates it
for you:

```bash
sudo systemctl edit horodateur
```

The editor opens on an almost empty file. Between the two comment lines shown
at the top, type:

```ini
[Service]
RestartSec=10s
```

Save and quit. `systemctl edit` runs the `daemon-reload` itself. Show the unit
as systemd sees it:

```bash
systemctl cat horodateur
```

```text
# /etc/systemd/system/horodateur.service
[Unit]
Description=Horodateur de demonstration

[Service]
Type=exec
ExecStart=/usr/local/bin/horodateur.sh
Restart=on-failure
RestartSec=2s

[Install]
WantedBy=multi-user.target

# /etc/systemd/system/horodateur.service.d/override.conf
[Service]
RestartSec=10s
```

The main file says `2s`, the drop-in says `10s`. Which one wins? Check with
`systemctl show -p RestartUSec --value horodateur`.

**Answer:** the drop-in. The command says `10s`. systemd reads the main file,
then the drop-ins on top of it. `systemctl status horodateur` shows it on a
`Drop-In:` line.

## 📚 8. Read a startup failure

Remove the execute bit from the script with `sudo chmod 0644`, then restart the
service:

```bash
sudo systemctl restart horodateur
```

```text
Job for horodateur.service failed because the control process exited with error code.
See "systemctl status horodateur.service" and "journalctl -xeu horodateur.service" for details.
```

Read the `Process:` line of `systemctl status horodateur`:

```text
     Active: activating (auto-restart) (Result: exit-code) since Sat 2026-12-12 17:34:54 UTC; 584ms ago
    Process: 2815 ExecStart=/usr/local/bin/horodateur.sh (code=exited, status=203/EXEC)
```

Code `203/EXEC` means systemd could not execute the program: the file is
missing, has no execute bit, or the path has a typo. It is the most common
failure. `activating (auto-restart)` shows that `Restart=on-failure` keeps
trying, every ten seconds now, with no more success.

`systemd-analyze verify` reads a unit the way systemd does, and finds this
kind of mistake before the first start:

```bash
sudo systemd-analyze verify /etc/systemd/system/horodateur.service
```

```text
horodateur.service: Command /usr/local/bin/horodateur.sh is not executable: Permission denied
```

Make the script executable again, run the check again, then restart the
service. What does `systemd-analyze verify` say on a healthy unit?

**Answer:** nothing, with exit code `0`. The service is `active` again.

## 📚 9. Prove it with a reboot

`enabled` is a promise. Only a reboot keeps it or not:

```bash
sudo systemctl reboot
```

The SSH session drops. Wait about fifteen seconds, then reconnect from your
workstation with `dsoxlab ssh alma-rhcsa-1`.

Who started the service this time, you or the boot? Read
`systemctl status horodateur` and `uptime`:

```text
     Active: active (running) since Sat 2026-12-12 17:35:09 UTC; 8s ago
   Main PID: 729 (horodateur.sh)
```

```text
 17:35:18 up 0 min,  1 user,  load average: 0.29, 0.06, 0.02
```

**Answer:** the boot. The machine has been up for less than a minute, and the
service has been active for eight seconds, without anyone starting it. Its low
process number confirms it: it was started early during boot.

Now remove the service. Deleting the file is not enough: the enablement link
survives. In this order:

```bash
sudo systemctl disable --now horodateur
sudo rm -r /etc/systemd/system/horodateur.service.d
sudo rm /etc/systemd/system/horodateur.service /usr/local/bin/horodateur.sh
sudo systemctl daemon-reload
```

```text
Removed '/etc/systemd/system/multi-user.target.wants/horodateur.service'.
```

`systemctl status horodateur` says `Unit horodateur.service could not be found.`
again.

Go back to your workstation, then prepare the challenge:

```bash
exit
dsoxlab run l3-service-create-unit
```

## 🎯 The challenge

Log in to `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow
the challenge statement (`dsoxlab challenge`, run from your workstation). When
you are done, go back to your workstation with `exit`, then click **4 Check**
in the training workspace, or run `dsoxlab check l3-service-create-unit`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| A change to the unit has no effect | systemd keeps its old copy | `sudo systemctl daemon-reload`, then `restart` |
| `failed` with `status=203/EXEC` | program missing or without execute bit | `ls -l` on the `ExecStart=` path |
| `enable` creates no link, `is-enabled` says `static` | no `[Install]` section | add `WantedBy=multi-user.target`, reload, enable again |
| The service stays down after a crash | no `Restart=` | add `Restart=on-failure` in `[Service]` |
| The service runs but is gone after a reboot | never enabled | `systemctl enable`, then `is-enabled` |
| `dsoxlab ssh` refused right after a reboot | the machine has not finished booting | wait a few seconds, then try again |
