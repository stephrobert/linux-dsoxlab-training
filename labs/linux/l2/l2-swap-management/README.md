# Add and manage swap space

Swap is disk space the kernel uses as an extension of memory: when memory
fills up, it moves the least used pages there. It absorbs peaks, but a
machine that swaps all the time becomes slow. A swap file is created,
formatted, enabled, then declared in `/etc/fstab` so that it comes back at
boot. The `vm.swappiness` setting tells the kernel how much to use it.

The course works on `/var/soupape.swap`. The challenge will ask you for
another file, of another size.

Related page: [Manage swap](https://www.stephane-robert.info/en/docs/linux/storage/swap/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-swap-management
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

`dsoxlab` runs on your computer, but the swap is created on the lab machine.
First note the name of your computer:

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
**there**, never on your computer. This machine is disposable: you will change
`/var`, `/etc/fstab` and `/etc/sysctl.d/` on it, and `dsoxlab reset` puts it
back in shape.

## 📚 2. Look before acting

Predict: does this machine already have swap? The kernel sets
`vm.swappiness` to 60 by default: which value will you read?

```bash
swapon --show
free -h
sysctl -n vm.swappiness
```

**Answer:**

`swapon --show` prints nothing: no swap is active, and the `Swap` line of
`free -h` is at `0B`. `vm.swappiness` is `30`, not 60. The `tuned` service
applies a profile suited to virtual machines, which sets that value:

```bash
tuned-adm active
```

```text
Current active profile: virtual-guest
```

## 📚 3. Create the file

`dd` copies blocks from a source to a file. `if=/dev/zero` reads zeros, `of=`
names the file written, `bs=1M` sets blocks of 1 MiB and `count=` their
number. Your turn: complete this for a 64 MiB file.

```text
sudo dd if=/dev/zero of=/var/soupape.swap bs=1M count=___
```

**Answer:**

`count=64`:

```text
64+0 records in
64+0 records out
67108864 bytes (67 MB, 64 MiB) copied, 0.0841985 s, 797 MB/s
```

Look at its permissions:

```bash
ls -l /var/soupape.swap
```

Question: who can read this file?

**Answer:**

Everyone: the line starts with `-rw-r--r--`. The dot after these permissions
marks an SELinux label, unrelated to permissions.

## 📚 4. The formatting that does not refuse

`mkswap` formats a file as swap. Predict: will it refuse this file readable by
everyone?

```bash
sudo mkswap /var/soupape.swap
```

**Answer:**

No. It warns, then formats anyway:

```text
mkswap: /var/soupape.swap: insecure permissions 0644, fix with: chmod 0600 /var/soupape.swap
Setting up swapspace version 1, size = 64 MiB (67104768 bytes)
no label, UUID=33fe2bef-b960-490f-add1-d6176a0ab2f3
```

The UUID differs on your side. Nothing stops the mistake: a swap file holds
memory pages, maybe passwords. Your turn: keep it for root only, then check
with `ls -l`.

**Answer:**

`sudo chmod 0600 /var/soupape.swap`. `ls -l` then shows `-rw-------`.

## 📚 5. Enable, then make it persistent

```bash
sudo swapon /var/soupape.swap
swapon --show
```

```text
NAME              TYPE SIZE USED PRIO
/var/soupape.swap file  64M   0B   -2
```

`free -h` also shows a `Swap` line of about 64 MiB. This swap will go away at
reboot: it must be declared in `/etc/fstab`. First back up this file, which
you are about to change:

```bash
sudo cp -a /etc/fstab /etc/fstab.bak
sudo vi /etc/fstab
```

In `vi`, `o` opens a new line below the cursor, `Esc` then `:wq` and `Enter`
save and quit. An `fstab` line has five fields: the file, the mount point, the
type, the options, then two numbers. Your turn: add the line for
`/var/soupape.swap`. A swap has no mount point.

**Answer:**

```text
/var/soupape.swap none swap sw 0 0
```

`none` stands in for the mount point, `sw` is the usual option of a swap, and
the two `0` turn off backup and boot-time checking.

Check that the line is read: disable the swap, then enable everything `fstab`
declares.

```bash
sudo swapoff /var/soupape.swap
sudo swapon -a
swapon --show
```

`/var/soupape.swap` is active again: the line is right.

## 📚 6. The line with the wrong type

Open `/etc/fstab` again and replace the `swap` type of your line with `swp`.
Then:

```bash
sudo swapoff /var/soupape.swap
sudo swapon -a
```

Predict: does `swapon -a` print an error?

**Answer:**

No, no message at all. But `swapon --show` no longer prints anything: the
line with the wrong type was skipped silently. The absence of an error proves
nothing; the proof is `swapon --show`.

Fix the type back to `swap`, then run `sudo swapon -a` again and check.

## 📚 7. Swappiness, live then lasting

`sysctl` reads and sets kernel parameters. `-w` changes a value right away:

```bash
sudo sysctl -w vm.swappiness=45
sysctl -n vm.swappiness
```

```text
vm.swappiness = 45
45
```

This value will be lost at reboot. A `.conf` file in `/etc/sysctl.d/` sets it
again at each boot. Create `/etc/sysctl.d/90-soupape.conf` with `sudo vi`,
with this single line:

```text
vm.swappiness = 45
```

Your turn: find in `man sysctl` the option that reloads **all** the
configuration files, and run it.

**Answer:**

`--system`:

```bash
sudo sysctl --system
```

The command prints each file read, in order, then the values applied. Your
file is among them:

```text
* Applying /etc/sysctl.d/90-soupape.conf ...
```

Files are read in name order: a file read after yours that set another value
would win.

## 📚 8. Reboot and check

Predict: after a reboot, will the swap be active? Which swappiness will you
read?

```bash
sudo systemctl reboot
```

The connection closes. Wait about fifteen seconds, then go back to the machine
with the command of exercise 1 and check:

```bash
dsoxlab ssh alma-rhcsa-1
swapon --show
sysctl -n vm.swappiness
```

**Answer:**

The swap is active, thanks to the `fstab` line. Swappiness is `45`: at boot,
`tuned` reapplies the files of `/etc/sysctl.d/` after its profile, so your
file wins over the profile's `30`.

## 📚 9. Clean up

Remove everything the course created:

```bash
sudo swapoff /var/soupape.swap
sudo rm /var/soupape.swap
sudo cp -a /etc/fstab.bak /etc/fstab
sudo rm /etc/fstab.bak
sudo rm /etc/sysctl.d/90-soupape.conf
```

Predict: what is `sysctl -n vm.swappiness` now?

**Answer:**

Still `45`. Removing the file does not change the value in memory: the file
would only have served at the next boot. Put back the profile's value:

```bash
sudo sysctl -w vm.swappiness=30
```

`swapon --show` must print nothing any more.

## 🎯 The challenge

Stay on `alma-rhcsa-1.lab` and follow the challenge statement
(`dsoxlab challenge`, run from your computer). When you are done, go back to
your computer with `exit`, then click **4 Check** in the learning workspace,
or run `dsoxlab check l2-swap-management`. `dsoxlab reset l2-swap-management`
puts the machine back in its starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| the commands find nothing, or change your computer | they were typed on your computer | `hostname`, then `dsoxlab ssh alma-rhcsa-1` |
| `insecure permissions 0644` | the file is readable by everyone | `chmod 0600` on the file |
| `swapon -a` says nothing and no swap is active | the `fstab` line has a wrong type, or a wrong path | read the line again, the type must be `swap` |
| swappiness goes back to 30 after a reboot | the value was only set with `sysctl -w` | write it in a file of `/etc/sysctl.d/` |
| swappiness does not take the value of your file | a file read after yours sets another one | `sudo sysctl --system` shows the reading order |
