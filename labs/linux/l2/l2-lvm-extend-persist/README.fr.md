# Étendre un volume logique et vérifier que le montage survit au redémarrage

LVM empile trois couches. Le volume physique (PV) est une partition donnée à
LVM. Le groupe de volumes (VG) réunit un ou plusieurs PV en un réservoir
d'espace. Le volume logique (LV) est taillé dans ce réservoir, et c'est lui
qui porte le système de fichiers. Agrandir un LV ne suffit pas : le système de
fichiers posé dessus doit suivre, sinon l'espace ajouté reste invisible.

Le cours construit sa propre pile, `vgessai` et `lvessai`, sur deux
partitions d'essai, et la monte sur `/mnt/essai`. Le challenge porte sur
`vgdata` et `/data` : n'y touchez pas pendant le cours.

Page associée : [Gérer le stockage logique avec LVM](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/lvm/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-lvm-extend-persist
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Une commande LVM ne demande pas toujours confirmation : on identifie le disque
avant d'y toucher. Relevez d'abord le nom de votre poste :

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

```bash
lsblk
sudo pvs
```

Questions : quel disque porte `/` ? Quelle partition est déjà un volume
physique, et dans quel VG ? Quelles partitions sont libres ?

**Réponse :**

```text
vdb               252:16   0   10G  0 disk
├─vdb1            252:17   0    4G  0 part
│ └─vgdata-lvdata 253:0    0    1G  0 lvm  /data
├─vdb2            252:18   0    2G  0 part
└─vdb3            252:19   0    1G  0 part
```

```text
  PV         VG     Fmt  Attr PSize  PFree
  /dev/vdb1  vgdata lvm2 a--  <4.00g <3.00g
```

`vda` porte `/`. `vdb1` est le PV de `vgdata`, dont le LV `lvdata` est monté
sur `/data` : c'est le challenge, on n'y touche pas. `vdb2` et `vdb3` sont
libres : ce sont les partitions du cours.

## 📚 2. Construire la pile

Les trois couches se créent dans l'ordre : le PV, le VG, puis le LV.

```bash
sudo pvcreate /dev/vdb2
sudo vgcreate vgessai /dev/vdb2
sudo lvcreate -L 512M -n lvessai vgessai
sudo vgs vgessai
```

`-L` donne la taille du LV, `-n` son nom. Question : combien d'espace
reste-t-il dans le réservoir ?

**Réponse :**

```text
  VG      #PV #LV #SN Attr    VSize  VFree
  vgessai   1   1   0 wz--n-- <2.00g <1.50g
```

`VFree`, un peu moins de 1,5 Gio : c'est la marge pour agrandir le LV sans
ajouter de disque.

## 📚 3. Formater, monter, déposer un témoin

Formatez le LV en XFS, montez-le, puis écrivez une ligne dans un fichier
témoin :

```bash
sudo mkfs.xfs /dev/vgessai/lvessai
sudo mkdir -p /mnt/essai
sudo mount /dev/vgessai/lvessai /mnt/essai
sudo vi /mnt/essai/temoin.txt
```

Relevez aussi l'UUID du système de fichiers, il servira à l'étape 7 :

```bash
sudo blkid /dev/vgessai/lvessai
```

Prédisez : `sudo lvs vgessai` dit 512 Mio. Que dira `df -h /mnt/essai` ?

**Réponse :**

```text
  LV      VG      Attr       LSize   Pool Origin Data%  Meta%  Move Log Cpy%Sync Convert
  lvessai vgessai -wi-ao---- 512.00m
```

```text
Filesystem                   Size  Used Avail Use% Mounted on
/dev/mapper/vgessai-lvessai  448M   35M  414M   8% /mnt/essai
```

448M : XFS garde une partie du volume pour ses structures, dont son journal.
`lvs` mesure le contenant, `df` ce qui reste pour les fichiers.

## 📚 4. Le piège : `lvextend` seul

Agrandissez le LV à 768 Mio :

```bash
sudo lvextend -L 768M /dev/vgessai/lvessai
```

```text
  Size of logical volume vgessai/lvessai changed from 512.00 MiB (128 extents) to 768.00 MiB (192 extents).
  Logical volume vgessai/lvessai successfully resized.
```

Prédisez : que va montrer `df -h /mnt/essai` ? Vérifiez avec `sudo lvs vgessai`
puis `df`.

**Réponse :**

`lvs` dit 768 Mio, `df` affiche toujours 448M. Le système de fichiers ignore
l'espace ajouté sous lui.

À vous : trouvez dans `man xfs_growfs` ce qu'il faut lui passer, et réparez.

**Réponse :**

Le point de montage, sans taille : `xfs_growfs` prend tout l'espace
disponible.

```bash
sudo xfs_growfs /mnt/essai
df -h /mnt/essai
```

```text
data blocks changed from 131072 to 196608
```

```text
Filesystem                   Size  Used Avail Use% Mounted on
/dev/mapper/vgessai-lvessai  704M   40M  665M   6% /mnt/essai
```

Un LV agrandi sous un système de fichiers qui n'a pas suivi : c'est
exactement l'état que le challenge refuse.

## 📚 5. Les deux gestes en une commande

À vous : faites grandir `lvessai` de 128 Mio de plus, volume et système de
fichiers en une seule commande. Une option de `lvextend` redimensionne aussi
le système de fichiers, et un signe distingue une taille ajoutée d'une taille
visée.

**Réponse :**

```bash
sudo lvextend -r -L +128M /dev/vgessai/lvessai
```

```text
  File system xfs found on vgessai/lvessai mounted at /mnt/essai.
  Size of logical volume vgessai/lvessai changed from 768.00 MiB (192 extents) to 896.00 MiB (224 extents).
  Extending file system xfs to 896.00 MiB (939524096 bytes) on vgessai/lvessai...
xfs_growfs /dev/vgessai/lvessai
```

`-r` lance lui-même `xfs_growfs`, la sortie le montre. `-L 768M` vise une
taille, `-L +128M` en ajoute une. `df` affiche maintenant 832M.

## 📚 6. Demander trop, puis agrandir le réservoir

Demandez 4 Gio pour `lvessai` :

```bash
sudo lvextend -r -L 4G /dev/vgessai/lvessai
```

```text
  Insufficient free space: 800 extents needed, but only 287 available
```

LVM découpe l'espace en extents, des blocs de taille fixe. À vous : avec
`sudo vgdisplay vgessai`, lignes `PE Size` et `Free PE / Size`, convertissez
les 287 extents disponibles en Mio.

**Réponse :**

```text
  PE Size               4.00 MiB
  Free  PE / Size       287 / 1.12 GiB
```

287 × 4 Mio = 1148 Mio, soit 1,12 Gio, la valeur de `VFree`. La commande a
échoué avant d'agir : rien n'a changé.

Ajoutez la seconde partition d'essai au réservoir. À vous : complétez la
seconde commande, puis relisez `sudo vgs vgessai`.

```text
sudo pvcreate /dev/vdb3
sudo vgextend vgessai ________
```

**Réponse :**

```bash
sudo vgextend vgessai /dev/vdb3
sudo vgs vgessai
```

```text
  VG      #PV #LV #SN Attr    VSize VFree
  vgessai   2   1   0 wz--n-- 2.99g <2.12g
```

`#PV` vaut 2, et `VFree` a grandi de 1 Gio.

## 📚 7. Ce qui ne change pas

Prédisez : après ces extensions, l'UUID relevé à l'étape 3 est-il le même ?
Vérifiez, puis relisez le témoin :

```bash
sudo blkid /dev/vgessai/lvessai
cat /mnt/essai/temoin.txt
```

Question : une ligne de `/etc/fstab` écrite à la création du système de
fichiers serait-elle encore bonne ?

**Réponse :**

L'UUID n'a pas changé, et le fichier témoin est intact. Agrandir ne demande
donc aucune retouche de `/etc/fstab`. Reformater en demanderait une : l'UUID
changerait, comme au lab `l2-fstab-persist-uuid`.

## 📚 8. Réduire un XFS

Prédisez : que va répondre la commande suivante ?

```bash
sudo lvreduce -r -L 512M /dev/vgessai/lvessai
```

**Réponse :**

```text
  File system size (896.00 MiB) is larger than the requested size (512.00 MiB).
  File system reduce is required and not supported (xfs).
```

XFS ne rétrécit pas : une extension est un aller sans retour. Sans `-r`,
`lvreduce` rognerait le volume sous le système de fichiers et le détruirait :
à ne jamais faire.

## 📚 9. Nettoyer et ouvrir le challenge

Défaites la pile dans l'ordre inverse. `lvremove` demande une confirmation :
répondez `y`.

```bash
cd
sudo umount /mnt/essai
sudo lvremove vgessai/lvessai
sudo vgremove vgessai
sudo pvremove /dev/vdb2 /dev/vdb3
sudo rmdir /mnt/essai
sudo pvs
```

`pvs` ne montre plus que `/dev/vdb1` et `vgdata`. Revenez sur votre poste,
puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-lvm-extend-persist
dsoxlab run l2-lvm-extend-persist
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-lvm-extend-persist`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `lsblk` ne montre pas `vdb` | les commandes sont tapées sur votre poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `lvs` a grandi, `df` non | le système de fichiers n'a pas suivi | `sudo xfs_growfs <point de montage>`, ou `lvextend -r` la prochaine fois |
| `Insufficient free space: N extents needed, but only M available` | le VG n'a pas assez d'espace libre | `vgextend` avec un nouveau PV, ou une taille plus petite |
| `File system reduce is required and not supported (xfs)` | XFS ne se réduit pas | sauvegarder, recréer plus petit, restaurer |
| le montage disparaît au redémarrage | aucune ligne dans `/etc/fstab` | ajoutez-la par UUID, puis contrôlez avec `findmnt --verify` |
