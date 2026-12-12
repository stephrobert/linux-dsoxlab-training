# Install from the internal repository, signature checked

## The situation

On `alma-rhcsa-1.lab`, the tooling team publishes its packages in an internal
repository: `/srv/depot-interne`. The packages there are signed by the team
key, whose public key is published in the same directory,
`RPM-GPG-KEY-interne`. `dnf` does not know this repository yet.

The server needs the `outil-interne` package. The security policy is clear: no
package is installed without its signature being checked.

## What is asked

1. `dnf` knows a repository named `interne`, enabled, and sees packages in it.
2. `outil-interne` is installed, from the `interne` repository.
3. The public key of the internal repository is known to the RPM database.
4. The `interne` repository requires signatures to be checked.

## Constraints

- Grading queries `dnf` and the RPM database: it does not read the commands
  typed.

## Grading

From your computer:

```bash
dsoxlab check l2-repo-configure
```
