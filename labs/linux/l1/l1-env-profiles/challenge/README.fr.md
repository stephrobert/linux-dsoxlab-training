# Variables d'environnement : export, PATH et un fichier env sourcé

## La situation

Beaucoup de projets livrent un fichier d'environnement qu'on source pour tout
régler d'un coup : quelques variables, dont une construite à partir d'une
autre, et le dossier d'outils du projet placé en tête de `PATH` pour que ses
outils passent en premier. Écrivez ce fichier pour le projet `dsoxlab`.

La validation source votre fichier dans un shell neuf, sans rien de votre
terminal, puis vérifie ce qu'un programme lancé ensuite reçoit.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/efficace-shell/variables-environnement/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-env-profiles
```

Ce dossier est vide. Écrivez-y un fichier `env.sh` qui, une fois sourcé
depuis ce dossier, laisse l'environnement dans cet état :

1. `PROJET` vaut `dsoxlab`, et un programme lancé ensuite la reçoit.
2. `EDITOR` vaut `vim`, et un programme lancé ensuite la reçoit.
3. `GREETING` vaut `Bienvenue sur dsoxlab`, construit à partir de la valeur
   de `PROJET` : si `PROJET` change dans le fichier, `GREETING` suit. Un
   programme lancé ensuite la reçoit.
4. Le premier dossier de `PATH` est le dossier `bin` du dossier depuis lequel
   on source le fichier. Les dossiers du système restent dans `PATH`, après
   lui.

## Contraintes

- Écrivez le fichier avec `echo` et des redirections, ou avec un éditeur.
- Ne modifiez ni `~/.bashrc`, ni `~/.profile`, ni `~/.bash_profile`.

`dsoxlab reset l1-env-profiles` vous rend le dossier de départ.

## Validation

```bash
dsoxlab check l1-env-profiles
```

Bloqué ? `dsoxlab hint l1-env-profiles` donne un indice, qui coûte des
points.
