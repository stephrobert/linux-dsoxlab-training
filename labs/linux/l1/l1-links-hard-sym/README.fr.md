# Créer des liens physiques et symboliques et les distinguer

Un nom de fichier n'est qu'une étiquette posée sur un **inode**, la fiche qui
décrit le fichier : où sont ses données, ses droits, son propriétaire. Un
**lien physique** ajoute une seconde étiquette sur le même inode. Un **lien
symbolique** est un petit fichier à part qui contient un chemin, et que le
système suit jusqu'à sa cible. `ln` crée les deux.

Page associée : [Liens physiques et symboliques](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/se-reperer-fichiers/liens-fichiers/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-links-hard-sym
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Lire l'inode et le compteur de liens

Créez un dossier d'essai et placez-vous dedans :

```bash
mkdir -p ~/atelier-liens
cd ~/atelier-liens
```

Le premier fichier est donné :

```bash
echo 'pain, lait' > courses.txt
```

À vous : créez un dossier `carnets` qui contient un fichier `janvier.txt`
avec une ligne de texte.

**Réponse :**

```bash
mkdir carnets
echo 'rendez-vous dentiste' > carnets/janvier.txt
```

Affichez maintenant le dossier avec `ls -li` :

```bash
ls -li
```

`-i` ajoute une première colonne : le numéro d'inode. Le nombre qui suit les
droits est le **compteur de liens** : le nombre de noms qui désignent cet
inode. Les numéros d'inode changent d'une machine à l'autre.

Question : que vaut le compteur de `courses.txt` ? Et celui de `carnets` ?

**Réponse :**

`1` pour `courses.txt` : un seul nom. `2` pour `carnets` : son nom ici, plus
l'entrée `.` qu'il contient et qui le désigne lui-même.

## 📚 2. Créer un lien physique

`ln` sans option crée un lien physique : la cible d'abord, le nouveau nom
ensuite.

```bash
ln courses.txt liste.txt
```

Prédisez avant de lancer `ls -li` : l'inode de `liste.txt` sera-t-il le même
que celui de `courses.txt` ? Que vaudra le compteur ?

**Réponse :**

Même numéro d'inode sur les deux lignes, et compteur à `2` sur les deux. Il y
a un seul fichier et deux noms.

Écrivez dans `liste.txt` :

```bash
echo 'oeufs' > liste.txt
```

Prédisez : qu'affichera `cat courses.txt` ?

**Réponse :**

```text
oeufs
```

Les deux noms mènent aux mêmes données.

## 📚 3. Retirer un nom : les données restent

Prédisez avant de lancer ces commandes : après `rm courses.txt`, les données
sont-elles perdues ? Que vaudra le compteur de `liste.txt` ?

```bash
rm courses.txt
ls -li
cat liste.txt
```

**Réponse :**

Les données restent : `cat liste.txt` affiche `oeufs`, et le compteur de
`liste.txt` repasse à `1`. `rm` retire un nom. Les données ne disparaissent
qu'avec le dernier nom.

À vous : redonnez le nom `courses.txt` au même inode, sans copie. Vérifiez
avec `ls -li`.

**Réponse :**

`ln liste.txt courses.txt`. Le compteur repasse à `2`, et les deux lignes ont
le même inode. Aucun des deux noms n'est « l'original ».

## 📚 4. Créer un lien symbolique vers un fichier

`ln -s cible nom` crée un lien symbolique : un fichier `nom` qui contient le
chemin `cible`. À vous : créez un lien symbolique `memo.txt` vers
`courses.txt`.

**Réponse :**

`ln -s courses.txt memo.txt`.

`courses.txt` pèse maintenant 6 octets : `oeufs` et le retour à la ligne.
Prédisez : quelle taille `ls -li` affichera-t-il pour `memo.txt` ?

**Réponse :**

`11` : la longueur du texte `courses.txt`. Le lien ne contient que ce chemin,
pas les données.

Question : dans `ls -li`, quelles sont les trois différences entre la ligne de
`memo.txt` et celle de `liste.txt` ?

**Réponse :**

`memo.txt` a son propre numéro d'inode. Sa ligne commence par `l` au lieu de
`-`. Elle finit par `memo.txt -> courses.txt`, la flèche vers la cible.

`readlink` affiche le chemin stocké dans un lien :

```bash
readlink memo.txt
```

```text
courses.txt
```

## 📚 5. Le lien qui pend dans le vide

Renommez la cible :

```bash
mv courses.txt achats.txt
```

Prédisez : `ls -l` signale-t-il un problème sur `memo.txt` ? Que répond
`cat memo.txt` ?

**Réponse :**

`ls -l` affiche toujours `memo.txt -> courses.txt`. Selon votre terminal, il
peut l'afficher dans une couleur d'alerte. `cat` répond :

```text
cat: memo.txt: No such file or directory
```

Le lien existe toujours, c'est sa cible qui manque. On dit qu'il pend dans le
vide.

À vous : faites remarcher `memo.txt` sans toucher au lien.

**Réponse :**

Redonnez son nom à la cible : `mv achats.txt courses.txt`. `cat memo.txt`
affiche de nouveau `oeufs`. Pendant ce temps, `liste.txt`, lien physique, n'a
rien perdu : il désigne l'inode, pas un chemin.

## 📚 6. Une cible relative se lit depuis le dossier du lien

Créez un lien dans le sous-dossier `carnets` :

```bash
ln -s courses.txt carnets/memo.txt
```

Prédisez : `cat carnets/memo.txt` affichera-t-il `oeufs` ?

**Réponse :**

Non :

```text
cat: carnets/memo.txt: No such file or directory
```

Le lien contient `courses.txt`, et le système cherche ce nom dans `carnets`,
le dossier du lien, pas dans le dossier où vous étiez en le créant.

À vous : supprimez ce lien et recréez-le pour qu'il marche, en gardant un
chemin relatif.

**Réponse :**

`rm carnets/memo.txt`, puis `ln -s ../courses.txt carnets/memo.txt`. Depuis
`carnets`, `..` remonte au dossier d'essai, où se trouve `courses.txt`.

## 📚 7. Un lien symbolique vers un dossier

À vous : créez un lien symbolique `actuel` vers le dossier `carnets`.

**Réponse :**

`ln -s carnets actuel`.

Prédisez : laquelle de ces deux commandes décrit le lien, et laquelle liste
`janvier.txt` ?

```bash
ls -l actuel
ls -l actuel/
```

**Réponse :**

Sans barre oblique, `ls -l actuel` décrit le lien : `actuel -> carnets`. Avec
la barre oblique, `ls -l actuel/` passe par le lien et liste le dossier au
bout : `janvier.txt` et `memo.txt`.

Entrez par le lien, puis comparez :

```bash
cd actuel
pwd
pwd -P
```

**Réponse :**

`pwd` affiche le chemin que vous avez suivi, qui finit par
`atelier-liens/actuel`. `pwd -P` affiche le vrai dossier, qui finit par
`atelier-liens/carnets`. Un `cd ..` vous ramène dans `atelier-liens`.

Un lien physique vers un dossier est refusé : `ln carnets dur-carnets` répond
`ln: carnets: hard link not allowed for directory`.

## 📚 8. Supprimer un lien sans perdre la cible

Revenez dans le dossier d'essai avec `cd ..` si ce n'est pas fait. Prédisez :
`rm actuel` supprime-t-il le contenu de `carnets` ?

```bash
rm actuel
ls carnets
```

**Réponse :**

Non. `rm actuel` retire le lien seul, et `ls carnets` affiche toujours
`janvier.txt` et `memo.txt`.

Question : la leçon cite une forme de `rm` qui vide le dossier visé au lieu
de retirer le lien. Laquelle, et à cause de quel caractère ?

**Réponse :**

`rm -r actuel/` : la barre oblique finale fait passer `rm` par le lien,
jusqu'au dossier. Ne la lancez pas. Pour retirer un lien, écrivez son nom
sans barre oblique.

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-liens
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Regardez le fichier de départ :

```bash
ls -li
```

`original.txt` a un compteur à `1`. Suivez maintenant l'énoncé du challenge
(`dsoxlab challenge`). Quand vous avez fini, cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l1-links-hard-sym`.
`dsoxlab reset l1-links-hard-sym` remet le dossier dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| deux noms, deux inodes différents | c'est une copie, pas un lien physique | supprimez la copie et créez un lien sans option |
| `No such file or directory` sur un lien qui s'affiche dans `ls` | la cible a été renommée ou déplacée | redonnez son nom à la cible, ou recréez le lien |
| un lien dans un sous-dossier ne marche pas | la cible relative se lit depuis le dossier du lien | ajoutez `../` devant la cible |
| `hard link not allowed for directory` | un lien physique vers un dossier est interdit | utilisez un lien symbolique |
| le compteur dépasse 2 | un nom de trop désigne le même inode | retirez le nom en trop avec `rm` |
