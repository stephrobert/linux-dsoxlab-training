# Monter un système de fichiers de façon persistante par UUID

Un `mount` tapé à la main disparaît au redémarrage. Pour qu'un montage revienne
tout seul, il se déclare dans `/etc/fstab`, une ligne par montage. Le disque y
est désigné par son UUID, un identifiant écrit dans le système de fichiers, et
pas par son nom `/dev/vdb1`, que le noyau peut changer d'un démarrage à
l'autre. Une ligne fautive ne se voit qu'au démarrage suivant, sauf si vous
la contrôlez avant avec `findmnt --verify`.

Le cours travaille sur une partition XFS d'essai, montée sur `/mnt/essai`. Le
challenge vous demandera une autre partition, d'un autre type, à un autre
endroit.

Page associée : [Monter un système de fichiers et le rendre persistant](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/montage-persistance/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-fstab-persist-uuid
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

`dsoxlab` tourne sur votre poste, mais les montages se font sur la machine du
lab. Relevez d'abord le nom de votre poste :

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

Deux précautions avant de toucher à `/etc/fstab` :

- le second disque de cette machine sert aussi aux autres labs de stockage :
  vous n'y touchez qu'à la partition d'essai ;
- ce cours ne redémarre jamais la machine. Au démarrage, une ligne fautive
  sans l'option `nofail` arrête la machine en mode de dépannage : elle attend
  le mot de passe root sur sa console, et `ssh` ne répond plus. Si cela vous
  arrive, reconstruisez-la depuis votre poste avec
  `dsoxlab destroy --host alma-rhcsa-1.lab --yes`, puis `dsoxlab provision`.

## 📚 2. Observer avant d'agir

Prédisez : combien de partitions porte le second disque, et de quels types ?

```bash
lsblk -f
```

**Réponse :**

```text
NAME   FSTYPE  FSVER LABEL  UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vda
├─vda1
├─vda2 vfat    FAT16        7263-4762                             190.7M     5% /boot/efi
├─vda3 xfs                  ab46fcd6-1cda-4850-bf82-1d72888f7f20  820.5M    15% /boot
└─vda4 xfs                  128f6b47-dbb9-4656-bf00-21d3d9cfb2c4   17.5G     6% /
vdb
├─vdb1 xfs           essai  ddadb8e5-716a-46c2-9ba4-96ca105b0a7e
└─vdb2 ext4    1.0          d748d697-02ac-4381-aed0-457aa906757a
```

`vda` porte le système. Le second disque, `vdb`, a deux partitions qui ne sont
montées nulle part : `vdb1` en XFS, étiquetée `essai`, pour ce cours, et
`vdb2` en ext4, réservée au challenge. Vos UUID sont différents : ils changent
d'une machine à l'autre.

Lisez maintenant le fichier des montages :

```bash
cat /etc/fstab
```

Questions : comment la racine `/` est-elle désignée ? Que valent ses deux
derniers champs ?

**Réponse :**

Par `UUID=`, suivi de l'UUID de `vda4`. Les deux derniers champs valent `0 0`.
Le cinquième ne sert plus. Le sixième est la passe : l'ordre dans lequel
`fsck`, l'outil qui vérifie un système de fichiers au démarrage, le contrôle.
`0` veut dire « jamais ». XFS se répare avec ses propres outils, d'où le `0`.

Gardez une copie du fichier avant de le modifier :

```bash
sudo cp -a /etc/fstab /etc/fstab.bak
```

## 📚 3. Relever l'UUID

```bash
sudo blkid /dev/vdb1
```

```text
/dev/vdb1: LABEL="essai" UUID="ddadb8e5-716a-46c2-9ba4-96ca105b0a7e" BLOCK_SIZE="512" TYPE="xfs" PARTLABEL="essai" PARTUUID="eca0692f-b02c-4ce6-b6cd-93e6389c205a"
```

Quatre identifiants sortent, et ils ne désignent pas la même chose :

| Champ | Ce qu'il identifie | Posé par |
|---|---|---|
| `UUID` | le **système de fichiers** | `mkfs` |
| `LABEL` | le système de fichiers, par un nom choisi | `mkfs -L` |
| `PARTUUID` | la **partition** dans la table de partitions | `parted` |
| `PARTLABEL` | la partition, par un nom choisi | `parted` |

Question : lequel change si vous reformatez la partition ?

**Réponse :**

`UUID`, puisque c'est `mkfs` qui le pose. `PARTUUID` ne change qu'en
recréant la partition.

À vous : trouvez dans `blkid --help` les deux options qui n'affichent que la
valeur de l'UUID, sans le reste.

**Réponse :**

`-s` choisit le champ, `-o value` n'affiche que sa valeur :

```bash
sudo blkid -s UUID -o value /dev/vdb1
```

```text
ddadb8e5-716a-46c2-9ba4-96ca105b0a7e
```

## 📚 4. Monter à la main, et la panne `target is busy`

Créez le point de montage, puis montez la partition par son UUID. Remplacez
l'UUID par le vôtre :

```bash
sudo mkdir -p /mnt/essai
sudo mount UUID=ddadb8e5-716a-46c2-9ba4-96ca105b0a7e /mnt/essai
findmnt /mnt/essai
```

```text
TARGET     SOURCE    FSTYPE OPTIONS
/mnt/essai /dev/vdb1 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

Entrez dans le montage, puis essayez de le démonter :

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
bash    8133 ansible  cwd    DIR 252,17        6  128 /mnt/essai
sudo    8183    root  cwd    DIR 252,17        6  128 /mnt/essai
lsof    8185    root  cwd    DIR 252,17        6  128 /mnt/essai
lsof    8186    root  cwd    DIR 252,17        6  128 /mnt/essai
```

C'est votre propre `bash` : `cwd` veut dire que son répertoire courant est
dans le montage. `sudo` et `lsof` n'y sont que parce que vous les avez lancés
de là. Sortez du répertoire, puis démontez :

```bash
cd
sudo umount /mnt/essai
```

`findmnt /mnt/essai` n'affiche plus rien.

## 📚 5. Écrire la ligne dans `/etc/fstab`

Une ligne de `fstab` a six champs, séparés par des espaces : quoi, où, type,
options, `0`, passe. Ouvrez le fichier :

```bash
sudo vi /etc/fstab
```

Ajoutez en fin de fichier cette ligne, en complétant les trous :

```text
UUID=________  /mnt/essai  ____  defaults,nofail  0 _
```

`nofail` dit au démarrage de continuer si la partition est absente, au lieu
de s'arrêter en mode de dépannage. Question : quelle passe pour XFS ? Et pour
un ext4 qui n'est pas la racine ?

**Réponse :**

L'UUID relevé à l'étape 3, le type `xfs`, et la passe `0`, comme la racine.
Un ext4 hors racine prend `2` : `fsck` le contrôle après la racine.

Enregistrez. Lancez maintenant le contrôle, avant toute autre commande :

```bash
sudo findmnt --verify
```

```text
   [W] your fstab has been modified, but systemd still uses the old version;
       use 'systemctl daemon-reload' to reload

0 parse errors, 0 errors, 1 warning
```

Au démarrage, ce n'est pas `fstab` que systemd lit directement : il en tire
une unité de montage par ligne, et il ne la refait qu'au
`systemctl daemon-reload`. L'ordre à retenir est donc : recharger, vérifier,
monter. Prédisez ce qu'affiche chacune de ces commandes :

```bash
sudo systemctl daemon-reload
sudo findmnt --verify
sudo mount -a
findmnt /mnt/essai
```

**Réponse :**

`findmnt --verify` affiche `Success, no errors or warnings detected`.
`mount -a` monte ce que déclare `fstab` et n'affiche rien. `findmnt` montre
la partition sur `/mnt/essai`.

## 📚 6. Le type faux que `mount -a` ne voit pas

La partition est montée. Dans `/etc/fstab`, remplacez `xfs` par `ext4` sur
votre ligne, puis rechargez :

```bash
sudo vi /etc/fstab
sudo systemctl daemon-reload
```

Prédisez : que va dire `sudo mount -a` ? Lancez-le, puis le contrôle :

```bash
sudo mount -a
sudo findmnt --verify
```

**Réponse :**

`mount -a` n'affiche rien : il ne touche pas un point déjà monté. Le contrôle,
lui, voit l'écart :

```text
/mnt/essai
   [W] ext4 does not match with on-disk xfs

0 parse errors, 0 errors, 1 warning
```

Au prochain démarrage, ce montage échouerait. Remettez `xfs`, puis
`sudo systemctl daemon-reload` et `sudo findmnt --verify`.

## 📚 7. Reformater : l'UUID change, et `nofail` se tait

Démontez, puis reformatez la partition d'essai :

```bash
sudo umount /mnt/essai
sudo mkfs.xfs -f -L essai /dev/vdb1
```

Prédisez : la ligne de `fstab` est-elle encore bonne ? Vérifiez :

```bash
sudo mount -a
findmnt /mnt/essai
sudo findmnt --verify
```

**Réponse :**

`mount -a` n'affiche rien, et `findmnt /mnt/essai` non plus : rien n'est
monté. Sans `nofail`, `mount -a` aurait signalé la partition introuvable.
Avec, il se tait. Le contrôle donne la cause :

```text
/mnt/essai
   [E] unreachable on boot required source: UUID=ddadb8e5-716a-46c2-9ba4-96ca105b0a7e

0 parse errors, 1 error, 0 warnings
```

`mkfs` a posé un nouvel UUID, et plus aucune partition ne porte l'ancien.

À vous : relevez le nouvel UUID, corrigez la ligne, puis rechargez, vérifiez
et montez.

**Réponse :**

`sudo blkid -s UUID -o value /dev/vdb1` donne le nouvel UUID. Après
correction, `sudo systemctl daemon-reload`, puis `sudo findmnt --verify` qui
affiche `Success, no errors or warnings detected`, puis `sudo mount -a`.
Retenez l'ordre : formater d'abord, relever l'UUID ensuite, écrire la ligne
en dernier.

## 📚 8. Ce que `fstab` déclare, ce qui est monté

Comparez les deux :

```bash
findmnt --fstab /mnt/essai
lsblk -f /dev/vdb
```

```text
TARGET     SOURCE                                    FSTYPE OPTIONS
/mnt/essai UUID=b5bce284-2a59-44d3-beb0-73601e4e64f3 xfs    defaults,nofail
```

```text
NAME   FSTYPE FSVER LABEL UUID                                 FSAVAIL FSUSE% MOUNTPOINTS
vdb
├─vdb1 xfs          essai b5bce284-2a59-44d3-beb0-73601e4e64f3  908.3M     5% /mnt/essai
└─vdb2 ext4   1.0         d748d697-02ac-4381-aed0-457aa906757a
```

Question : les deux UUID sont-ils les mêmes ? Que se passerait-il au
démarrage s'ils différaient ?

**Réponse :**

Ils sont identiques. S'ils différaient, le montage actuel viendrait d'un
`mount` tapé à la main, et il ne reviendrait pas au démarrage.

## 📚 9. Pourquoi un UUID

```bash
ls -l /dev/disk/by-uuid/
```

Extrait :

```text
lrwxrwxrwx. 1 root root 10 Dec 11 16:21 b5bce284-2a59-44d3-beb0-73601e4e64f3 -> ../../vdb1
lrwxrwxrwx. 1 root root 10 Dec 11 16:20 d748d697-02ac-4381-aed0-457aa906757a -> ../../vdb2
```

Question : si le noyau appelait ce disque `vdc` au prochain démarrage, quelle
ligne continuerait de marcher, celle écrite avec `/dev/vdb1` ou celle écrite
avec `UUID=` ?

**Réponse :**

Celle avec `UUID=`. Ces liens sont refaits à chaque démarrage, d'après ce qui
est écrit sur chaque partition : l'UUID suit le disque, quel que soit son nom.
La ligne avec `/dev/vdb1` monterait une autre partition, ou rien.

## 📚 10. Nettoyer

Retirez ce que le cours a créé, puis vérifiez qu'aucune ligne fautive ne
reste :

```bash
sudo umount /mnt/essai
sudo cp -a /etc/fstab.bak /etc/fstab
sudo rm /etc/fstab.bak
sudo systemctl daemon-reload
sudo findmnt --verify
sudo rmdir /mnt/essai
```

`findmnt --verify` doit afficher `Success, no errors or warnings detected`.
La partition du challenge, `vdb2`, n'a pas bougé.

## 🎯 Le challenge

Restez sur `alma-rhcsa-1.lab` et suivez l'énoncé du challenge
(`dsoxlab challenge`, à lancer depuis votre poste). Quand vous avez fini,
revenez sur votre poste avec `exit`, puis cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l2-fstab-persist-uuid`.
`dsoxlab reset l2-fstab-persist-uuid` remet la machine dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| les commandes ne trouvent rien, ou modifient votre poste | elles ont été tapées sur le poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `umount: ... target is busy.` | un processus a son répertoire courant ou un fichier ouvert dans le montage | `sudo lsof <point>`, puis sortez du répertoire |
| `[W] your fstab has been modified, but systemd still uses the old version` | `fstab` modifié sans rechargement | `sudo systemctl daemon-reload` |
| `[W] ... does not match with on-disk ...` | le type déclaré est faux, mais le montage existe déjà, donc `mount -a` se tait | corrigez le troisième champ |
| `mount -a` ne dit rien, et pourtant rien n'est monté | `nofail` sur une ligne dont la source est introuvable | `sudo findmnt --verify` affiche `[E] unreachable` : relevez l'UUID |
| `parse error at line N` | un champ manque sur une ligne | six champs, séparés par des espaces |
| le montage disparaît après un redémarrage | aucune ligne dans `/etc/fstab` | ajoutez la ligne, puis rechargez, vérifiez, montez |
