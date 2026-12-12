# Install, remove and query packages with dnf

On AlmaLinux, software is installed as an RPM package. `dnf` fetches packages
from the repositories, resolves their dependencies, and installs or removes
them. `rpm` reads the database of installed packages: it tells the real
software state of the machine.

The course works with the `wget` and `bind-utils` packages. The challenge is
about `tree`, `zip` and `rsync`: do not touch them during the course.

Related page: [Manage packages with dnf](https://www.stephane-robert.info/docs/admin-serveurs/linux/maintenir/paquets/dnf/).

## 🔧 Before you start

If you follow this course in the learning workspace (TUI), the lab is already
started. Otherwise, start it from your computer:

```bash
dsoxlab run l2-package-management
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

## 📚 2. Query before installing

`rpm -q` says whether a package is installed, and at which version:

```bash
rpm -q wget
```

```text
package wget is not installed
```

`dnf info` describes a package of the repositories, installed or not.
Question: in which repository is `wget`, and at which version?

```bash
dnf info wget
```

**Answer:**

Excerpt:

```text
Available Packages
Name         : wget
Version      : 1.24.5
Release      : 8.el10_2
Repository   : appstream
Summary      : A utility for retrieving files using the HTTP or FTP protocols
```

In the `appstream` repository, at version `1.24.5-8.el10_2`.
`Available Packages` says it is not installed.

## 📚 3. Install

`-y` answers yes to the confirmation in advance:

```bash
sudo dnf install -y wget
```

Excerpt:

```text
Installing:
 wget         x86_64         1.24.5-8.el10_2            appstream         813 k
```

```text
Installed:
  wget-1.24.5-8.el10_2.x86_64
Complete!
```

Your turn: prove that the package is installed, with the RPM database.

**Answer:**

```bash
rpm -q wget
```

```text
wget-1.24.5-8.el10_2.x86_64
```

## 📚 4. Find the package of a command

A tutorial asks for `dig`. Where is the command, and which package installed
it? `rpm -qf` gives the package that owns a file:

```bash
command -v dig
rpm -qf /usr/bin/dig
```

```text
/usr/bin/dig
```

```text
bind-utils-9.18.33-30.el10_3.1.x86_64
```

When the command is not installed, `rpm -qf` knows nothing: it only looks at
the database of **installed** packages. `dnf provides` searches the
repositories:

```bash
dnf provides /usr/bin/dig
```

Excerpt:

```text
bind-utils-32:9.18.33-29.el10_3.x86_64 : Utilities for querying DNS name servers
Repo        : appstream
Matched from:
Filename    : /usr/bin/dig
```

It names several versions of `bind-utils`: the repositories keep more than
one. The `32:` in front of the version is the *epoch*, a counter that wins
over the version number.

## 📚 5. Remove

Predict: what will `dnf remove wget` remove?

```bash
sudo dnf remove -y wget
```

**Answer:**

Excerpt:

```text
Removing:
 wget         x86_64         1.24.5-8.el10_2           @appstream         3.3 M
```

```text
Removed:
  wget-1.24.5-8.el10_2.x86_64
Complete!
```

`wget` alone: no other package had been installed for it. When a package
pulled dependencies, `dnf remove` removes them too, if nothing uses them any
more. `rpm -q wget` answers `package wget is not installed` again.

## 📚 6. Go back to a version, and hold it there

An update can break a validated service. You then go back to the validated
version, and prevent updates from replacing it. That is the job of the
**version lock**:

```bash
dnf versionlock list
```

```text
No such command: versionlock. Please use /usr/bin/dnf --help
It could be a DNF plugin command, try: "dnf install 'dnf-command(versionlock)'"
```

The command comes from a plugin, not installed on the lab image. Install it:

```bash
sudo dnf install -y python3-dnf-plugin-versionlock
```

List the versions of `bind-utils` the repositories offer:

```bash
dnf list --showduplicates bind-utils
```

Excerpt:

```text
Installed Packages
bind-utils.x86_64               32:9.18.33-30.el10_3.1                @appstream
Available Packages
bind-utils.x86_64               32:9.18.33-29.el10_3                  appstream
bind-utils.x86_64               32:9.18.33-30.el10_3                  appstream
bind-utils.x86_64               32:9.18.33-30.el10_3.1                appstream
```

Install the oldest one, giving the name followed by the version. Predict what
`dnf` will do with the installed version:

```bash
sudo dnf install -y bind-utils-9.18.33-29.el10_3
```

**Answer:**

Excerpt:

```text
Downgrading:
 bind-libs         x86_64      32:9.18.33-29.el10_3        appstream      1.3 M
 bind-license      noarch      32:9.18.33-29.el10_3        appstream       15 k
 bind-utils        x86_64      32:9.18.33-29.el10_3        appstream      226 k
```

It replaces it with the old one: `Downgrading`. The two packages `bind-utils`
depends on follow, to stay at the same version.

Lock it, then run an upgrade:

```bash
sudo dnf versionlock add bind-utils
sudo dnf upgrade -y bind-utils
rpm -q bind-utils
```

Excerpt:

```text
Adding versionlock on: bind-utils-32:9.18.33-29.el10_3.*
```

```text
Nothing to do.
Complete!
```

```text
bind-utils-9.18.33-29.el10_3.x86_64
```

The upgrade finds nothing to do: the lock holds the version.
`sudo dnf versionlock list` shows the locks in place.

Your turn: remove the lock on `bind-utils`, bring it back to its latest
version, and check the installed version. The plugin has a subcommand to
remove a lock: `dnf versionlock --help` gives it.

**Answer:**

```bash
sudo dnf versionlock delete bind-utils
sudo dnf upgrade -y bind-utils
rpm -q bind-utils
```

```text
Deleting versionlock for: bind-utils-32:9.18.33-29.el10_3.*
```

```text
bind-utils-9.18.33-30.el10_3.1.x86_64
```

## 📚 7. Clean up and open the challenge

`wget` is already removed, and `bind-utils` is up to date again. Go back to
your computer, then reset the lab:

```bash
exit
dsoxlab clean l2-package-management
dsoxlab run l2-package-management
```

## 🎯 The challenge

Enter `alma-rhcsa-1.lab` again with `dsoxlab ssh alma-rhcsa-1` and follow the
challenge statement (`dsoxlab challenge`, run from your computer). When you are
done, go back to your computer with `exit`, then click **4 Check** in the
learning workspace, or run `dsoxlab check l2-package-management`.

## Troubleshooting

| Symptom | Cause | What to do |
|---|---|---|
| `No such command: versionlock` | the plugin is not installed | `sudo dnf install python3-dnf-plugin-versionlock` |
| `rpm -qf` does not find the file | the command is not installed | `dnf provides <path>` searches the repositories |
| an upgrade answers `Nothing to do` while a more recent version exists | a lock holds the package | `dnf versionlock list` |
