# Mount an NFS share that comes back at boot

## The situation

The server `alma-rhcsa-2.lab` exports `/srv/export` to the lab network. The
team wants this share on the client `alma-rhcsa-1.lab`, under `/mnt/nfs`, at
every boot. If the server is missing at boot, the client must still boot
normally.

## What is asked

1. `/mnt/nfs` is mounted, as NFS, from the server's `/srv/export` export.
2. The `hello.txt` file of the share can be read through the mount.
3. The client's `/etc/fstab` has a line for `/mnt/nfs`, of type `nfs`, that
   names the same source as the current mount.
4. A server missing at boot does not degrade the client's boot.
5. Nothing in the line keeps the mount from happening at boot.

## Constraints

- All the work happens on the client. Do not change the server.
- Do not reboot the machines.
- The check reads the state of the client: the mount and the content of
  `/etc/fstab`.

## Check

From your computer:

```bash
dsoxlab check l2-nfs-mount-persist
```
