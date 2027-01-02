# Diagnose a systemd service stuck in a restart loop

When a service's program stops as soon as it starts, and the `Restart=`
directive restarts it, the service goes round in circles: start, stop,
restart. Troubleshooting always follows the same order: read the state, read
the journal, find the first error message, fix, then check that the service
runs and that it will start with the machine.

The course uses a practice service, `releve-metriques`. The challenge is
about another service: leave it alone during the course.

Related page: [Troubleshoot a Linux service that fails to start with systemd](https://www.stephane-robert.info/docs/admin-serveurs/linux/depanner/service-ne-demarre-pas/).

## 🔧 Before you start

If you follow this course in the learning space (TUI), the lab is already
running. Otherwise, start it from your workstation:

```bash
dsoxlab run l3-service-diagnose
```

The lab runs on AlmaLinux by default. For Ubuntu, add `--target ubuntu`. The
terminal stays on your workstation: open a session on the lab machine.

```bash
dsoxlab ssh alma-rhcsa-1
```

On Ubuntu, the machine is called `ubuntu-lfcs-1`. Type every command of the
course in that session.

## 📚 1. Start the service and read its state

The lab installed the `releve-metriques` service without starting it.

**Exercise 1.** Start it:

```bash
sudo systemctl start releve-metriques
```

The command prints nothing. Before going further, write down your answer: is
the service running? Then read its state:

```bash
systemctl status releve-metriques
```

<details>
<summary>Answer</summary>

```text
● releve-metriques.service - Releve de metriques (exercices du cours)
     Loaded: loaded (/etc/systemd/system/releve-metriques.service; disabled; preset: disabled)
     Active: activating (auto-restart) (Result: exit-code) since …
    Process: 12584 ExecStart=/usr/local/sbin/releve-metriques (code=exited, status=203/EXEC)
   Main PID: 12584 (code=exited, status=203/EXEC)
```

No, it is not running. `start` does not report the failure: it returns as
soon as systemd has launched the start. Three parts of the `Active:` line and
the lines below say so:

- `activating (auto-restart)`: the program stopped, and systemd waits before
  restarting it;
- `Result: exit-code`: the program exited with an error code;
- `status=203/EXEC`: this is that code.

On Ubuntu, the `Loaded:` line ends with `preset: enabled`. The preset is the
distribution's default setting, not the state of the service.

</details>

**Exercise 2.** Wait about ten seconds and run
`systemctl status releve-metriques` again. What changed?

<details>
<summary>Answer</summary>

```text
× releve-metriques.service - Releve de metriques (exercices du cours)
     Active: failed (Result: exit-code) since …
```

```text
releve-metriques.service: Scheduled restart job, restart counter is at 5.
releve-metriques.service: Start request repeated too quickly.
releve-metriques.service: Failed with result 'exit-code'.
Failed to start releve-metriques.service - Releve de metriques (exercices du cours).
```

The service went to `failed`, and systemd no longer restarts it. By default,
it accepts 5 starts in 10 seconds. Beyond that, it gives up and says so:
`Start request repeated too quickly`.

These lines describe the end of the loop. They say nothing about its cause.

</details>

## 📚 2. Find the first message

The cause is at the start of the journal, not at the end. `journalctl -u`
shows the lines of a single service, and `-b` limits them to the current
boot of the machine:

```bash
sudo journalctl -u releve-metriques -b --no-pager | head -20
```

**Exercise 3.** Read the first lines. Is the `203/EXEC` code produced by the
program, or by systemd?

<details>
<summary>Answer</summary>

On AlmaLinux, the journal names the cause:

```text
releve-metriques.service: Unable to locate executable '/usr/local/sbin/releve-metriques': Permission denied
releve-metriques.service: Failed at step EXEC spawning /usr/local/sbin/releve-metriques: Permission denied
releve-metriques.service: Main process exited, code=exited, status=203/EXEC
```

On Ubuntu 24.04, only the `status=203/EXEC` line appears.

Codes from 200 upwards come from systemd: it could not launch the program.
The program itself never ran. `EXEC` names the step that failed: launching
the file named by `ExecStart=`.

</details>

**Exercise 4.** Find out why systemd cannot launch the program, and fix it.
The program's path is in the `Process:` line of the status.

<details>
<summary>Hint</summary>

Look at the file's permissions:

```bash
ls -l /usr/local/sbin/releve-metriques
```

</details>

<details>
<summary>Answer</summary>

```text
-rw-r--r--. 1 root root 521 … /usr/local/sbin/releve-metriques
```

No `x`: the file is not executable. This is AlmaLinux's
`Permission denied`. A wrong path would give the same `203/EXEC` code, with
`No such file or directory` instead.

```bash
sudo chmod 755 /usr/local/sbin/releve-metriques
```

</details>

## 📚 3. Restart a service that gave up

**Exercise 5.** The service has been `failed` since exercise 2. Before
typing the command, write down your answer: will systemd agree to restart
it, and will the service run?

```bash
sudo systemctl restart releve-metriques
systemctl status releve-metriques
```

<details>
<summary>Answer</summary>

`restart` prints nothing: it is accepted. The service still does not run:

```text
     Active: activating (auto-restart) (Result: exit-code) since …
    Process: 7032 ExecStart=/usr/local/sbin/releve-metriques (code=exited, status=78)
```

The code changed: it is no longer `203`. The `chmod` did fix the first
fault, and the program starts. But it still stops, and a few seconds later
the service goes back to `failed`.

</details>

The limit of 5 starts applies to a 10-second window. During those 10
seconds, systemd refuses any new start. To see it, type
`sudo systemctl start releve-metriques` as soon as the service goes back to
`failed`:

```text
Job for releve-metriques.service failed because the control process exited with error code.
See "systemctl status releve-metriques.service" and "journalctl -xeu releve-metriques.service" for details.
```

The journal says why: `Start request repeated too quickly`. The refusal only
lasts a few seconds: the same `start` is accepted once the window is over.
`sudo systemctl reset-failed releve-metriques` resets the counters without
waiting.

## 📚 4. Count the restarts

`systemctl show` gives one precise value instead of the whole status.
`NRestarts` counts the restarts done by systemd.

**Exercise 6.** Restart the service, then run the `systemctl show` command
three times, a few seconds apart:

```bash
sudo systemctl restart releve-metriques
systemctl show releve-metriques -p NRestarts -p ActiveState -p SubState
```

Is the service fixed?

<details>
<summary>Answer</summary>

```text
NRestarts=0
ActiveState=activating
SubState=auto-restart
```

```text
NRestarts=2
ActiveState=activating
SubState=auto-restart
```

```text
NRestarts=5
ActiveState=failed
SubState=failed
```

No. The counter goes up, then the service goes back to `failed`. A service
that no longer restarts is not necessarily fixed: it may have given up.

</details>

**Exercise 7.** The loop has a new cause. Find the new first error message,
and say who wrote it: systemd or the program.

<details>
<summary>Hint</summary>

The journal now holds a line that does not start with
`releve-metriques.service:`.

</details>

<details>
<summary>Answer</summary>

```text
    Process: 14485 ExecStart=/usr/local/sbin/releve-metriques (code=exited, status=78)
```

```text
erreur: fichier de configuration illisible: /etc/releve-metriques.conf
```

The program's messages are in French: this one says that the configuration
file cannot be read. Code `78` is below 200: the program did start, then
stopped by itself. The error line is its own: it does not carry the
`releve-metriques.service:` prefix of systemd's messages. This time, the
cause is in what the program expects, not in the unit.

</details>

## 📚 5. Fix the configuration

The message names the file, but not its content. The program is a script:
read it.

```bash
cat /usr/local/sbin/releve-metriques
```

**Exercise 8.** Create the expected configuration file, with an interval of
30 seconds. Open it with an editor, for example `sudo vi`. Then restart the
service and check that it runs.

<details>
<summary>Answer</summary>

The script reads the `intervalle` key (French for interval) and rejects a
non-numeric value. The file holds a single line:

```text
intervalle=30
```

```bash
sudo systemctl restart releve-metriques
systemctl is-active releve-metriques
```

```text
active
```

The program writes its first normal line to the journal (every 30 s):

```text
releve toutes les 30 s
```

Look at the file you created too:

```bash
ls -l /etc/releve-metriques.conf
```

```text
-rw-r--r--. 1 root root 14 … /etc/releve-metriques.conf
```

A file created by root with `sudo` belongs to root, with mode `644`: anyone
can read it, only root can change it. That is what you expect from a system
configuration. A `chmod 777` would let any account change the service's
behaviour.

</details>

Here, `restart` was needed because the service was `failed`. As long as a
service is in `activating (auto-restart)`, systemd restarts it by itself
after the pause set by `RestartSec=`: once the cause is fixed, it comes back
without typing anything. `restart` only saves the wait.

## 📚 6. Active is not enabled

**Exercise 9.** The service runs. Will it start after the machine reboots?
Write down your answer, then check:

```bash
systemctl is-enabled releve-metriques
```

<details>
<summary>Answer</summary>

```text
disabled
```

No. `is-active` describes the present moment, `is-enabled` the next boot of
the machine. `enable` creates the missing link:

```bash
sudo systemctl enable releve-metriques
```

```text
Created symlink '/etc/systemd/system/multi-user.target.wants/releve-metriques.service' → '/etc/systemd/system/releve-metriques.service'.
```

The `Loaded:` line of the status now shows `enabled`.
`sudo systemctl enable --now <service>` enables and starts in one command.

</details>

## 📚 7. systemd's other codes

When systemd fails before launching the program, the step name points to the
unit directive to check. Recorded on the same service, with a modified unit:

| Code | Journal message | Directive to check |
|---|---|---|
| `203/EXEC` | `Failed at step EXEC … Permission denied` | permissions of the `ExecStart=` file |
| `203/EXEC` | `Failed at step EXEC … No such file or directory` | path of `ExecStart=` |
| `200/CHDIR` | `Failed at step CHDIR … No such file or directory` | `WorkingDirectory=` |
| `217/USER` | `Failed at step USER … No such process` | `User=` |

On Ubuntu 24.04, only the `status=…` line appears in the journal: the code
is enough to pick the directive.

The journal is not always kept across reboots. On AlmaLinux,
`/var/log/journal` does not exist: the journal lives in memory, and a reboot
erases the messages. Read the journal before rebooting the machine.

## 📚 8. Put the service back

Stop and disable the service, then undo both fixes:

```bash
sudo systemctl disable --now releve-metriques
sudo rm /etc/releve-metriques.conf
sudo chmod 644 /usr/local/sbin/releve-metriques
```

The service is back to its initial state: installed, stopped, with its two
faults. `dsoxlab reset l3-service-diagnose` does the same, but also resets
the challenge.

Type `exit` to leave the lab machine.

## 🎯 The challenge

You can read the state, find the first message, tell a systemd code from a
program code, and make a service last across reboots. Open the mission:

```bash
dsoxlab challenge l3-service-diagnose
```

## Troubleshooting

| Symptom | Likely cause | Check |
|---|---|---|
| `Active: activating (auto-restart)` | the program stops, systemd restarts it | first lines of `journalctl -u <service> -b` |
| `Start request repeated too quickly` | the limit of 5 starts in 10 s is reached | `sudo systemctl reset-failed <service>` |
| `start` or `restart` answers `Job for … failed` in the seconds after the failure | the 10 s window of the limit is not over | wait a few seconds, or `sudo systemctl reset-failed <service>` |
| code below 200 | the program stopped by itself | its own lines in the journal |
| code from 200 upwards | systemd could not launch the program | the named step (`EXEC`, `CHDIR`, `USER`) |
| `journalctl` answers `Hint: You are currently not seeing messages from other users and the system.` | the account may not read the system journal | run it again with `sudo` |
| the modified unit changes nothing | `daemon-reload` forgotten | `sudo systemctl daemon-reload` |
