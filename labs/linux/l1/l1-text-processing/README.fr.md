# Transformer et agréger du texte avec cut, sort, uniq, sed et awk

Un fichier de données texte, c'est des lignes découpées en champs par un
séparateur. Les outils du shell en tirent des faits sans tableur : `cut`
isole une colonne, `sort` trie, `uniq -c` compte, `awk` calcule, `tr` et
`sed` remplacent. Chacun fait une seule chose ; le travail consiste à choisir
le bon.

Page associée : [Filtrer et transformer du texte](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/manipuler-fichiers-texte/filtrer-texte/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-text-processing
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Construire le fichier d'essai

Les exercices travaillent sur un relevé d'interventions, au format
`agent:minutes:service:date`. Créez un dossier d'essai :

```bash
mkdir ~/atelier-texte
cd ~/atelier-texte
```

Les deux premières lignes sont données :

```bash
echo 'adrien:35:reseau:2026-03-02' > releve.txt
echo 'elodie:120:stockage:2026-03-02' >> releve.txt
```

`>` envoie la sortie de `echo` dans le fichier, et remplace tout ce qu'il
contenait. `>>` l'ajoute à la fin, sans rien effacer. Avec `>` à la deuxième
ligne, `releve.txt` ne garderait que la ligne d'elodie.

À vous : ajoutez ces six lignes avec `>>`, puis affichez le fichier avec
`cat`.

```text
bruno:9:sauvegarde:2026-03-03
adrien:10:sauvegarde:2026-03-03
zoe:5:messagerie:2026-03-04
elodie:12:stockage:2026-03-04
bruno:90:reseau:2026-03-05
zoe:30:reseau:2026-03-06
```

Chaque ligne a quatre champs séparés par `:` : l'agent, les minutes passées,
le service, la date. `cat releve.txt` doit afficher huit lignes.

## 📚 2. Découper une colonne avec `cut`

`-d` donne le séparateur, `-f` le numéro du champ :

```bash
cut -d: -f1 releve.txt
```

```text
adrien
elodie
bruno
adrien
zoe
elodie
bruno
zoe
```

À vous : affichez la colonne des services. Avant de lancer la commande,
prédisez : combien de lignes ?

**Réponse :**

`cut -d: -f3 releve.txt` affiche huit lignes, doublons compris. `cut` découpe
chaque ligne, il ne trie rien et ne retire rien.

## 📚 3. Garder chaque valeur une fois avec `sort -u`

`sort -u` trie les lignes qu'il reçoit et garde chacune une seule fois. Le
tube `|` lui passe la sortie de `cut` :

```bash
cut -d: -f1 releve.txt | sort -u
```

Prédisez : combien d'agents ?

**Réponse :**

```text
adrien
bruno
elodie
zoe
```

Quatre. À vous : écrivez la liste des services, sans doublon, dans
`services.txt`.

**Réponse :**

`cut -d: -f3 releve.txt | sort -u > services.txt` :

```text
messagerie
reseau
sauvegarde
stockage
```

## 📚 4. Compter avec `uniq -c`, d'abord sans trier

`uniq -c` écrit chaque ligne précédée de son nombre de répétitions. Mettez
d'abord la colonne des services dans un fichier :

```bash
cut -d: -f3 releve.txt > colonne.txt
```

Avant de lancer `uniq -c colonne.txt`, prédisez : quel nombre s'affichera
devant `reseau` ?

**Réponse :**

```text
      1 reseau
      1 stockage
      2 sauvegarde
      1 messagerie
      1 stockage
      2 reseau
```

`reseau` apparaît deux fois, avec 1 puis 2, alors qu'il y a trois lignes
`reseau`. `uniq` ne compare une ligne qu'à celle juste avant : il ne regroupe
que des lignes qui se suivent.

À vous : écrivez le compte juste dans `par-service.txt`, sans modifier
`colonne.txt`.

**Réponse :**

Triez d'abord, pour que les lignes identiques se suivent :
`sort colonne.txt | uniq -c > par-service.txt`.

```text
      1 messagerie
      3 reseau
      2 sauvegarde
      2 stockage
```

Passer par `colonne.txt` évite un long enchaînement de tubes : travailler en
deux commandes est permis.

## 📚 5. Additionner une colonne avec `awk`

`cut` sait découper, pas calculer. `awk` lit le fichier ligne par ligne et
découpe chaque ligne en champs : `-F` fixe le séparateur, et `$2` désigne le
deuxième champ. Le bloc entre accolades s'exécute à chaque ligne.

```bash
awk -F: '{print $2}' releve.txt
```

```text
35
120
9
10
5
12
90
30
```

Un bloc précédé de `END` ne s'exécute qu'une fois, après la dernière ligne.
`total += x` ajoute `x` à la variable `total`, qui vaut zéro au départ. À
vous : complétez la commande pour qu'elle affiche la somme des minutes.

```text
awk -F: '{total += __} END {print total}' releve.txt
```

**Réponse :**

`awk -F: '{total += $2} END {print total}' releve.txt` affiche `311`. Ajoutez
`> minutes.txt` à la fin pour l'écrire dans un fichier.

Une condition placée devant les accolades choisit les lignes : le bloc ne
s'exécute que si elle est vraie. `$1 == "bruno"` compare le premier champ au
texte `bruno`, avec deux signes égal.

```bash
awk -F: '$1 == "bruno" {total += $2} END {print total}' releve.txt
```

Cette commande affiche `99`, soit 9 + 90. À vous : affichez les minutes
d'elodie.

**Réponse :**

`awk -F: '$1 == "elodie" {total += $2} END {print total}' releve.txt` affiche
`132`. Avec un seul signe égal, `$1 = "elodie"` ne compare plus rien : il
remplace le premier champ, la condition est toujours vraie, et vous retrouvez
le total de tout le monde, `311`.

## 📚 6. Changer de séparateur avec `tr`, puis `sed`

`tr` remplace des caractères un pour un. Il ne lit pas de nom de fichier : on
lui envoie le contenu avec `<`.

```bash
tr ':' '|' < releve.txt
```

```text
adrien|35|reseau|2026-03-02
elodie|120|stockage|2026-03-02
...
```

`sed 's/ancien/nouveau/'` remplace du texte sur chaque ligne. Avant de lancer
cette commande, prédisez : combien de `:` seront remplacés sur chaque ligne ?

```bash
sed 's/:/|/' releve.txt
```

**Réponse :**

```text
adrien|35:reseau:2026-03-02
elodie|120:stockage:2026-03-02
...
```

Un seul, le premier. Sans option, `sed` s'arrête au premier remplacement de
chaque ligne. À vous : écrivez dans `releve-barres.txt` la version avec `|`
partout. L'option à ajouter après le dernier `/` est `g`, pour *global*.

**Réponse :**

`sed 's/:/|/g' releve.txt > releve-barres.txt`.

Jusqu'ici, `sed` n'a fait qu'afficher. Avec `-i`, il modifie le fichier
lui-même, et `-i.bak` garde d'abord l'ancienne version sous le même nom suivi
de `.bak`. Travaillez sur une copie :

```bash
cp releve.txt copie.txt
sed -i.bak 's/reseau/lan/' copie.txt
ls copie.txt*
```

`sed` n'affiche rien, et `ls` montre deux fichiers : `copie.txt` et
`copie.txt.bak`. À vous : affichez les lignes changées avec `diff`, l'ancien
fichier en premier. Prédisez : combien de lignes ?

**Réponse :**

`diff copie.txt.bak copie.txt` montre les lignes 1, 7 et 8, les trois lignes
`reseau` : le `<` donne l'ancienne ligne, le `>` la nouvelle.

```text
1c1
< adrien:35:reseau:2026-03-02
---
> adrien:35:lan:2026-03-02
7,8c7,8
< bruno:90:reseau:2026-03-05
< zoe:30:reseau:2026-03-06
---
> bruno:90:lan:2026-03-05
> zoe:30:lan:2026-03-06
```

Pour revenir en arrière, remettez la sauvegarde à sa place :
`mv copie.txt.bak copie.txt`. `diff releve.txt copie.txt` n'affiche alors plus
rien : les deux fichiers sont identiques. Une deuxième commande `sed -i.bak`
sur le même fichier aurait remplacé la sauvegarde : revenez en arrière avant
de corriger à nouveau.

## 📚 7. Protéger un séparateur que le shell interprète

Cette commande doit afficher la colonne des services de `releve-barres.txt` :

```bash
cut -d| -f3 releve-barres.txt
```

Elle affiche deux messages d'erreur, dans un ordre qui peut varier. Le début
de la ligne `command not found` change selon la distribution :

```text
cut: option requires an argument -- 'd'
Try 'cut --help' for more information.
-f3: command not found
```

Question : qu'a fait le shell du `|` ?

**Réponse :**

Il l'a lu comme un tube, avant que `cut` le voie. Il a lancé `cut -d` sans
séparateur, et voulu passer sa sortie à une commande nommée `-f3`. Entre
guillemets simples, le `|` arrive tel quel à `cut` :

```bash
cut -d'|' -f3 releve-barres.txt
```

Retenez la règle : `|`, `;`, `&` et l'espace se mettent entre guillemets
simples, dans `cut -d` comme dans `awk -F`.

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-texte
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Affichez le fichier du challenge sans le
modifier :

```bash
cat ventes.csv
```

`ventes.csv` se lit, il ne se modifie pas : vos résultats vont dans de
nouveaux fichiers. Une redirection `>` vers `ventes.csv` le viderait.

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-text-processing`. Si `ventes.csv` a été abîmé,
`dsoxlab reset l1-text-processing` le remet.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `command not found` après un `cut -d` ou un `awk -F` | le séparateur n'est pas entre guillemets et le shell l'a interprété | guillemets simples autour du séparateur |
| une même valeur comptée sur deux lignes par `uniq -c` | les lignes n'ont pas été triées | `sort` avant `uniq -c` |
| des doublons dans une liste | la liste n'est pas passée par `sort -u` | ajoutez `sort -u` |
| `awk` affiche une somme fausse ou `0` | mauvais séparateur ou mauvais numéro de champ | vérifiez `-F` et comptez les champs d'une ligne |
| `sed` ne remplace que le premier caractère | l'option `g` manque | `s/ancien/nouveau/g` |
| `tr: extra operand` | `tr` ne lit pas de nom de fichier | envoyez le fichier avec `<` |
