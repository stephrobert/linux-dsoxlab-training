# Variables d'environnement : export, PATH et un fichier env sourcé

Le shell garde des valeurs dans des variables. Certaines sont **exportées** :
le shell les transmet aux programmes qu'il lance. `PATH` est l'une d'elles :
c'est la liste des dossiers où le shell cherche les commandes. Un fichier
**sourcé** règle tout cela d'un coup dans le shell courant.

Tous les essais se font dans un dossier à part. Ceux qui changent `PATH` se
font dans un shell enfant, que vous quittez avec `exit` : ses réglages
disparaissent avec lui, et votre terminal reste intact.

Page associée : [Variables d'environnement](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/efficace-shell/variables-environnement/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-env-profiles
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Créer l'atelier

```bash
mkdir -p ~/atelier-env/outils
cd ~/atelier-env
```

## 📚 2. Variable de shell, variable exportée

```bash
APPLI=facturation
echo $APPLI
```

```text
facturation
```

`printenv APPLI` lance un programme à part, qui affiche la variable s'il la
reçoit. Prédisez : qu'affiche-t-il ?

```bash
printenv APPLI
```

**Réponse :**

Rien. `echo` fait partie du shell et voit toutes ses variables. `printenv`
est un autre programme : il ne reçoit que les variables exportées.

Exportez la variable, puis relancez `printenv APPLI` :

```bash
export APPLI
printenv APPLI
```

```text
facturation
```

## 📚 3. Pas d'espace autour du `=`

Prédisez la réponse du shell à cette ligne :

```bash
PAGE = accueil
```

**Réponse :**

`PAGE: command not found`. Avec des espaces, le shell lit une commande nommée
`PAGE`, suivie de deux arguments. `echo "[$PAGE]"` affiche alors `[]` : la
variable est vide.

À vous : corrigez pour que `echo "[$PAGE]"` affiche `[accueil]`.

**Réponse :**

`PAGE=accueil`, sans espace.

## 📚 4. Construire une variable sur une autre

Entre guillemets doubles, `$APPLI` est remplacé par sa valeur :

```bash
export BANNIERE="Session $APPLI ouverte"
echo $BANNIERE
```

```text
Session facturation ouverte
```

Prédisez : qu'affiche `echo $BANNIERE` si vous écrivez la même ligne entre
guillemets simples ?

```bash
export BANNIERE='Session $APPLI ouverte'
echo $BANNIERE
```

**Réponse :**

```text
Session $APPLI ouverte
```

Les guillemets simples empêchent le remplacement.

Remettez la version entre guillemets doubles, puis changez `APPLI` :

```bash
export BANNIERE="Session $APPLI ouverte"
export APPLI=paie
```

Prédisez : qu'affiche maintenant `echo $BANNIERE` ?

**Réponse :**

Toujours `Session facturation ouverte`. Le remplacement a eu lieu une seule
fois, au moment où `BANNIERE` a reçu sa valeur. Remettez
`export APPLI=facturation`.

## 📚 5. Ajouter un dossier au `PATH`

Copiez la commande `date` sous un autre nom, dans le dossier `outils` :

```bash
cp /usr/bin/date outils/horloge
```

Prédisez : la commande `horloge` fonctionne-t-elle ?

**Réponse :**

Non : `horloge: command not found`. Le shell ne cherche les commandes que dans
les dossiers de `PATH`, et `outils` n'en fait pas partie.

Ouvrez un shell enfant, ajoutez `outils` en tête de `PATH`, puis réessayez :

```bash
bash
export PATH="$HOME/atelier-env/outils:$PATH"
horloge
command -v horloge
```

`horloge` affiche la date, et `command -v` donne le chemin du programme
trouvé, qui finit par `atelier-env/outils/horloge`.

Quittez le shell enfant avec `exit`. Prédisez : `horloge` fonctionne-t-il
encore ?

**Réponse :**

Non, `command not found` à nouveau. Le `PATH` modifié a disparu avec le shell
enfant.

## 📚 6. En tête ou en fin de `PATH`

Copiez `date` sous le nom d'une commande qui existe déjà, `whoami` :

```bash
cp /usr/bin/date outils/whoami
```

Ouvrez un shell enfant avec `bash`. À vous : complétez pour placer `outils`
**après** les dossiers du système, puis lancez `whoami`.

```text
export PATH="______"
```

**Réponse :**

`export PATH="$PATH:$HOME/atelier-env/outils"`. `whoami` affiche votre nom
d'utilisateur : le vrai `whoami` est trouvé en premier.

Quittez avec `exit`, ouvrez un nouveau shell enfant, et placez cette fois
`outils` **avant** les dossiers du système. Prédisez ce qu'affiche `whoami`.

**Réponse :**

La date. Le shell lit `PATH` de gauche à droite et lance le premier programme
qui porte le nom demandé. C'est pour cela qu'un dossier d'outils de projet se
met en tête.

Quittez avec `exit`. Dernier shell enfant : tapez
`export PATH="$HOME/atelier-env/outils"`, sans `$PATH`, puis `ls`.

**Réponse :**

`ls: command not found` : `PATH` ne contient plus que `outils`. `exit`, qui
fait partie du shell, fonctionne encore et vous ramène dans votre terminal,
intact.

## 📚 7. Sourcer ou lancer un fichier

Ouvrez un shell enfant avec `bash`. Écrivez un fichier de réglages de deux
lignes. La seconde est à compléter : elle crée `ACCUEIL`, qui vaut
`Agence de lyon`, à partir de la variable `SITE`.

```text
echo 'export SITE=lyon' > reglages.sh
echo 'export ACCUEIL=______' >> reglages.sh
```

**Réponse :**

`echo 'export ACCUEIL="Agence de $SITE"' >> reglages.sh`. Les guillemets
simples autour de la ligne écrivent `$SITE` tel quel dans le fichier.
`cat reglages.sh` le vérifie.

`bash reglages.sh` lance le fichier dans un nouveau shell. Prédisez :
qu'affiche ensuite `echo "[$SITE]"` ?

**Réponse :**

`[]`. Les variables sont nées et mortes dans le shell lancé pour lire le
fichier.

Sourcez maintenant le fichier :

```bash
source reglages.sh
echo $ACCUEIL
```

```text
Agence de lyon
```

`source` fait lire le fichier par le shell courant : les réglages restent.
`.` est un raccourci de `source`.

## 📚 8. `$PWD` au moment du `source`

Toujours dans le shell enfant, ajoutez une ligne au fichier :

```bash
echo 'export JOURNAUX="$PWD/journaux"' >> reglages.sh
source reglages.sh
echo $JOURNAUX
```

La valeur finit par `atelier-env/journaux`. Placez-vous ailleurs et sourcez
le même fichier :

```bash
cd ~
source atelier-env/reglages.sh
```

Prédisez : par quoi finit maintenant `echo $JOURNAUX` ?

**Réponse :**

Par votre dossier personnel suivi de `/journaux`. `$PWD` vaut le dossier
courant au moment du `source`, pas le dossier où le fichier est rangé.
Revenez avec `cd ~/atelier-env`, puis quittez le shell enfant avec `exit`.

## 📚 9. Les fichiers de démarrage, sans y toucher

À l'ouverture d'une session, le shell lit des fichiers cachés de votre dossier
personnel. Regardez lesquels existent, sans rien modifier :

```bash
ls -a ~
```

Question : voyez-vous `.bash_profile`, `.bash_login` ou `.profile` ?

**Réponse :**

Sur Debian et Ubuntu, en général `.profile` seul ; sur AlmaLinux,
`.bash_profile`. Un shell de connexion lit le premier présent dans cet ordre :
`.bash_profile`, `.bash_login`, `.profile`. Créer un `.bash_profile` là où il
n'existait pas ferait donc ignorer `.profile`. C'est pour cela que ce cours ne
touche pas à ces fichiers.

## 📚 10. Retirer ses variables

À vous : faites en sorte que `printenv APPLI` et `printenv BANNIERE`
n'affichent plus rien.

**Réponse :**

`unset APPLI BANNIERE` retire les deux variables du shell. `PATH` n'a jamais
changé dans ce terminal : tous les essais sur `PATH` se sont faits dans des
shells enfants.

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-env
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Il est vide :

```bash
ls
```

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Pour essayer
votre fichier sans abîmer votre terminal, faites comme dans le cours : `bash`,
`source env.sh`, vos vérifications, puis `exit`. Quand vous avez fini,
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-env-profiles`. `dsoxlab reset l1-env-profiles` remet le
dossier dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `command not found` pour un outil du projet | son dossier n'est pas dans `PATH` | ajoutez le dossier en tête de `PATH` |
| un programme ne voit pas la variable | la variable n'est pas exportée | `export NOM` |
| `NOM: command not found` | des espaces autour du `=` | `NOM=valeur`, sans espace |
| les variables ont disparu après `bash fichier` | le fichier a été lancé, pas sourcé | `source fichier` |
| le mauvais programme se lance | le dossier est en fin de `PATH` | placez-le en tête |
| plus aucune commande ne marche | `PATH` a été remplacé sans `$PATH` | `exit` pour quitter le shell enfant |
