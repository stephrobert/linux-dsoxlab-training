# Lire et décoder une commande

Une commande ne reçoit pas une phrase : elle reçoit une liste de mots. Le
premier est la commande, ceux qui commencent par `-` sont des options, les
autres sont des arguments. Ce cours vous fait lire ce découpage, puis écrire
des commandes qui copient, coupent et redirigent.

Page associée : [Anatomie d'une commande Linux](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/anatomie-commande/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-read-a-command
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

Le cours travaille dans un dossier d'essai, `/tmp/cours-commande`. `mkdir`
crée un dossier, `cd` y entre :

```bash
mkdir /tmp/cours-commande
cd /tmp/cours-commande
```

## 📚 1. Découper une ligne en commande, options et arguments

Avant de lancer quoi que ce soit, regardez cette ligne :

```text
head -n 3 /etc/os-release
```

Repérez la commande, l'option, la valeur de l'option et l'argument.

**Réponse :**

`head` est la commande : elle affiche le début d'un fichier. `-n` est
l'option : elle fixe le nombre de lignes. `3` est la valeur de cette option.
`/etc/os-release` est l'argument : le fichier à lire.

Lancez-la :

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
VERSION_ID="24.04"
```

Trois lignes, comme demandé.

## 📚 2. Copier un fichier

`cp` copie un fichier. Il prend deux arguments : la source d'abord, la
destination ensuite.

```bash
cp /etc/os-release identite.txt
```

Vérifiez avec `ls`, puis affichez la copie avec `cat`.

Question : que répond `cp identite.txt`, avec un seul argument ? Prédisez,
puis lancez.

**Réponse :**

```text
cp: missing destination file operand after 'identite.txt'
Try 'cp --help' for more information.
```

Il manque la destination, un argument obligatoire. `cp` le dit et ne fait rien.

## 📚 3. L'ordre des arguments compte

Vous vouliez une sauvegarde de `identite.txt` nommée `sauvegarde.txt`, et vous
avez tapé la ligne suivante. Lancez-la :

```bash
cp sauvegarde.txt identite.txt
```

Question : que dit `cp`, et pourquoi ?

**Réponse :**

```text
cp: cannot stat 'sauvegarde.txt': No such file or directory
```

`cp` lit ses arguments dans l'ordre : il cherche une source nommée
`sauvegarde.txt`, qui n'existe pas. Si elle avait existé, `cp` aurait écrasé
`identite.txt` sans rien demander.

À vous : corrigez la commande avec la flèche Haut, sans tout retaper, pour
créer `sauvegarde.txt`.

## 📚 4. Donner sa valeur à une option

Une option à valeur prend le mot qui la suit, quel qu'il soit.

```bash
head -n 2 identite.txt
```

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
```

À vous : affichez les quatre premières lignes avec la forme longue de
l'option, `--lines=`.

**Réponse :**

`head --lines=4 identite.txt` affiche quatre lignes. La forme longue colle la
valeur à l'option avec un `=`.

Lancez maintenant cette ligne, où la valeur a été oubliée :

```bash
head -n identite.txt
```

```text
head: invalid number of lines: ‘identite.txt’
```

`-n` a pris le mot suivant comme valeur, même si c'était le nom du fichier.

Question : laquelle de ces deux lignes fonctionne, `head -vn2 identite.txt` ou
`head -n2v identite.txt` ? `-v` affiche le nom du fichier en tête.

**Réponse :**

La première. Dans un groupe d'options courtes, une option à valeur termine le
groupe : `-vn2` se lit `-v -n 2`. Dans `-n2v`, la valeur de `-n` devient `2v` :

```text
head: invalid number of lines: ‘2v’
```

## 📚 5. Trouver une option dans un `--help`

Personne ne retient toutes les options. Chaque commande les décrit quand on lui
passe `--help`.

```bash
cp --help
```

La sortie fait 93 lignes : faites défiler avec la molette. La première ligne
est le synopsis, le résumé de la forme d'une commande :

```text
Usage: cp [OPTION]... [-T] SOURCE DEST
```

| Notation | Sens |
|---|---|
| `[OPTION]` | facultatif |
| `...` | peut se répéter |
| `SOURCE DEST` | obligatoires, dans cet ordre |

À vous : trouvez l'option de `cp` qui demande une confirmation avant
d'écraser un fichier. Puis copiez `identite.txt` vers `sauvegarde.txt` avec
cette option, et répondez `n`.

**Réponse :**

```text
  -i, --interactive            prompt before overwrite (overrides a previous -n
```

```text
cp: overwrite 'sauvegarde.txt'?
```

Avec `n`, `cp` ne copie rien.

## 📚 6. Écrire la sortie dans un fichier

`>` envoie ce qu'une commande affiche dans un fichier, au lieu de l'écran.

À vous : écrivez les deux premières lignes de `identite.txt` dans `debut.txt`,
puis affichez `debut.txt`.

**Réponse :**

`head -n 2 identite.txt > debut.txt`, puis `cat debut.txt` :

```text
PRETTY_NAME="Ubuntu 24.04.5 LTS"
NAME="Ubuntu"
```

Maintenant, une erreur volontaire, sur la copie seulement :

```bash
head -n 2 identite.txt > identite.txt
cat identite.txt
```

Question : où est passé le contenu ?

**Réponse :**

`cat` n'affiche rien : `identite.txt` est vide. Le shell vide le fichier de
destination **avant** de lancer `head`, qui lit alors un fichier vide. C'est
pour cette raison que le challenge demande de ne pas toucher à `source.txt`.

Réparez avec le geste de l'exercice 2.

## 📚 7. Un fichier dont le nom commence par un tiret

`touch` crée un fichier vide. Créez-en un dont le nom commence par un tiret :

```bash
touch ./-liste.txt
head -n 1 -liste.txt
```

```text
head: invalid option -- 'l'
Try 'head --help' for more information.
```

Question : que comprend `head` ?

**Réponse :**

Il prend `-liste.txt` pour des options, et `l` n'est pas une option de `head`.

À vous : affichez ce fichier sans erreur, de deux façons.

**Réponse :**

`head -n 1 -- -liste.txt` : `--` dit que les options sont finies.
`head -n 1 ./-liste.txt` : avec `./`, le nom ne commence plus par un tiret.

## 🧹 Nettoyage

Revenez dans votre répertoire personnel, puis supprimez le dossier d'essai.
`rm -r` supprime un dossier et tout ce qu'il contient, sans demander :

```bash
cd
rm -r /tmp/cours-commande
```

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`.

Affichez le fichier du challenge sans le modifier :

```bash
cat source.txt
```

Il fait cinq lignes. Suivez maintenant l'énoncé du challenge
(`dsoxlab challenge`). Quand vous avez fini, cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l1-read-a-command`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `missing destination file operand` | il manque un argument à `cp` | la source, puis la destination |
| `cannot stat` | la source n'existe pas | vérifiez le nom avec `ls`, complétez avec Tab |
| `invalid number of lines` | la valeur de `-n` manque ou est mal placée | `-n` suivi du nombre, juste après |
| un fichier vide après `>` | la destination était aussi le fichier lu | écrivez dans un autre fichier |
| `invalid option` sur un nom de fichier | le nom commence par un tiret | `--` avant le nom, ou `./` devant |
