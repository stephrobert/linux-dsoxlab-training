# Créer des partitions GPT sur un disque avec parted

Un disque neuf n'a pas de table de partitions. Cette table est le sommaire du
disque : elle dit où commence et où finit chaque partition. Sans elle, aucun
système de fichiers, aucun volume LVM, aucun RAID. `parted` écrit la table
(`mklabel`), puis découpe les partitions entre deux bornes (`mkpart`).

Le cours découpe des partitions `essai1`, `essai2` et `essai3`, de 300, 700 et
500 Mio. Le challenge vous demandera d'autres tailles.

Page associée : [Gérer les partitions sous Linux](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/partitions/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-partition-gpt
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

`dsoxlab` tourne sur votre poste, mais les partitions se créent sur la machine
du lab. Relevez d'abord le nom de votre poste :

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

L'invite affiche maintenant `alma-rhcsa-1`. Tout ce qui suit se tape **là**,
jamais sur votre poste : les commandes de ce cours effacent un disque sans
poser de question. Sur votre poste, elles effaceraient le vôtre.

Repérez maintenant le disque à découper :

```bash
lsblk -o NAME,SIZE,TYPE,MOUNTPOINTS
```

Question : quel disque porte le système ? Lequel n'a ni partition ni point de
montage ?

**Réponse :**

```text
NAME    SIZE TYPE MOUNTPOINTS
sr0      48K rom
vda      20G disk
├─vda1    1M part
├─vda2  200M part /boot/efi
├─vda3    1G part /boot
└─vda4 18.8G part /
vdb      10G disk
```

`vda` porte `/`, `/boot` et `/boot/efi` : on n'y touche pas. `vdb`, 10 Gio,
sans partition, est le disque de réserve. C'est lui, et lui seul, que vous
allez découper et effacer. Il sert aussi aux autres labs de stockage, qui le
remettent en état à leur lancement. Sur une autre machine, il peut s'appeler
`sdb` : lisez la sortie, ne supposez pas.

## 📚 2. Lire un disque vierge

Prédisez : que va dire `parted` d'un disque qui n'a pas de table ?

```bash
sudo parted -s /dev/vdb print
```

**Réponse :**

```text
Error: /dev/vdb: unrecognised disk label
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 10.7GB
Sector size (logical/physical): 512B/512B
Partition Table: unknown
Disk Flags:
```

`unrecognised disk label` : aucune table. Repérez la ligne
`Partition Table:`. Vous la relirez à chaque étape : `unknown`, puis `msdos`,
puis `gpt`. L'option `-s` fait travailler `parted` sans poser de question.

## 📚 3. La limite du MBR

Le MBR, l'ancien format de table, s'appelle `msdos` dans `parted`. Posez-en
un, puis créez une première partition de 100 Mio :

```bash
sudo parted -s /dev/vdb mklabel msdos
sudo parted -s /dev/vdb mkpart primary 1MiB 101MiB
```

En `msdos`, le mot après `mkpart` est le type de la partition : `primary`,
une partition principale. La partition va de la borne de début à la borne de
fin, et on commence à `1MiB` pour bien aligner les données sur le disque.

À vous : créez trois autres partitions de 100 Mio, à la suite. Écrivez leurs
bornes.

**Réponse :**

```bash
sudo parted -s /dev/vdb mkpart primary 101MiB 201MiB
sudo parted -s /dev/vdb mkpart primary 201MiB 301MiB
sudo parted -s /dev/vdb mkpart primary 301MiB 401MiB
```

Prédisez : `parted` accepte-t-il une cinquième partition, de `401MiB` à
`501MiB` ?

**Réponse :**

```text
Error: Can't create any more partitions.
```

Un MBR ne décrit que quatre partitions principales. Sa seconde limite est la
taille. Sur un disque de 3 Tio, `parted` refuse une partition qui prend tout
le disque :

```text
Error: partition length of 6442448896 sectors exceeds the
msdos-partition-table-imposed maximum of 4294967295
```

Question : sachant qu'un secteur fait 512 octets, quelle est la plus grande
partition qu'un MBR peut décrire ?

**Réponse :**

4 294 967 295 × 512 octets, soit environ 2 199 milliards d'octets : 2 Tio. GPT
n'a ni l'une ni l'autre de ces limites.

## 📚 4. `mklabel gpt` efface tout

Prédisez : après la commande suivante, que restera-t-il des quatre
partitions ? `parted` va-t-il demander une confirmation ?

```bash
sudo parted -s /dev/vdb mklabel gpt
sudo parted -s /dev/vdb print
```

**Réponse :**

```text
Model: Virtio Block Device (virtblk)
Disk /dev/vdb: 10.7GB
Sector size (logical/physical): 512B/512B
Partition Table: gpt
Disk Flags:

Number  Start  End  Size  File system  Name  Flags
```

Plus aucune partition, et aucune question : `mklabel` écrit une table neuve
par-dessus l'ancienne. C'est pour cela qu'on relit `lsblk` avant, à chaque
fois.

## 📚 5. Deux partitions à la suite

En GPT, le mot après `mkpart` change de rôle : c'est le **nom** de la
partition. Sa taille est l'écart entre ses deux bornes.

À vous : créez `essai1` de 300 Mio, à partir de `1MiB`, puis `essai2` de
700 Mio juste après, sans trou. Vérifiez ensuite avec `print`, puis avec
`lsblk /dev/vdb`.

**Réponse :**

```bash
sudo parted -s /dev/vdb mkpart essai1 1MiB 301MiB
sudo parted -s /dev/vdb mkpart essai2 301MiB 1001MiB
sudo parted -s /dev/vdb print
```

```text
Number  Start   End     Size   File system  Name    Flags
 1      1049kB  316MB   315MB               essai1
 2      316MB   1050MB  734MB               essai2
```

```text
NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vdb    252:16   0   10G  0 disk
├─vdb1 252:17   0  300M  0 part
└─vdb2 252:18   0  700M  0 part
```

Les deux disent la même taille dans deux unités. `parted` affiche des
mégaoctets (1 MB = 1 000 000 octets), `lsblk` des mébioctets
(1 Mio = 1 048 576 octets) : 300 Mio font 315 MB.

## 📚 6. Le noyau et `/dev`

Juste après `mkpart`, regardez ce que le noyau connaît, puis les fichiers de
`/dev` :

```bash
grep vdb /proc/partitions
ls -l /dev/vdb1 /dev/vdb2
```

```text
 252       16   10485760 vdb
 252       17     307200 vdb1
 252       18     716800 vdb2
```

```text
brw-rw----. 1 root disk 252, 17 Dec 11 16:48 /dev/vdb1
brw-rw----. 1 root disk 252, 18 Dec 11 16:48 /dev/vdb2
```

Question : le noyau voit-il déjà les partitions ?

**Réponse :**

Oui : `parted` l'a prévenu lui-même. Les fichiers `/dev/vdb1` et `/dev/vdb2`,
eux, sont créés par udev, le service qui gère `/dev`, parfois avec un léger
retard : juste après `mkpart`, il arrive que `/dev/vdb1` n'existe pas encore.
Deux commandes règlent ces cas :

```bash
sudo partprobe /dev/vdb
sudo udevadm settle
```

`partprobe` demande au noyau de relire la table, utile quand un autre outil
l'a modifiée sans le prévenir. `udevadm settle` attend qu'udev ait fini. Avant
de formater une partition toute neuve, lancez le second.

## 📚 7. Des bornes qui se chevauchent

Créez une troisième partition qui commence à 900 Mio :

```bash
sudo parted -s /dev/vdb mkpart essai3 900MiB 1400MiB
```

```text
Error: You requested a partition from 944MB to 1468MB (sectors 1843200..2867199).
The closest location we can manage is 1050MB to 1468MB (sectors 2050048..2867199).
```

À vous : trouvez où commence l'espace libre avec
`sudo parted -s /dev/vdb print free`, puis créez `essai3` de 500 Mio à cet
endroit.

**Réponse :**

```text
Number  Start   End     Size    File system  Name    Flags
        17.4kB  1049kB  1031kB  Free Space
 1      1049kB  316MB   315MB                essai1
 2      316MB   1050MB  734MB                essai2
        1050MB  10.7GB  9688MB  Free Space
```

900 Mio tombe au milieu d'`essai2`. L'espace libre commence à la fin
d'`essai2`, `1001MiB` :

```bash
sudo parted -s /dev/vdb mkpart essai3 1001MiB 1501MiB
```

## 📚 8. Le type d'une partition

Une partition porte aussi un type, qui dit à quoi elle sert. Une partition
destinée à LVM se marque avec le drapeau `lvm` :

```bash
sudo parted -s /dev/vdb set 1 lvm on
sudo parted -s /dev/vdb print
```

Question : où voyez-vous le changement ?

**Réponse :**

```text
Number  Start   End     Size   File system  Name    Flags
 1      1049kB  316MB   315MB               essai1  lvm
 2      316MB   1050MB  734MB               essai2
 3      1050MB  1574MB  524MB               essai3
```

Dans la colonne `Flags` de la partition 1. Le chiffre après `set` est le
numéro de la partition.

## 📚 9. Sauvegarder et restaurer la table

Une table effacée par erreur se restaure, à condition d'en avoir une copie.
`sfdisk --dump` l'écrit en texte. Enregistrez-la dans votre répertoire :

```bash
sudo sfdisk --dump /dev/vdb > ~/table-vdb.txt
cat ~/table-vdb.txt
```

```text
label: gpt
label-id: 335D050E-293F-4A62-B282-1139F9DC0224
device: /dev/vdb
unit: sectors
first-lba: 34
last-lba: 20971486
sector-size: 512

/dev/vdb1 : start=        2048, size=      614400, type=E6D6D379-F507-44C2-A23C-238F2A3DF928, uuid=AEE550BF-7068-4026-8153-ED84120A212A, name="essai1"
/dev/vdb2 : start=      616448, size=     1433600, type=0FC63DAF-8483-4772-8E79-3D69D8477DE4, uuid=6EA6F85D-0BBC-49D5-9F6E-FBD736EC4FFD, name="essai2"
/dev/vdb3 : start=     2050048, size=     1024000, type=0FC63DAF-8483-4772-8E79-3D69D8477DE4, uuid=7E9C4479-625D-45B0-AB29-A9405A5D9CF5, name="essai3"
```

Chaque partition y figure avec son début, sa taille, son type et son nom. Le
type de `essai1` n'est pas celui des deux autres : c'est le drapeau `lvm`.

Effacez la table, puis constatez :

```bash
sudo wipefs -a /dev/vdb
lsblk /dev/vdb
```

```text
/dev/vdb: 8 bytes were erased at offset 0x00000200 (gpt): 45 46 49 20 50 41 52 54
/dev/vdb: 8 bytes were erased at offset 0x27ffffe00 (gpt): 45 46 49 20 50 41 52 54
/dev/vdb: 2 bytes were erased at offset 0x000001fe (PMBR): 55 aa
/dev/vdb: calling ioctl to re-read partition table: Success
```

`wipefs` efface les signatures, les quelques octets qui disent ce qu'il y a
sur un disque : la table GPT au début du disque, sa copie de secours à la fin
(l'offset est la position, comptée depuis le début du disque), et le MBR de
protection. `lsblk` ne montre plus que `vdb`.

À vous : restaurez la table avec `sfdisk`, qui lit le fichier sur son entrée,
puis vérifiez avec `print`.

**Réponse :**

```bash
sudo sfdisk /dev/vdb < ~/table-vdb.txt
sudo parted -s /dev/vdb print
```

`sfdisk` termine par `The partition table has been altered.`, et `print`
montre les trois partitions, avec leurs noms et le drapeau `lvm`.

## 📚 10. La signature qui revient, puis le nettoyage

Formatez `essai1`, puis effacez seulement la table du disque et recréez une
partition au même endroit :

```bash
sudo mkfs.xfs -f /dev/vdb1
sudo wipefs -a /dev/vdb
sudo parted -s /dev/vdb mklabel gpt
sudo parted -s /dev/vdb mkpart essai1 1MiB 301MiB
```

Prédisez : la nouvelle partition est-elle vierge ? Vérifiez :

```bash
sudo lsblk -f /dev/vdb
```

**Réponse :**

```text
NAME   FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb
└─vdb1 xfs                d6320494-df02-475f-bfec-9bfadedd8054
```

Non : le système de fichiers XFS est revenu. Effacer la table du disque n'a
pas touché la signature XFS, écrite au début de la partition. Dès qu'une
partition recouvre à nouveau cet endroit, elle réapparaît. D'où l'ordre du
nettoyage : les partitions d'abord, le disque ensuite.

Nettoyez :

```bash
sudo wipefs -a /dev/vdb1
sudo wipefs -a /dev/vdb
sudo lsblk -f /dev/vdb
rm ~/table-vdb.txt
```

`lsblk -f` ne montre plus que `vdb`, sans partition ni signature : le disque
est dans l'état de départ du challenge.

## 🎯 Le challenge

Restez sur `alma-rhcsa-1.lab` et suivez l'énoncé du challenge
(`dsoxlab challenge`, à lancer depuis votre poste). Quand vous avez fini,
revenez sur votre poste avec `exit`, puis cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l2-partition-gpt`.
`dsoxlab reset l2-partition-gpt` remet le disque dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `lsblk` montre d'autres disques que `vda` et `vdb` | les commandes sont tapées sur votre poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `unrecognised disk label` | le disque n'a pas de table | `mklabel gpt` |
| `Can't create any more partitions.` | table `msdos` et quatre partitions principales | passez en `gpt` |
| `The closest location we can manage is ...` | les bornes chevauchent une partition existante | `print free`, puis repartez de la fin de la dernière partition |
| une partition a une taille inattendue | bornes mal calculées | taille = borne de fin moins borne de début |
| `/dev/vdb1` n'existe pas juste après `mkpart` | udev n'a pas fini | `sudo udevadm settle` |
| un ancien système de fichiers réapparaît | signature restée dans une partition | `wipefs -a` sur les partitions, puis sur le disque |
