# Diagnostiquer un système de fichiers plein et récupérer de l'espace

Quand un disque se remplit, les écritures échouent avec
`No space left on device`. `df` dit quel système de fichiers est plein, `du`
dit quel dossier occupe la place. Trois cas ne se voient pas avec `df -h`
seul : les inodes épuisés, un fichier supprimé qu'un processus garde ouvert,
et la réserve d'ext4 destinée à `root`.

Le cours travaille sur deux petits systèmes de fichiers préparés par le lab,
`/mnt/demo` et `/mnt/demo-inodes`, et sur un service de démonstration,
`demo-ecrivain`. Le challenge porte sur `/srv/data` : n'y touchez pas pendant
le cours.

Page associée : [Contrôler capacité et quotas disque](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/espace-disque/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-disk-space-troubleshoot
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Les commandes de ce cours tournent avec `sudo` : elles doivent partir sur la
machine du lab, jamais sur votre poste. Relevez d'abord le nom de votre poste :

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

Regardez les deux montages :

```bash
findmnt /srv/data
findmnt /mnt/demo
```

```text
TARGET    SOURCE    FSTYPE OPTIONS
/srv/data /dev/vdb1 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
TARGET    SOURCE    FSTYPE OPTIONS
/mnt/demo /dev/vdb2 ext4   rw,relatime,seclabel
```

`/srv/data` est celui du challenge : vous n'y touchez pas. `/mnt/demo` et
`/mnt/demo-inodes` sont à vous.

## 📚 2. Lire `df`

```bash
df -hT -x tmpfs -x devtmpfs
```

`-h` affiche des tailles lisibles, `-T` le type, et `-x` cache les systèmes
de fichiers en mémoire, qui encombrent la liste.

```text
Filesystem     Type      Size  Used Avail Use% Mounted on
/dev/vda4      xfs        19G  1.3G   18G   7% /
efivarfs       efivarfs  256K   26K  226K  11% /sys/firmware/efi/efivars
/dev/vda3      xfs       960M  140M  821M  15% /boot
/dev/vda2      vfat      200M  9.1M  191M   5% /boot/efi
/dev/vdb1      xfs       336M  329M  7.3M  98% /srv/data
/dev/vdb2      ext4       55M   40M   12M  78% /mnt/demo
/dev/vdb3      ext4       15M   15K   14M   1% /mnt/demo-inodes
```

Questions : hors `/srv/data`, quel système de fichiers est le plus plein ?
Additionnez `Used` et `Avail` de `/mnt/demo` : retrouvez-vous `Size` ?

**Réponse :**

`/mnt/demo`, à 78 %. 40M plus 12M font 52M, pas 55M. L'écart, environ 5 %,
est la réserve de `root`, que vous verrez à l'étape 9.

## 📚 3. Descendre avec `du`

`du` additionne la taille des fichiers, dossier par dossier.
`--max-depth=1` s'arrête au premier niveau, et `sort -h` range les tailles
lisibles de la plus petite à la plus grande :

```bash
sudo du -h --max-depth=1 /mnt/demo | sort -h
```

```text
1.0K	/mnt/demo/bac-a-sable
12K	/mnt/demo/lost+found
3.1M	/mnt/demo/rapports
6.1M	/mnt/demo/archives
11M	/mnt/demo/journal
21M	/mnt/demo/exports
40M	/mnt/demo
```

La dernière ligne est le total. À vous : descendez d'un étage dans le dossier
le plus lourd, jusqu'au fichier qui occupe la place, puis listez-le avec
`ls -lh`.

**Réponse :**

```bash
sudo du -h --max-depth=1 /mnt/demo/exports
ls -lh /mnt/demo/exports/2026-07
```

```text
-rw-r--r--. 1 root root 20M Dec 11 17:16 extraction.log
```

On ne fouille pas au hasard : on suit la ligne la plus lourde. Supprimez ce
fichier, puis relisez `df` :

```bash
sudo rm /mnt/demo/exports/2026-07/extraction.log
df -h /mnt/demo
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb2        55M   20M   32M  38% /mnt/demo
```

## 📚 4. `du` sans `sudo`

Prédisez : `du -sh /var` sans `sudo` affichera-t-il plus ou moins que la même
commande avec `sudo` ? `-s` donne le seul total.

```bash
du -sh /var
sudo du -sh /var
```

**Réponse :**

Moins : 63M sans `sudo`, 87M avec. Sans `sudo`, `du` saute les dossiers qu'il
ne peut pas lire, et le dit par des lignes comme celle-ci :

```text
du: cannot read directory '/var/tmp/systemd-private-9aebfdd50e5344e9b6782ab70fca917d-fwupd.service-6fmhvZ': Permission denied
```

Un diagnostic sans `sudo` peut passer à côté du vrai coupable.

## 📚 5. Plein, avec de la place : les inodes

Chaque fichier consomme un inode, la fiche qui décrit le fichier. Leur nombre
est fixé à la création d'un ext4. Essayez de créer un fichier :

```bash
sudo touch /mnt/demo-inodes/test
```

```text
touch: cannot touch '/mnt/demo-inodes/test': No space left on device
```

Lisez `df -h /mnt/demo-inodes` : il reste 14M libres, à 1 %. À vous : trouvez
dans `df --help` l'option qui explique le refus, puis le dossier qui contient
les fichiers en cause.

**Réponse :**

`-i` compte les inodes au lieu des octets :

```bash
df -i /mnt/demo-inodes
```

```text
Filesystem     Inodes IUsed IFree IUse% Mounted on
/dev/vdb3          64    64     0  100% /mnt/demo-inodes
```

Plus un seul inode libre. `du` a la même option, `--inodes`, qui compte les
fichiers au lieu de les peser :

```bash
sudo du --inodes --max-depth=1 /mnt/demo-inodes
```

```text
53	/mnt/demo-inodes/sessions
1	/mnt/demo-inodes/lost+found
55	/mnt/demo-inodes
```

Videz `sessions`, puis refaites le `touch` :

```bash
sudo rm -r /mnt/demo-inodes/sessions
sudo touch /mnt/demo-inodes/test
df -i /mnt/demo-inodes
```

Le `touch` passe, et `IUse%` tombe à 19 %. Lancez aussi `df -i /` : la racine,
en XFS, annonce près de dix millions d'inodes. XFS les crée au fil des
besoins.

## 📚 6. Supprimer un fichier ouvert

Le service `demo-ecrivain` écrit dans `/mnt/demo/journal/ecrivain.log`.
Vérifiez qu'il tourne, puis relevez `df` et `du` :

```bash
systemctl status demo-ecrivain
df -h /mnt/demo
sudo du -sh /mnt/demo
```

`df` et `du` disent tous les deux 20M. Supprimez le journal du service.
Prédisez : `df` va-t-il baisser ?

```bash
sudo rm /mnt/demo/journal/ecrivain.log
df -h /mnt/demo
sudo du -sh /mnt/demo
```

**Réponse :**

`du` tombe à 9.1M, `df` reste à 20M. `rm` retire le nom du fichier, pas le
fichier. Le service le tient encore par un descripteur, le numéro que le noyau
lui a donné en l'ouvrant. Tant qu'un processus tient le fichier, le noyau
garde ses blocs.

## 📚 7. Trouver qui tient le fichier

`lsof +L1` liste les fichiers ouverts qui n'ont plus de nom :

```bash
sudo lsof +L1
```

La liste porte aussi des lignes `memfd`, des zones de mémoire sans rapport
avec le disque. À vous : trouvez dans la page associée l'option qui limite la
liste à `/mnt/demo`.

**Réponse :**

`-a` combine les deux conditions : sans nom, et sur `/mnt/demo`.

```bash
sudo lsof -a +L1 /mnt/demo
```

```text
COMMAND     PID USER   FD   TYPE DEVICE SIZE/OFF NLINK NODE NAME
demo-ecri 31659 root    1w   REG 252,18 10485805     0   19 /mnt/demo/journal/ecrivain.log (deleted)
demo-ecri 31659 root    2w   REG 252,18 10485805     0   19 /mnt/demo/journal/ecrivain.log (deleted)
sleep     31671 root    1w   REG 252,18 10485805     0   19 /mnt/demo/journal/ecrivain.log (deleted)
sleep     31671 root    2w   REG 252,18 10485805     0   19 /mnt/demo/journal/ecrivain.log (deleted)
```

`NLINK` à 0 : plus aucun nom. `(deleted)` : supprimé. `FD` donne le
descripteur, `1w` étant le descripteur 1 ouvert en écriture. `sleep` est un
enfant du script : il a hérité de ses descripteurs. Vos PID sont différents.

Question : comment faire relâcher le fichier sans tuer de processus à la main ?

**Réponse :**

On redémarre le service : systemd arrête tous ses processus, puis le relance,
et il ouvre un journal neuf.

```bash
sudo systemctl restart demo-ecrivain
df -h /mnt/demo
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb2        55M  9.1M   42M  18% /mnt/demo
```

`df` rejoint `du`, et `sudo lsof -a +L1 /mnt/demo` n'affiche plus rien.

## 📚 8. Vider en urgence par le descripteur

Quand on ne peut pas redémarrer le service, on peut vider le fichier par son
descripteur, sous `/proc/<PID>/fd/`. Supprimez de nouveau le journal, puis
relevez le PID et le descripteur :

```bash
sudo rm /mnt/demo/journal/ecrivain.log
sudo lsof -a +L1 /mnt/demo
```

À vous : complétez la commande avec le PID de la ligne `demo-ecri` et le
numéro du descripteur, sans sa lettre. Vérifiez ensuite que le service tourne
encore.

```text
sudo truncate -s 0 /proc/____/fd/__
```

**Réponse :**

Par exemple, avec un PID de 31817 :

```bash
sudo truncate -s 0 /proc/31817/fd/1
systemctl is-active demo-ecrivain
sudo lsof -a +L1 /mnt/demo
```

Le service est toujours `active`, et `SIZE/OFF` vaut `0` dans `lsof`. Les
blocs sont libérés, mais le fichier reste ouvert, et son contenu est perdu.
Ce geste se réserve à un journal qu'on accepte de perdre. Redémarrez le
service pour revenir à un état propre :

```bash
sudo systemctl restart demo-ecrivain
```

## 📚 9. La réserve d'ext4

Un ext4 garde environ 5 % de ses blocs pour `root`. Remplissez le dossier
`bac-a-sable` sans `sudo`, avec votre compte ordinaire. `dd` copie des zéros
par blocs de 1 Mio jusqu'à ce que le disque refuse :

```bash
dd if=/dev/zero of=/mnt/demo/bac-a-sable/plein bs=1M
df -h /mnt/demo
```

```text
dd: error writing '/mnt/demo/bac-a-sable/plein': No space left on device
```

```text
Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb2        55M   51M  1.0K 100% /mnt/demo
```

Prédisez : `root` peut-il encore écrire ? Essayez :

```bash
sudo dd if=/dev/zero of=/mnt/demo/bac-a-sable/root bs=1M
```

**Réponse :**

Oui, environ 3 Mio de plus :

```text
3354624 bytes (3.4 MB, 3.2 MiB) copied, 0.00323788 s, 1.0 GB/s
```

C'est la réserve. Lisez-la dans les paramètres du système de fichiers :

```bash
sudo tune2fs -l /dev/vdb2 | grep -i reserved
```

```text
Reserved block count:     3276
Reserved GDT blocks:      256
Reserved blocks uid:      0 (user root)
Reserved blocks gid:      0 (group root)
```

3276 blocs de 1 Kio réservés à l'utilisateur 0, `root`. Un service qui tourne
en `root` peut donc écrire sur un disque « plein » pour les autres : ce n'est
pas de la place retrouvée, c'est la réserve qui s'entame. XFS n'a pas de
réserve de ce genre.

## 📚 10. Nettoyer et ouvrir le challenge

Supprimez les deux fichiers de remplissage, puis vérifiez :

```bash
sudo rm /mnt/demo/bac-a-sable/plein /mnt/demo/bac-a-sable/root
df -h /mnt/demo
```

`/mnt/demo` revient à 18 %. Le cours n'a pas touché à `/srv/data` : le
challenge vous attend tel quel. Si vous l'avez modifié par erreur, revenez
sur votre poste avec `exit`, puis lancez
`dsoxlab clean l2-disk-space-troubleshoot` et
`dsoxlab run l2-disk-space-troubleshoot`.

Pour aller plus loin, la page associée montre comment agrandir un système de
fichiers et comment purger les journaux de systemd.

## 🎯 Le challenge

Restez sur `alma-rhcsa-1.lab` et suivez l'énoncé du challenge
(`dsoxlab challenge`, à lancer depuis votre poste). Quand vous avez fini,
revenez sur votre poste avec `exit`, puis cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l2-disk-space-troubleshoot`.
`dsoxlab reset l2-disk-space-troubleshoot` remet la machine dans son état de
départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `findmnt /mnt/demo` ne rend rien | les commandes sont tapées sur votre poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `du` affiche des `Permission denied` | `du` lancé sans `sudo` | relancez avec `sudo` |
| `No space left on device` alors que `df -h` montre de la place | inodes épuisés | `df -i`, puis `du --inodes` |
| `df` ne baisse pas après un `rm` | un processus tient encore le fichier | `sudo lsof -a +L1 <point>`, puis redémarrez le service |
| `root` écrit, les autres comptes non | réserve d'ext4 | ce n'est pas de la place libre : libérez de l'espace |
