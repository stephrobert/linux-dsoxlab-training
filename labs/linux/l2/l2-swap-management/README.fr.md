# Ajouter et gérer le swap

Le swap est un espace disque que le noyau utilise comme extension de la
mémoire : quand la mémoire se remplit, il y déplace les pages peu utilisées.
Il absorbe les pics, mais une machine qui swappe en permanence devient lente.
Un fichier de swap se crée, se formate, s'active, puis se déclare dans
`/etc/fstab` pour revenir au démarrage. Le réglage `vm.swappiness` dit au
noyau à quel point il doit s'en servir.

Le cours travaille sur `/var/soupape.swap`. Le challenge vous demandera un
autre fichier, d'une autre taille.

Page associée : [Gérer le swap](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/swap/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-swap-management
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

`dsoxlab` tourne sur votre poste, mais le swap se crée sur la machine du lab.
Relevez d'abord le nom de votre poste :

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
jamais sur votre poste. Cette machine est jetable : vous allez y modifier
`/var`, `/etc/fstab` et `/etc/sysctl.d/`, et `dsoxlab reset` la remet en
état.

## 📚 2. Observer avant d'agir

Prédisez : cette machine a-t-elle déjà du swap ? Le noyau règle
`vm.swappiness` à 60 par défaut : quelle valeur allez-vous lire ?

```bash
swapon --show
free -h
sysctl -n vm.swappiness
```

**Réponse :**

`swapon --show` n'affiche rien : aucun swap n'est actif, et la ligne `Swap`
de `free -h` est à `0B`. `vm.swappiness` vaut `30`, pas 60. Le service
`tuned` applique un profil adapté aux machines virtuelles, qui pose cette
valeur :

```bash
tuned-adm active
```

```text
Current active profile: virtual-guest
```

## 📚 3. Créer le fichier

`dd` copie des blocs d'une source vers un fichier. `if=/dev/zero` lit des
zéros, `of=` nomme le fichier écrit, `bs=1M` fixe des blocs de 1 MiB et
`count=` leur nombre. À vous : complétez pour un fichier de 64 MiB.

```text
sudo dd if=/dev/zero of=/var/soupape.swap bs=1M count=___
```

**Réponse :**

`count=64` :

```text
64+0 records in
64+0 records out
67108864 bytes (67 MB, 64 MiB) copied, 0.0841985 s, 797 MB/s
```

Regardez ses droits :

```bash
ls -l /var/soupape.swap
```

Question : qui peut lire ce fichier ?

**Réponse :**

Tout le monde : la ligne commence par `-rw-r--r--`. Le point qui suit ces
droits signale une étiquette SELinux, sans rapport avec les droits.

## 📚 4. Le formatage qui ne refuse pas

`mkswap` formate un fichier en swap. Prédisez : va-t-il refuser ce fichier
lisible par tous ?

```bash
sudo mkswap /var/soupape.swap
```

**Réponse :**

Non. Il prévient, puis formate quand même :

```text
mkswap: /var/soupape.swap: insecure permissions 0644, fix with: chmod 0600 /var/soupape.swap
Setting up swapspace version 1, size = 64 MiB (67104768 bytes)
no label, UUID=33fe2bef-b960-490f-add1-d6176a0ab2f3
```

L'UUID change chez vous. Rien n'arrête l'erreur : un fichier de swap contient
des pages de mémoire, peut-être des mots de passe. À vous : réservez-le à
root, puis vérifiez avec `ls -l`.

**Réponse :**

`sudo chmod 0600 /var/soupape.swap`. `ls -l` affiche alors `-rw-------`.

## 📚 5. Activer, puis rendre persistant

```bash
sudo swapon /var/soupape.swap
swapon --show
```

```text
NAME              TYPE SIZE USED PRIO
/var/soupape.swap file  64M   0B   -2
```

`free -h` montre aussi une ligne `Swap` d'environ 64 Mio. Ce swap disparaîtra
au redémarrage : il faut le déclarer dans `/etc/fstab`. Sauvegardez d'abord
ce fichier, que vous allez modifier :

```bash
sudo cp -a /etc/fstab /etc/fstab.bak
sudo vi /etc/fstab
```

Dans `vi`, `o` ouvre une nouvelle ligne sous le curseur, `Échap` puis `:wq`
et `Entrée` enregistrent et quittent. Une ligne de `fstab` a cinq champs : le
fichier, le point de montage, le type, les options, puis deux nombres. À
vous : ajoutez la ligne de `/var/soupape.swap`. Un swap n'a pas de point de
montage.

**Réponse :**

```text
/var/soupape.swap none swap sw 0 0
```

`none` tient la place du point de montage, `sw` est l'option habituelle d'un
swap, et les deux `0` désactivent la sauvegarde et la vérification au
démarrage.

Vérifiez que la ligne est lue : désactivez le swap, puis activez tout ce que
`fstab` déclare.

```bash
sudo swapoff /var/soupape.swap
sudo swapon -a
swapon --show
```

`/var/soupape.swap` est de nouveau actif : la ligne est bonne.

## 📚 6. La ligne au mauvais type

Rouvrez `/etc/fstab` et remplacez le type `swap` de votre ligne par `swp`.
Puis :

```bash
sudo swapoff /var/soupape.swap
sudo swapon -a
```

Prédisez : `swapon -a` affiche-t-il une erreur ?

**Réponse :**

Non, aucun message. Mais `swapon --show` n'affiche plus rien : la ligne au
mauvais type a été ignorée en silence. L'absence d'erreur ne prouve rien ;
la preuve, c'est `swapon --show`.

Corrigez le type en `swap`, puis relancez `sudo swapon -a` et vérifiez.

## 📚 7. La swappiness, à chaud puis durable

`sysctl` lit et règle les paramètres du noyau. `-w` change une valeur tout de
suite :

```bash
sudo sysctl -w vm.swappiness=45
sysctl -n vm.swappiness
```

```text
vm.swappiness = 45
45
```

Cette valeur se perdra au redémarrage. Un fichier `.conf` dans
`/etc/sysctl.d/` la repose à chaque démarrage. Créez
`/etc/sysctl.d/90-soupape.conf` avec `sudo vi`, avec cette seule ligne :

```text
vm.swappiness = 45
```

À vous : trouvez dans `man sysctl` l'option qui relit **tous** les fichiers de
configuration, et lancez-la.

**Réponse :**

`--system` :

```bash
sudo sysctl --system
```

La commande affiche chaque fichier lu, dans l'ordre, puis les valeurs
appliquées. Votre fichier y figure :

```text
* Applying /etc/sysctl.d/90-soupape.conf ...
```

Les fichiers sont lus par ordre de nom : un fichier lu après le vôtre qui
fixerait une autre valeur l'emporterait.

## 📚 8. Redémarrer et vérifier

Prédisez : après un redémarrage, le swap sera-t-il actif ? Quelle
swappiness lirez-vous ?

```bash
sudo systemctl reboot
```

La connexion se ferme. Attendez une quinzaine de secondes, puis revenez sur
la machine avec la commande de l'exercice 1 et vérifiez :

```bash
dsoxlab ssh alma-rhcsa-1
swapon --show
sysctl -n vm.swappiness
```

**Réponse :**

Le swap est actif, grâce à la ligne de `fstab`. La swappiness vaut `45` : au
démarrage, `tuned` réapplique les fichiers de `/etc/sysctl.d/` après son
profil, donc votre fichier l'emporte sur le `30` du profil.

## 📚 9. Nettoyer

Retirez tout ce que le cours a créé :

```bash
sudo swapoff /var/soupape.swap
sudo rm /var/soupape.swap
sudo cp -a /etc/fstab.bak /etc/fstab
sudo rm /etc/fstab.bak
sudo rm /etc/sysctl.d/90-soupape.conf
```

Prédisez : que vaut maintenant `sysctl -n vm.swappiness` ?

**Réponse :**

Toujours `45`. Supprimer le fichier ne change pas la valeur en mémoire : il ne
servira plus qu'au prochain démarrage. Remettez la valeur du profil :

```bash
sudo sysctl -w vm.swappiness=30
```

`swapon --show` ne doit plus rien afficher.

## 🎯 Le challenge

Restez sur `alma-rhcsa-1.lab` et suivez l'énoncé du challenge
(`dsoxlab challenge`, à lancer depuis votre poste). Quand vous avez fini,
revenez sur votre poste avec `exit`, puis cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l2-swap-management`.
`dsoxlab reset l2-swap-management` remet la machine dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| les commandes ne trouvent rien, ou modifient votre poste | elles ont été tapées sur le poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `insecure permissions 0644` | le fichier est lisible par tous | `chmod 0600` sur le fichier |
| `swapon -a` ne dit rien et aucun swap n'est actif | la ligne `fstab` a un mauvais type, ou un mauvais chemin | relisez la ligne, le type doit être `swap` |
| la swappiness revient à 30 après un redémarrage | la valeur a été posée seulement avec `sysctl -w` | écrivez-la dans un fichier de `/etc/sysctl.d/` |
| la swappiness ne prend pas la valeur de votre fichier | un fichier lu après le vôtre en fixe une autre | `sudo sysctl --system` montre l'ordre de lecture |
