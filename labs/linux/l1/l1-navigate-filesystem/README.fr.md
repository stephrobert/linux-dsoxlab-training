# Construire une arborescence de fichiers

Préparer un projet, c'est créer des dossiers, des fichiers, et ranger ceux qui
existent déjà. Ce cours vous fait construire une petite arborescence, tomber
dans les pannes classiques de `mkdir` et `touch`, puis ranger, copier et
retirer des fichiers.

Page associée : [Naviguer et manipuler les fichiers](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/se-reperer-fichiers/navigation-fichiers/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-navigate-filesystem
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Créer le dossier d'essai et s'y placer

`mkdir` et `touch` travaillent dans le dossier où vous êtes. Savoir où l'on
est évite de construire au mauvais endroit.

```bash
mkdir /tmp/cours-arbo
cd /tmp/cours-arbo
```

Avant de lancer `pwd`, prédisez ce qu'il va afficher.

**Réponse :**

```text
/tmp/cours-arbo
```

## 📚 2. Créer un dossier dans un parent absent

```bash
mkdir site/pages
```

```text
mkdir: cannot create directory ‘site/pages’: No such file or directory
```

Question : pourquoi `mkdir` refuse-t-il ?

**Réponse :**

Le dossier parent `site` n'existe pas encore. `mkdir` ne crée qu'un dossier à
la fois, dans un parent qui existe.

À vous : trouvez dans `mkdir --help` l'option qui crée les parents manquants,
puis relancez la commande avec elle.

**Réponse :**

```text
  -p, --parents     no error if existing, make parent directories as needed,
```

`mkdir -p site/pages` crée `site`, puis `site/pages`.

## 📚 3. Créer plusieurs dossiers en une commande

`mkdir` accepte plusieurs chemins sur la même ligne.

À vous : créez `site/images` et `site/styles` en une seule commande, puis
listez `site`.

**Réponse :**

`mkdir site/images site/styles`, puis `ls site` :

```text
images  pages  styles
```

## 📚 4. Créer des fichiers vides

`touch` crée un fichier vide au chemin donné :

```bash
touch site/index.html
ls -l site/index.html
```

```text
-rw-rw-r-- 1 student student 0 Dec 11 13:00 site/index.html
```

La taille est `0` : le fichier est vide.

À vous : créez `site/pages/contact.html` et `site/styles/main.css` en une seule
commande.

Question : que fait `touch site/menu/haut.html`, alors que `site/menu`
n'existe pas ? Prédisez, puis lancez.

**Réponse :**

```text
touch: cannot touch 'site/menu/haut.html': No such file or directory
```

`touch` ne crée pas de dossier, et il n'a pas d'option `-p`. Créez d'abord
`site/menu`, puis relancez `touch`.

## 📚 5. Vérifier une arborescence

`mkdir` et `touch` ne disent rien quand ils réussissent : c'est à vous de
vérifier. `ls -R` liste un dossier et tout ce qu'il contient :

```bash
ls -R site
```

```text
site:
images  index.html  menu  pages  styles

site/images:

site/menu:
haut.html

site/pages:
contact.html

site/styles:
main.css
```

Question : combien de fichiers voyez-vous, et dans quels dossiers ?

**Réponse :**

Quatre : `index.html` dans `site`, `haut.html` dans `site/menu`,
`contact.html` dans `site/pages`, `main.css` dans `site/styles`. Chaque bloc
commence par le nom d'un dossier suivi de `:`. La commande `tree` dessine un
arbre, mais elle n'est pas installée partout.

## 📚 6. Ranger un fichier créé au mauvais endroit

```bash
cd site/pages
touch logo.png
```

Question : où est `logo.png` ?

**Réponse :**

Dans `site/pages`, le dossier où vous étiez : `pwd` le confirme. Un fichier se
crée dans le dossier courant.

`mv` déplace un fichier sans le recréer :

```bash
cd /tmp/cours-arbo
mv site/pages/logo.png site/images/
```

À vous : renommez `site/pages/contact.html` en
`site/pages/nous-contacter.html`. `mv` sert aussi à renommer.

**Réponse :**

`mv site/pages/contact.html site/pages/nous-contacter.html`.

## 📚 7. Copier un fichier sans perdre l'original

À vous : faites une copie de `site/index.html` nommée
`site/pages/accueil.html`.

Question : combien de fichiers `index.html` restera-t-il ?

**Réponse :**

`cp site/index.html site/pages/accueil.html`. L'original `site/index.html`
reste en place : `cp` copie, `mv` déplace.

```text
site:
images  index.html  menu  pages  styles

site/images:
logo.png

site/menu:
haut.html

site/pages:
accueil.html  nous-contacter.html

site/styles:
main.css
```

## 📚 8. Retirer ce qui est en trop

La cible de ce site ne contient pas de dossier `menu`. Il est en trop.

```bash
rm site/menu
```

```text
rm: cannot remove 'site/menu': Is a directory
```

Question : comment le retirer ?

**Réponse :**

Retirez d'abord le fichier, puis le dossier vide :

```bash
rm site/menu/haut.html
rmdir site/menu
```

`rmdir` ne supprime qu'un dossier vide. `rm -r site/menu` aurait tout retiré
d'un coup, sans demander.

## 🧹 Nettoyage

```bash
cd
rm -r /tmp/cours-arbo
```

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Listez son contenu :

```bash
ls
```

Vous y voyez les deux fichiers fournis, `brouillon.txt` et `modele.conf`.
Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-navigate-filesystem`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `mkdir: cannot create directory … No such file or directory` | le parent n'existe pas | `mkdir -p` |
| `touch: cannot touch … No such file or directory` | le dossier n'existe pas | créez le dossier d'abord |
| un fichier n'est pas là où il devrait | il a été créé dans le dossier courant | `pwd`, puis `mv` vers le bon dossier |
| `rm: cannot remove … Is a directory` | `rm` seul ne retire pas un dossier | `rmdir` pour un dossier vide, `rm -r` sinon |
