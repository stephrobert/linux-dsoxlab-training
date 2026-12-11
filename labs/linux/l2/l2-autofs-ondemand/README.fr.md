# Monter un système de fichiers à la demande avec autofs

autofs monte un système de fichiers au moment où quelqu'un y accède, et le
démonte après un délai sans activité. Deux fichiers le pilotent. La carte
maître dit sous quel dossier autofs veille. La carte de montage dit, pour
chaque nom de ce dossier, quoi monter et comment. Tant que personne
n'accède au nom, rien n'est monté.

Le cours travaille sur `alma-rhcsa-1` : une partition d'essai montée sous
`/mnt/auto`, et deux partages NFS servis par `alma-rhcsa-2`. Le challenge vous
demandera une autre partition, sous un autre dossier.

Page associée : [Monter des systèmes de fichiers à la demande avec autofs](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/autofs/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-autofs-ondemand
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Tout ce lab se tape sur `alma-rhcsa-1`, jamais sur votre poste. Relevez
d'abord le nom de votre poste :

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

Le cours va créer `/etc/auto.master.d/essai.autofs` et des cartes
`/etc/auto.essai`, `/etc/auto.tardif` et `/etc/auto.partages`, puis les
retirer. Ne touchez ni à `/autofs`, ni à `/etc/auto.lab`, ni à la partition du
challenge.

## 📚 2. Où en est la machine

```bash
systemctl is-active autofs
grep -v '^#' /etc/auto.master
```

```text
active
```

```text
/misc	/etc/auto.misc
/net	-hosts
+dir:/etc/auto.master.d
+auto.master
```

`grep -v '^#'` masque les lignes de commentaire. Question : quels dossiers
autofs surveille-t-il déjà, et où pouvez-vous déclarer les vôtres ?

**Réponse :**

`/misc` et `/net`, livrés avec le paquet. La ligne `+dir:/etc/auto.master.d`
lit aussi chaque fichier `.autofs` de ce dossier : c'est là qu'on ajoute ses
propres déclarations, sans toucher au fichier livré.

Regardez maintenant les partitions du disque de réserve, et le fichier qui dit
laquelle sert au challenge :

```bash
lsblk -f /dev/vdb
sudo cat /root/autofs-disk.env
```

```text
NAME   FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb
├─vdb1 xfs          defi  6e960c0e-bd96-4f0b-975a-400766d14299
└─vdb2 xfs          essai 4e4d3313-0e1f-4191-9c4f-14615a4c58a8
```

```text
DISK=/dev/vdb
PART=/dev/vdb1
PART_COURS=/dev/vdb2
```

`vdb1` sert au challenge. `vdb2`, étiquetée `essai`, sert au cours. Aucune
n'est montée. `/root` n'est lisible qu'avec `sudo`.

## 📚 3. La carte maître

Déclarez le dossier `/mnt/auto`, géré par la carte `/etc/auto.essai`, avec un
délai de 30 secondes avant démontage :

```bash
sudo vi /etc/auto.master.d/essai.autofs
```

```text
/mnt/auto  /etc/auto.essai  --timeout=30
```

Faites relire sa configuration à autofs. Prédisez : `mount` montrera-t-il
`/mnt/auto` en `autofs` ou en `xfs` ?

```bash
sudo systemctl reload autofs
mount | grep /mnt/auto
```

**Réponse :**

```text
/etc/auto.essai on /mnt/auto type autofs (rw,relatime,fd=11,pgrp=6481,timeout=30,minproto=5,maxproto=5,indirect,pipe_ino=38830)
```

En `autofs` : autofs a créé `/mnt/auto` et y a posé son déclencheur,
`timeout=30`. Rien n'est monté pour l'instant. `indirect` veut dire que les
montages se feront dans des sous-dossiers de `/mnt/auto`.

## 📚 4. La carte de montage, vers une partition

Ouvrez la carte de montage, et complétez la ligne avec le type et la partition
relevés à l'étape 2 :

```bash
sudo vi /etc/auto.essai
```

```text
archives  -fstype=____  :__________
```

**Réponse :**

```text
archives  -fstype=xfs  :/dev/vdb2
```

`archives` est la clé : le nom du sous-dossier. Le `:` devant le chemin dit
que la source est locale, sans serveur.

Prédisez : `ls /mnt/auto` affiche-t-il `archives` ?

```bash
ls /mnt/auto
ls /mnt/auto/archives
mount | grep /mnt/auto
```

**Réponse :**

`ls /mnt/auto` n'affiche rien : le dossier reste vide tant qu'on ne nomme pas
la clé. `ls /mnt/auto/archives` montre `bienvenue.txt`, et `mount` affiche
une seconde ligne :

```text
/dev/vdb2 on /mnt/auto/archives type xfs (rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota)
```

C'est l'accès au nom qui a déclenché le montage.

## 📚 5. Observer sans déclencher

Attendez une minute sans toucher au dossier. Prédisez : `findmnt` dira-t-il
que `/mnt/auto/archives` est monté ?

```bash
findmnt /mnt/auto/archives
grep /mnt/auto/archives /proc/self/mounts
```

**Réponse :**

`findmnt` n'affiche rien, puis `grep` montre le montage :

```text
/dev/vdb2 /mnt/auto/archives xfs rw,seclabel,relatime,attr2,inode64,logbufs=8,logbsize=32k,noquota 0 0
```

Le montage avait été retiré, entre 30 et 35 secondes après le dernier accès.
En nommant le chemin, `findmnt` l'a déclenché à nouveau. Pour observer sans
déclencher, lisez la table des montages, `mount` ou `/proc/self/mounts`, sans
nommer la clé.

## 📚 6. Quand faut-il recharger ?

Ajoutez une seconde clé à `/etc/auto.essai`, vers un partage NFS du serveur :

```text
partage  -fstype=nfs  alma-rhcsa-2.lab:/srv/essai
```

Ici, la source est `serveur:chemin`. Sans recharger autofs, prédisez : la clé
neuve est-elle servie ?

```bash
cat /mnt/auto/partage/bienvenue.txt
```

**Réponse :**

```text
partage d'essai du cours
```

Oui : autofs relit la carte de montage à chaque accès à une clé inconnue.
`mount | grep partage` montre un montage `nfs4`.

Déclarez maintenant un second dossier. Ajoutez cette ligne à
`/etc/auto.master.d/essai.autofs` :

```text
/mnt/tardif  /etc/auto.tardif
```

et créez `/etc/auto.tardif` avec une clé :

```text
k  -fstype=nfs  alma-rhcsa-2.lab:/srv/archives
```

Puis :

```bash
ls /mnt/tardif/k
```

```text
ls: cannot access '/mnt/tardif/k': No such file or directory
```

À vous : quelle commande corrige l'erreur ?

**Réponse :**

`sudo systemctl reload autofs`. Une clé neuve se lit toute seule, mais un
dossier neuf dans la carte maître n'est pris en compte qu'au rechargement.
Après le `reload`, `ls /mnt/tardif/k` affiche `2025.txt`. `reload` garde les
montages en cours. `restart` les coupe tous : `/mnt/auto/archives` serait
démonté.

## 📚 7. Une ligne pour toutes les clés

Déclarez un troisième dossier, `/mnt/partages`, géré par
`/etc/auto.partages`. Dans cette carte, une seule ligne doit monter
`/srv/essai` sous la clé `essai` et `/srv/archives` sous la clé `archives`, sans
les nommer. À vous de compléter :

```text
____  -fstype=nfs  alma-rhcsa-2.lab:/srv/__
```

Rechargez autofs, puis lisez un fichier de chaque partage.

**Réponse :**

```text
*  -fstype=nfs  alma-rhcsa-2.lab:/srv/&
```

`*` accepte n'importe quelle clé, et `&` la reprend dans la source :

```bash
sudo systemctl reload autofs
cat /mnt/partages/essai/bienvenue.txt
cat /mnt/partages/archives/2025.txt
```

```text
partage d'essai du cours
archives en lecture seule
```

Et `ls /mnt/partages/1999` répond `No such file or directory` : le serveur
n'exporte pas `/srv/1999`.

## 📚 8. Le montage qui ne part pas

Dans `/etc/auto.essai`, remplacez `xfs` par `ext4` sur la ligne `archives`.
Attendez le démontage, puis :

```bash
ls /mnt/auto/archives
sudo journalctl -u autofs -n 8
```

`ls` répond `No such file or directory`, et le journal ne dit rien de
l'échec. Le mode bavard d'autofs donne la cause. Ouvrez une seconde session
sur la même machine, avec `dsoxlab ssh alma-rhcsa-1` depuis un autre terminal
de votre poste. Dans la première session, arrêtez le service, puis lancez
autofs au premier plan, en mode bavard :

```bash
sudo systemctl stop autofs
sudo automount -f -v
```

Dans la seconde session, déclenchez le montage :

```bash
ls /mnt/auto/archives
```

À vous : dans la première session, quelle ligne donne la cause ?

**Réponse :**

```text
attempting to mount entry /mnt/auto/archives
mount(ext2): failed to mount /dev/vdb2 (type ext4) on /mnt/auto/archives
failed to mount /mnt/auto/archives
```

La partition n'est pas en ext4. Remettez `xfs` dans la carte, arrêtez
`automount` avec Ctrl+C, puis relancez le service. Sans ce `start`, plus rien
ne se monte :

```bash
sudo systemctl start autofs
```

Fermez la seconde session avec `exit`.

## 📚 9. Nettoyer et ouvrir le challenge

Retirez les fichiers du cours, puis rechargez :

```bash
sudo rm /etc/auto.master.d/essai.autofs
sudo rm /etc/auto.essai /etc/auto.tardif /etc/auto.partages
sudo systemctl reload autofs
mount | grep autofs
systemctl is-active autofs
```

`mount` ne montre plus que `/misc`, `/net` et une ligne de systemd sur
`/proc/sys/fs/binfmt_misc`. Le service répond `active`.

## 🎯 Le challenge

Restez sur `alma-rhcsa-1.lab` et suivez l'énoncé du challenge
(`dsoxlab challenge`, à lancer depuis votre poste). Quand vous avez fini,
revenez sur votre poste avec `exit`, puis cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l2-autofs-ondemand`.
`dsoxlab reset l2-autofs-ondemand` remet les deux machines dans leur état de
départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `lsblk` ne montre pas `vdb` | les commandes sont tapées sur votre poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| le dossier déclaré n'existe pas | la carte maître n'a pas été relue | `sudo systemctl reload autofs` |
| `ls` du dossier parent n'affiche rien | normal : seul l'accès à une clé déclenche | nommez la clé |
| `No such file or directory` sur une clé | carte fausse, ou source introuvable | mode bavard : `sudo automount -f -v`, service arrêté |
| `findmnt` montre un montage qui devrait être retiré | `findmnt` a déclenché le montage en nommant le chemin | lisez `mount` ou `/proc/self/mounts` |
| plus rien ne se monte | le service est arrêté | `sudo systemctl start autofs` |
