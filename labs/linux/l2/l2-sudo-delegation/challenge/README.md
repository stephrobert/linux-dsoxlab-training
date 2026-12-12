# Restart services without becoming root

## The situation

On `alma-rhcsa-1.lab`, the operations team, the `operators` group, must be
able to drive services. It must get nothing else as root. Its members are
`ops` and `nadia`. For now, the group has no sudo right.

## What is asked

1. Any member of `operators` runs `/usr/bin/systemctl` as root through `sudo`,
   **without a password**.
2. The right is given to the **group**, not account by account: `ops` and
   `nadia` both have it.
3. The rule lives in its own file under `/etc/sudoers.d`. `/etc/sudoers` does
   not change.
4. `ops` cannot run **any other** command as root.
5. The sudo policy stays valid: `visudo -c` accepts all of it.

## Constraints

- A broken sudo policy can block every `sudo` on the machine: check yours
  before leaving the session.
- Grading makes `ops` and `nadia` run `systemctl`, and reads the effective
  policy: it does not read the commands typed.

## Grading

From your computer:

```bash
dsoxlab check l2-sudo-delegation
```
