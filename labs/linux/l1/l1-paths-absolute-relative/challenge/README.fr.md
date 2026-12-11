# Chemins absolus et relatifs

## La situation

Un chemin absolu part de la racine `/` et marche depuis n'importe où. Un
chemin relatif part du dossier où vous êtes. Ce lab vous fait copier un
fichier, écrire le chemin absolu d'une copie, puis calculer des chemins
relatifs de tête.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/se-reperer-fichiers/chemins-linux/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-paths-absolute-relative
```

Ce dossier contient `source.txt` et `puzzles.txt`.

1. Copiez `source.txt` dans `backup/absolute/` et dans `backup/relative/`, sous
   le même nom.
2. Dans `puzzles.txt`, à la ligne `ABSOLUTE`, écrivez le chemin absolu de
   votre copie `backup/absolute/source.txt`.
3. Pour chacune des cinq énigmes de `puzzles.txt`, remplacez `<value>` par le
   plus court chemin relatif qui mène du départ à la cible. Un `./` en tête est
   accepté. Majuscules et minuscules comptent.

## Contraintes

- Gardez les lignes qui commencent par `#`.
- Il ne doit plus rester aucun `<value>`.

Si vous vous trompez, `dsoxlab reset l1-paths-absolute-relative` vous rend le
dossier de départ.

## Validation

```bash
dsoxlab check l1-paths-absolute-relative
```

Bloqué ? `dsoxlab hint l1-paths-absolute-relative` donne un indice, qui coûte
des points.
