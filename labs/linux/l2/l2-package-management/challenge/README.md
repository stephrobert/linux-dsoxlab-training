# Bring the machine to the validated software state

## The situation

On `alma-rhcsa-1.lab`, the team validated a precise software state for the
server:

- `tree` is needed, and it is missing;
- `zip` must not be there, and it is installed;
- `rsync` was validated at version **3.5.0-3.el10_2**. The server received a
  more recent version that nobody validated. It must go back to the validated
  version, and stay there until the team decides otherwise, even if someone
  runs an upgrade.

## What is asked

1. The `tree` package is installed, and the `tree` command works.
2. The `zip` package is no longer installed.
3. `rsync` is at version `3.5.0-3.el10_2`.
4. An upgrade of `rsync` finds nothing to do.

## Constraints

- Grading reads the RPM database and runs an upgrade of `rsync` answering
  no: it does not read the commands typed.

## Grading

From your computer:

```bash
dsoxlab check l2-package-management
```
