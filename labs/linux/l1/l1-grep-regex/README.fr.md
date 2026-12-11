# Filtrer un journal avec grep et les expressions régulières

`grep` lit un fichier ligne par ligne et garde celles qui contiennent un
motif. Une expression régulière rend ce motif précis : « en fin de ligne »,
« un 5 suivi de deux chiffres », « tout sauf un point-virgule ». Avec quatre
options, le même outil sélectionne des lignes, en exclut, en extrait un
morceau ou les compte.

Page associée : [Expressions régulières de base](https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/regex-base/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-grep-regex
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Construire le fichier d'essai et le voir en entier

Les exercices travaillent sur un inventaire de machines, au format
`nom;service;port;état`. Créez un dossier d'essai :

```bash
mkdir ~/atelier-grep
cd ~/atelier-grep
```

Les deux premières lignes sont données :

```bash
echo '# parc de l atelier' > parc.csv
echo 'web-01;frontal;8080;actif' >> parc.csv
```

À vous : ajoutez ces cinq lignes avec `>>`. Attention à la ligne `db-01` :
elle se termine par une espace après `actif`.

```text
web-02;frontal;8080;arrete
db-01;base;5432;actif 
cache-01;cache;6379;Actif
bastion-01;acces;22;maintenance
web-01;frontal;8443;actif
```

`cat -A` affiche le fichier avec ses caractères invisibles : un `$` marque la
fin de chaque ligne.

```bash
cat -A parc.csv
```

**Réponse :**

```text
# parc de l atelier$
web-01;frontal;8080;actif$
web-02;frontal;8080;arrete$
db-01;base;5432;actif $
cache-01;cache;6379;Actif$
bastion-01;acces;22;maintenance$
web-01;frontal;8443;actif$
```

L'espace de `db-01` se voit juste avant le `$`. Si votre fichier diffère,
recommencez-le avec `>` sur la première ligne.

## 📚 2. Chercher un mot, puis ignorer la casse

Avant de lancer cette commande, prédisez : combien de lignes affichera-t-elle ?

```bash
grep actif parc.csv
```

**Réponse :**

```text
web-01;frontal;8080;actif
db-01;base;5432;actif 
web-01;frontal;8443;actif
```

Trois. `grep` distingue majuscules et minuscules : `Actif`, sur la ligne
`cache-01`, n'est pas `actif`.

À vous : retrouvez aussi la ligne `cache-01`. L'option qui ignore la casse est
dans `grep --help`.

**Réponse :**

`grep -i actif parc.csv` affiche quatre lignes. `-i` veut dire *ignore case*.

## 📚 3. Ancrer au début et en fin de ligne

`^` désigne le début de la ligne :

```bash
grep '^web' parc.csv
```

```text
web-01;frontal;8080;actif
web-02;frontal;8080;arrete
web-01;frontal;8443;actif
```

`$` désigne la fin de la ligne. Un motif qui contient `$` ou `^` se met entre
guillemets simples : le shell n'y touche pas.

Prédisez : `grep 'actif$' parc.csv` affiche-t-il les mêmes trois lignes qu'à
l'exercice 2 ?

**Réponse :**

```text
web-01;frontal;8080;actif
web-01;frontal;8443;actif
```

Non, `db-01` a disparu. Question : pourquoi ? Relisez la sortie de `cat -A`.

**Réponse :**

Sa ligne finit par une espace, pas par `actif`. `$` ne pardonne rien : le
caractère juste avant la fin de ligne doit être le dernier du motif.

## 📚 4. Décrire un nombre avec une classe et `{n}`

`[0-9]` est une classe : elle vaut un chiffre, n'importe lequel. `{4}` répète
ce qui précède quatre fois. Les accolades font partie des expressions
régulières **étendues** : il faut l'option `-E`.

```bash
grep -E ';[0-9]{4};' parc.csv
```

```text
web-01;frontal;8080;actif
web-02;frontal;8080;arrete
db-01;base;5432;actif 
cache-01;cache;6379;Actif
web-01;frontal;8443;actif
```

`bastion-01`, port `22`, n'apparaît pas : il n'a que deux chiffres entre ses
points-virgules.

À vous : complétez le motif pour ne garder que les ports à quatre chiffres qui
commencent par 8.

```text
grep -E ';8______;' parc.csv
```

**Réponse :**

`grep -E ';8[0-9]{3};' parc.csv` : un 8, puis trois chiffres. Il reste les
trois lignes `web`.

## 📚 5. Exclure avec `-v` et écrire le résultat dans un fichier

`-v` inverse la sélection : `grep` garde les lignes qui **ne** contiennent
**pas** le motif.

À vous : écrivez dans `sans-commentaire.txt` toutes les lignes de `parc.csv`
sauf la ligne de commentaire, celle qui commence par `#`.

**Réponse :**

`grep -v '^#' parc.csv > sans-commentaire.txt`. Le fichier contient les six
lignes de machines.

Refaites la même commande en ajoutant `-n`, puis affichez le fichier avec
`cat`. Qu'est-ce qui a changé ?

**Réponse :**

```text
2:web-01;frontal;8080;actif
3:web-02;frontal;8080;arrete
4:db-01;base;5432;actif 
5:cache-01;cache;6379;Actif
6:bastion-01;acces;22;maintenance
7:web-01;frontal;8443;actif
```

`-n` écrit le numéro de ligne **dans** le fichier. C'est pratique à l'écran,
mais un fichier de résultat doit garder les lignes telles quelles.

## 📚 6. Extraire avec `-o`, puis dédoublonner avec `sort -u`

`-o` n'affiche que la partie de la ligne qui correspond au motif, au lieu de
la ligne entière. `[a-z]+` veut dire « une lettre minuscule ou plus » :

```bash
grep -oE '^[a-z]+-[0-9]+' parc.csv
```

Avant de lancer la commande, prédisez : combien de lignes ?

**Réponse :**

```text
web-01
web-02
db-01
cache-01
bastion-01
web-01
```

Six, dont `web-01` deux fois. La ligne de commentaire ne commence pas par une
lettre suivie d'un tiret : elle ne donne rien.

`sort -u` trie les lignes qu'il reçoit et garde chacune une seule fois. À
vous : écrivez la liste des noms, sans doublon, dans `machines.txt`.

**Réponse :**

`grep -oE '^[a-z]+-[0-9]+' parc.csv | sort -u > machines.txt` :

```text
bastion-01
cache-01
db-01
web-01
web-02
```

## 📚 7. Compter avec `-c`

`-c` affiche le nombre de lignes trouvées au lieu des lignes.

À vous : écrivez dans `nb-frontal.txt` le nombre de lignes qui parlent du
service `frontal`.

**Réponse :**

`grep -c frontal parc.csv > nb-frontal.txt`. Le fichier contient `3`.

Ajoutez une machine dont la ligne contient deux fois le mot :

```bash
echo 'proxy-01;frontal;443;frontal-secours' >> parc.csv
```

Prédisez : `grep -c frontal parc.csv` affichera-t-il `4` ou `5` ?

**Réponse :**

`4`. `-c` compte des **lignes**, pas des mots : une ligne qui contient deux
fois le motif ne compte qu'une fois.

## 📚 8. Réparer un motif étendu lancé sans `-E`

Le `|` d'une expression étendue veut dire « ou ». Cette commande doit afficher
les machines arrêtées ou en maintenance :

```bash
grep 'arrete|maintenance' parc.csv
```

Elle n'affiche rien, et aucun message d'erreur. Question : que manque-t-il ?

**Réponse :**

L'option `-E`. Sans elle, `|`, `+` et `{4}` sont des caractères ordinaires :
`grep` cherche le texte `arrete|maintenance`, qui n'existe pas. Avec `-E` :

```text
web-02;frontal;8080;arrete
bastion-01;acces;22;maintenance
```

Si un motif avec `+`, `|` ou des accolades ne trouve rien, vérifiez d'abord
le `-E`.

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-grep
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Affichez le fichier du challenge sans le
modifier :

```bash
cat acces.log
```

`acces.log` se lit, il ne se modifie pas : vos résultats vont dans de nouveaux
fichiers. Une redirection `>` vers `acces.log` le viderait.

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-grep-regex`. Si `acces.log` a été abîmé,
`dsoxlab reset l1-grep-regex` le remet.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| une ligne attendue manque avec `$` | un caractère invisible, souvent une espace, avant la fin de ligne | regardez la ligne avec `cat -A` |
| un motif avec `+`, `\|` ou `{n}` ne trouve rien | l'option `-E` manque | ajoutez `-E` |
| le shell transforme le motif | le motif n'est pas entre guillemets | guillemets simples autour du motif |
| des numéros en tête des lignes du fichier | `-n` dans la commande | retirez `-n` |
| la ligne entière au lieu d'un morceau | `-o` manque | ajoutez `-o` |
| des doublons dans une liste | la liste n'est pas passée par `sort -u` | ajoutez `\| sort -u` |
| un fichier vide après `>` | la commande a échoué, ou elle lisait ce même fichier | redirigez vers un autre fichier |
