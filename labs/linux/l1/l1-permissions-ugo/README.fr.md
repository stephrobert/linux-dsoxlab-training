# Poser les permissions exactes avec chmod

Chaque fichier porte trois jeux de droits, appelés triplets : un pour son
propriétaire (`u`), un pour son groupe (`g`), un pour les autres (`o`).
Chaque triplet dit qui peut lire (`r`), modifier (`w`) et exécuter (`x`).
`chmod` règle ces droits, en lettres ou en chiffres. Tous les exercices se
font sous votre compte, sur vos propres fichiers : vous n'avez pas besoin de
`sudo`.

Page associée : [Modifier les droits](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/utilisateurs-droits-processus/modifier-droits/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-permissions-ugo
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Construire les fichiers d'essai

Créez un dossier d'essai et placez-vous dedans :

```bash
mkdir -p ~/atelier-droits
cd ~/atelier-droits
```

Le premier fichier est donné :

```bash
echo 'liste des courses' > carnet.txt
```

À vous : créez `equipe.txt`, qui contient `reunion lundi`, puis `outil.sh`,
qui contient la ligne `echo bonjour`, puis un dossier `coffre` avec dedans un
fichier `plan.txt` qui contient `trajet`.

**Réponse :**

```bash
echo 'reunion lundi' > equipe.txt
echo 'echo bonjour' > outil.sh
mkdir coffre
echo 'trajet' > coffre/plan.txt
```

Question : vos fichiers neufs sont-ils exécutables ?

**Réponse :**

Non. Un fichier ne reçoit jamais le droit `x` à sa création. Ses autres
droits dépendent d'un réglage de votre machine, le masque (`umask`) : la
leçon [Les permissions sous Linux](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/utilisateurs-droits-processus/permissions-linux/)
l'explique.

## 📚 2. Lire un mode

```bash
ls -l
```

La première colonne compte dix caractères. Le premier donne le type : `-`
pour un fichier, `d` pour un dossier. Les neuf suivants sont les trois
triplets, dans l'ordre propriétaire, groupe, autres. Sur une machine où
SELinux est actif, un point suit ces dix caractères : il signale une étiquette
SELinux, sans rapport avec les droits.

Chaque triplet s'écrit aussi en un chiffre : `r` vaut 4, `w` vaut 2, `x` vaut
1, et on additionne. `rw-` vaut 6, `r--` vaut 4, `rwx` vaut 7. `stat` affiche
ce nombre directement :

```bash
stat -c '%a %n' carnet.txt
```

`%a` affiche le mode en chiffres, `%n` le nom du fichier. Lisez la première
colonne de `ls -l` pour `outil.sh`, et prédisez : quel nombre `stat` va-t-il
afficher ?

**Réponse :**

Si `ls -l` montre `-rw-r--r--`, `stat -c '%a %n' outil.sh` affiche
`644 outil.sh`. S'il montre `-rw-rw-r--`, il affiche `664 outil.sh`. `stat`
lit les mêmes droits que la validation du lab.

## 📚 3. Rendre un script exécutable avec des lettres

```bash
./outil.sh
```

La commande répond `Permission denied`. Question : quel triplet, et quelle
lettre, manquent ?

**Réponse :**

Le triplet du propriétaire, celui qui vous concerne, n'a pas `x`. Ajoutez-le :

```bash
chmod u+x outil.sh
./outil.sh
```

```text
bonjour
```

`u+x` ajoute `x` au seul propriétaire. Prédisez : quel nombre affiche
maintenant `stat -c '%a %n' outil.sh` ?

**Réponse :**

Le premier chiffre gagne 1 : `744` si vous partiez de `644`, `764` si vous
partiez de `664`. Les deux autres chiffres ne bougent pas.

Remarque : `bash outil.sh` affiche `bonjour` même sans `x`, parce que c'est
`bash` qui lit le fichier. Le droit `x` compte quand on lance le fichier
lui-même, avec `./outil.sh`.

## 📚 4. `+` ajoute, `=` remplace

Donnez à `equipe.txt` la lecture et l'écriture pour tout le monde :

```bash
chmod 666 equipe.txt
```

Prédisez : après `chmod o+r equipe.txt`, le mode change-t-il ?

**Réponse :**

Non, `stat` affiche toujours `666`. `o+r` ajoute la lecture aux autres, qui
l'avaient déjà. Le `w` des autres reste.

À vous : complétez la commande pour que les autres n'aient plus que la
lecture.

```text
chmod o_r equipe.txt
```

**Réponse :**

`chmod o=r equipe.txt` : `=` remplace tout le triplet. `stat` affiche `664`.
Quand on vous demande un mode exact, utilisez `=` ou les chiffres, jamais `+`
seul.

## 📚 5. Du besoin aux trois chiffres

Pour chaque fichier, traduisez le besoin en trois triplets, puis en trois
chiffres. Lancez `chmod ___ <fichier>`, puis vérifiez avec `stat`.

- `carnet.txt` : vous seul le lisez, personne ne le modifie ;
- `outil.sh` : vous le lisez, le modifiez et l'exécutez ; le groupe et les
  autres le lisent et l'exécutent ;
- `equipe.txt` : vous et votre groupe le lisez et le modifiez ; les autres
  n'ont rien.

**Réponse :**

```bash
chmod 400 carnet.txt
chmod 755 outil.sh
chmod 660 equipe.txt
```

`carnet.txt` : `r--`, `---`, `---`, soit `400`. `outil.sh` : `rwx`, `r-x`,
`r-x`, soit `755`. `equipe.txt` : `rw-`, `rw-`, `---`, soit `660`. C'est le
raisonnement du challenge.

## 📚 6. Les droits d'un dossier

Sur un dossier, `r` permet de lister les noms, `w` d'ajouter ou de retirer
des fichiers, et `x` d'entrer dedans et d'atteindre ses fichiers. Retirez
votre `x` sur `coffre` :

```bash
chmod 600 coffre
```

Prédisez pour chacune de ces trois commandes : passe-t-elle ?

```bash
ls coffre
cat coffre/plan.txt
cd coffre
```

**Réponse :**

`ls coffre` affiche `plan.txt` : le `r` suffit pour lire les noms. `cat`
répond `cat: coffre/plan.txt: Permission denied`, et `cd` répond aussi
`Permission denied` : sans `x`, on ne peut ni entrer ni atteindre un fichier.

À vous : donnez tous les droits à vous-même sur `coffre`, et seulement le
droit d'entrer au groupe et aux autres.

**Réponse :**

`chmod 711 coffre` : `rwx` pour vous, `--x` pour le groupe et les autres.
`cat coffre/plan.txt` affiche de nouveau `trajet`.

## 📚 7. Un seul triplet s'applique

Donnez au groupe et aux autres plus de droits qu'à vous :

```bash
chmod 466 carnet.txt
```

Prédisez : le groupe et les autres peuvent modifier `carnet.txt`. Et vous, le
propriétaire ?

```bash
echo ajout >> carnet.txt
```

**Réponse :**

Non, la commande répond `Permission denied`. Linux prend le premier triplet
qui vous concerne : propriétaire, sinon groupe, sinon autres. Il n'additionne
pas les triplets. Vous êtes le propriétaire, donc seul `r--` compte pour
vous.

Remettez des droits normaux avant de continuer :

```bash
chmod 644 carnet.txt
```

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-droits
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Regardez les fichiers et leurs droits :

```bash
ls -l
```

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-permissions-ugo`. `dsoxlab reset l1-permissions-ugo` remet
les fichiers dans leur état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `./script` répond `Permission denied` | votre triplet n'a pas `x` | `chmod u+x script` |
| le mode n'a pas changé après `chmod o+r` | `+` ajoute un droit déjà présent | `=` ou les trois chiffres pour un mode exact |
| des droits en trop pour le groupe ou les autres | `+x` sans lettre devant s'applique aux trois triplets | précisez `u`, `g` ou `o`, ou donnez les trois chiffres |
| `cd` ou `cat` refusé dans votre propre dossier | le dossier n'a pas `x` pour vous | ajoutez `x` à votre triplet |
| le propriétaire ne peut pas écrire alors que le groupe le peut | seul le premier triplet qui vous concerne s'applique | donnez les droits voulus dans le triplet du propriétaire |
