# Créer et étiqueter un système de fichiers XFS, puis le monter

Une partition n'est qu'un espace réservé. Pour y ranger des fichiers, il faut
y créer un système de fichiers : c'est le rôle de `mkfs.xfs`. XFS est le
système de fichiers par défaut de RHEL et d'AlmaLinux. Une étiquette, le
label, lui donne un nom lisible. Le montage le rattache ensuite à un
répertoire de l'arborescence.

Le cours crée ses propres partitions dans l'espace libre du disque, les
étiquette `archives` puis `depot`, et les monte sur `/mnt/essai`. Le
challenge vous demandera une autre étiquette, à un autre endroit, sur la
partition que le lab a préparée.

Page associée : [Administrer un système de fichiers XFS](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/xfs/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-filesystem-create-xfs
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

`dsoxlab` tourne sur votre poste, mais le disque à formater est sur la machine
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
jamais sur votre poste.

Repérez le disque et l'espace libre. L'option `free` de `parted` affiche aussi
l'espace qui n'appartient à aucune partition :

```bash
lsblk -f
sudo parted -s /dev/vdb print free
```

Questions : quel disque porte `/` ? Quelle partition n'a pas de système de
fichiers ? Où commence l'espace libre ?

**Réponse :**

```text
vdb
└─vdb1
```

```text
Number  Start   End     Size    File system  Name     Flags
        17.4kB  1049kB  1031kB  Free Space
 1      1049kB  2149MB  2147MB               primary
        2149MB  10.7GB  8589MB  Free Space
```

`vda` porte `/` : on n'y touche jamais. `vdb1`, 2 Gio, sans rien dans la
colonne `FSTYPE`, est la partition du challenge : le cours n'y touche pas.
L'espace libre commence à 2149 MB, soit `2049MiB` : `parted` affiche des
mégaoctets décimaux, la partition finit à 2049 Mio. Ce disque sert à tous les
labs de stockage, et chaque lab le remet en état à son lancement.

## 📚 2. Créer deux partitions d'essai

C'est le geste du lab précédent. À vous : créez `petite`, de 200 Mio, juste
après `vdb1`, puis `essai`, de 1 Gio, juste après. Attendez qu'udev crée les
fichiers de `/dev`, puis vérifiez :

```bash
sudo udevadm settle
lsblk /dev/vdb
```

**Réponse :**

```bash
sudo parted -s /dev/vdb mkpart petite 2049MiB 2249MiB
sudo parted -s /dev/vdb mkpart essai 2249MiB 3273MiB
```

```text
NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS
vdb    252:16   0   10G  0 disk
├─vdb1 252:17   0    2G  0 part
├─vdb2 252:18   0  200M  0 part
└─vdb3 252:19   0    1G  0 part
```

## 📚 3. Formater : deux refus

Prédisez : `mkfs.xfs` accepte-t-il de formater la petite partition ?

```bash
sudo mkfs.xfs -L archives /dev/vdb2
```

**Réponse :**

```text
Filesystem must be larger than 300MB.
```

Suivi du rappel des options. XFS refuse une partition de moins de 300 Mo.
Formatez la grande, avec la même commande :

```bash
sudo mkfs.xfs -L archives /dev/vdb3
```

Extrait de la sortie :

```text
meta-data=/dev/vdb3              isize=512    agcount=4, agsize=65536 blks
data     =                       bsize=4096   blocks=262144, imaxpct=25
log      =internal log           bsize=4096   blocks=16384, version=2
```

`agcount=4` : XFS découpe la partition en quatre groupes d'allocation, des
zones qu'il gère en parallèle. `bsize=4096` : il range les données par blocs
de 4096 octets. `internal log` : son journal est dans la partition.

Relancez exactement la même commande sur `/dev/vdb3`. Que se passe-t-il, et
quelle option lève le refus ?

**Réponse :**

```text
mkfs.xfs: /dev/vdb3 appears to contain an existing filesystem (xfs).
mkfs.xfs: Use the -f option to force overwrite.
```

`mkfs.xfs` ne formate pas par-dessus un système de fichiers existant sans
l'option `-f`, qui force. Ce garde-fou protège une partition déjà formatée.
Il en existe un second, que vous verrez à l'étape 6.

## 📚 4. L'étiquette

À vous : trouvez dans `man mkfs.xfs` la longueur maximale d'une étiquette
(tapez `/-L` pour chercher, `q` pour sortir). Puis prédisez :
`archives-projet` passe-t-il ?

```bash
sudo mkfs.xfs -f -L archives-projet /dev/vdb3
```

**Réponse :**

```text
Invalid value archives-projet for -L option
```

Douze caractères au plus, et `archives-projet` en compte quinze. Reformatez
avec une étiquette valide, puis lisez-la avec `xfs_admin`, l'outil qui
modifie un XFS existant :

```bash
sudo mkfs.xfs -f -L archives /dev/vdb3
sudo xfs_admin -l /dev/vdb3
```

```text
label = "archives"
```

À vous : changez l'étiquette en `depot` sans reformater. L'option se trouve
dans le résumé qu'affiche `xfs_admin` lancé sans argument.

**Réponse :**

```bash
sudo xfs_admin -L depot /dev/vdb3
```

```text
writing all SBs
new label = "depot"
```

Comparez maintenant ce que lisent `blkid` et `lsblk` :

```bash
sudo blkid /dev/vdb3
lsblk -f /dev/vdb3
```

```text
/dev/vdb3: LABEL="depot" UUID="6fef0329-de11-4e4f-9af6-3851558e5747" BLOCK_SIZE="512" TYPE="xfs" PARTLABEL="essai" PARTUUID="253d831f-59bb-4747-9bce-2da855a7f739"
```

```text
NAME FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb3 xfs          depot 6fef0329-de11-4e4f-9af6-3851558e5747
```

Question : `essai` et `depot` sont deux noms pour la même partition. Lequel
appartient à quoi ?

**Réponse :**

`LABEL` (`depot`) et `UUID` appartiennent au système de fichiers : `mkfs.xfs`
et `xfs_admin` les posent. `PARTLABEL` (`essai`) et `PARTUUID` appartiennent
à la table de partitions : `parted` les pose. Reformater change les premiers,
pas les seconds.

## 📚 5. Monter, démonter, remonter

Créez le point de montage, montez, puis regardez :

```bash
sudo mkdir -p /mnt/essai
sudo mount /dev/vdb3 /mnt/essai
findmnt /mnt/essai
df -h /mnt/essai
```

```text
TARGET     SOURCE    FSTYPE OPTIONS
/mnt/essai /dev/vdb3 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb3       960M   51M  910M   6% /mnt/essai
```

Question : vous n'avez rien écrit. Pourquoi 51 Mo sont-ils déjà occupés ?

**Réponse :**

Le journal interne et les structures de XFS prennent cette place dès le
formatage.

Écrivez un fichier témoin, démontez, puis regardez le répertoire :

```bash
sudo touch /mnt/essai/temoin.txt
sudo umount /mnt/essai
ls -A /mnt/essai
```

Le répertoire est vide : le fichier est resté sur la partition, et le
répertoire n'est qu'un point d'accès. À vous : remontez la partition par son
UUID, lu avec `blkid`, en complétant la commande, puis vérifiez que le témoin
est revenu :

```text
sudo mount UUID=________ /mnt/essai
```

**Réponse :**

```bash
sudo mount UUID=6fef0329-de11-4e4f-9af6-3851558e5747 /mnt/essai
ls -A /mnt/essai
```

```text
temoin.txt
```

Avec votre UUID, qui diffère de celui-ci.

## 📚 6. Les deux garde-fous

La partition est montée. Prédisez : `mkfs.xfs` la formate-t-il, cette fois
avec `-f` ?

```bash
sudo mkfs.xfs -f -L autre /dev/vdb3
```

**Réponse :**

```text
mkfs.xfs: /dev/vdb3 contains a mounted filesystem
```

`-f` lève le refus d'une signature existante, jamais celui d'un système de
fichiers monté. Entrez maintenant dans le montage, puis essayez de démonter :

```bash
cd /mnt/essai
sudo umount /mnt/essai
```

```text
umount: /mnt/essai: target is busy.
```

À vous : trouvez qui occupe le montage avec `sudo lsof /mnt/essai`, puis
démontez.

**Réponse :**

```text
COMMAND  PID    USER   FD   TYPE DEVICE SIZE/OFF NODE NAME
bash    3396 ansible  cwd    DIR 252,19       24  128 /mnt/essai
sudo    3524    root  cwd    DIR 252,19       24  128 /mnt/essai
lsof    3526    root  cwd    DIR 252,19       24  128 /mnt/essai
lsof    3527    root  cwd    DIR 252,19       24  128 /mnt/essai
```

Votre propre `bash` a son répertoire courant (`cwd`) dans le montage. Sortez,
puis démontez :

```bash
cd
sudo umount /mnt/essai
```

## 📚 7. Reformater : l'UUID change

Relevez l'UUID actuel :

```bash
sudo blkid -s UUID -o value /dev/vdb3
```

Prédisez : après un nouveau formatage, l'UUID sera-t-il le même ?

```bash
sudo mkfs.xfs -f -L depot /dev/vdb3
sudo blkid -s UUID -o value /dev/vdb3
```

**Réponse :**

Non, l'UUID est neuf : il appartient au système de fichiers, et `mkfs` en crée
un nouveau. Une ligne de `/etc/fstab` écrite avec l'ancien UUID ne monterait
plus rien. D'où l'ordre que vous suivrez au lab suivant : formater, relire
l'UUID, écrire `/etc/fstab` en dernier.

## 📚 8. Agrandir à chaud

XFS s'agrandit pendant qu'il est monté, en deux temps : d'abord la partition,
ensuite le système de fichiers. Montez la partition, puis essayez de
l'agrandir jusqu'à 3785 Mio :

```bash
sudo mount /dev/vdb3 /mnt/essai
sudo parted -s /dev/vdb resizepart 3 3785MiB
```

```text
Warning: Partition /dev/vdb3 is being used. Are you sure you want to continue?
```

Avec `-s`, `parted` ne pose pas la question : il répond non, et la partition
garde sa taille. Démontez, agrandissez, puis remontez :

```bash
sudo umount /mnt/essai
sudo parted -s /dev/vdb resizepart 3 3785MiB
sudo mount /dev/vdb3 /mnt/essai
df -h /mnt/essai
```

Prédisez : `df` affiche-t-il 1,5 Gio ?

**Réponse :**

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb3       960M   51M  910M   6% /mnt/essai
```

Non : `lsblk` montre une partition de 1,5 Gio, mais le système de fichiers n'a
pas bougé. Agrandissez-le, à chaud :

```bash
sudo xfs_growfs /mnt/essai
df -h /mnt/essai
```

```text
data blocks changed from 262144 to 393216
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb3       1.5G   61M  1.4G   5% /mnt/essai
```

À vous : avec `sudo xfs_info /mnt/essai`, relevez le nombre de groupes
d'allocation. Combien y en avait-il à l'étape 3 ?

**Réponse :**

`agcount=6`, contre 4 au formatage. XFS a ajouté deux groupes de même taille
pour couvrir l'espace gagné. L'opération inverse n'existe pas : un XFS ne se
réduit pas.

## 📚 9. Vérifier avec `xfs_repair -n`

`xfs_repair` contrôle et répare un XFS. Avec `-n`, il ne fait que contrôler,
sans rien écrire. Lancez-le sur la partition montée :

```bash
sudo xfs_repair -n /dev/vdb3
```

```text
xfs_repair: /dev/vdb3 contains a mounted and writable filesystem

fatal error -- couldn't initialize XFS library
```

À vous : corrigez, en deux commandes. Essayez aussi avec le point de montage à
la place de la partition : qu'attend la commande ?

**Réponse :**

```bash
sudo umount /mnt/essai
sudo xfs_repair -n /dev/vdb3
```

La sortie déroule ses phases et finit par :

```text
No modify flag set, skipping filesystem flush and exiting.
```

Avec `/mnt/essai`, elle répond `can't determine device size` : `xfs_repair`
travaille sur une partition démontée, jamais sur un répertoire.

## 📚 10. Nettoyer et ouvrir le challenge

Vérifiez que rien n'est monté, retirez le point de montage, puis supprimez
vos deux partitions. `parted rm` retire une partition par son numéro :

```bash
findmnt /mnt/essai
sudo rmdir /mnt/essai
sudo parted -s /dev/vdb rm 3
```

À vous : supprimez la seconde partition d'essai, puis vérifiez.

**Réponse :**

```bash
sudo parted -s /dev/vdb rm 2
lsblk -f /dev/vdb
```

```text
NAME   FSTYPE FSVER LABEL UUID FSAVAIL FSUSE% MOUNTPOINTS
vdb
└─vdb1
```

Il ne reste que `vdb1`, sans système de fichiers. Revenez sur votre poste, puis
remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-filesystem-create-xfs
dsoxlab run l2-filesystem-create-xfs
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-filesystem-create-xfs`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `lsblk` montre d'autres disques que `vda` et `vdb` | les commandes sont tapées sur votre poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `Filesystem must be larger than 300MB.` | la partition est trop petite pour XFS | une partition de plus de 300 Mo |
| `appears to contain an existing filesystem` | la partition est déjà formatée | `-f`, si vous êtes sûr de la partition |
| `contains a mounted filesystem` | la partition est montée | démontez d'abord |
| `Invalid value ... for -L option` | étiquette de plus de 12 caractères | une étiquette plus courte |
| `umount: ... target is busy.` | un processus est dans le montage | `sudo lsof <point>`, puis sortez du répertoire |
| `df` n'a pas grandi après `resizepart` | seule la partition a grandi | `sudo xfs_growfs <point>` |
| `resizepart` ne change rien | la partition était montée, `parted -s` a répondu non | démontez, puis relancez |
| `contains a mounted and writable filesystem` | `xfs_repair` sur un XFS monté | démontez d'abord |
