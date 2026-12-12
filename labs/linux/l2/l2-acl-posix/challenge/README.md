# An access that ugo permissions cannot express

## The situation

On `alma-rhcsa-1.lab`, `root` owns the directory `/srv/projet` (`0750`) and the
file `/srv/projet/report.txt` (`0640`). Two needs come in:

- `carol` must be able to change the report;
- the `auditors` group, of which `dora` is a member, must be able to browse
  the directory and read the report, as well as any file created later in the
  directory.

Neither the owner nor the owning group may change, and the rest of the world
must see nothing. The `ugo` permissions alone cannot express these needs.

## What is asked

1. `carol` can write to `/srv/projet/report.txt`.
2. A member of `auditors` can list `/srv/projet`.
3. A file created from now on in `/srv/projet` is readable by a member of
   `auditors`, without any other action.
4. A member of `auditors` can read `/srv/projet/report.txt`.
5. `/srv/projet` and `report.txt` stay `root:root`, and an account that is
   neither `carol` nor a member of `auditors` does not read the report.

## Constraints

- Grading makes the accounts act themselves: `carol`, `dora`, and an account
  outside the group. It does not read the commands typed.

## Grading

From your computer:

```bash
dsoxlab check l2-acl-posix
```
