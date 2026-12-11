# Localiser des fichiers avec find par nom, taille et permissions

## La situation

`find` parcourt une arborescence entière, à toutes les profondeurs, et filtre
sur autre chose que le nom : le type, la taille, les droits. Ce lab vous fait
dresser quatre listes de chemins dans un petit projet, sans ouvrir les
dossiers un par un.

La validation lit le contenu des fichiers produits.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/manipuler-fichiers-texte/rechercher-fichiers/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-find-files
```

Ce dossier contient `projet/`, une arborescence de dossiers et de fichiers.
Depuis le dossier de travail, produisez quatre fichiers. Chacun contient un
chemin par ligne, et chaque chemin commence par `projet/`. L'ordre des lignes
ne compte pas.

1. `logs.txt` : les fichiers dont le nom se termine par `.log`, à toutes les
   profondeurs de `projet/`.
2. `dossiers.txt` : tous les dossiers de `projet/`, `projet` compris, et aucun
   fichier.
3. `gros.txt` : les fichiers réguliers de plus de 1000 octets.
4. `prives.txt` : les fichiers réguliers dont le mode vaut exactement `600`
   (`-rw-------` dans `ls -l`).

## Contraintes

- Ne modifiez rien dans `projet/` : ni fichier déplacé, ni droit changé.
- Les listes se produisent avec `find` et une redirection, pas à la main.

Si vous abîmez `projet/`, `dsoxlab reset l1-find-files` vous rend
l'arborescence de départ.

## Validation

```bash
dsoxlab check l1-find-files
```

Bloqué ? `dsoxlab hint l1-find-files` donne un indice, qui coûte des points.
