# Monter un export NFS de façon persistante depuis un serveur

NFS permet à une machine de monter un dossier servi par une autre, à travers
le réseau. Le serveur déclare ce qu'il partage, et à qui. Le client le monte
comme un disque local, puis le déclare dans `/etc/fstab` pour qu'il revienne
au démarrage. Un partage réseau peut être absent au démarrage : la ligne doit
le prévoir.

Ce lab utilise deux machines. `alma-rhcsa-2` est le serveur : il exporte
`/srv/essai` et `/srv/archives` pour le cours. `alma-rhcsa-1` est le client.
Le challenge vous demandera un autre export, monté ailleurs.

Page associée : [Utiliser NFS sur Linux](https://www.stephane-robert.info/docs/services/stockage/nfs/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-nfs-mount-persist
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Ce lab a deux machines, et une commande tapée sur la mauvaise casse le lab.
Ouvrez deux terminaux sur votre poste. Dans le premier, entrez sur le client :

```bash
dsoxlab ssh alma-rhcsa-1
hostname
```

```text
alma-rhcsa-1.lab
```

Dans le second, entrez sur le serveur, puis relevez son adresse :

```bash
dsoxlab ssh alma-rhcsa-2
hostname
hostname -I
```

```text
alma-rhcsa-2.lab
10.10.30.12
```

Dans la suite, chaque étape dit sur quelle machine taper. L'adresse du
serveur, ici `10.10.30.12`, revient dans les commandes du client : remplacez-la
par la vôtre si elle diffère.

Vous allez modifier `/etc/fstab` du client. Sur le **client**, gardez-en une
copie :

```bash
sudo cp -a /etc/fstab /etc/fstab.bak
```

Le service NFS du serveur sera arrêté une fois, à l'étape 5, puis relancé. Ne
touchez ni à `/etc/exports` du serveur, ni à `/srv/export`, ni à `/mnt/nfs` :
ils servent au challenge.

## 📚 2. Ce que le serveur exporte, ce que le client voit

Sur le **serveur** :

```bash
sudo exportfs -v
```

```text
/srv/export   	10.10.30.0/24(sync,wdelay,hide,no_subtree_check,sec=sys,rw,secure,no_root_squash,no_all_squash)
/srv/essai    	10.10.30.0/24(sync,wdelay,hide,no_subtree_check,sec=sys,rw,secure,root_squash,no_all_squash)
/srv/archives 	10.10.30.0/24(sync,wdelay,hide,no_subtree_check,sec=sys,ro,secure,root_squash,no_all_squash)
```

Questions : quel réseau a le droit de monter ? Quelle différence entre
`/srv/essai` et `/srv/archives` ?

**Réponse :**

`10.10.30.0/24`, le réseau du lab. `/srv/essai` est en `rw`, lecture et
écriture ; `/srv/archives` en `ro`, lecture seule. Les deux portent
`root_squash`, une option active par défaut, que vous verrez à l'œuvre à
l'étape 4.

Prédisez : le client verra-t-il les mêmes informations ? Sur le **client** :

```bash
showmount -e 10.10.30.12
```

**Réponse :**

```text
Export list for 10.10.30.12:
/srv/archives 10.10.30.0/24
/srv/essai    10.10.30.0/24
/srv/export   10.10.30.0/24
```

Le client voit les chemins et les réseaux autorisés, pas les options. Pour les
options, c'est `exportfs -v`, sur le serveur.

## 📚 3. Monter à la main

Sur le **client**, créez le point de montage, puis montez l'export d'essai :

```bash
sudo mkdir -p /mnt/essai
sudo mount -t nfs 10.10.30.12:/srv/essai /mnt/essai
findmnt /mnt/essai
```

```text
TARGET     SOURCE                 FSTYPE OPTIONS
/mnt/essai 10.10.30.12:/srv/essai nfs4   rw,relatime,vers=4.2,rsize=262144,wsize=262144,namlen=255,hard,fatal_neterrors=none,proto=tcp,timeo=600,retrans=2,sec=sys,clientaddr=10.10.30.11,local_lock=none,addr=10.10.30.12
```

Questions : quel type s'affiche, et quelle version du protocole ?

**Réponse :**

`nfs4`, et `vers=4.2` : le client a demandé `nfs`, puis a négocié la version
la plus récente avec le serveur. La source s'écrit `serveur:/chemin`, avec le
chemin complet du dossier exporté. Lisez maintenant le fichier servi :

```bash
cat /mnt/essai/bienvenue.txt
```

```text
partage d'essai du cours
```

## 📚 4. Ce que le client demande, ce que le serveur impose

À vous : sur le **client**, montez `/srv/archives` sur `/mnt/archives`, sur le
modèle de l'étape 3, puis lisez les options avec `findmnt`. Affiche-t-il `rw`
ou `ro` ?

**Réponse :**

```bash
sudo mkdir -p /mnt/archives
sudo mount -t nfs 10.10.30.12:/srv/archives /mnt/archives
findmnt /mnt/archives
```

Le client affiche `rw`. Prédisez : peut-on y créer un fichier ?

```bash
sudo touch /mnt/archives/essai.txt
```

**Réponse :**

```text
touch: cannot touch '/mnt/archives/essai.txt': Read-only file system
```

Non : c'est le serveur qui décide, et il a exporté le dossier en `ro`.

Créez maintenant un fichier en `root` dans le partage en écriture, puis
regardez à qui il appartient :

```bash
sudo touch /mnt/essai/de-root.txt
ls -l /mnt/essai
```

```text
-rw-r--r--. 1 root   root   25 Dec 11 18:17 bienvenue.txt
-rw-r--r--. 1 nobody nobody  0 Dec 11 18:17 de-root.txt
```

Le fichier appartient à `nobody` : `root_squash` remplace le `root` du client
par un compte sans droits. Un `root` local n'est pas `root` sur le serveur.

## 📚 5. Le serveur disparaît : `soft`

Par défaut, un montage NFS est `hard` : quand le serveur ne répond plus, le
client attend sans limite, et la commande reste figée. L'option `soft` fait
abandonner après un délai. Sur le **client**, démontez, puis remontez avec
`soft` et un délai court, `timeo=30` (trois secondes) :

```bash
sudo umount /mnt/essai
sudo mount -t nfs -o soft,timeo=30 10.10.30.12:/srv/essai /mnt/essai
```

Sur le **serveur**, arrêtez NFS :

```bash
sudo systemctl stop nfs-server
```

Sur le **client**, prédisez : que fait la commande suivante ? `time` mesure sa
durée.

```bash
time cat /mnt/essai/bienvenue.txt
```

**Réponse :**

```text
cat: /mnt/essai/bienvenue.txt: Input/output error

real	0m9.062s
```

Une erreur, au bout de 9 secondes, et pas 3 : le client réessaie avant
d'abandonner. Avec `hard`, `cat` aurait attendu sans fin. En production, on
garde pourtant `hard` : `soft` peut perdre des écritures sans le dire.

Sur le **serveur**, relancez NFS tout de suite, le challenge en dépend :

```bash
sudo systemctl start nfs-server
```

## 📚 6. Écrire la ligne et la contrôler

Sur le **client**, démontez, puis ouvrez `/etc/fstab` :

```bash
sudo umount /mnt/essai
sudo vi /etc/fstab
```

Ajoutez en fin de fichier cette ligne, en complétant les trous :

```text
10.10.30.12:/srv/essai  /mnt/essai  ____  ______  0 0
```

Le troisième champ est le type. Le quatrième est l'option qui laisse la
machine démarrer normalement si le serveur est absent. Puis, dans l'ordre vu
au lab `l2-fstab-persist-uuid` :

```bash
sudo systemctl daemon-reload
sudo findmnt --verify
sudo mount -a
findmnt /mnt/essai
```

**Réponse :**

`nfs` et `nofail`. `findmnt --verify` affiche
`Success, no errors or warnings detected`, `mount -a` n'affiche rien, et
`findmnt` montre le montage. `0 0` : un partage réseau ne se sauvegarde pas
avec `dump` et ne se vérifie pas avec `fsck` sur le client.

## 📚 7. La faute de type

Sur le **client**, démontez `/mnt/essai`, puis remplacez `nfs` par `nsf` sur
votre ligne, et rechargez :

```bash
sudo umount /mnt/essai
sudo vi /etc/fstab
sudo systemctl daemon-reload
```

Prédisez : `findmnt --verify` signale-t-il une erreur ?

```bash
sudo findmnt --verify
sudo mount -a
```

**Réponse :**

```text
/mnt/essai
   [W] unreachable source: 10.10.30.12:/srv/essai: No such file or directory
   [W] nsf seems unsupported by the current kernel
   [W] cannot detect on-disk filesystem type (No such file or directory)

0 parse errors, 0 errors, 3 warnings
```

```text
mount: /mnt/essai: unknown filesystem type 'nsf'.
```

Trois avertissements, aucune erreur : `findmnt --verify` ne bloque pas sur
cette faute, il faut lire ses `[W]`. `mount -a`, lui, échoue. Corrigez la
ligne, rechargez, puis `sudo mount -a`.

## 📚 8. Ce que `nofail` change, sans redémarrer

Au démarrage, systemd attend `remote-fs.target`, qui regroupe les montages
réseau. Sur le **client** :

```bash
systemctl show remote-fs.target -p Requires -p Wants
```

```text
Requires=
Wants=mnt-essai.mount nfs-client.target
```

`mnt-essai.mount` est l'unité que systemd tire de votre ligne. Prédisez : où
apparaîtra-t-elle si vous remplacez `nofail` par `defaults` ? Faites-le,
rechargez, relancez la commande, puis remettez `nofail` et rechargez.

**Réponse :**

```text
Requires=mnt-essai.mount
Wants=nfs-client.target
```

Sans `nofail`, le montage passe dans `Requires` : un serveur absent ferait
échouer `remote-fs.target`, et le démarrage serait dégradé. Avec `nofail`, il
est seulement souhaité.

Regardez enfin ce que l'unité attend :

```bash
systemctl show mnt-essai.mount -p After -p Wants
```

```text
Wants=network-online.target
After=-.mount systemd-journald.socket system.slice network.target remote-fs-pre.target network-online.target
```

Question : la ligne ne porte pas `_netdev`. Le montage attend-il le réseau ?

**Réponse :**

Oui, `network-online.target` : systemd reconnaît le type `nfs` comme un
montage réseau. `_netdev` sert aux types qu'il ne reconnaît pas. Ce qui
protège le démarrage, c'est `nofail`. Ne testez jamais une ligne NFS par un
redémarrage.

## 📚 9. Nettoyer et ouvrir le challenge

Sur le **client** :

```bash
sudo umount /mnt/essai /mnt/archives
sudo cp -a /etc/fstab.bak /etc/fstab
sudo rm /etc/fstab.bak
sudo systemctl daemon-reload
sudo findmnt --verify
sudo rmdir /mnt/essai /mnt/archives
```

`findmnt --verify` doit afficher `Success, no errors or warnings detected`.
Sur le **serveur**, vérifiez que NFS tourne :

```bash
systemctl is-active nfs-server
```

Il doit répondre `active`. Tapez `exit` dans le terminal du serveur.

## 🎯 Le challenge

Restez sur `alma-rhcsa-1.lab` et suivez l'énoncé du challenge
(`dsoxlab challenge`, à lancer depuis votre poste). Quand vous avez fini,
revenez sur votre poste avec `exit`, puis cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l2-nfs-mount-persist`.
`dsoxlab reset l2-nfs-mount-persist` remet les deux machines dans leur état de
départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `showmount` ou `mount` ne trouvent pas le serveur | mauvaise adresse, ou commande tapée sur le serveur | `hostname`, puis l'adresse relevée à l'étape 1 |
| `Read-only file system` alors que `findmnt` dit `rw` | l'export est en `ro` sur le serveur | `sudo exportfs -v` sur le serveur |
| un fichier créé en `root` appartient à `nobody` | `root_squash`, actif par défaut | c'est voulu : le `root` du client n'est pas `root` sur le serveur |
| une commande reste figée sur le partage | serveur arrêté, montage `hard` | relancez NFS sur le serveur |
| `unknown filesystem type` | faute dans le type de la ligne `fstab` | corrigez le troisième champ |
| le montage manque après un redémarrage | aucune ligne dans `/etc/fstab` | ajoutez-la avec `nofail`, puis rechargez, vérifiez, montez |
