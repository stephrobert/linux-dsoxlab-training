# Reconnaître la famille de sa distribution

Deux grandes familles se partagent les serveurs Linux : la famille Debian
(Debian, Ubuntu) et la famille Red Hat (RHEL, Rocky Linux, AlmaLinux). Ce cours
vous apprend à reconnaître la famille d'une machine, à vérifier si une commande
y est installée, et à écrire la commande d'installation de chaque famille.

Page associée : [Choisir une distribution Linux pour serveur](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/distributions-serveur/).

Le fichier `/etc/os-release` a été vu au lab précédent,
`l1-discover-linux-map`.

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-choose-distro
```

Le cours ne crée aucun fichier et n'installe rien : vous pouvez rester dans
ce dossier. Aucune commande ne demande `sudo`.

## 📚 1. Déduire la famille à partir de `ID` et `ID_LIKE`

La famille ne se devine pas au nom de la distribution : elle se lit dans
`/etc/os-release`. Deux lignes comptent :

- `ID` : l'identifiant de la distribution ;
- `ID_LIKE` : la ou les familles dont elle dérive.

Voici ces lignes sur trois distributions. Pour chacune, écrivez la famille
(`debian`, `rhel` ou `suse`) avant de lire la réponse.

Kali Linux :

```text
ID=kali
ID_LIKE=debian
```

Rocky Linux 10 :

```text
ID="rocky"
ID_LIKE="rhel centos fedora"
```

openSUSE Tumbleweed :

```text
ID="opensuse-tumbleweed"
ID_LIKE="opensuse suse"
```

**Réponse :**

Kali est de la famille `debian`, Rocky de la famille `rhel`, openSUSE de la
famille `suse`. `ID_LIKE` donne la famille. Quand il cite plusieurs noms,
prenez le premier qui est une famille : `debian`, `rhel`, `suse`, `arch` ou
`alpine`. Pour Rocky, c'est `rhel`. Une distribution dérivée d'Ubuntu écrit
souvent `ID_LIKE="ubuntu debian"` : `ubuntu` n'est pas une famille, la famille
est `debian`. Si la ligne `ID_LIKE` ne cite aucune famille, la famille est dans
la ligne `ID`. C'est le cas de Red Hat Enterprise Linux 10 :

```text
ID="rhel"
ID_LIKE="centos fedora"
```

Une distribution sans ligne `ID_LIKE` est elle-même à la tête de sa famille.
C'est le cas de Debian : son `/etc/os-release` contient `ID=debian` et aucune
ligne `ID_LIKE`.

## 📚 2. Lire votre propre `/etc/os-release`

À vous, sans commande donnée : affichez le fichier qui décrit votre
distribution, avec la commande vue au lab précédent. Relevez `PRETTY_NAME` et
`VERSION_ID`.

Question : votre fichier a-t-il une ligne `ID_LIKE` ? Répondez par oui ou non.
La famille, vous la déduirez dans le challenge.

**Réponse :**

La commande est `cat /etc/os-release`. Sur une Ubuntu 24.04, `PRETTY_NAME`
vaut `"Ubuntu 24.04.5 LTS"` et `VERSION_ID` vaut `"24.04"`, et il y a une
ligne `ID_LIKE`. Sur Debian, il n'y en a pas.

`PRETTY_NAME` est fait pour être lu par un humain. `ID` est fait pour être lu
par un script : il est court, en minuscules, et ne change pas d'une version à
l'autre.

## 📚 3. Savoir si une commande est installée

Avant de suivre une procédure, vérifiez que l'outil existe sur la machine.
`command -v` suivi d'un nom affiche le chemin du programme si la commande
existe, et rien du tout sinon :

```bash
command -v vi
```

```text
/usr/bin/vi
```

Un chemin s'affiche : `vi` est installé.

À vous : vérifiez si `mc` est installé. `mc` est un gestionnaire de fichiers
en mode texte.

**Réponse :**

```text
student@ubuntu-vm:~$ command -v mc
student@ubuntu-vm:~$
```

Rien ne s'affiche : `mc` n'est pas installé sur cette machine. Si vous
lancez quand même la commande, le shell répond :

```text
-bash: mc: command not found
```

Sur une Ubuntu qui a le paquet `command-not-found`, comme une Ubuntu Server, la
réponse propose aussi le paquet à installer :

```text
Command 'mc' not found, but can be installed with:
sudo apt install mc
```

Dans les deux cas, la commande n'existe pas sur la machine.

Chez vous, `mc` est peut-être installé : un chemin s'affiche alors.

## 📚 4. Une commande absente ne dit pas la famille

Un tutoriel demande `netplan`, un autre `nmcli`. Ce sont deux outils de
configuration du réseau. Vérifiez si chacun est installé chez vous, avec la
commande de l'exercice 3.

Sur trois machines installées à partir d'une image minimale, voici ce qu'on
obtient :

| Machine | `netplan` | `nmcli` |
|---|---|---|
| Ubuntu 24.04 | `/usr/sbin/netplan` | rien |
| Debian 12 | rien | rien |
| AlmaLinux 10 | rien | `/bin/nmcli` |

Question : si `netplan` est absent, est-ce que la machine est de la famille
Red Hat ?

**Réponse :**

Rien ne permet de le dire. `command -v netplan` ne répond rien sur AlmaLinux,
de la famille Red Hat, ni sur cette Debian, de la famille Debian. Sur cette
Debian, pourtant, `netplan` est installé. `command -v` ne cherche que dans les
dossiers listés par la variable `PATH`, et `/usr/sbin`, où vit `netplan`,
n'est pas dans celui de ce compte. Une réponse vide dit seulement que la
commande n'est pas trouvée par ce compte. La présence d'un outil dépend de ce
qui a été installé et de qui le cherche, pas de la famille. Pour connaître la
famille, lisez `/etc/os-release`, comme à l'exercice 1.

## 📚 5. Écrire la commande d'installation de l'autre famille

La commande d'installation est la première chose qui change d'une famille à
l'autre. Un collègue sur une AlmaLinux tape `apt install mc` et obtient :

```text
[student@alma-vm ~]$ apt install mc
-bash: apt: command not found
```

Question : qu'aurait-il fallu écrire ? Et à l'inverse, pour un collègue sur
Debian qui a tapé `dnf install mc` ?

Écrivez seulement les deux commandes, ne les lancez pas.

**Réponse :**

Sur AlmaLinux, famille Red Hat : `sudo dnf install mc`. Sur Debian, famille
Debian : `sudo apt install mc`.

`sudo` lance une commande avec les droits d'administration : installer un
logiciel en a besoin. Ce lab vous demande d'**écrire** la commande, pas de la
lancer : vous n'installez rien.

## 📚 6. Relier une situation à une distribution

Le choix de la distribution décide des commandes que vous taperez ensuite.
Répondez à l'aide du tableau « Quelle distribution choisir ? » de la leçon :

1. Vous préparez la RHCSA. Quelle distribution installez-vous, et avec quel
   gestionnaire de paquets installerez-vous un logiciel ?
2. Vous montez un serveur web chez un hébergeur cloud. Mêmes questions.

**Réponse :**

1. Rocky Linux ou AlmaLinux, compatibles avec RHEL, sur laquelle se passe
   l'examen. Famille Red Hat, donc `dnf`.
2. Ubuntu Server LTS ou Debian. Famille Debian, donc `apt`.

## 🎯 Le challenge

Le cours n'a rien créé : il n'y a rien à nettoyer.

Si vous êtes sorti du dossier de travail du lab, revenez-y avec `cd` suivi de
son chemin. Affichez le fichier du challenge sans le modifier :

```bash
cat choix-distro.txt
```

Vous y voyez trois champs qui attendent leur valeur. Suivez maintenant
l'énoncé du challenge (`dsoxlab challenge`). Si vous abîmez le fichier,
`dsoxlab reset l1-choose-distro` vous rend le fichier de départ.

## Repères

Ce qui change d'une famille à l'autre, et où vous le pratiquerez :

| Sujet | Famille Debian | Famille Red Hat | Lab |
|---|---|---|---|
| Paquets | `apt` | `dnf` | `l2-package-management` |
| Réseau | Netplan (Ubuntu) | NetworkManager | `l4-network-static-persist` |
| Pare-feu | ufw (Ubuntu) | firewalld | `l4-firewall-persist` |
| Sécurité | AppArmor | SELinux | `l4-selinux-context-fix` |
