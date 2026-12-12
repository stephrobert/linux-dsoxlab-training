# Configure a dnf repository with a .repo file

`dnf` looks for packages in **repositories**. Each repository is declared in a
`.repo` file of `/etc/yum.repos.d/`, in INI format: one section in square
brackets per repository, then its settings. A repository can be a web site, or
a simple directory of the disk that holds RPMs and their index, `repodata/`.

Before installing, `dnf` checks the **signature** of each package with the
public keys the RPM database knows. That is what guarantees that a package
really comes from whoever publishes it, and that it was not changed on the way.

The course works with the `/srv/depot-demo` repository and its `outil-demo`
package. The challenge is about `/srv/depot-interne`: do not touch it during
the course. The lab preparation built both repositories, and signed their
packages with a key of its own.

Related page: [Manage packages with dnf](https://www.stephane-robert.info/docs/admin-serveurs/linux/maintenir/paquets/dnf/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-repo-configure
```

Either way, the terminal stays on your computer.

## 📚 1. Where to type

First write down the name of your computer:

```bash
hostname
```

Then enter the lab machine and read its name:

```bash
dsoxlab ssh alma-rhcsa-1
hostname
```

```text
alma-rhcsa-1.lab
```

The prompt now shows `alma-rhcsa-1`. Everything that follows is typed
**there**.

## 📚 2. What dnf already knows

`dnf repolist` lists the enabled repositories:

```bash
dnf repolist
```

```text
repo id                          repo name
appstream                        AlmaLinux 10 - AppStream
baseos                           AlmaLinux 10 - BaseOS
crb                              AlmaLinux 10 - CRB
extras                           AlmaLinux 10 - Extras
```

Each one comes from a file of `/etc/yum.repos.d/`. `dnf config-manager --dump`
shows the **effective** configuration of a repository, default settings
included. Question: does the `baseos` repository check signatures, and with
which key?

```bash
dnf config-manager --dump baseos
```

**Answer:**

Excerpt:

```text
enabled = 1
gpgcheck = 1
gpgkey = file:///etc/pki/rpm-gpg/RPM-GPG-KEY-AlmaLinux-10
mirrorlist = https://mirrors.almalinux.org/mirrorlist/10/baseos
```

Yes: `gpgcheck = 1`, with the AlmaLinux key stored in `/etc/pki/rpm-gpg/`.
`mirrorlist` gives an address that returns a list of mirrors; a repository can
also give its direct address, with `baseurl`.

## 📚 3. The course repository

Look at what the repository directory holds:

```bash
ls /srv/depot-demo
```

```text
outil-demo-1.0-1.noarch.rpm
repodata
RPM-GPG-KEY-demo
```

An RPM, the `repodata/` index that `dnf` reads, and the public key of whoever
signed the package. `rpm -K` checks the signature of an RPM file, without
installing anything. Predict its answer:

```bash
rpm -K /srv/depot-demo/outil-demo-1.0-1.noarch.rpm
```

**Answer:**

```text
/srv/depot-demo/outil-demo-1.0-1.noarch.rpm: digests SIGNATURES NOT OK
```

The package is signed, but the RPM database does not know the key that signed
it yet: the signature cannot be checked.

## 📚 4. Declare the repository

With `sudo vi`, create `/etc/yum.repos.d/demo.repo`. The `.repo` extension is
required. Write:

```ini
[demo]
name=Depot du cours
baseurl=file:///srv/depot-demo
enabled=1
gpgcheck=1
```

`[demo]` is the identifier of the repository. `baseurl` points at the
directory: `file://` followed by the absolute path, so three slashes in total.

Listing a repository does not prove that `dnf` can read it. `-v` shows the
number of packages it finds there:

```bash
dnf repolist -v --repo demo
```

Excerpt:

```text
Repo-id            : demo
Repo-name          : Depot du cours
Repo-pkgs          : 1
Repo-baseurl       : file:///srv/depot-demo
Repo-filename      : /etc/yum.repos.d/demo.repo
```

`Repo-pkgs : 1`: `dnf` read the index, and finds one package there.

## 📚 5. Install, and the refusal

Predict: will the installation go through?

```bash
sudo dnf install -y outil-demo
```

**Answer:**

Excerpt:

```text
Installing:
 outil-demo            noarch            1.0-1            demo            6.7 k
```

```text
Public key for outil-demo-1.0-1.noarch.rpm is not installed
Error: GPG check FAILED
```

No. `gpgcheck=1` requires a checked signature, and the key is missing. `dnf`
downloaded the package, then refused to install it.

## 📚 6. Give the key to the repository

The `gpgkey` directive says where to find the public key of the repository.
`dnf` reads it, and imports it into the RPM database when installing. Your
turn: add to `demo.repo` the `gpgkey` line that points at the key published in
the repository directory, then run the installation again.

**Answer:**

```ini
gpgkey=file:///srv/depot-demo/RPM-GPG-KEY-demo
```

```bash
sudo dnf install -y outil-demo
```

Excerpt:

```text
Importing GPG key 0x996CBA0E:
 Userid     : "Depot interne du lab <depot@lab.invalid>"
 Fingerprint: 08BC 0A7C 35DF F500 0B12 969B FA89 95F0 996C BA0E
 From       : /srv/depot-demo/RPM-GPG-KEY-demo
Key imported successfully
```

```text
Installed:
  outil-demo-1.0-1.noarch
Complete!
```

The key is generated again at each lab preparation: your identifier and your
fingerprint differ. Without `-y`, `dnf` shows the fingerprint and asks for
confirmation. That is the moment to compare it with the one the publisher of
the repository publishes.

Imported keys show up in the RPM database as packages named `gpg-pubkey`. Read
them, then check the RPM file again:

```bash
rpm -qa gpg-pubkey
rpm -K /srv/depot-demo/outil-demo-1.0-1.noarch.rpm
```

```text
gpg-pubkey-c2a1e572-668fe8ef
gpg-pubkey-996cba0e-6b1d221d
```

```text
/srv/depot-demo/outil-demo-1.0-1.noarch.rpm: digests signatures OK
```

The AlmaLinux key and the lab key. The signature is now checked.

## 📚 7. The wrong fix, the one that works

Question: with `gpgcheck=0` instead of adding `gpgkey`, would the installation
have succeeded?

**Answer:** yes. Measured on a repository of the same lab: with
`gpgcheck=0`, `dnf` installs the package without importing the key, so without
checking anything. `gpgcheck=0` fixes nothing: it removes the check that would
have reported a modified package. The real fix is to give the right key.

## 📚 8. Clean up and open the challenge

Remove the package and the declaration of the course repository:

```bash
sudo dnf remove -y outil-demo
sudo rm /etc/yum.repos.d/demo.repo
```

Go back to your computer, then reset the lab. The preparation also removes the
lab key from the RPM database:

```bash
exit
dsoxlab clean l2-repo-configure
dsoxlab run l2-repo-configure
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you are
done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-repo-configure`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| the repository does not appear in `dnf repolist` | file without the `.repo` extension, or `enabled=0` | rename the file, or enable the repository |
| `Repo-pkgs : 0`, or a metadata error | `baseurl` does not lead to a directory with `repodata/` | check the path, with its three slashes |
| `Public key … is not installed` then `GPG check FAILED` | the key of the repository is missing | add `gpgkey` to the `.repo` file |
| `digests SIGNATURES NOT OK` with `rpm -K` | the key that signed the package is not in the RPM database | import it, through `gpgkey` or `rpm --import` |
