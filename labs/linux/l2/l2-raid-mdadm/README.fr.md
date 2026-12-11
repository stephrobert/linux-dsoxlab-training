# Construire un RAID 1 logiciel avec mdadm

Un RAID 1 écrit chaque donnée sur deux disques à la fois : si l'un tombe, l'autre
garde tout. Sans contrôleur matériel, Linux le fait en logiciel avec `mdadm`.
La grappe obtenue, `/dev/mdN`, se formate et se monte comme un disque. Pour
qu'elle revienne au démarrage, deux lignes comptent : l'une dans
`/etc/mdadm.conf`, l'autre dans `/etc/fstab`.

Le cours construit `/dev/md10` sur quatre petites partitions d'essai, le monte
sur `/srv/miroir-demo`, puis simule une panne. Le challenge vous demandera une
autre grappe, sur deux autres partitions.

Page associée : [RAID logiciel sous Linux avec mdadm](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/raid-mdadm/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-raid-mdadm
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

`mdadm --create` écrase ce qu'il trouve sur les partitions qu'on lui donne :
on identifie tout avant d'agir. Relevez d'abord le nom de votre poste :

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

Tout ce qui suit se tape sur `alma-rhcsa-1`. Regardez les disques, les grappes
existantes et le fichier du challenge :

```bash
lsblk
cat /proc/mdstat
sudo cat /root/raid-disks.env
```

Questions : quelles partitions sont réservées au challenge ? Lesquelles sont
libres pour le cours ? Une grappe existe-t-elle déjà ?

**Réponse :**

```text
vdb    252:16   0   10G  0 disk
├─vdb1 252:17   0    1G  0 part
├─vdb2 252:18   0    1G  0 part
├─vdb3 252:19   0  512M  0 part
├─vdb4 252:20   0  512M  0 part
├─vdb5 252:21   0  512M  0 part
└─vdb6 252:22   0  512M  0 part
```

```text
DISK1=/dev/vdb1
DISK2=/dev/vdb2
```

`vdb1` et `vdb2` sont au challenge : vous n'y touchez pas. Les quatre
partitions de 512 Mio, `vdb3` à `vdb6`, sont au cours. `/proc/mdstat` affiche
`unused devices: <none>` : aucune grappe.

## 📚 2. Créer le miroir

Créez un RAID 1 de deux membres, `vdb3` et `vdb4`, avec `vdb5` en secours, un
disque de réserve qui remplace automatiquement un membre en panne. La commande
tient sur une ligne :

```bash
sudo mdadm --create /dev/md10 --level=1 --raid-devices=2 /dev/vdb3 /dev/vdb4 --spare-devices=1 /dev/vdb5
```

`mdadm` pose deux questions. La première propose un bitmap, un petit journal
qui accélère la reconstruction après une coupure : répondez `y`. La seconde
prévient que les métadonnées sont au début des partitions, ce qui ne convient
pas à `/boot` : répondez `y`.

```text
mdadm: array /dev/md10 started.
```

Prédisez : dans `/proc/mdstat`, combien de `U` entre crochets, et quel signe
marque `vdb5` ?

```bash
cat /proc/mdstat
```

**Réponse :**

```text
md10 : active raid1 vdb5[2](S) vdb4[1] vdb3[0]
      523264 blocks super 1.2 [2/2] [UU]
```

`[2/2] [UU]` : deux membres attendus, deux en marche. `(S)` marque le secours.
Juste après la création, une ligne `resync` peut apparaître : c'est la
première recopie d'un membre sur l'autre, pas une panne.

Lisez le détail :

```bash
sudo mdadm --detail /dev/md10
```

```text
        Raid Level : raid1
      Raid Devices : 2
             State : clean
    Active Devices : 2
   Working Devices : 3
     Spare Devices : 1
              Name : alma-rhcsa-1.lab:10  (local to host alma-rhcsa-1.lab)
              UUID : 461d28bf:8e299dba:a35273fb:16a605dc
```

Question : pourquoi `Working Devices` vaut 3 alors que `Raid Devices` vaut 2 ?

**Réponse :**

`Raid Devices` compte les membres actifs du miroir, `Working Devices` compte
aussi le secours. Pour un miroir sans secours, on retire
`--spare-devices=1 /dev/vdb5` de la commande.

## 📚 3. Formater, monter, déposer un témoin

À vous, sans commande donnée : formatez `/dev/md10` en XFS, montez-le sur
`/srv/miroir-demo`, puis écrivez une ligne dans
`/srv/miroir-demo/temoin.txt` avec `sudo vi`. Vérifiez avec `findmnt`.

**Réponse :**

```bash
sudo mkfs.xfs /dev/md10
sudo mkdir -p /srv/miroir-demo
sudo mount /dev/md10 /srv/miroir-demo
sudo vi /srv/miroir-demo/temoin.txt
findmnt /srv/miroir-demo
```

```text
TARGET           SOURCE    FSTYPE OPTIONS
/srv/miroir-demo /dev/md10 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

Une grappe se formate et se monte comme un disque : ce sont les gestes du lab
`l2-filesystem-create-xfs`.

## 📚 4. Déclarer la grappe

`mdadm --detail --scan` décrit chaque grappe en une ligne :

```bash
sudo mdadm --detail --scan
```

```text
ARRAY /dev/md10 metadata=1.2 spares=1 UUID=461d28bf:8e299dba:a35273fb:16a605dc
```

La ligne désigne la grappe par son UUID. Elle doit aller dans
`/etc/mdadm.conf`. Essayez avec une redirection :

```bash
sudo mdadm --detail --scan >> /etc/mdadm.conf
```

```text
-bash: /etc/mdadm.conf: Permission denied
```

Question : `sudo` est pourtant là. Qui ouvre le fichier ?

**Réponse :**

Votre shell, sans droits root : `sudo` ne s'applique qu'à `mdadm`, et la
redirection `>>` est faite avant, par le shell. `tee`, lancé par `sudo`, écrit
le fichier lui-même, et `-a` ajoute à la fin :

```bash
sudo mdadm --detail --scan | sudo tee -a /etc/mdadm.conf
cat /etc/mdadm.conf
```

La ligne `ARRAY` est maintenant dans le fichier.

Au démarrage, le noyau charge d'abord l'initramfs, une petite image qui
prépare les disques avant de monter `/`. Elle n'a besoin de savoir assembler
une grappe que si celle-ci porte `/`. Une grappe de données comme celle-ci
est assemblée plus tard, par le système lui-même. Prédisez quand même :
l'image contient-elle de quoi assembler une grappe ? Le module de dracut qui
s'en charge s'appelle `mdraid`.

```bash
sudo lsinitrd -m | grep mdraid
```

**Réponse :**

Rien ne s'affiche : l'image actuelle a été construite avant la grappe.
Régénérez-la, puis relancez la vérification :

```bash
sudo dracut --force
sudo lsinitrd -m | grep mdraid
```

```text
mdraid
```

`dracut --force` reconstruit l'image du noyau en cours, et y ajoute `mdraid`
parce qu'une grappe existe maintenant. Retenez le geste : il devient
indispensable le jour où une grappe porte `/`.

## 📚 5. D'où vient le nom de la grappe

Démontez, arrêtez la grappe, puis mettez la configuration de côté :

```bash
sudo umount /srv/miroir-demo
sudo mdadm --stop /dev/md10
sudo mv /etc/mdadm.conf /root/mdadm.conf.save
```

Prédisez : sans `mdadm.conf`, `mdadm` retrouvera-t-il la grappe, et sous quel
nom ?

```bash
sudo mdadm --assemble --scan
cat /proc/mdstat
```

**Réponse :**

```text
mdadm: /dev/md/10 has been started with 2 drives and 1 spare.
```

`/proc/mdstat` montre `md10`. `mdadm` lit les superblocs, les quelques octets
que chaque membre porte pour dire à quelle grappe il appartient. Leur nom,
`alma-rhcsa-1.lab:10`, est local à cette machine : `mdadm` garde donc le numéro
10. Sur une autre machine, ce nom ne serait plus local, et le numéro ne serait
plus garanti. La ligne `ARRAY` fixe le nom par l'UUID, où que soit la grappe.

Remettez la configuration en place, réassemblez, puis remontez :

```bash
sudo mdadm --stop /dev/md10
sudo mv /root/mdadm.conf.save /etc/mdadm.conf
sudo mdadm --assemble --scan
sudo mount /dev/md10 /srv/miroir-demo
```

## 📚 6. Une panne, et la reconstruction

Ralentissez la recopie pour avoir le temps de la voir. Relevez d'abord la
valeur actuelle :

```bash
sysctl dev.raid.speed_limit_max
sudo sysctl -w dev.raid.speed_limit_max=2000
```

```text
dev.raid.speed_limit_max = 200000
```

Simulez la panne de `vdb3`. Prédisez : que montrera `/proc/mdstat` pour
`vdb3`, pour `vdb5`, et entre crochets ?

```bash
sudo mdadm /dev/md10 --fail /dev/vdb3
cat /proc/mdstat
```

**Réponse :**

```text
md10 : active raid1 vdb3[0](F) vdb5[2] vdb4[1]
      523264 blocks super 1.2 [2/1] [_U]
      [>....................]  recovery =  1.1% (6144/523264) finish=2.7min speed=3072K/sec
```

`(F)` : `vdb3` est en panne. `[_U]` : un seul membre en marche. Le secours
`vdb5` a perdu son `(S)` : il est en cours de reconstruction, ligne
`recovery`. Pendant ce temps, lisez votre témoin :

```bash
cat /srv/miroir-demo/temoin.txt
```

Il reste lisible : c'est le rôle du miroir. Mais tant que `[_U]` s'affiche,
une seconde panne perdrait tout. Remettez le débit d'origine :

```bash
sudo sysctl -w dev.raid.speed_limit_max=200000
```

Quelques secondes plus tard, `/proc/mdstat` affiche de nouveau `[2/2] [UU]`.

## 📚 7. Retirer, remplacer, et le superbloc qui reste

À vous : retirez `vdb3` de la grappe, puis ajoutez `vdb6` à sa place, en
complétant les deux commandes :

```text
sudo mdadm /dev/md10 --______ /dev/vdb3
sudo mdadm /dev/md10 --___ /dev/vdb6
```

**Réponse :**

```bash
sudo mdadm /dev/md10 --remove /dev/vdb3
sudo mdadm /dev/md10 --add /dev/vdb6
cat /proc/mdstat
```

```text
md10 : active raid1 vdb6[3](S) vdb5[2] vdb4[1]
      523264 blocks super 1.2 [2/2] [UU]
```

`vdb6` devient le nouveau secours. Prédisez : `vdb3`, sorti de la grappe,
porte-t-il encore un superbloc ?

```bash
sudo mdadm --examine /dev/vdb3
```

**Réponse :**

```text
          Magic : a92b4efc
     Array UUID : 461d28bf:8e299dba:a35273fb:16a605dc
     Raid Level : raid1
```

Oui. Créer une autre grappe avec `vdb3` ferait répondre `mdadm` :
`/dev/vdb3 appears to be part of a raid array`. `--zero-superblock` efface ce
superbloc avant de réutiliser la partition.

## 📚 8. Nettoyer et ouvrir le challenge

Démontez, arrêtez la grappe, effacez les superblocs des quatre partitions :

```bash
sudo umount /srv/miroir-demo
sudo mdadm --stop /dev/md10
sudo mdadm --zero-superblock /dev/vdb3
sudo mdadm --zero-superblock /dev/vdb4
sudo mdadm --zero-superblock /dev/vdb5
sudo mdadm --zero-superblock /dev/vdb6
```

Retirez la ligne `ARRAY /dev/md10` de `/etc/mdadm.conf` avec `sudo vi`, puis
régénérez l'image de démarrage : une ligne qui décrit une grappe disparue est
un piège pour le démarrage suivant.

```bash
sudo vi /etc/mdadm.conf
sudo dracut --force
cat /proc/mdstat
sudo mdadm --examine /dev/vdb3
sudo rmdir /srv/miroir-demo
```

`/proc/mdstat` n'affiche plus de grappe, et `mdadm --examine` répond
`No md superblock detected on /dev/vdb3.` Revenez sur votre poste, puis
remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-raid-mdadm
dsoxlab run l2-raid-mdadm
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-raid-mdadm`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `lsblk` ne montre pas `vdb` | les commandes sont tapées sur votre poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `Permission denied` sur `/etc/mdadm.conf` | la redirection `>>` est faite par votre shell, sans root | `sudo tee -a` |
| `[_U]` dans `/proc/mdstat` | un membre est en panne ou absent | `sudo mdadm --detail`, puis remplacez le membre |
| `appears to be part of a raid array` | la partition porte encore un superbloc | `sudo mdadm --zero-superblock` sur la partition |
| `mdraid` absent de `lsinitrd -m` | l'image de démarrage date d'avant la grappe | `sudo dracut --force`, indispensable si la grappe porte `/` |
| la grappe ne revient pas au démarrage | pas de ligne `ARRAY` | `mdadm --detail --scan` dans `/etc/mdadm.conf` |
