# Archiver, compresser et extraire sélectivement avec tar, gzip et xz

`tar` regroupe plusieurs fichiers et dossiers en un seul fichier, l'archive.
Il sait aussi lister ce qu'elle contient et en ressortir tout ou partie. Il ne
compresse pas lui-même : il appelle un programme de compression, `gzip` ou
`xz`, selon la lettre que vous lui donnez.

Page associée : [Archives et compression](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/manipuler-fichiers-texte/archives-compression/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-tar-archives
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Vérifier que les outils sont installés

`command -v` affiche le chemin d'un programme s'il est installé, et rien
sinon :

```bash
command -v tar
command -v xz
```

Si les deux commandes affichent un chemin, comme `/usr/bin/tar`, passez à
l'exercice 2. Une installation minimale peut ne pas avoir l'un des deux :
`xz` manque souvent sur Debian et Ubuntu, `tar` sur AlmaLinux. Installez ce
qui manque avec le gestionnaire de paquets de votre distribution. `sudo`
demande votre mot de passe.

Sur Debian ou Ubuntu :

```bash
sudo apt install xz-utils
```

Sur RHEL ou AlmaLinux :

```bash
sudo dnf install tar xz
```

Relancez ensuite `command -v xz` : il doit afficher `/usr/bin/xz`.

## 📚 2. Construire les fichiers d'essai

Créez un dossier d'essai et placez-vous dedans :

```bash
mkdir -p ~/atelier-tar
cd ~/atelier-tar
```

Le premier fichier est donné :

```bash
echo 'vis;120' > stock.csv
```

À vous : créez `fournisseurs.txt`, qui contient `quincaillerie martin`, et
`historique.log`, qui contient `2026-03-02 inventaire fait`. Puis créez un
dossier `inventaire` et copiez-y `stock.csv`.

**Réponse :**

```bash
echo 'quincaillerie martin' > fournisseurs.txt
echo '2026-03-02 inventaire fait' > historique.log
mkdir inventaire
cp stock.csv inventaire/
```

`wc -c` affiche la taille d'un fichier en octets :

```bash
wc -c stock.csv fournisseurs.txt historique.log
```

```text
 8 stock.csv
21 fournisseurs.txt
27 historique.log
56 total
```

## 📚 3. Créer une archive

`tar` prend ses actions sous forme de lettres. `c` crée une archive, `f`
annonce son nom, qui vient juste après. Viennent ensuite les fichiers à
ranger :

```bash
tar cf stock.tar stock.csv fournisseurs.txt historique.log
```

`tar cf` et `tar -cf` font la même chose : la leçon emploie la seconde forme.

Prédisez : l'archive pèse-t-elle plus ou moins que les 56 octets des trois
fichiers ?

**Réponse :**

```bash
wc -c stock.tar
```

```text
10240 stock.tar
```

Bien plus. `tar` ajoute un en-tête à chaque fichier et complète l'archive par
blocs : il regroupe, il ne compresse pas.

## 📚 4. Lister une archive, et garder le listing

`t` liste le contenu d'une archive :

```bash
tar tf stock.tar
```

```text
stock.csv
fournisseurs.txt
historique.log
```

Chaque ligne est un **membre** : un fichier rangé dans l'archive, sous le nom
exact que `tar tf` affiche.

Question : cette commande a-t-elle créé ou modifié un fichier ? Vérifiez
avec `ls`.

**Réponse :**

Non. Lister ne touche pas au disque. Ajoutez `v` (`tar tvf stock.tar`) pour
une forme détaillée : chaque ligne montre alors les droits, le propriétaire,
la taille et la date, comme `ls -l`, puis le nom du membre.

À vous : écrivez le listing court de `stock.tar` dans `contenu.txt`, puis
affichez ce fichier.

**Réponse :**

`tar tf stock.tar > contenu.txt`, puis `cat contenu.txt` affiche les trois
noms. Le listing est du texte ordinaire : il se redirige comme la sortie de
n'importe quelle commande.

## 📚 5. Compresser avec gzip, et le nom qui ment

`z` demande à `tar` de passer l'archive par `gzip`. À vous : créez
`stock.tar.gz`, une archive compressée des trois mêmes fichiers.

**Réponse :**

`tar czf stock.tar.gz stock.csv fournisseurs.txt historique.log`.

Prédisez : `stock.tar.gz` sera-t-il plus petit que `stock.tar` ?

**Réponse :**

```bash
wc -c stock.tar stock.tar.gz
```

```text
10240 stock.tar
  229 stock.tar.gz
```

Oui : les blocs de remplissage de `tar` se compressent très bien.

Maintenant, créez une archive avec un nom en `.gz`, mais sans `z` :

```bash
tar cf menteuse.tar.gz stock.csv fournisseurs.txt historique.log
```

`gzip -l` affiche les tailles d'un fichier compressé avec gzip. Comparez :

```bash
gzip -l stock.tar.gz
gzip -l menteuse.tar.gz
```

```text
         compressed        uncompressed  ratio uncompressed_name
                229               10240  97.9% stock.tar

gzip: menteuse.tar.gz: not in gzip format
```

Question : pourquoi `menteuse.tar.gz` n'est-il pas compressé ?

**Réponse :**

`tar` ne regarde pas l'extension quand il crée une archive : seule la lettre
`z` déclenche la compression. Le nom `.tar.gz` n'est qu'une convention.

## 📚 6. Extraire un seul membre dans un dossier

`x` extrait. `-C` donne le dossier où extraire, et un nom de membre après
l'archive limite l'extraction à ce membre. Lancez cette commande sans créer
le dossier `restauration` :

```bash
tar xzf stock.tar.gz -C restauration stock.csv
```

```text
tar: restauration: Cannot open: No such file or directory
tar: Error is not recoverable: exiting now
```

À vous : corrigez le geste qui manque, relancez la même commande, puis
affichez le contenu de `restauration`.

**Réponse :**

`tar` ne crée pas le dossier de `-C`. `mkdir restauration`, puis la même
commande `tar xzf`. `ls restauration` affiche `stock.csv`, et lui seul.

Demandez maintenant un membre qui n'existe pas sous ce nom :

```bash
tar xzf stock.tar.gz -C restauration stock
```

```text
tar: stock: Not found in archive
tar: Exiting with failure status due to previous errors
```

Un membre se nomme exactement comme `tar tf` l'affiche, extension comprise.

Archivez maintenant le dossier `inventaire` :

```bash
tar czf inventaire.tar.gz inventaire
tar tzf inventaire.tar.gz
```

```text
inventaire/
inventaire/stock.csv
```

Créez un dossier `retour`. Prédisez : quel nom de membre faut-il donner pour
en extraire `stock.csv`, et où le fichier arrivera-t-il ?

**Réponse :**

Le membre s'appelle `inventaire/stock.csv`. Avec seulement `stock.csv`, `tar`
répond `Not found in archive`. Après
`tar xzf inventaire.tar.gz -C retour inventaire/stock.csv`, le fichier arrive
dans `retour/inventaire/stock.csv` : `tar` recrée le chemin du membre sous le
dossier de `-C`.

## 📚 7. Compresser avec xz

La lettre de `xz` est un `J` majuscule. À vous : créez `stock.tar.xz`, une
archive des trois fichiers compressée avec xz.

**Réponse :**

`tar cJf stock.tar.xz stock.csv fournisseurs.txt historique.log`.

Si `xz` manque, `tar` répond `xz: not found` et laisse une archive vide de
0 octet : revenez à l'exercice 1.

Prédisez : `stock.tar.xz` sera-t-il plus petit que `stock.tar.gz` ?

**Réponse :**

```bash
wc -c stock.tar.gz stock.tar.xz
```

Non : autour de 230 octets pour gzip, autour de 290 pour xz. Sur trois
fichiers de quelques octets, les en-têtes de xz pèsent plus que ce qu'il
gagne. Sur de gros fichiers, xz compresse en général mieux que gzip, mais
plus lentement. `xz -l stock.tar.xz` confirme que le fichier est bien
compressé avec xz.

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-tar
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Regardez ce qu'il contient :

```bash
ls
```

Les trois fichiers du challenge sont là, à la racine du dossier. Créez vos
archives ici, en nommant les fichiers sans dossier devant.

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-tar-archives`. `dsoxlab reset l1-tar-archives` remet le
dossier dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `xz: not found`, archive de 0 octet | le programme `xz` n'est pas installé | installez-le (exercice 1), puis recréez l'archive |
| `tar: command not found` | `tar` n'est pas installé | installez-le (exercice 1) |
| `gzip -l` répond `not in gzip format` | l'archive a été créée sans `z` | recréez-la avec `z` |
| `Cannot open: No such file or directory` avec `-C` | le dossier cible n'existe pas | créez-le avec `mkdir` |
| `Not found in archive` | le nom du membre ne correspond pas | copiez le nom exact affiché par `tar tf` |
| le fichier extrait arrive dans un sous-dossier | le membre porte un chemin dans l'archive | c'est normal : `tar` recrée le chemin sous `-C` |
