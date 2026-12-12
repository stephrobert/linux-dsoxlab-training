# Accorder des accès fins avec les ACL POSIX

Les droits `ugo` ne connaissent que trois cases : le propriétaire, le groupe
propriétaire et tous les autres. Une ACL (liste de contrôle d'accès) ajoute des
entrées pour un utilisateur ou un groupe nommés, sans toucher à ces trois
cases. `setfacl` pose les entrées, `getfacl` les lit.

Le cours travaille dans `/srv/atelier`, avec les comptes `hugo` et `ines` et le
groupe `lecteurs`. Le challenge porte sur `/srv/projet` : n'y touchez pas
pendant le cours.

Page associée : [Les ACL POSIX](https://www.stephane-robert.info/docs/admin-serveurs/linux/securiser/acl/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-acl-posix
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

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

L'invite affiche maintenant `alma-rhcsa-1`. Tout ce qui suit se tape **là**.

## 📚 2. Lire une ACL

`getfacl` et `setfacl` viennent du paquet `acl`. Sur l'image AlmaLinux 10 du
lab, il n'est pas installé d'origine : la préparation du lab l'a installé.
Lisez l'ACL d'un fichier ordinaire :

```bash
getfacl /etc/hostname
```

```text
getfacl: Removing leading '/' from absolute path names
# file: etc/hostname
# owner: root
# group: root
user::rw-
group::r--
other::r--
```

La première ligne est un simple avertissement. Sans entrée nommée, l'ACL ne
contient que les trois cases `ugo` : `user::` pour le propriétaire, `group::`
pour le groupe propriétaire, `other::` pour les autres.

## 📚 3. Le décor

Créez un dossier et un fichier fermés au reste du monde, puis les comptes du
cours :

```bash
sudo mkdir /srv/atelier
echo "note du cours" | sudo tee /srv/atelier/note.txt
sudo chmod 750 /srv/atelier
sudo chmod 640 /srv/atelier/note.txt
sudo useradd -m hugo
sudo groupadd lecteurs
sudo useradd -m -G lecteurs ines
```

`hugo` et `ines` ne sont ni propriétaires ni dans le groupe `root` : pour eux,
c'est la case `other`, vide.

## 📚 4. Une ACL utilisateur, et la première surprise

Donnez à `hugo` la lecture et l'écriture sur la note. `-m` ajoute ou modifie
une entrée ; `u:hugo:rw` veut dire « utilisateur hugo, droits rw » :

```bash
sudo setfacl -m u:hugo:rw /srv/atelier/note.txt
sudo getfacl /srv/atelier/note.txt
```

Extrait :

```text
user::rw-
user:hugo:rw-
group::r--
mask::rw-
other::---
```

L'entrée `user:hugo:rw-` est là. `sudo -u hugo` lance une commande en tant que
`hugo`. Prédisez : peut-il lire la note ?

```bash
sudo -u hugo cat /srv/atelier/note.txt
```

**Réponse :**

```text
cat: /srv/atelier/note.txt: Permission denied
```

Non. Pour atteindre un fichier, il faut aussi pouvoir **traverser** chaque
dossier du chemin, c'est le droit `x`. `/srv/atelier` est en `750`, et `hugo`
est dans la case `other`.

À vous : donnez à `hugo` le seul droit de traverser `/srv/atelier`, sans lui
permettre d'en lister le contenu, puis relisez la note.

**Réponse :**

```bash
sudo setfacl -m u:hugo:x /srv/atelier
sudo -u hugo cat /srv/atelier/note.txt
```

```text
note du cours
```

`test -w` vérifie qu'un compte peut écrire, sans rien écrire : un code 0 veut
dire oui.

```bash
sudo -u hugo test -w /srv/atelier/note.txt
echo $?
```

```text
0
```

## 📚 5. Une ACL de groupe sur un dossier

Donnez au groupe `lecteurs` le droit de lister le dossier et de le traverser.
`g:` désigne un groupe :

```bash
sudo setfacl -m g:lecteurs:rx /srv/atelier
sudo -u ines ls /srv/atelier
```

```text
note.txt
```

Prédisez : `ines`, membre de `lecteurs`, peut-elle lire la note ?

```bash
sudo -u ines cat /srv/atelier/note.txt
```

**Réponse :**

```text
cat: /srv/atelier/note.txt: Permission denied
```

Non. L'ACL du dossier ne vaut que pour le dossier. La note a sa propre ACL, qui
ne cite pas `lecteurs`.

## 📚 6. Le masque : un plafond que `chmod` déplace

Retirez l'écriture au groupe avec un `chmod` ordinaire, puis relisez l'ACL :

```bash
sudo chmod g-w /srv/atelier/note.txt
sudo getfacl /srv/atelier/note.txt
```

Extrait :

```text
user::rw-
user:hugo:rw-	#effective:r--
group::r--
mask::r--
other::---
```

Question : `hugo` peut-il encore écrire ?

**Réponse :** non. Sur un fichier qui a une ACL, les bits de groupe de `chmod`
règlent le **masque** (`mask::`), et le masque plafonne toutes les entrées
nommées. `#effective:r--` le dit : `hugo` n'a plus que la lecture.
`sudo -u hugo test -w` rend maintenant `1`.

À vous : remontez le masque à `rw`, sans `chmod`, puis vérifiez que `hugo`
peut de nouveau écrire. Le masque se désigne par `m::`.

**Réponse :**

```bash
sudo setfacl -m m::rw /srv/atelier/note.txt
sudo -u hugo test -w /srv/atelier/note.txt
echo $?
```

```text
0
```

## 📚 7. L'ACL par défaut, pour que les nouveaux fichiers héritent

Une ACL **par défaut**, posée sur un dossier, est recopiée sur chaque fichier
créé ensuite dans ce dossier. Elle se pose avec `d:` devant l'entrée :

```bash
sudo setfacl -m d:g:lecteurs:r /srv/atelier
sudo getfacl /srv/atelier
```

Extrait :

```text
group:lecteurs:r-x
default:group:lecteurs:r--
```

Créez un fichier, puis lisez-le en tant qu'`ines` :

```bash
sudo touch /srv/atelier/nouveau.txt
sudo getfacl /srv/atelier/nouveau.txt
sudo -u ines cat /srv/atelier/nouveau.txt
```

Extrait :

```text
group:lecteurs:r--
mask::r--
```

Le nouveau fichier a reçu l'entrée `group:lecteurs:r--`, et `ines` le lit sans
erreur. Prédisez : peut-elle lire maintenant `note.txt`, créée avant ?

```bash
sudo -u ines cat /srv/atelier/note.txt
```

**Réponse :**

```text
cat: /srv/atelier/note.txt: Permission denied
```

Non. L'ACL par défaut ne s'applique qu'aux fichiers créés **après** elle. À
vous : donnez à `lecteurs` la lecture de `note.txt`, puis relisez-la en tant
qu'`ines`.

**Réponse :**

```bash
sudo setfacl -m g:lecteurs:r /srv/atelier/note.txt
sudo -u ines cat /srv/atelier/note.txt
```

```text
note du cours
```

## 📚 8. Retirer une entrée, ou toute l'ACL

`-x` retire une entrée, `-b` retire toute l'ACL et ne garde que les droits
`ugo` :

```bash
sudo setfacl -x u:hugo /srv/atelier/note.txt
sudo -u hugo test -w /srv/atelier/note.txt
echo $?
sudo setfacl -b /srv/atelier/note.txt
sudo getfacl /srv/atelier/note.txt
```

```text
1
```

Extrait :

```text
user::rw-
group::r--
other::---
```

## 📚 9. Nettoyer et ouvrir le challenge

Retirez le dossier, les comptes et le groupe du cours :

```bash
sudo rm -r /srv/atelier
sudo userdel -r hugo
sudo userdel -r ines
sudo groupdel lecteurs
```

Revenez sur votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-acl-posix
dsoxlab run l2-acl-posix
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-acl-posix`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `getfacl: command not found` | le paquet `acl` n'est pas installé | installez le paquet `acl` |
| `Permission denied` malgré une ACL sur le fichier | un dossier du chemin n'est pas traversable | donnez `x` sur le dossier |
| `#effective:` plus faible que l'entrée | le masque plafonne les entrées nommées, souvent après un `chmod` | `setfacl -m m::<droits>` |
| un fichier existant ne suit pas l'ACL par défaut | l'ACL par défaut ne vaut que pour les fichiers créés après | posez l'entrée sur le fichier lui-même |
