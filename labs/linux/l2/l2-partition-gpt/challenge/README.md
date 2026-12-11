# Partition a disk in GPT

## The situation

The spare disk of `alma-rhcsa-1.lab` is blank: it has no partition table. The
team wants two areas on it, one for logs, the other for data. Before it can
carry a filesystem or an LVM volume, a disk needs a partition table, and
recent systems use GPT.

## What is asked

1. The spare disk carries a **GPT** partition table.
2. It has exactly **two** partitions.
3. The first one is **512 MiB**.
4. The second one is **1 GiB**.
5. The kernel sees both partitions: they show in `lsblk`.

## Constraints

- Only touch the spare disk, the one with neither partition nor mount point.
  The system disk stays intact.
- The check reads the state of the disk: its table, its partitions and their
  sizes.

## Check

From your computer:

```bash
dsoxlab check l2-partition-gpt
```
