# A password policy that really applies

## The situation

An audit of `alma-rhcsa-1.lab` finds three gaps: the password of `bob` never
expires, accounts created in the future will inherit the same lack of expiry,
and a 6-character password is accepted.

## What is asked

1. The password of `bob` must change at most every **60 days**, cannot be
   changed less than **7 days** after the previous one, and `bob` is warned
   **7 days** before expiry.
2. An account created from now on gets a maximum password age of **60 days**.
3. A password shorter than **12 characters** is refused, even if it mixes
   uppercase, lowercase, digits and symbols.

## Constraints

- Grading measures the effect: it reads `/etc/shadow`, creates then removes a
  test account, and submits an 11-character password to `pwscore`.

## Grading

From your computer:

```bash
dsoxlab check l2-password-policy
```
