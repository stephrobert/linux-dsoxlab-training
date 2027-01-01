# Localiser des fichiers avec find par nom, taille et permissions

`find` part d'un dossier et descend dans tous ses sous-dossiers. Pour chaque
élément rencontré, il applique les critères que vous lui donnez : le nom, le
type, la taille, les droits. Il affiche le chemin de ce qui passe tous les
critères. Sans action comme `-delete`, `find` ne fait que lire : il ne
modifie rien. Ce lab n'emploie aucune action qui modifie.

Page associée : [Rechercher des fichiers](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/manipuler-fichiers-texte/rechercher-fichiers/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-find-files
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Construire l'arborescence d'essai

Créez un dossier d'essai et placez-vous dedans :

```bash
mkdir -p ~/atelier-find/config
cd ~/atelier-find
```

Les deux premiers fichiers sont donnés :

```bash
echo 'port=80' > config/web.conf
head -c 1500 /etc/services > config/gros.conf
```

`head -c 1500` garde les 1500 premiers octets d'un fichier, comme `head -n`
garde les premières lignes. `gros.conf` pèse donc exactement 1500 octets.

À vous : créez le reste de l'arborescence.

- `config/app.conf`, qui contient `nom=atelier` ;
- `config/anciens.conf`, qui est un **dossier**, malgré son nom ;
- les dossiers `notes` et `outils` ;
- `notes/vide.txt`, un fichier vide ;
- `outils/sauver.sh`, qui contient `echo sauvegarde`.

**Réponse :**

```bash
echo 'nom=atelier' > config/app.conf
mkdir -p config/anciens.conf notes outils
touch notes/vide.txt
echo 'echo sauvegarde' > outils/sauver.sh
```

Pour finir, cette commande réserve le script à son propriétaire :

```bash
chmod 700 outils/sauver.sh
```

Vous seul pouvez maintenant lire, modifier et lancer ce script. Le lab
`l1-permissions-ugo` explique le nombre `700`.

## 📚 2. `find` sans critère

Avant de lancer la commande, prédisez : le point de départ `.` fera-t-il
partie de la liste ? La liste sera-t-elle triée ?

```bash
find .
```

**Réponse :**

```text
.
./config
./config/anciens.conf
./config/app.conf
./config/web.conf
./config/gros.conf
./outils
./outils/sauver.sh
./notes
./notes/vide.txt
```

Le point de départ vient en tête, puis tout ce qu'il contient, à toutes les
profondeurs. La liste n'est pas triée : `find` suit l'ordre où les éléments
sont rangés sur le disque. Chez vous, l'ordre peut être différent.

## 📚 3. Chercher par nom avec `-name`

`-name` garde les éléments dont le nom correspond à un motif. `*` remplace
n'importe quelle suite de caractères :

```bash
find . -name '*.conf'
```

```text
./config/anciens.conf
./config/app.conf
./config/web.conf
./config/gros.conf
```

Maintenant, placez-vous dans `config` et lancez la même recherche sans les
guillemets :

```bash
cd config
find . -name *.conf
```

```text
find: paths must precede expression: `app.conf'
find: possible unquoted pattern after predicate `-name'?
```

Question : qui a remplacé `*.conf` avant que `find` le reçoive ?

**Réponse :**

Le shell. Dans `config`, il a remplacé `*.conf` par les noms des fichiers
présents, et `find` a reçu plusieurs noms au lieu d'un motif. Entre
guillemets simples, le motif arrive intact à `find`. Revenez au dossier
d'essai avec `cd ..`.

## 📚 4. Filtrer par type avec `-type`

Dans la liste de l'exercice 3, `anciens.conf` est un dossier, pas un fichier.
`-type f` ne garde que les fichiers réguliers.

Prédisez : combien de lignes affichera `find . -name '*.conf' -type f` ?

**Réponse :**

```text
./config/app.conf
./config/web.conf
./config/gros.conf
```

Trois : le dossier `anciens.conf` a disparu. Deux critères écrits l'un après
l'autre doivent être vrais tous les deux.

`-type d` garde les dossiers. À vous : listez tous les dossiers de
l'arborescence d'essai.

**Réponse :**

`find . -type d` :

```text
.
./notes
./config
./config/anciens.conf
./outils
```

Le point de départ est un dossier : il fait partie du résultat.

## 📚 5. Filtrer par taille avec `-size`

`-size` compare la taille à un nombre suivi d'une unité. `c` compte en
octets. Un `+` devant le nombre veut dire « strictement plus », un `-`
« strictement moins ».

Prédisez : `gros.conf`, qui pèse 1500 octets, sera-t-il listé ?

```bash
find . -type f -size +1500c
```

**Réponse :**

Non, la commande n'affiche rien. `+1500c` veut dire « plus de 1500 octets »,
et 1500 n'est pas plus que 1500.

À vous : listez les fichiers de plus de 1400 octets.

**Réponse :**

`find . -type f -size +1400c` affiche `./config/gros.conf`.

Gardez l'unité `c` quand vous parlez en octets. Les autres unités, comme `k`,
arrondissent chaque taille au bloc supérieur : `find . -type f -size -1k` ne
garde que `vide.txt`, et pas `web.conf`, qui ne pèse que 8 octets.

## 📚 6. Filtrer par droits avec `-perm`

```bash
ls -l outils config
```

La première colonne montre les droits. Pour `sauver.sh`, elle affiche
`-rwx------` : lecture, écriture et exécution pour le propriétaire, rien pour
les autres. Ce mode s'écrit `700`. De la même façon, `-rw-r--r--` s'écrit
`644` et `-rw-rw-r--` s'écrit `664`. `find -perm` prend ce nombre.

Faites une copie du script et donnez-lui plus de droits :

```bash
cp outils/sauver.sh outils/lancer.sh
chmod 755 outils/lancer.sh
```

Prédisez : laquelle de ces deux commandes liste aussi `lancer.sh` ?

```bash
find . -type f -perm 700
find . -type f -perm -700
```

**Réponse :**

La seconde. Sans tiret, le mode doit être **exactement** `700` : seul
`sauver.sh` passe. Avec un tiret, le fichier doit avoir **au moins** ces
droits : `lancer.sh`, en `755`, les a aussi.

À vous : listez les fichiers qui ont exactement le même mode que `web.conf`.
Lisez d'abord ce mode dans `ls -l config` : il dépend du réglage par défaut
de votre machine, ne le devinez pas.

**Réponse :**

Si `ls -l` affiche `-rw-r--r--` pour `web.conf`, la commande est
`find . -type f -perm 644`. S'il affiche `-rw-rw-r--`, c'est
`find . -type f -perm 664`. Dans les deux cas, elle liste les trois fichiers
de `config` et `notes/vide.txt`.

## 📚 7. Écrire la liste dans un fichier

Chaque ligne affichée par `find` commence par le point de départ que vous lui
avez donné. Prédisez : par quoi commence chaque ligne de ces deux commandes ?

```bash
find config -type f
find . -type f
```

**Réponse :**

Par `config/` pour la première, par `./` pour la seconde.

À vous : écrivez dans `confs.txt` la liste des fichiers `.conf` de `config`,
chaque ligne commençant par `config/`. Vérifiez avec `cat confs.txt`.

**Réponse :**

`find config -name '*.conf' -type f > confs.txt` :

```text
config/app.conf
config/web.conf
config/gros.conf
```

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-find
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Regardez ce qu'il contient :

```bash
ls
```

Le dossier `projet/` est l'arborescence à explorer. Lancez vos recherches
depuis le dossier de travail, sur `projet` : chaque chemin commencera alors
par `projet/`. Vos listes vont dans le dossier de travail, pas dans
`projet/`, et rien ne doit changer dans `projet/`.

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-find-files`. Si `projet/` a été abîmé,
`dsoxlab reset l1-find-files` le remet.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `paths must precede expression` | le motif de `-name` n'est pas entre guillemets et le shell l'a remplacé | guillemets simples autour du motif |
| un dossier dans une liste de fichiers | `-type f` manque | ajoutez `-type f` |
| un fichier de la taille exacte manque | `+` veut dire strictement plus | baissez le nombre, ou relisez la consigne |
| une taille en `k` donne un résultat étrange | les unités autres que `c` arrondissent au bloc | comptez en octets avec `c` |
| des fichiers avec plus de droits dans la liste | `-perm -MODE` garde « au moins ces droits » | `-perm MODE`, sans tiret, pour un mode exact |
| les chemins commencent par `./` ou par `/` | la recherche ne part pas du bon point | lancez `find` sur le dossier voulu, depuis le dossier qui le contient |
