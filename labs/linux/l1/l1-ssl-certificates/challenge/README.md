# Inspect a TLS certificate with openssl

## The situation

You are handed `serveur.crt`, a server's certificate, and asked the basic
questions: who is it for, from when to when is it valid, what is its
fingerprint, and which public key does it hold. You answer offline, on the
file, without any server running.

Validation compares your files with what `openssl` prints for the starting
certificate, on your machine.

Related lesson:
https://www.stephane-robert.info/en/docs/networks/fundamentals/tls-diagnostics/

## Mission

Go to the lab's work folder. In the learning workspace (TUI), the lab is
already started and the terminal opens in that folder. On the command line,
start the lab, it takes you there:

```bash
dsoxlab run l1-ssl-certificates
```

This folder holds `serveur.crt`, and three certificates used by the course.
From `serveur.crt`, produce four files, each with the output of `openssl` as
is, and nothing else:

1. `sujet.txt`: the subject of the certificate, that is who it is issued for.
2. `dates.txt`: its two validity dates, start and end.
3. `empreinte.txt`: its SHA-256 fingerprint.
4. `cle-publique.pem`: the public key it holds.

## Constraints

- Do not change `serveur.crt`.
- No file must contain the encoded block of the certificate.
- If `openssl` is missing, install it with the package manager, as the course
  shows.

`dsoxlab reset l1-ssl-certificates` gives you the starting folder back.

## Validation

```bash
dsoxlab check l1-ssl-certificates
```

Stuck? `dsoxlab hint l1-ssl-certificates` gives a hint, which costs points.
