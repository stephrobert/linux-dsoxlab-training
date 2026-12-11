# Mount an NFS export persistently from a server

NFS lets a machine mount a directory served by another one, over the network.
The server declares what it shares, and with whom. The client mounts it like
a local disk, then declares it in `/etc/fstab` so it comes back at boot. A
network share can be missing at boot: the line must allow for that.

This lab uses two machines. `alma-rhcsa-2` is the server: it exports
`/srv/essai` and `/srv/archives` for the course. `alma-rhcsa-1` is the client.
The challenge will ask you for another export, mounted somewhere else.

Related page: [Use NFS on Linux](https://www.stephane-robert.info/en/docs/linux/storage/nfs/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-nfs-mount-persist
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

This lab has two machines, and a command typed on the wrong one breaks the
lab. Open two terminals on your computer. In the first one, enter the client:

```bash
dsoxlab ssh alma-rhcsa-1
hostname
```

```text
alma-rhcsa-1.lab
```

In the second one, enter the server, then note its address:

```bash
dsoxlab ssh alma-rhcsa-2
hostname
hostname -I
```

```text
alma-rhcsa-2.lab
10.10.30.12
```

From here on, each step says which machine to type on. The server address,
here `10.10.30.12`, comes back in the client commands: replace it with yours
if it differs.

You are going to change `/etc/fstab` on the client. On the **client**, keep a
copy of it:

```bash
sudo cp -a /etc/fstab /etc/fstab.bak
```

The server NFS service will be stopped once, in step 5, then started again.
Touch neither `/etc/exports` on the server, nor `/srv/export`, nor
`/mnt/nfs`: they belong to the challenge.

## 📚 2. What the server exports, what the client sees

On the **server**:

```bash
sudo exportfs -v
```

```text
/srv/export   	10.10.30.0/24(sync,wdelay,hide,no_subtree_check,sec=sys,rw,secure,no_root_squash,no_all_squash)
/srv/essai    	10.10.30.0/24(sync,wdelay,hide,no_subtree_check,sec=sys,rw,secure,root_squash,no_all_squash)
/srv/archives 	10.10.30.0/24(sync,wdelay,hide,no_subtree_check,sec=sys,ro,secure,root_squash,no_all_squash)
```

Questions: which network is allowed to mount? What differs between
`/srv/essai` and `/srv/archives`?

**Answer:**

`10.10.30.0/24`, the lab network. `/srv/essai` is `rw`, read and write;
`/srv/archives` is `ro`, read only. Both carry `root_squash`, an option on by
default, which you will see at work in step 4.

Predict: will the client see the same information? On the **client**:

```bash
showmount -e 10.10.30.12
```

**Answer:**

```text
Export list for 10.10.30.12:
/srv/archives 10.10.30.0/24
/srv/essai    10.10.30.0/24
/srv/export   10.10.30.0/24
```

The client sees the paths and the allowed networks, not the options. For the
options, it is `exportfs -v`, on the server.

## 📚 3. Mount by hand

On the **client**, create the mount point, then mount the test export:

```bash
sudo mkdir -p /mnt/essai
sudo mount -t nfs 10.10.30.12:/srv/essai /mnt/essai
findmnt /mnt/essai
```

```text
TARGET     SOURCE                 FSTYPE OPTIONS
/mnt/essai 10.10.30.12:/srv/essai nfs4   rw,relatime,vers=4.2,rsize=262144,wsize=262144,namlen=255,hard,fatal_neterrors=none,proto=tcp,timeo=600,retrans=2,sec=sys,clientaddr=10.10.30.11,local_lock=none,addr=10.10.30.12
```

Questions: which type is shown, and which protocol version?

**Answer:**

`nfs4`, and `vers=4.2`: the client asked for `nfs`, then agreed on the most
recent version with the server. The source is written `server:/path`, with the
full path of the exported directory. Now read the served file:

```bash
cat /mnt/essai/bienvenue.txt
```

```text
partage d'essai du cours
```

## 📚 4. What the client asks, what the server imposes

Your turn: on the **client**, mount `/srv/archives` on `/mnt/archives`, like
in step 3, then read the options with `findmnt`. Does it show `rw` or `ro`?

**Answer:**

```bash
sudo mkdir -p /mnt/archives
sudo mount -t nfs 10.10.30.12:/srv/archives /mnt/archives
findmnt /mnt/archives
```

The client shows `rw`. Predict: can you create a file there?

```bash
sudo touch /mnt/archives/essai.txt
```

**Answer:**

```text
touch: cannot touch '/mnt/archives/essai.txt': Read-only file system
```

No: the server decides, and it exported the directory as `ro`.

Now create a file as `root` in the writable share, then see who owns it:

```bash
sudo touch /mnt/essai/de-root.txt
ls -l /mnt/essai
```

```text
-rw-r--r--. 1 root   root   25 Dec 11 18:17 bienvenue.txt
-rw-r--r--. 1 nobody nobody  0 Dec 11 18:17 de-root.txt
```

The file belongs to `nobody`: `root_squash` replaces the client's `root` with
an account without rights. A local `root` is not `root` on the server.

## 📚 5. The server disappears: `soft`

By default, an NFS mount is `hard`: when the server stops answering, the
client waits forever, and the command hangs. The `soft` option gives up after
a delay. On the **client**, unmount, then mount again with `soft` and a short
delay, `timeo=30` (three seconds):

```bash
sudo umount /mnt/essai
sudo mount -t nfs -o soft,timeo=30 10.10.30.12:/srv/essai /mnt/essai
```

On the **server**, stop NFS:

```bash
sudo systemctl stop nfs-server
```

On the **client**, predict: what does the next command do? `time` measures
how long it takes.

```bash
time cat /mnt/essai/bienvenue.txt
```

**Answer:**

```text
cat: /mnt/essai/bienvenue.txt: Input/output error

real	0m9.062s
```

An error, after 9 seconds, not 3: the client retries before giving up. With
`hard`, `cat` would have waited forever. In production you still keep `hard`:
`soft` can lose writes without telling you.

On the **server**, start NFS again right away, the challenge depends on it:

```bash
sudo systemctl start nfs-server
```

## 📚 6. Write the line and check it

On the **client**, unmount, then open `/etc/fstab`:

```bash
sudo umount /mnt/essai
sudo vi /etc/fstab
```

Add this line at the end of the file, filling the blanks:

```text
10.10.30.12:/srv/essai  /mnt/essai  ____  ______  0 0
```

The third field is the type. The fourth is the option that lets the machine
boot normally if the server is missing. Then, in the order seen in the
`l2-fstab-persist-uuid` lab:

```bash
sudo systemctl daemon-reload
sudo findmnt --verify
sudo mount -a
findmnt /mnt/essai
```

**Answer:**

`nfs` and `nofail`. `findmnt --verify` prints
`Success, no errors or warnings detected`, `mount -a` prints nothing, and
`findmnt` shows the mount. `0 0`: a network share is not backed up with `dump`
and not checked with `fsck` on the client.

## 📚 7. The type typo

On the **client**, unmount `/mnt/essai`, then replace `nfs` with `nsf` on
your line, and reload:

```bash
sudo umount /mnt/essai
sudo vi /etc/fstab
sudo systemctl daemon-reload
```

Predict: does `findmnt --verify` report an error?

```bash
sudo findmnt --verify
sudo mount -a
```

**Answer:**

```text
/mnt/essai
   [W] unreachable source: 10.10.30.12:/srv/essai: No such file or directory
   [W] nsf seems unsupported by the current kernel
   [W] cannot detect on-disk filesystem type (No such file or directory)

0 parse errors, 0 errors, 3 warnings
```

```text
mount: /mnt/essai: unknown filesystem type 'nsf'.
```

Three warnings, no error: `findmnt --verify` does not stop on this typo, you
have to read its `[W]` lines. `mount -a` fails. Fix the line, reload, then
`sudo mount -a`.

## 📚 8. What `nofail` changes, without rebooting

At boot, systemd waits for `remote-fs.target`, which groups the network
mounts. On the **client**:

```bash
systemctl show remote-fs.target -p Requires -p Wants
```

```text
Requires=
Wants=mnt-essai.mount nfs-client.target
```

`mnt-essai.mount` is the unit systemd builds from your line. Predict: where
will it show if you replace `nofail` with `defaults`? Do it, reload, run the
command again, then put `nofail` back and reload.

**Answer:**

```text
Requires=mnt-essai.mount
Wants=nfs-client.target
```

Without `nofail`, the mount moves to `Requires`: a missing server would make
`remote-fs.target` fail, and the boot would be degraded. With `nofail`, it is
only wanted.

Finally, look at what the unit waits for:

```bash
systemctl show mnt-essai.mount -p After -p Wants
```

```text
Wants=network-online.target
After=-.mount systemd-journald.socket system.slice network.target remote-fs-pre.target network-online.target
```

Question: the line has no `_netdev`. Does the mount wait for the network?

**Answer:**

Yes, `network-online.target`: systemd recognizes the `nfs` type as a network
mount. `_netdev` is for the types it does not recognize. What protects the
boot is `nofail`. Never test an NFS line with a reboot.

## 📚 9. Clean up and open the challenge

On the **client**:

```bash
sudo umount /mnt/essai /mnt/archives
sudo cp -a /etc/fstab.bak /etc/fstab
sudo rm /etc/fstab.bak
sudo systemctl daemon-reload
sudo findmnt --verify
sudo rmdir /mnt/essai /mnt/archives
```

`findmnt --verify` must print `Success, no errors or warnings detected`. On
the **server**, check that NFS runs:

```bash
systemctl is-active nfs-server
```

It must answer `active`. Type `exit` in the server terminal.

## 🎯 The challenge

Stay on `alma-rhcsa-1.lab` and follow the challenge statement
(`dsoxlab challenge`, run from your computer). When you are done, go back to
your computer with `exit`, then click **4 Check** in the learning workspace,
or run `dsoxlab check l2-nfs-mount-persist`.
`dsoxlab reset l2-nfs-mount-persist` puts both machines back in their
starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `showmount` or `mount` cannot find the server | wrong address, or command typed on the server | `hostname`, then the address noted in step 1 |
| `Read-only file system` while `findmnt` says `rw` | the export is `ro` on the server | `sudo exportfs -v` on the server |
| a file created as `root` belongs to `nobody` | `root_squash`, on by default | this is intended: the client's `root` is not `root` on the server |
| a command hangs on the share | server stopped, `hard` mount | start NFS again on the server |
| `unknown filesystem type` | typo in the type of the `fstab` line | fix the third field |
| the mount is missing after a reboot | no line in `/etc/fstab` | add it with `nofail`, then reload, check, mount |
