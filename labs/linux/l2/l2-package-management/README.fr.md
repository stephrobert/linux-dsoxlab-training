# Installer, retirer et interroger des paquets avec dnf

Sur AlmaLinux, un logiciel s'installe sous forme de paquet RPM. `dnf` va
chercher les paquets dans les dépôts, résout leurs dépendances, et les
installe ou les retire. `rpm` lit la base des paquets installés : c'est elle
qui dit l'état logiciel réel de la machine.

Le cours travaille avec les paquets `wget` et `bind-utils`. Le challenge porte
sur `tree`, `zip` et `rsync` : n'y touchez pas pendant le cours.

Page associée : [Gérer les paquets avec dnf](https://www.stephane-robert.info/docs/admin-serveurs/linux/maintenir/paquets/dnf/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-package-management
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

## 📚 2. Interroger avant d'installer

`rpm -q` dit si un paquet est installé, et dans quelle version :

```bash
rpm -q wget
```

```text
package wget is not installed
```

`dnf info` décrit un paquet des dépôts, installé ou non. Question : dans quel
dépôt `wget` se trouve-t-il, et en quelle version ?

```bash
dnf info wget
```

**Réponse :**

Extrait :

```text
Available Packages
Name         : wget
Version      : 1.24.5
Release      : 8.el10_2
Repository   : appstream
Summary      : A utility for retrieving files using the HTTP or FTP protocols
```

Dans le dépôt `appstream`, en version `1.24.5-8.el10_2`. `Available Packages`
dit qu'il n'est pas installé.

## 📚 3. Installer

`-y` répond oui d'avance à la confirmation :

```bash
sudo dnf install -y wget
```

Extrait :

```text
Installing:
 wget         x86_64         1.24.5-8.el10_2            appstream         813 k
```

```text
Installed:
  wget-1.24.5-8.el10_2.x86_64
Complete!
```

À vous : prouvez que le paquet est installé, avec la base RPM.

**Réponse :**

```bash
rpm -q wget
```

```text
wget-1.24.5-8.el10_2.x86_64
```

## 📚 4. Retrouver le paquet d'une commande

Un tutoriel demande `dig`. Où est la commande, et quel paquet l'a installée ?
`rpm -qf` donne le paquet propriétaire d'un fichier :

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

Quand la commande n'est pas installée, `rpm -qf` ne sait rien : seule la base
des paquets **installés** l'intéresse. `dnf provides` cherche dans les dépôts :

```bash
dnf provides /usr/bin/dig
```

Extrait :

```text
bind-utils-32:9.18.33-29.el10_3.x86_64 : Utilities for querying DNS name servers
Repo        : appstream
Matched from:
Filename    : /usr/bin/dig
```

Il cite plusieurs versions de `bind-utils` : les dépôts en gardent plus d'une.
Le `32:` devant la version est l'*epoch*, un compteur qui prime sur le numéro
de version.

## 📚 5. Retirer

Prédisez : que va retirer `dnf remove wget` ?

```bash
sudo dnf remove -y wget
```

**Réponse :**

Extrait :

```text
Removing:
 wget         x86_64         1.24.5-8.el10_2           @appstream         3.3 M
```

```text
Removed:
  wget-1.24.5-8.el10_2.x86_64
Complete!
```

`wget` seul : aucun autre paquet n'avait été installé pour lui. Quand un paquet
a tiré des dépendances, `dnf remove` les retire aussi, si plus rien ne s'en
sert. `rpm -q wget` répond de nouveau `package wget is not installed`.

## 📚 6. Revenir à une version, et l'y retenir

Une mise à jour peut casser un service validé. On revient alors à la version
validée, et on empêche les mises à jour de la remplacer. C'est le rôle du
**verrou de version** :

```bash
dnf versionlock list
```

```text
No such command: versionlock. Please use /usr/bin/dnf --help
It could be a DNF plugin command, try: "dnf install 'dnf-command(versionlock)'"
```

La commande vient d'un greffon, non installé sur l'image du lab. Installez-le :

```bash
sudo dnf install -y python3-dnf-plugin-versionlock
```

Listez les versions de `bind-utils` que les dépôts proposent :

```bash
dnf list --showduplicates bind-utils
```

Extrait :

```text
Installed Packages
bind-utils.x86_64               32:9.18.33-30.el10_3.1                @appstream
Available Packages
bind-utils.x86_64               32:9.18.33-29.el10_3                  appstream
bind-utils.x86_64               32:9.18.33-30.el10_3                  appstream
bind-utils.x86_64               32:9.18.33-30.el10_3.1                appstream
```

Installez la plus ancienne, en donnant le nom suivi de la version. Prédisez ce
que `dnf` va faire de la version installée :

```bash
sudo dnf install -y bind-utils-9.18.33-29.el10_3
```

**Réponse :**

Extrait :

```text
Downgrading:
 bind-libs         x86_64      32:9.18.33-29.el10_3        appstream      1.3 M
 bind-license      noarch      32:9.18.33-29.el10_3        appstream       15 k
 bind-utils        x86_64      32:9.18.33-29.el10_3        appstream      226 k
```

Il la remplace par l'ancienne : `Downgrading`. Les deux paquets dont
`bind-utils` dépend suivent, pour rester dans la même version.

Verrouillez-la, puis lancez une mise à jour :

```bash
sudo dnf versionlock add bind-utils
sudo dnf upgrade -y bind-utils
rpm -q bind-utils
```

Extrait :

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

La mise à jour ne trouve rien à faire : le verrou retient la version.
`sudo dnf versionlock list` affiche les verrous en place.

À vous : retirez le verrou de `bind-utils`, remettez-le à sa dernière version,
et vérifiez la version installée. Le greffon a une sous-commande pour retirer
un verrou : `dnf versionlock --help` la donne.

**Réponse :**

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

## 📚 7. Nettoyer et ouvrir le challenge

`wget` est déjà retiré, et `bind-utils` est de nouveau à jour. Revenez sur
votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-package-management
dsoxlab run l2-package-management
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-package-management`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `No such command: versionlock` | le greffon n'est pas installé | `sudo dnf install python3-dnf-plugin-versionlock` |
| `rpm -qf` ne trouve pas le fichier | la commande n'est pas installée | `dnf provides <chemin>` cherche dans les dépôts |
| une mise à jour répond `Nothing to do` alors qu'une version plus récente existe | un verrou retient le paquet | `dnf versionlock list` |
