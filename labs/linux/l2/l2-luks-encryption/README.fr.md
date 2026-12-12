# Chiffrer un disque avec LUKS

LUKS chiffre une partition entière. Sur le disque, il pose un en-tête qui décrit
le chiffrement et garde la clé de chiffrement, elle-même protégée par une ou
plusieurs phrases de passe ou fichiers-clés. Tant que le volume est fermé, la
partition ne contient que des octets illisibles. Une fois ouvert, il apparaît
comme un nouveau périphérique, `/dev/mapper/<nom>`, sur lequel on pose un
système de fichiers comme sur n'importe quel disque.

Le cours chiffre la partition 2 du disque de réserve, étiquetée `essai`, et la
monte sur `/mnt/essai`. Le challenge porte sur la partition 1, étiquetée
`coffre` : n'y touchez pas pendant le cours.

Page associée : [Chiffrer un disque avec LUKS](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/chiffrement-luks/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-luks-encryption
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Chiffrer une partition efface ce qu'elle contient : on identifie le disque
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
```

Question : quel disque porte `/` ? Quelles partitions sont libres ?

**Réponse :**

```text
vda    252:0    0   20G  0 disk
├─vda1 252:1    0    1M  0 part
├─vda2 252:2    0  200M  0 part /boot/efi
├─vda3 252:3    0    1G  0 part /boot
└─vda4 252:4    0 18.8G  0 part /
vdb    252:16   0   10G  0 disk
├─vdb1 252:17   0    1G  0 part
└─vdb2 252:18   0    1G  0 part
```

`vda` porte le système. `vdb1` et `vdb2` sont libres : `vdb1` est pour le
challenge, `vdb2` pour le cours.

## 📚 2. Chiffrer la partition

`cryptsetup luksFormat` pose l'en-tête LUKS et efface l'accès à tout ce que la
partition contenait. `--type luks2` choisit la version 2 du format. Choisissez
une phrase de passe, et retenez-la pour la suite du cours :

```bash
sudo cryptsetup luksFormat --type luks2 /dev/vdb2
```

```text
WARNING!
========
This will overwrite data on /dev/vdb2 irrevocably.

Are you sure? (Type 'yes' in capital letters): YES
Enter passphrase for /dev/vdb2:
Verify passphrase:
```

La confirmation exige `YES` en majuscules : un `yes` en minuscules annule. La
phrase de passe ne s'affiche pas pendant la saisie.

## 📚 3. Lire l'en-tête

`luksDump` affiche l'en-tête. Questions : quelle version de LUKS ? Combien
d'emplacements de clé (*keyslots*) sont occupés ?

```bash
sudo cryptsetup luksDump /dev/vdb2
```

**Réponse :**

Extrait :

```text
LUKS header information
Version:       	2
UUID:          	95eafb9b-5ab8-4337-8fab-f39bad3b62ed

Data segments:
  0: crypt
	offset: 16777216 [bytes]
	cipher: aes-xts-plain64

Keyslots:
  0: luks2
```

LUKS2, un seul emplacement occupé, le 0 : celui de votre phrase de passe. Les
données commencent à 16 Mio du début de la partition : l'en-tête occupe ce qui
précède. Votre UUID est différent.

Prédisez ce que `blkid` va dire du type de la partition :

```bash
sudo blkid /dev/vdb2
```

**Réponse :**

```text
/dev/vdb2: UUID="95eafb9b-5ab8-4337-8fab-f39bad3b62ed" TYPE="crypto_LUKS" PARTLABEL="essai" PARTUUID="78befc8a-5d36-4f41-9ca3-04e0b21b6afb"
```

`crypto_LUKS`, avec l'UUID de l'en-tête. Il n'y a pas encore de système de
fichiers : il se posera sur le volume ouvert, pas sur la partition.

## 📚 4. Ouvrir, formater, monter

`cryptsetup open` déchiffre la partition et la présente sous le nom choisi :

```bash
sudo cryptsetup open /dev/vdb2 essai
lsblk /dev/vdb
```

```text
NAME      MAJ:MIN RM  SIZE RO TYPE  MOUNTPOINTS
vdb       252:16   0   10G  0 disk
├─vdb1    252:17   0    1G  0 part
└─vdb2    252:18   0    1G  0 part
  └─essai 253:0    0 1008M  0 crypt
```

Question : pourquoi `essai` fait-il 1008 Mio et non 1 Gio ?

**Réponse :** les 16 Mio de l'en-tête ne sont pas disponibles pour les données.

À vous : posez un système de fichiers XFS sur le volume ouvert, montez-le sur
`/mnt/essai`, puis écrivez avec `vi` un fichier `/mnt/essai/temoin.txt` qui
contient la ligne `ligne témoin du cours`.

**Réponse :**

```bash
sudo mkfs.xfs /dev/mapper/essai
sudo mkdir /mnt/essai
sudo mount /dev/mapper/essai /mnt/essai
sudo vi /mnt/essai/temoin.txt
```

Le système de fichiers va sur `/dev/mapper/essai`, jamais sur `/dev/vdb2` :
formater la partition détruirait l'en-tête LUKS.

## 📚 5. Vérifier que le chiffrement protège

`grep -a` cherche aussi dans un fichier binaire, et `-c` compte les lignes
trouvées. Écrivez d'abord sur le disque ce qui est encore en mémoire, puis
cherchez la ligne témoin dans le volume ouvert :

```bash
sync
sudo grep -a -c "ligne témoin" /dev/mapper/essai
```

```text
1
```

Prédisez : combien de fois la trouvera-t-on en lisant directement la
partition ?

```bash
sudo grep -a -c "ligne témoin" /dev/vdb2
```

**Réponse :**

```text
0
```

Le même octet est écrit deux fois : en clair dans le volume ouvert, chiffré sur
la partition. Quelqu'un qui emporte le disque n'a que la partition.

## 📚 6. Ajouter un fichier-clé

Au démarrage, personne ne tapera la phrase de passe. Un fichier-clé la
remplace : un fichier de données aléatoires, lisible par root seul, qu'on
ajoute dans un second emplacement de l'en-tête. `dd` copie 4 blocs de 512
octets du générateur aléatoire dans le fichier :

```bash
sudo dd if=/dev/urandom of=/root/essai.key bs=512 count=4
sudo chmod 0400 /root/essai.key
```

`luksAddKey` ajoute une clé. Il demande d'abord une clé déjà valide, votre
phrase de passe :

```bash
sudo cryptsetup luksAddKey /dev/vdb2 /root/essai.key
```

```text
Enter any existing passphrase:
```

Relisez les emplacements de clé avec `luksDump`. Question : combien sont
occupés maintenant ?

**Réponse :**

Extrait :

```text
Keyslots:
  0: luks2
  1: luks2
```

Deux : l'emplacement 0 pour la phrase de passe, le 1 pour le fichier-clé.
L'un ou l'autre ouvre le volume.

`--test-passphrase` vérifie qu'une clé ouvre le volume, sans rien ouvrir.
Prédisez la réponse pour le fichier-clé du cours, puis pour celui du challenge :

```bash
sudo cryptsetup open --test-passphrase --key-file /root/essai.key /dev/vdb2
echo $?
sudo cryptsetup open --test-passphrase --key-file /root/coffre.key /dev/vdb2
echo $?
```

**Réponse :**

```text
0
```

```text
No key available with this passphrase.
```

```text
2
```

Le fichier du cours est dans un emplacement, celui du challenge dans aucun.

## 📚 7. Sauvegarder l'en-tête

La clé de chiffrement n'existe que dans l'en-tête. Si ses premiers mégaoctets
sont écrasés, par un `mkfs` ou un `dd` sur la mauvaise partition, aucune phrase
de passe ne rouvrira plus le volume. Une sauvegarde de l'en-tête se fait une
fois, se range hors de la machine, et se protège comme une clé :

```bash
sudo cryptsetup luksHeaderBackup /dev/vdb2 --header-backup-file /root/essai-entete.img
sudo stat -c %s /root/essai-entete.img
```

```text
16777216
```

16 Mio, la taille de l'en-tête. `cryptsetup` crée le fichier lisible par root
seul. Prédisez : quel UUID affichera `luksDump` sur ce
fichier ?

```bash
sudo cryptsetup luksDump /root/essai-entete.img
```

**Réponse :** le même que celui de la partition :

```text
UUID:          	95eafb9b-5ab8-4337-8fab-f39bad3b62ed
```

`luksDump` lit une sauvegarde comme une partition. La sauvegarde garde aussi les
emplacements de clé de ce moment-là : une clé retirée plus tard ouvre encore le
volume avec une sauvegarde ancienne.

## 📚 8. Déverrouiller et monter au démarrage

Deux fichiers jouent au démarrage, dans cet ordre. `/etc/crypttab` dit quels
volumes ouvrir, et avec quelle clé ; `/etc/fstab` dit quoi monter. Une ligne de
`crypttab` porte le nom du volume, la partition, la clé et des options.

Relevez l'UUID LUKS de la partition :

```bash
sudo cryptsetup luksUUID /dev/vdb2
```

À vous : avec `sudo vi /etc/crypttab`, ajoutez la ligne qui ouvre `essai` avec
le fichier-clé, en complétant :

```text
essai UUID=_____ _____ luks
```

Puis, avec `sudo vi /etc/fstab`, ajoutez la ligne qui monte le volume ouvert :

```text
/dev/mapper/essai /mnt/essai xfs defaults 0 0
```

**Réponse :**

```text
essai UUID=95eafb9b-5ab8-4337-8fab-f39bad3b62ed /root/essai.key luks
```

Avec votre UUID. D'après `man crypttab`, avec `none` à la place du fichier-clé,
systemd cherche un fichier `essai.key` dans `/etc/cryptsetup-keys.d/` ; s'il
n'y en a pas, la phrase de passe se tape à la console, au démarrage, et
personne n'y répondrait.

systemd lit ces deux fichiers pour générer ses unités. Faites-les relire, puis
contrôlez `fstab` et l'unité générée pour `essai` :

```bash
sudo systemctl daemon-reload
sudo findmnt --verify
systemctl status systemd-cryptsetup@essai
```

```text
Success, no errors or warnings detected
```

```text
○ systemd-cryptsetup@essai.service - Cryptography Setup for essai
     Loaded: loaded (/etc/crypttab; generated)
     Active: inactive (dead)
```

L'unité existe, générée depuis `/etc/crypttab`. Question : pourquoi est-elle
`inactive` alors que le volume est ouvert ?

**Réponse :** vous avez ouvert le volume à la main, à l'étape 4. L'unité ne
servira qu'au prochain démarrage.

Redémarrez la machine. La connexion se coupe :

```bash
sudo systemctl reboot
```

Patientez une vingtaine de secondes, puis rentrez sur la machine et
vérifiez, sans rien ouvrir à la main :

```bash
dsoxlab ssh alma-rhcsa-1
findmnt /mnt/essai
cat /mnt/essai/temoin.txt
systemctl status systemd-cryptsetup@essai
```

```text
TARGET     SOURCE            FSTYPE OPTIONS
/mnt/essai /dev/mapper/essai xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
ligne témoin du cours
```

Extrait :

```text
● systemd-cryptsetup@essai.service - Cryptography Setup for essai
     Loaded: loaded (/etc/crypttab; generated)
```

La ligne `Active` indique maintenant `active (exited)`. Le volume a été ouvert par le fichier-clé et monté, sans saisie.

## 📚 9. Ce que LUKS ne protège pas

LUKS protège les données quand le volume est **fermé** : disque emporté seul,
machine éteinte. Une fois ouvert, `/dev/mapper/essai` se lit comme n'importe
quel disque, par tout utilisateur qui a les droits sur les fichiers.

Le fichier-clé est rangé sur `/`, un disque qui n'est pas chiffré ici. Qui
emporte toute la machine emporte la clé avec le disque. Le déverrouillage
automatique protège donc le disque de réserve volé seul, pas la machine volée
entière.

## 📚 10. Nettoyer et ouvrir le challenge

Avec `sudo vi`, retirez la ligne `essai` de `/etc/crypttab` et la ligne
`/mnt/essai` de `/etc/fstab`. Puis faites relire systemd, fermez le volume et
effacez l'en-tête :

```bash
sudo systemctl daemon-reload
sudo umount /mnt/essai
sudo cryptsetup close essai
sudo wipefs -a /dev/vdb2
sudo rm /root/essai.key /root/essai-entete.img
sudo rmdir /mnt/essai
```

`wipefs -a` efface les signatures LUKS de la partition :

```text
/dev/vdb2: 6 bytes were erased at offset 0x00000000 (crypto_LUKS): 4c 55 4b 53 ba be
/dev/vdb2: 6 bytes were erased at offset 0x00004000 (crypto_LUKS): 53 4b 55 4c ba be
```

Revenez sur votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-luks-encryption
dsoxlab run l2-luks-encryption
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-luks-encryption`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `lsblk` ne montre pas `vdb` | les commandes sont tapées sur votre poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `Operation aborted.` après `luksFormat` | la confirmation n'était pas `YES` en majuscules | relancez et tapez `YES` |
| `No key available with this passphrase.` | la clé n'est dans aucun emplacement | relisez les emplacements avec `luksDump`, ajoutez la clé avec `luksAddKey` |
| `Unit systemd-cryptsetup@<nom>.service could not be found.` | systemd n'a pas relu `/etc/crypttab`, ou le nom diffère | `sudo systemctl daemon-reload`, puis relisez la première colonne de `crypttab` |
| `/dev/mapper/<nom>` manque après le démarrage | ligne de `crypttab` fausse : UUID, chemin de la clé | comparez l'UUID avec `cryptsetup luksUUID` |
