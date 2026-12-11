# Chemins absolus et relatifs

Un chemin absolu part de la racine `/` : il marche depuis n'importe où. Un
chemin relatif part du dossier où vous êtes, et `..` remonte d'un niveau. Ce
cours vous fait calculer des chemins de tête, puis les vérifier dans le
terminal.

Page associée : [Chemins absolus et relatifs sous Linux](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/se-reperer-fichiers/chemins-linux/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-paths-absolute-relative
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Construire le décor

Les chemins se calculent sur une arborescence connue. Créez celle du cours :

```bash
mkdir -p /tmp/cours-chemins/atelier/notes
```

À vous : créez `outils` et `archives/2019` à côté de `notes`, dans `atelier`.
Puis créez deux fichiers avec `echo` et `>` :

```bash
echo "Memo du mardi." > /tmp/cours-chemins/atelier/notes/memo.txt
echo "Bilan 2019." > /tmp/cours-chemins/atelier/archives/2019/bilan.md
```

Vérifiez avec `ls -R /tmp/cours-chemins` :

```text
/tmp/cours-chemins:
atelier

/tmp/cours-chemins/atelier:
archives  notes  outils

/tmp/cours-chemins/atelier/archives:
2019

/tmp/cours-chemins/atelier/archives/2019:
bilan.md

/tmp/cours-chemins/atelier/notes:
memo.txt

/tmp/cours-chemins/atelier/outils:
```

Dessinez cet arbre sur une feuille : il sert jusqu'à la fin du cours.

```text
atelier/
├── archives/
│   └── 2019/
│       └── bilan.md
├── notes/
│   └── memo.txt
└── outils/
```

## 📚 2. Lire le même fichier depuis deux endroits

```bash
cd /tmp/cours-chemins/atelier/notes
cat memo.txt
```

```text
Memo du mardi.
```

Avant de lancer la suite, prédisez : que va répondre `cat memo.txt` depuis
`outils` ?

```bash
cd /tmp/cours-chemins/atelier/outils
cat memo.txt
```

**Réponse :**

```text
cat: memo.txt: No such file or directory
```

`memo.txt` est un chemin relatif : il est cherché dans le dossier où vous
êtes, et `outils` n'en contient pas.

À vous : lisez `memo.txt` sans changer de dossier.

**Réponse :**

Avec son chemin absolu, qui marche depuis n'importe où :
`cat /tmp/cours-chemins/atelier/notes/memo.txt`.

## 📚 3. Écrire le chemin absolu d'un fichier

```bash
cd /tmp/cours-chemins/atelier/archives/2019
pwd
```

```text
/tmp/cours-chemins/atelier/archives/2019
```

À vous : complétez « le chemin absolu de `bilan.md` est ____ ». Puis revenez
dans votre répertoire personnel avec `cd`, et vérifiez votre réponse avec
`ls -l` suivi du chemin.

**Réponse :**

`/tmp/cours-chemins/atelier/archives/2019/bilan.md` : la sortie de `pwd`, plus
`/bilan.md`.

```text
-rw-rw-r-- 1 student student 12 Dec 11 13:04 /tmp/cours-chemins/atelier/archives/2019/bilan.md
```

## 📚 4. Copier en absolu, puis en relatif

À vous : depuis votre répertoire personnel, copiez `memo.txt` dans
`archives/2019` en n'écrivant que des chemins absolus. Puis placez-vous dans
`atelier` et copiez `bilan.md` dans `notes` en n'écrivant que des chemins
relatifs.

Question : combien de fichiers y aura-t-il ensuite dans `notes` ?

**Réponse :**

`cp /tmp/cours-chemins/atelier/notes/memo.txt /tmp/cours-chemins/atelier/archives/2019/`,
puis `cd /tmp/cours-chemins/atelier` et `cp archives/2019/bilan.md notes/`.

```text
student@ubuntu-vm:/tmp/cours-chemins/atelier$ ls notes archives/2019
archives/2019:
bilan.md  memo.txt

notes:
bilan.md  memo.txt
```

Deux fichiers dans `notes`.

Maintenant, copiez vers un dossier qui n'existe pas :

```bash
cp notes/memo.txt brouillons/
```

```text
cp: cannot create regular file 'brouillons/': Not a directory
```

`cp` ne crée pas de dossier. Créez-le d'abord avec `mkdir`.

## 📚 5. Remonter de plusieurs niveaux

Placez-vous dans `archives/2019`. Prédisez : où mène `cd ../..` ?

**Réponse :**

```text
student@ubuntu-vm:/tmp/cours-chemins/atelier/archives/2019$ cd ../..
student@ubuntu-vm:/tmp/cours-chemins/atelier$ pwd
/tmp/cours-chemins/atelier
```

Chaque `..` remonte d'un niveau : de `2019` à `archives`, puis à `atelier`.

Question : que fait `cd ..` depuis la racine `/` ?

**Réponse :**

Rien : `pwd` affiche toujours `/`. La racine n'a pas de parent, et il n'y a
pas de message d'erreur.

## 📚 6. Calculer un chemin d'une branche à l'autre

Calculez de tête, sur votre feuille, le chemin relatif de `notes/` vers
`archives/2019/bilan.md`. La méthode : remonter jusqu'au dossier commun aux
deux, puis redescendre vers la cible.

Ensuite seulement, vérifiez :

```bash
cd /tmp/cours-chemins/atelier/notes
```

et `cat` suivi de votre réponse.

**Réponse :**

Le dossier commun est `atelier`, un niveau au-dessus de `notes`. On remonte
d'un niveau, puis on redescend : `../archives/2019/bilan.md`.

```text
Bilan 2019.
```

À vous, de tête : le chemin relatif de `archives/2019/` vers `outils/`.

**Réponse :**

`../../outils` : deux niveaux pour remonter jusqu'à `atelier`, puis une
descente.

## 📚 7. Choisir le plus court chemin

Depuis `notes/`, lancez ces deux commandes :

```bash
cat ../archives/2019/bilan.md
cat ../../atelier/archives/2019/bilan.md
```

Les deux affichent `Bilan 2019.`.

Question : lequel est le plus court, et pourquoi l'autre fait-il un détour ?

**Réponse :**

Le premier. Le second remonte jusqu'à `cours-chemins`, plus haut que le
dossier commun, puis redescend dans `atelier` : un détour inutile. On ne
remonte que jusqu'au dossier commun.

À vous, de tête : depuis `atelier/`, le chemin vers `archives/2019/bilan.md`.

**Réponse :**

`archives/2019/bilan.md`, sans aucun `..` : la cible est sous le départ. Un
`./` en tête (`./archives/2019/bilan.md`) désigne le même fichier.

## 📚 8. Réparer un chemin faux

Depuis `archives/2019`, cette commande échoue :

```bash
cat ../notes/memo.txt
```

```text
cat: ../notes/memo.txt: No such file or directory
```

Question : combien de `..` manque-t-il ? Vérifiez votre réponse avec `cat`.

**Réponse :**

Un. `..` mène à `archives`, qui ne contient pas `notes`. Il faut remonter
jusqu'à `atelier` : `../../notes/memo.txt` affiche `Memo du mardi.`.

## 🧹 Nettoyage

```bash
cd
rm -r /tmp/cours-chemins
```

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Listez son contenu avec `ls`, puis ouvrez
`puzzles.txt` dans un éditeur pour voir où écrire les réponses.

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-paths-absolute-relative`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `No such file or directory` avec un chemin relatif | il manque un `..`, ou il y en a un de trop | `pwd`, puis comptez les niveaux sur l'arbre |
| `cp: cannot create regular file … Not a directory` | le dossier de destination n'existe pas | `mkdir` d'abord |
| un chemin juste refusé par le challenge | ce n'est pas le plus court | ne remontez que jusqu'au dossier commun |
| `cd ..` ne change rien | vous êtes à la racine `/` | normal, la racine n'a pas de parent |
