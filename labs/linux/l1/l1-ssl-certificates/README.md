# Inspect a TLS certificate with openssl

A TLS certificate is a server's identity card: it says who it is issued for,
who signed it, from when to when it is valid, and it carries the server's
public key. It is stored in a text file, but that text is encoded.
`openssl x509` decodes it and prints each piece of information, offline, from
the file.

The course works on three practice certificates shipped with the lab. The
challenge is about a fourth one.

Related page: [TLS diagnostics](https://www.stephane-robert.info/en/docs/networks/fundamentals/tls-diagnostics/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started: the terminal is open in its work folder. Otherwise, start the lab:

```bash
dsoxlab run l1-ssl-certificates
```

Print the path of the work folder with `pwd` and keep it in view: you will
come back to it for the challenge.

## 📚 1. Check openssl and prepare the practice folder

```bash
command -v openssl
```

If the command prints nothing, `openssl` is missing: this is the case on a
minimal AlmaLinux install. Install it with `sudo dnf install openssl` on RHEL
or AlmaLinux, or `sudo apt install openssl` on Debian or Ubuntu.

From the lab's work folder, copy the three practice certificates into a
separate folder, then go into it:

```bash
mkdir -p ~/atelier-tls
cp atelier.crt vitrine.crt ancien.crt ~/atelier-tls/
cd ~/atelier-tls
ls
```

```text
ancien.crt
atelier.crt
vitrine.crt
```

## 📚 2. A certificate is encoded text

Predict: does `cat atelier.crt` print the server's name?

**Answer:**

No. `cat` prints a block of letters and digits between
`-----BEGIN CERTIFICATE-----` and `-----END CERTIFICATE-----`. This is the PEM
format: the content is encoded.

`openssl x509` decodes the certificate given after `-in`. `-subject` prints
its subject, that is who it is issued for:

```bash
openssl x509 -in atelier.crt -noout -subject
```

```text
subject=C = FR, O = DSOXLab, CN = atelier.lab
```

Depending on the `openssl` version, the spaces around the `=` may be missing:
`subject=C=FR, O=DSOXLab, CN=atelier.lab`. `CN` is the server's name.

Run the command again without `-noout`. Question: what does this option do?

**Answer:**

Without `-noout`, `openssl` also prints the encoded block of the certificate,
after the `subject=` line. `-noout` removes it from the output.

## 📚 3. Who signed it

The signer of a certificate is called the issuer. Your turn: print the issuer
of `atelier.crt`.

**Answer:**

```bash
openssl x509 -in atelier.crt -noout -issuer
```

```text
issuer=C = FR, O = DSOXLab, CN = Autorite Atelier
```

An authority, `Autorite Atelier`, signed this certificate.

`vitrine.crt` is self-signed: the server signed its own card. Predict what you
will see when you print its subject and its issuer, with both options in the
same command.

**Answer:**

```text
subject=C = FR, O = DSOXLab, CN = vitrine.lab
issuer=C = FR, O = DSOXLab, CN = vitrine.lab
```

The subject and the issuer are the same.

## 📚 4. Until when

`-dates` prints the two validity dates. Your turn: print those of
`ancien.crt`.

**Answer:**

```bash
openssl x509 -in ancien.crt -noout -dates
```

```text
notBefore=Mar  1 00:00:00 2020 GMT
notAfter=Mar  1 00:00:00 2021 GMT
```

Question: is this certificate still valid today? `date` gives today's date.

**Answer:**

No. `notBefore` means "not before", `notAfter` "not after". The `notAfter`
date is past: the certificate has expired, and a client refuses it. `openssl`
reads it anyway: reading a certificate says nothing about its validity.

## 📚 5. The fingerprint

The fingerprint is a summary computed over the whole certificate. Two
identical copies have the same fingerprint; a single changed byte changes it
completely.

```bash
openssl x509 -in atelier.crt -noout -fingerprint -sha256
```

```text
sha256 Fingerprint=0E:C6:55:6D:88:2E:48:11:13:2F:05:E3:7A:4E:40:6F:8C:60:8D:2E:D1:FC:61:2E:69:3E:9B:F9:6E:94:D8:FA
```

`-sha256` picks the algorithm. Make a copy of the certificate:

```bash
cp atelier.crt copie.crt
```

Predict the fingerprint of `copie.crt`, then that of `vitrine.crt`.

**Answer:**

`copie.crt` has exactly the same fingerprint as `atelier.crt`. `vitrine.crt`
has a completely different one, which starts with `88:D5:54`. This is how you
check that the deployed certificate is the one you expect.

## 📚 6. Find the public key option

The certificate holds the server's public key. Your turn: find in the help of
`openssl x509` the option that prints it, then run it on `atelier.crt`.

```bash
openssl x509 -help
```

**Answer:**

The line `-pubkey  Print the public key in PEM format` describes it.

```bash
openssl x509 -in atelier.crt -noout -pubkey
```

The output is a block between `-----BEGIN PUBLIC KEY-----` and
`-----END PUBLIC KEY-----`.

## 📚 7. The redirection that leaves an empty file

The certificate name is mistyped in this command:

```bash
openssl x509 -in atelier.cert -noout -subject > qui.txt
```

Predict: does `qui.txt` exist? What does it hold? Check with `ls -l` and
`cat`.

**Answer:**

An error message shows in the terminal. It starts with
`Could not open file or uri for loading certificate from atelier.cert`.
`qui.txt` exists all the same, and it is empty: the shell creates the `>` file
before starting the command, which then fails.

Your turn: fix the command, then check the content of `qui.txt`.

**Answer:**

With `atelier.crt`, `qui.txt` holds the line `subject=…`. A file that exists
proves nothing: always check its content.

## 🧹 Clean up

```bash
cd
rm -r ~/atelier-tls
```

`-r` removes the folder and everything in it.

## 🎯 The challenge

Go back to the lab's work folder: `cd`, a space, then the path you noted at
the start with `pwd`. The challenge is about `serveur.crt`, which you read
without changing it.

Now follow the challenge statement (`dsoxlab challenge`). When you are done,
click **4 Check** in the learning workspace, or run
`dsoxlab check l1-ssl-certificates`. `dsoxlab reset l1-ssl-certificates` puts
the folder back in its starting state.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `openssl: command not found` | `openssl` is not installed | install it (exercise 1) |
| `Could not open file … for loading certificate` | the file does not exist under that name | check the name with `ls` |
| the encoded block shows with the information | `-noout` is missing | add `-noout` |
| an empty output file | the command failed before writing | run it again and read its message |
| the fingerprint is shorter than expected | the default algorithm is not SHA-256 | add `-sha256` |
| the `notAfter` date is past | the certificate has expired | it can be read, but a client refuses it |
