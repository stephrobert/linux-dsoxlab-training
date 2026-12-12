# A shared directory that really shares

## The situation

On `alma-rhcsa-1.lab`, the `devteam` group (`alice` and `bob`) needs a common
directory, `/srv/partage`. Today, it belongs to `root:root` with `0755`, and
already holds `plan.txt`, left by `alice` before the setup.

The team wants everyone to be able to take over the work of the others,
without being able to erase the work of the others.

## What is asked

1. `/srv/partage` belongs to the `devteam` group, and everything created in it
   gets the `devteam` group.
2. A file created in the directory by `alice`, from an ordinary login shell,
   can be changed by `bob`. And the other way round.
3. `plan.txt` belongs to the `devteam` group, and `bob` can change it.
4. `bob` cannot delete a file created by `alice`.
5. An account outside `devteam`, such as `eve`, cannot write anything in the
   directory.

## Constraints

- Grading makes `alice`, `bob` and `eve` act: it creates files as `alice`,
  tries to change and delete them as `bob`. It does not read the commands
  typed.

## Grading

From your computer:

```bash
dsoxlab check l2-collaborative-setgid
```
