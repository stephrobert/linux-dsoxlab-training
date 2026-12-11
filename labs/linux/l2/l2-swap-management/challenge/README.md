# Add and manage swap space

## The situation

You run `alma-rhcsa-1.lab`. A batch job sometimes drives memory up, and the
kernel has already stopped it twice for lack of memory. Until the job is
fixed, you need a safety valve: a small swap space that absorbs the peaks,
without the machine swapping all the time. That valve must still be there
after a reboot, and the kernel must only use it as a last resort.

Validation reads the state of the machine: file, permissions, active swap,
`/etc/fstab` and kernel setting.

Related lesson:
https://www.stephane-robert.info/en/docs/linux/storage/swap/

## Mission

Start the lab from your computer. In the learning workspace (TUI), it is
already started; on the command line:

```bash
dsoxlab run l2-swap-management
```

The terminal stays on your computer. Enter `alma-rhcsa-1.lab` and reach this
state:

1. A swap file `/swapfile` of 256 MiB, owned by `root:root`, that only root
   can read and write.
2. This file is an active swap.
3. `/etc/fstab` declares it, with the type `swap`, so that it comes back after
   a reboot.
4. `vm.swappiness` is 10, and this value is set by a file in
   `/etc/sysctl.d/`, so that it comes back after a reboot too.

## Constraints

- Everything happens on `alma-rhcsa-1.lab`, nothing on your computer.
- Validation does not reboot the machine: it checks the configuration the
  boot will read again.

Go back to your computer (`exit`) before running the validation.
`dsoxlab reset l2-swap-management` puts the machine back in its starting
state.

## Validation

```bash
dsoxlab check l2-swap-management
```

Stuck? `dsoxlab hint l2-swap-management` gives a hint, which costs points.
