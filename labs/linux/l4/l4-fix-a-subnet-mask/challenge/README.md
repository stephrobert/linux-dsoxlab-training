# The 10.40 network

## The situation

On the same virtual machine, another network is waiting. It has three
machines, `north`, `south` and `west`, a router, `gateway`, and beyond the
router a server, `backend` (`10.40.9.30`). A user complains: from their
machine, another machine on the same network does not answer. No error
message, nothing.

One of the three machines is set up wrong. Find which one, and fix it.

## What is asked

### Mission

Enter the machines with `entrer <machine>`, as in the course. Fix the wrong
setting, then fill in `/srv/reseau/releve.txt`: one value per line, after the
colon.

### Goal (expected state)

- The machine set up wrong carries the right mask, and a single IPv4 address
  on `eth0`.
- From that machine, the machine it could not reach is a direct neighbour,
  and the `backend` server still answers.
- The report holds:

| Line | What it holds |
|---|---|
| `premiere_adresse` | the first usable address of the network of `north`, `south` and `west` |
| `derniere_adresse` | the last usable address of that network |
| `machine_mal_reglee` | the name of the machine set up wrong |
| `machine_injoignable` | the name of the machine it could not reach |

### Constraints

- Do not change the address of the faulty machine, the two other machines,
  or the router.
- Keep the default route of the machine you fix.

### Validation

From your workstation:

```bash
dsoxlab check l4-fix-a-subnet-mask
```
