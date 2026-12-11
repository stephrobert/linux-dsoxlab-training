# Cartographier Linux : noyau, distribution et répertoires clés

Linux, au sens strict, est un noyau. Une distribution l'assemble avec tout le
reste : les commandes, l'installateur, les paquets. Ce cours vous fait relever
sur votre machine la version du noyau, celle de la distribution, et lire le
contenu d'un dossier en distinguant les fichiers des dossiers.

Page associée : [Les notions de base de Linux](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/notions/).

Les familles de distributions viennent dans le lab suivant,
`l1-choose-distro`, et le détail de l'arborescence dans `l1-linux-filesystem`.

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-discover-linux-map
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge. Puis allez dans votre répertoire
personnel avec `cd`.

Les cinq premiers exercices lisent sans rien modifier. Au sixième, vous
écrivez un fichier d'essai, que vous effacez ensuite. Aucune commande ne
demande `sudo`.

Chez vous, les numéros et les noms de fichiers seront différents de ceux des
exemples : c'est le but, vous relevez votre propre machine.

## 📚 1. Afficher la version du noyau qui tourne

La leçon explique que Linux est un noyau. Une commande dit lequel tourne sur
votre machine. `uname` affiche des informations sur le noyau, et `-r` demande
sa version :

```bash
uname -r
```

```text
6.8.0-155-generic
```

Sur Debian 12, la réponse ressemble à `6.1.0-58-amd64`. Sur AlmaLinux ou
RHEL 10, à `6.12.0-264.24.1.el10_3.x86_64`.

Question : ce numéro, est-ce la version de votre Ubuntu, Debian ou RHEL ?
Gardez la question en tête, l'exercice 3 y répond.

## 📚 2. Lister un dossier et comparer avec ce qui tourne

`ls` affiche le contenu d'un dossier. `/boot` est le dossier du démarrage :
il contient les noyaux installés. Avant de lancer la commande, prédisez
combien de fichiers commencent par `vmlinuz-`.

```bash
ls /boot
```

```text
config-6.8.0-155-generic      initrd.img.old
efi                           System.map-6.8.0-155-generic
grub                          vmlinuz
initrd.img                    vmlinuz-6.8.0-155-generic
initrd.img-6.8.0-155-generic  vmlinuz.old
```

À vous : comparez le numéro écrit après `vmlinuz-` avec la réponse de
`uname -r` à l'exercice 1.

**Réponse :**

Ici, un seul fichier commence par `vmlinuz-`, et son numéro est celui de
`uname -r`. Le noyau installé est celui qui tourne.

S'il y a deux fichiers `vmlinuz-` et que `uname -r` affiche le plus ancien, un
nouveau noyau est installé mais pas encore utilisé : il attend un
redémarrage. Installer un noyau ne le fait pas tourner.

Sur Ubuntu, `vmlinuz` et `vmlinuz.old`, sans numéro, sont des raccourcis vers
un noyau. Debian range ce raccourci à la racine, `/vmlinuz`, et non dans
`/boot`. AlmaLinux n'en a pas.

## 📚 3. Lire la carte d'identité de la distribution

Le fichier `/etc/os-release` décrit la distribution installée. `cat` affiche
le contenu d'un fichier :

```bash
cat /etc/os-release
```

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
VERSION="24.04.5 LTS (Noble Numbat)"
VERSION_CODENAME=noble
ID=ubuntu
ID_LIKE=debian
HOME_URL="https://www.ubuntu.com/"
...
```

Chaque ligne a la forme `NOM=valeur`. Les plus utiles :

| Ligne | Ce qu'elle contient |
|---|---|
| `PRETTY_NAME` | le nom complet, pour un humain |
| `NAME` | le nom de la distribution |
| `VERSION_ID` | le numéro de version de la distribution |
| `ID` | l'identifiant court de la distribution, en minuscules |
| `ID_LIKE` | les distributions dont elle est proche |

Question : quelle ligne donne la version de votre distribution, et que
vaut-elle sans les guillemets ?

**Réponse :**

C'est `VERSION_ID`. Ici, elle vaut `24.04`. Les guillemets entourent la
valeur, ils n'en font pas partie.

Comparez avec l'exercice 1 : `24.04` d'un côté, `6.8.0-155-generic` de
l'autre. Les deux numéros n'ont aucun rapport. Le noyau et la distribution
sont deux projets, avec chacun leur numérotation.

Sur AlmaLinux et RHEL, toutes les valeurs sont entre guillemets, `ID`
compris :

```text
ID="almalinux"
ID_LIKE="rhel centos fedora"
VERSION_ID="10.3"
```

## 📚 4. Reconnaître un fichier d'un dossier

Un dossier contient des fichiers et d'autres dossiers. `ls` seul ne les
distingue pas. L'option `-l` affiche une ligne détaillée par élément :

```bash
ls -l /boot
```

```text
total 44757
-rw-r--r-- 1 root root   287761 Dec  2 09:58 config-6.8.0-155-generic
drwxr-xr-x 3 root root      512 Jan  1  1970 efi
drwxr-xr-x 5 root root     4096 Dec 10 07:47 grub
lrwxrwxrwx 1 root root       28 Dec 10 07:46 initrd.img -> initrd.img-6.8.0-155-generic
-rw-r--r-- 1 root root 21242339 Dec 10 07:46 initrd.img-6.8.0-155-generic
lrwxrwxrwx 1 root root       28 Dec 10 07:46 initrd.img.old -> initrd.img-6.8.0-155-generic
-rw------- 1 root root  9161713 Dec  2 09:58 System.map-6.8.0-155-generic
lrwxrwxrwx 1 root root       25 Dec 10 07:46 vmlinuz -> vmlinuz-6.8.0-155-generic
-rw------- 1 root root 15124872 Dec  2 11:17 vmlinuz-6.8.0-155-generic
lrwxrwxrwx 1 root root       25 Dec 10 07:46 vmlinuz.old -> vmlinuz-6.8.0-155-generic
```

Ne regardez que le premier caractère de chaque ligne :

| Premier caractère | Type |
|---|---|
| `-` | un fichier |
| `d` | un dossier (*directory*) |
| `l` | un lien, c'est-à-dire un raccourci vers un autre fichier |

Les autres colonnes (droits, propriétaire, taille, date) viennent plus tard,
dans `l1-permissions-ugo`.

Question : quelles entrées de `/boot` sont des dossiers ?

**Réponse :**

`efi` et `grub`, dont la ligne commence par `d`. Sur AlmaLinux et RHEL, ce
sont `efi`, `grub2` et `loader`.

À vous, sans commande donnée : listez `/var` avec la même option, et trouvez
le dossier où le système range ses journaux (*logs*).

**Réponse :**

```text
drwxrwxr-x  5 root syslog 4096 Dec 11 09:59 log
```

C'est `log`, et sa ligne commence par `d` : c'est un dossier. Son chemin
complet est `/var/log`.

## 📚 5. Vérifier qu'un nom existe avant de l'écrire

La validation compare chacune de vos réponses à la machine réelle. Une faute
de frappe suffit à échouer. Lancez cette commande, qui contient une faute
volontaire (`x` au lieu de `z`) :

```bash
ls -l /boot/vmlinux
```

```text
ls: cannot access '/boot/vmlinux': No such file or directory
```

Le système dit que ce nom n'existe pas. Le message peut être en français sur
votre machine.

Deux touches évitent de tout retaper. La flèche Haut rappelle la commande
précédente. Tab complète un nom de fichier commencé. À vous : corrigez la
commande avec ces deux touches.

**Réponse :**

Flèche Haut pour rappeler la commande, effacez le `x`, tapez `z-`, puis Tab.
Le shell complète le nom :

```text
-rw------- 1 root root 15124872 Dec  2 11:17 /boot/vmlinuz-6.8.0-155-generic
```

Un nom complété par Tab existe forcément. C'est le moyen le plus sûr de
recopier un nom sans faute.

## 📚 6. Reporter ses relevés dans un fichier

Le challenge se rend dans un fichier à compléter. La leçon d'accueil de la
formation présente l'éditeur nano : ici, vous vous en servez seul.

Créez `/tmp/carte.txt` avec votre éditeur, avec ces trois lignes :

```text
NOYAU:
VERSION_DISTRO:
DOSSIER_BOOT:
```

Complétez chacune avec vos relevés : la version du noyau (exercice 1), la
version de la distribution sans guillemets (exercice 3), et le nom d'un
dossier de `/boot` (exercice 4). Enregistrez, quittez, puis affichez le
fichier.

**Réponse :**

```text
student@ubuntu-vm:~$ cat /tmp/carte.txt
NOYAU: 6.8.0-155-generic
VERSION_DISTRO: 24.04
DOSSIER_BOOT: grub
```

Deux symptômes disent qu'un enregistrement manque :

- `cat` répond `No such file or directory` : rien n'a été enregistré, le
  fichier n'existe pas ;
- `cat` montre les étiquettes sans valeur après les `:` : seule une première
  version a été enregistrée, avant que vous complétiez les lignes.

Dans les deux cas, rouvrez le fichier, complétez-le, puis Ctrl+O et Entrée
dans nano avant Ctrl+X.

## 🧹 Nettoyage

Supprimez le fichier d'essai :

```bash
rm /tmp/carte.txt
```

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Collez-le avec Ctrl+Maj+V, ou tapez-le en vous
aidant de Tab.

Affichez le fichier du challenge sans le modifier :

```bash
cat notions.md
```

Vous y voyez quatre champs qui attendent leur valeur. Suivez maintenant
l'énoncé du challenge (`dsoxlab challenge`). Si vous abîmez le fichier,
`dsoxlab reset l1-discover-linux-map` vous rend le fichier de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `uname -r` ne donne pas le noyau le plus récent de `/boot` | un nouveau noyau attend un redémarrage | rien à faire pour ce lab : relevez ce que donne `uname -r` |
| « quelle version de Linux ? » : deux numéros possibles | noyau et distribution ont chacun le leur | noyau : `uname -r` ; distribution : `VERSION_ID` dans `/etc/os-release` |
| `No such file or directory` | faute dans le nom | rappelez la commande avec Haut et complétez le nom avec Tab |
| `ls` n'affiche pas si c'est un fichier ou un dossier | `ls` seul ne le dit pas | `ls -l`, et lisez le premier caractère |
