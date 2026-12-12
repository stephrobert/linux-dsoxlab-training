# An arrival, a move, a departure

## The situation

On `alma-rhcsa-1.lab`, the team changes this week:

- **alice** arrives, as a developer;
- **marc**, already a member of the `projets` and `audit` groups, also joins
  the developers;
- **paul** leaves the team. His files must stay available to his manager.

## What is asked

1. The `alice` account exists, with **UID 1500**, the home directory
   `/home/alice` (created, and hers) and the shell `/bin/bash`.
2. The **primary** group of `alice` is `staff`.
3. `alice` is a member of the `developers` group.
4. `marc` is a member of `developers`, and **still** of `projets` and `audit`.
5. `paul` can no longer log in, neither with a password, nor with an SSH key,
   nor through a shell opened from another account. His account stays.
6. `/home/paul` and `/home/paul/rapport-annuel.txt` stay in place, owned by
   `paul`.

The `staff` and `developers` groups do not exist yet.

## Constraints

- Grading reads the state of the machine (`getent`, `id`, `/etc/shadow`), not
  the commands typed.

## Grading

From your computer:

```bash
dsoxlab check l2-user-lifecycle
```
