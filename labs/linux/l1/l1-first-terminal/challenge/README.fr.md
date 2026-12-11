# Premiers pas dans le terminal

## La situation

Vous venez d'ouvrir votre premier terminal. Avant d'aller plus loin, vous
relevez quatre informations sur votre session : qui vous êtes, le nom de la
machine, votre répertoire personnel et la date du système.

La validation compare vos réponses à l'état réel de la machine. Une valeur
inventée ou recopiée d'un exemple échoue.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/prompt-terminal/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation (TUI), le
lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne de
commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-first-terminal
```

Ce dossier contient déjà le fichier
`premiers-pas.txt`, avec quatre lignes à compléter :

```text
USER: <value>
MACHINE: <value>
HOME: <value>
DATE: <value>
```

Ouvrez ce fichier dans un éditeur et remplacez chaque `<value>` par la vraie
valeur :

- `USER` : votre nom d'utilisateur ;
- `MACHINE` : le nom de la machine ;
- `HOME` : le chemin complet de votre répertoire personnel. Il est rangé dans
  la variable `HOME` ;
- `DATE` : la sortie de la commande `date`, lancée maintenant.

## Contraintes

- Modifiez le fichier dans un éditeur. Ne le recréez pas.
- Gardez les lignes d'en-tête qui commencent par `#`.
- Il ne doit plus rester aucun `<value>`.
- Recopiez les valeurs telles que le système les affiche, sans les deviner.

Si vous abîmez le fichier, `dsoxlab reset l1-first-terminal` vous rend le
fichier de départ.

## Validation

```bash
dsoxlab check l1-first-terminal
```
