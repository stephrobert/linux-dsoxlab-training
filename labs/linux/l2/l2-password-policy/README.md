# Enforce password aging and complexity policy

A password policy is set in three places, which do not have the same reach:

| Setting | Where | For whom |
|---|---|---|
| durations of an existing account | `/etc/shadow`, through `chage` | that account only |
| default durations | `/etc/login.defs` | accounts created **after** the change |
| complexity | `/etc/security/pwquality.conf` | any password chosen afterwards |

The course works with the `zoe` and `yann` accounts. The challenge is about
`bob`: do not touch it during the course.

Related page: [Manage users and groups](https://www.stephane-robert.info/docs/admin-serveurs/linux/securiser/utilisateurs-groupes/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-password-policy
```

Either way, the terminal stays on your computer.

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

## 📚 2. The durations of an account

Create `zoe`, then read her line of `/etc/shadow`. `cut -d: -f1,4-6` keeps the
name and fields 4 to 6: the minimum age, the maximum age and the warning, in
days.

```bash
sudo useradd -m zoe
sudo getent shadow zoe | cut -d: -f1,4-6
```

```text
zoe:0:99999:7
```

Question: after how many days will `zoe` have to change her password?

**Answer:** 99999 days, so never in practice. A minimum age of 0 also lets her
change her password as many times as she wants, in a row.

`chage` sets these durations: `-M` the maximum age, `-m` the minimum age, `-W`
the warning before expiry. Set 90, 1 and 14, then read again:

```bash
sudo chage -M 90 -m 1 -W 14 zoe
sudo getent shadow zoe | cut -d: -f1,4-6
```

```text
zoe:1:90:14
```

`chage -l` shows the same values in plain words:

```bash
sudo chage -l zoe
```

Excerpt:

```text
Minimum number of days between password change		: 1
Maximum number of days between password change		: 90
Number of days of warning before password expires	: 14
```

Question: what is a minimum age of 1 day for?

**Answer:** without it, a user forced to change her password could change it
several times in a row, until she is back to the old one.

## 📚 3. The system default

Created accounts get their maximum age from `/etc/login.defs`:

```bash
grep ^PASS_MAX_DAYS /etc/login.defs
```

```text
PASS_MAX_DAYS	99999
```

With `sudo vi /etc/login.defs`, set this value to `45`. Then create `yann`.

Predict: which maximum age will `yann` get? And `zoe`?

```bash
sudo useradd -m yann
sudo getent shadow yann | cut -d: -f1,4-6
sudo getent shadow zoe | cut -d: -f1,4-6
```

**Answer:**

```text
yann:0:45:7
```

```text
zoe:1:90:14
```

`yann`, created after the change, gets 45. `zoe` keeps her 90 days:
`login.defs` only serves at creation. An existing account is set with `chage`.

Set `PASS_MAX_DAYS` back to `99999` in `/etc/login.defs`.

## 📚 4. Complexity

`pwscore` reads a password on its input and judges it with the rules of
`/etc/security/pwquality.conf`, those `passwd` applies. Read the minimum length
in place, then try a word that is too short:

```bash
grep minlen /etc/security/pwquality.conf
echo court | pwscore
```

```text
minlen = 6
```

```text
Password quality check failed:
 The password is shorter than 6 characters
```

Predict the answer for an 11-character password mixing the four types of
characters:

```bash
echo Kx9-mQ2_vLp | pwscore
```

**Answer:**

```text
100
```

Accepted, with the best score. Your turn: with `sudo vi`, require at least 12
characters in `/etc/security/pwquality.conf`, then run the same command again,
and try a 12-character password.

**Answer:** `minlen = 12`.

```bash
echo Kx9-mQ2_vLp | pwscore
echo Kx9-mQ2_vLp7 | pwscore
```

```text
Password quality check failed:
 The password is shorter than 12 characters
```

```text
40
```

The 11 characters are refused, the 12 accepted. The score drops, because the
password barely exceeds the minimum any more.

## 📚 5. The fragment trap

Many tools read a directory of fragments where each file adds or replaces a
setting. `pwquality` has one:

```bash
ls /etc/security/pwquality.conf.d/
```

It is empty. Put a fragment there that requires 30 characters:

```bash
echo minlen = 30 | sudo tee /etc/security/pwquality.conf.d/99-demo.conf
```

Predict: does the 12-character password still pass?

```bash
echo Kx9-mQ2_vLp7 | pwscore
```

**Answer:**

```text
40
```

Yes: the fragment is ignored. `man pwquality.conf` says fragments are read
**first**, then the main file, which overwrites what they set. It is the
opposite of `sysctl.d` or systemd, where the fragment wins.

Your turn: with `sudo vi`, comment the `minlen` line of the main file by
adding `#` in front of it, then run the same command again.

**Answer:**

```text
Password quality check failed:
 The password is shorter than 30 characters
```

The fragment was read, it lost the contest. A `minlen` set in a fragment only
counts if the main file has none. An audit that finds a compliant fragment and
a lax main file must conclude that the lax one applies.

Remove the fragment, and put the `minlen = 6` line back, without `#`, in the
main file:

```bash
sudo rm /etc/security/pwquality.conf.d/99-demo.conf
```

## 📚 6. Clean up and open the challenge

Remove the course accounts:

```bash
sudo userdel -r zoe
sudo userdel -r yann
```

Go back to your computer, then reset the lab:

```bash
exit
dsoxlab clean l2-password-policy
dsoxlab run l2-password-policy
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you are
done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-password-policy`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| an existing account keeps 99999 days after a `login.defs` change | `login.defs` only serves at creation | `chage -M` on that account |
| `pwscore` accepts a word shorter than the `minlen` of a fragment | the main file has its own `minlen`, which wins | change `minlen` in `/etc/security/pwquality.conf` |
| `bash: !…: event not found` | a `!` in a command is taken by the bash history | avoid `!` in test passwords, or put them between `'…'` |
