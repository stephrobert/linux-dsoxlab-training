# Déclarer un dépôt dnf avec un fichier .repo

`dnf` cherche les paquets dans des **dépôts**. Chaque dépôt se déclare dans un
fichier `.repo` de `/etc/yum.repos.d/`, au format INI : une section entre
crochets par dépôt, puis ses réglages. Un dépôt peut être un site web, ou un
simple dossier du disque qui contient des RPM et leur index, `repodata/`.

Avant d'installer, `dnf` vérifie la **signature** de chaque paquet avec les
clés publiques que la base RPM connaît. C'est ce qui garantit qu'un paquet
vient bien de celui qui le publie, et qu'il n'a pas été modifié en route.

Le cours travaille avec le dépôt `/srv/depot-demo` et son paquet `outil-demo`.
Le challenge porte sur `/srv/depot-interne` : n'y touchez pas pendant le cours.
La préparation du lab a construit les deux dépôts, et signé leurs paquets avec
une clé propre au lab.

Page associée : [Gérer les paquets avec dnf](https://www.stephane-robert.info/docs/admin-serveurs/linux/maintenir/paquets/dnf/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-repo-configure
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Relevez d'abord le nom de votre poste :

```bash
hostname
```

Entrez ensuite sur la machine du lab, puis relevez son nom :

```bash
dsoxlab ssh alma-rhcsa-1
hostname
```

```text
alma-rhcsa-1.lab
```

L'invite affiche maintenant `alma-rhcsa-1`. Tout ce qui suit se tape **là**.

## 📚 2. Ce que dnf connaît déjà

`dnf repolist` liste les dépôts activés :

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

Chacun vient d'un fichier de `/etc/yum.repos.d/`. `dnf config-manager --dump`
affiche la configuration **effective** d'un dépôt, réglages par défaut compris.
Question : le dépôt `baseos` vérifie-t-il les signatures, et avec quelle clé ?

```bash
dnf config-manager --dump baseos
```

**Réponse :**

Extrait :

```text
enabled = 1
gpgcheck = 1
gpgkey = file:///etc/pki/rpm-gpg/RPM-GPG-KEY-AlmaLinux-10
mirrorlist = https://mirrors.almalinux.org/mirrorlist/10/baseos
```

Oui : `gpgcheck = 1`, avec la clé AlmaLinux posée dans `/etc/pki/rpm-gpg/`.
`mirrorlist` donne une adresse qui renvoie une liste de miroirs ; un dépôt peut
aussi donner son adresse directe, avec `baseurl`.

## 📚 3. Le dépôt du cours

Regardez ce que contient le dossier du dépôt :

```bash
ls /srv/depot-demo
```

```text
outil-demo-1.0-1.noarch.rpm
repodata
RPM-GPG-KEY-demo
```

Un RPM, l'index `repodata/` que `dnf` lit, et la clé publique de celui qui a
signé le paquet. `rpm -K` vérifie la signature d'un fichier RPM, sans rien
installer. Prédisez sa réponse :

```bash
rpm -K /srv/depot-demo/outil-demo-1.0-1.noarch.rpm
```

**Réponse :**

```text
/srv/depot-demo/outil-demo-1.0-1.noarch.rpm: digests SIGNATURES NOT OK
```

Le paquet est signé, mais la base RPM ne connaît pas encore la clé qui l'a
signé : la signature ne peut pas être vérifiée.

## 📚 4. Déclarer le dépôt

Avec `sudo vi`, créez `/etc/yum.repos.d/demo.repo`. L'extension `.repo` est
obligatoire. Écrivez :

```ini
[demo]
name=Depot du cours
baseurl=file:///srv/depot-demo
enabled=1
gpgcheck=1
```

`[demo]` est l'identifiant du dépôt. `baseurl` pointe sur le dossier :
`file://` suivi du chemin absolu, soit trois barres obliques au total.

Lister un dépôt ne prouve pas que `dnf` sait le lire. `-v` affiche le nombre de
paquets qu'il y trouve :

```bash
dnf repolist -v --repo demo
```

Extrait :

```text
Repo-id            : demo
Repo-name          : Depot du cours
Repo-pkgs          : 1
Repo-baseurl       : file:///srv/depot-demo
Repo-filename      : /etc/yum.repos.d/demo.repo
```

`Repo-pkgs : 1` : `dnf` a lu l'index, et y trouve un paquet.

## 📚 5. Installer, et le refus

Prédisez : l'installation va-t-elle passer ?

```bash
sudo dnf install -y outil-demo
```

**Réponse :**

Extrait :

```text
Installing:
 outil-demo            noarch            1.0-1            demo            6.7 k
```

```text
Public key for outil-demo-1.0-1.noarch.rpm is not installed
Error: GPG check FAILED
```

Non. `gpgcheck=1` exige une signature vérifiée, et la clé manque. `dnf` a
téléchargé le paquet, puis refusé de l'installer.

## 📚 6. Donner la clé au dépôt

La directive `gpgkey` dit où trouver la clé publique du dépôt. `dnf` la lit, et
l'importe dans la base RPM au moment d'installer. À vous : ajoutez à
`demo.repo` la ligne `gpgkey`, qui désigne la clé publiée dans le dossier du
dépôt, puis relancez l'installation.

**Réponse :**

```ini
gpgkey=file:///srv/depot-demo/RPM-GPG-KEY-demo
```

```bash
sudo dnf install -y outil-demo
```

Extrait :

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

La clé est régénérée à chaque préparation du lab : votre identifiant et votre
empreinte sont différents. Sans `-y`, `dnf` affiche l'empreinte et demande
confirmation. C'est le moment de la comparer à celle que publie l'éditeur du
dépôt.

Les clés importées apparaissent dans la base RPM comme des paquets nommés
`gpg-pubkey`. Relisez-les, puis vérifiez de nouveau le fichier RPM :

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

La clé AlmaLinux et celle du lab. La signature est maintenant vérifiée.

## 📚 7. La mauvaise solution, celle qui marche

Question : avec `gpgcheck=0` au lieu d'ajouter `gpgkey`, l'installation
aurait-elle réussi ?

**Réponse :** oui. Mesuré sur un dépôt du même lab : avec `gpgcheck=0`,
`dnf` installe le paquet sans importer la clé, donc sans rien vérifier.
`gpgcheck=0` ne répare rien : il supprime le contrôle qui aurait signalé un
paquet modifié. La vraie correction est de donner la bonne clé.

## 📚 8. Nettoyer et ouvrir le challenge

Retirez le paquet et la déclaration du dépôt du cours :

```bash
sudo dnf remove -y outil-demo
sudo rm /etc/yum.repos.d/demo.repo
```

Revenez sur votre poste, puis remettez le lab à neuf. La préparation retire
aussi la clé du lab de la base RPM :

```bash
exit
dsoxlab clean l2-repo-configure
dsoxlab run l2-repo-configure
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-repo-configure`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| le dépôt n'apparaît pas dans `dnf repolist` | fichier sans l'extension `.repo`, ou `enabled=0` | renommez le fichier, ou activez le dépôt |
| `Repo-pkgs : 0`, ou une erreur de métadonnées | `baseurl` ne mène pas à un dossier avec `repodata/` | vérifiez le chemin, avec ses trois barres obliques |
| `Public key … is not installed` puis `GPG check FAILED` | la clé du dépôt manque | ajoutez `gpgkey` au fichier `.repo` |
| `digests SIGNATURES NOT OK` avec `rpm -K` | la clé qui a signé le paquet n'est pas dans la base RPM | importez-la, par `gpgkey` ou `rpm --import` |
