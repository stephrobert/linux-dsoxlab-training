# Identifier sa machine Linux

Une machine d'étude se casse et se recrée. Avant de travailler dessus, on
relève de quoi elle dispose. Ce cours vous apprend à trouver une information
précise dans la sortie d'une commande d'inventaire, à lire un fichier de
`/proc`, et à distinguer un disque de ses partitions.

Page associée : [Installer Linux dans une machine virtuelle](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/installer-vm/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-prepare-vm
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

Aucune commande du cours ne modifie la machine ni ne demande `sudo`. Chez
vous, les valeurs seront différentes de celles des exemples.

## 📚 1. Trouver une ligne précise dans la sortie de `lscpu`

Une commande d'inventaire affiche vingt lignes, et on n'en cherche souvent
qu'une. `lscpu` décrit le processeur :

```bash
lscpu
```

```text
Architecture:                            x86_64
CPU op-mode(s):                          32-bit, 64-bit
Address sizes:                           39 bits physical, 48 bits virtual
Byte Order:                              Little Endian
CPU(s):                                  2
On-line CPU(s) list:                     0,1
Vendor ID:                               GenuineIntel
Model name:                              12th Gen Intel(R) Core(TM) i7-12650H
...
```

Chaque ligne a la forme `Nom: valeur`. La sortie continue sur une vingtaine de
lignes : les premières suffisent.

Question : quel est le modèle de votre processeur ?

**Réponse :**

C'est la ligne `Model name` (`Nom de modèle` si votre système est en
français). Ici : `12th Gen Intel(R) Core(TM) i7-12650H`.

Dans une machine virtuelle, cette ligne affiche souvent le processeur du poste
qui l'héberge. Les lignes voisines donnent le nombre de processeurs et
l'architecture : vous les relèverez dans le challenge.

## 📚 2. Lire un fichier de `/proc`

Certaines informations ne se lisent pas avec une commande, mais dans un
fichier. `/proc` est un dossier où le noyau publie l'état de la machine sous
forme de fichiers. Rien n'y est écrit sur le disque : le contenu est calculé
au moment où vous le lisez.

`/proc/meminfo` décrit la mémoire. Il fait plus de cinquante lignes. `head`
affiche le début d'un fichier, et `-n 3` en garde trois lignes :

```bash
head -n 3 /proc/meminfo
```

```text
MemTotal:        1874512 kB
MemFree:         1325584 kB
MemAvailable:    1623036 kB
```

Les valeurs sont en `kB`, des kilo-octets. `MemAvailable` est la mémoire
encore disponible pour lancer de nouveaux programmes.

À vous : complétez `MemAvailable vaut : ____ kB` avec votre valeur, sans
l'unité. Est-ce plus ou moins de 1 Go ? 1 Go fait environ 1 000 000 kB.

**Réponse :**

Ici, `MemAvailable` vaut `1623036`, soit un peu plus de 1,6 Go. La valeur
change à chaque lecture, puisque la mémoire utilisée bouge sans arrêt.

`MemAvailable` est toujours plus petit que `MemTotal`, la ligne du haut, qui
est la mémoire totale de la machine.

## 📚 3. Distinguer un disque de ses partitions

Un disque se découpe en partitions, des morceaux qui servent chacun à un
usage. `lsblk` liste les disques et leurs partitions. Avant de lancer la
commande, prédisez combien de partitions porte le disque de votre machine.

```bash
lsblk
```

```text
NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
sda      8:0    0   10G  0 disk
├─sda1   8:1    0  100M  0 part /boot/efi
└─sda2   8:2    0  9.9G  0 part /
```

Regardez la colonne `TYPE` :

| `TYPE` | Ce que c'est |
|---|---|
| `disk` | un disque entier |
| `part` | une partition d'un disque |
| `rom` | un lecteur de CD ou de DVD |
| `loop` | un fichier présenté comme un disque, pas un vrai disque |

Les traits `├─` et `└─` montrent à quel disque appartient chaque partition.

Question : quelle ligne est une partition, et quelle est sa taille ?

**Réponse :**

Ici, `sda1` (100 Mo) et `sda2` (9,9 Go) sont des partitions, de type `part`.
Elles appartiennent au disque `sda`, de type `disk`. La colonne
`MOUNTPOINTS` dit où chaque partition est rangée dans l'arborescence : `/`
est la racine.

## 📚 4. Vérifier qu'un nom est bien un disque

Le noyau liste les disques dans le dossier `/sys/block`. À vous, sans
commande donnée : affichez le contenu de ce dossier.

Question avant la réponse : la partition relevée à l'exercice 3 y figure-t-elle ?

**Réponse :**

```text
student@ubuntu-vm:~$ ls /sys/block
loop0  loop1  loop2  loop3  loop4  loop5  loop6  loop7  sda
```

Non. `/sys/block` ne liste que des disques entiers et des périphériques comme
les `loop`. On y trouve `sda`, mais pas `sda1` ni `sda2`.

Les `loop` y figurent, mais ce ne sont pas des disques. Pour nommer un
disque, prenez une ligne de type `disk` dans `lsblk`, et écrivez son nom sans
`/dev/` devant.

## 📚 5. Reporter ses relevés dans un fichier

Le challenge se rend dans un fichier à compléter. Vous connaissez le geste :
ici, vous le faites seul.

Créez `/tmp/inventaire.txt` avec votre éditeur, avec ces trois lignes :

```text
MODELE_CPU:
MEM_DISPO_KB:
PARTITION:
```

Complétez-les avec vos relevés des exercices 1, 2 et 3. Enregistrez, quittez,
puis affichez le fichier.

**Réponse :**

```text
student@ubuntu-vm:~$ cat /tmp/inventaire.txt
MODELE_CPU: 12th Gen Intel(R) Core(TM) i7-12650H
MEM_DISPO_KB: 1623036
PARTITION: sda2
```

Le nombre est écrit sans `kB`, et la partition sans `/dev/`. Si `cat` affiche
des valeurs vides, le fichier n'a pas été enregistré : rouvrez-le, puis
Ctrl+O et Entrée dans nano avant Ctrl+X.

## 🧹 Nettoyage

Supprimez le fichier d'essai :

```bash
rm /tmp/inventaire.txt
```

## 🎯 Le challenge

Si vous êtes sorti du dossier de travail du lab, revenez-y : `cd`, une
espace, puis le chemin relevé au début avec `pwd`.

Affichez le fichier du challenge sans le modifier :

```bash
cat vm-info.txt
```

Vous y voyez quatre champs qui attendent leur valeur. Suivez maintenant
l'énoncé du challenge (`dsoxlab challenge`). Si vous abîmez le fichier,
`dsoxlab reset l1-prepare-vm` vous rend le fichier de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `lsblk` affiche des `loop` | ce sont des fichiers présentés comme des disques | ignorez-les, prenez une ligne de type `disk` |
| la validation refuse le nom du disque | c'est une partition, ou il reste `/dev/` | le nom de la ligne `disk` dans `lsblk`, seul |
| la validation refuse la mémoire | il reste `kB`, ou c'est une autre ligne | le nombre de la ligne `MemTotal`, seul |
| `lscpu` affiche des noms en français | le système est en français | mêmes lignes, autres noms : `Nom de modèle` pour `Model name` |
