# Obtenir de l'aide en ligne de commande

Personne ne retient toutes les commandes ni toutes leurs options. Ce cours
vous fait pratiquer la boucle du challenge : partir d'un besoin, trouver la
commande, trouver son option, la lancer et écrire le résultat dans un fichier.

Page associée : [Obtenir de l'aide en ligne de commande](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/obtenir-aide/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-get-help
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Vérifier que les outils d'aide sont là

Sur une installation minimale, la documentation peut manquer. `command -v`
affiche le chemin de chaque commande trouvée, et rien pour celles qui
manquent :

```bash
command -v man apropos whatis
```

Question : combien de lignes attendez-vous si tout est installé ?

**Réponse :**

Trois, une par commande :

```text
/usr/bin/man
/usr/bin/apropos
/usr/bin/whatis
```

S'il en manque, le paquet `man-db` n'est pas installé. C'est souvent le cas
d'une image minimale ou d'un conteneur. L'installer demande les droits
d'administration : la leçon donne la commande pour chaque distribution.

## 📚 2. Trouver une commande par son besoin

`apropos` cherche un mot dans la description d'une ligne de chaque page de
manuel. Vous cherchez la commande qui affiche les lignes d'un fichier en
commençant par la dernière :

```bash
apropos reverse
```

```text
col (1)              - filter reverse line feeds from input
rev (1)              - reverse lines characterwise
tac (1)              - concatenate and print files in reverse
xxd (1)              - make a hex dump or do the reverse.
```

Question : laquelle répond au besoin ?

**Réponse :**

`tac`, qui affiche les fichiers à l'envers. `rev` inverse les caractères de
chaque ligne, ce n'est pas la même chose. Le `(1)` est la section du manuel :
1 pour les commandes. Sur certaines distributions, des pages de la section 3
(programmation) apparaissent aussi : ignorez-les.

À vous : trouvez la commande qui trie les lignes d'un fichier texte, puis
confirmez avec `whatis`, qui affiche la description d'une commande dont on
connaît le nom.

**Réponse :**

`apropos sort` la trouve, et `whatis sort` confirme :

```text
sort (1)             - sort lines of text files
```

## 📚 3. Reformuler une recherche qui échoue

```bash
apropos trier
```

```text
trier: nothing appropriate.
```

Question : pourquoi rien ?

**Réponse :**

Les descriptions sont en anglais, et `apropos` ne cherche que leurs mots.
« trier » n'y figure pas, « sort » oui.

À vous : trouvez la commande qui compare deux fichiers ligne par ligne.

**Réponse :**

`apropos compare` donne plusieurs réponses :

```text
cmp (1)              - compare two files byte by byte
comm (1)             - compare two sorted files line by line
diff (1)             - compare files line by line
```

C'est la description qui tranche : `diff` compare ligne par ligne, `cmp`
octet par octet, et `comm` veut deux fichiers déjà triés.

## 📚 4. Trouver une option, puis lancer la commande

La commande trouvée, il reste son option. Lancez `sort --help` : la première
ligne est le synopsis, et la liste des options suit.

À vous : trouvez l'option qui trie à l'envers, puis triez `/etc/shells` à
l'envers. Ce fichier liste les shells de la machine.

**Réponse :**

```text
  -r, --reverse               reverse the result of comparisons
```

```text
/usr/bin/sh
/usr/bin/rbash
/usr/bin/dash
/usr/bin/bash
# /etc/shells: valid login shells
/bin/sh
/bin/rbash
/bin/dash
/bin/bash
```

`sort --help` fait 72 lignes. Si vous préférez chercher : `man sort`, puis
tapez `/reverse` et Entrée, `n` pour l'occurrence suivante, `q` pour quitter.

Question : que fait `tac /etc/shells` de différent ?

**Réponse :**

`tac` retourne l'ordre du fichier, de la dernière ligne à la première. `sort -r`
trie les lignes par ordre alphabétique inverse. Les deux sorties ne sont pas
les mêmes.

## 📚 5. Écrire la sortie dans un fichier

Le challenge se rend sous forme de fichiers. `>` écrit la sortie d'une
commande dans un fichier au lieu de l'écran, et remplace son contenu.

Travaillez dans un dossier d'essai :

```bash
mkdir /tmp/cours-aide
cd /tmp/cours-aide
```

À vous : écrivez `/etc/shells` trié à l'envers dans `shells.txt`, puis
vérifiez avec `cat`.

Question : qu'affiche le terminal quand vous lancez la commande avec `>` ?

**Réponse :**

Rien : la sortie part dans le fichier. `sort -r /etc/shells > shells.txt`, puis
`cat shells.txt` affiche la liste triée.

Ne dirigez jamais `>` vers le fichier que vous lisez : il serait vidé avant
d'être lu.

## 📚 6. Savoir quelle commande le shell lance

Avant de lancer cette commande, prédisez : `echo --help` affiche-t-il une
aide ?

```bash
echo --help
```

```text
--help
```

`echo` a simplement affiché le mot. `type -a` dit quelle commande le shell
lance quand vous tapez un nom :

```bash
type -a echo
```

```text
echo is a shell builtin
echo is /usr/bin/echo
echo is /bin/echo
```

À vous : faites de même pour `pwd`, puis dites laquelle des versions le shell
lance.

**Réponse :**

```text
pwd is a shell builtin
pwd is /usr/bin/pwd
pwd is /bin/pwd
```

La première ligne gagne : le shell lance sa commande interne (*builtin*).
`man pwd` décrit pourtant le programme `/usr/bin/pwd`. Une commande interne se
documente avec `help` : `help pwd`.

## 🧹 Nettoyage

```bash
cd
rm -r /tmp/cours-aide
```

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`.

Affichez le fichier du challenge sans le modifier :

```bash
cat donnees.txt
```

Ce sont quelques lignes de log. Suivez maintenant l'énoncé du challenge
(`dsoxlab challenge`). Quand vous avez fini, cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l1-get-help`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `apropos: command not found` | `man-db` n'est pas installé | voyez la leçon pour l'installer |
| `nothing appropriate` | le mot n'est pas dans les descriptions anglaises | essayez un autre mot anglais |
| trop de résultats | le mot est courant | ajoutez un second mot, gardez la section `(1)` |
| `--help` affiche le mot tel quel | c'est une commande interne du shell | `help <commande>` |
| un fichier vide après `>` | la destination était aussi le fichier lu | écrivez dans un autre fichier |
