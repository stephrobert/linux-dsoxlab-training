# Créer des liens physiques et symboliques et les distinguer

## La situation

Une équipe partage un dossier de travail. Le fichier `original.txt` doit être
joignable sous plusieurs noms, et l'équipe veut un raccourci vers un dossier
de données. Selon le besoin, le nom ajouté doit survivre à la suppression de
l'original, ou au contraire suivre un chemin.

La validation lit l'inode, le compteur de liens et la cible réelle de chaque
lien : une copie ne passe pas.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/se-reperer-fichiers/liens-fichiers/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-links-hard-sym
```

Ce dossier contient `original.txt`. Mettez en place :

1. `copie-dure.txt` : un second nom pour les données de `original.txt`, sans
   copie. Si quelqu'un supprime `original.txt`, `copie-dure.txt` doit garder
   les données.
2. `original.txt` ne doit porter que ces deux noms : le sien et
   `copie-dure.txt`.
3. `raccourci.txt` : un raccourci qui mène à `original.txt` en suivant son
   chemin, et qui fonctionne.
4. `data` : un vrai dossier, et `lien-data`, un raccourci qui mène à ce
   dossier.

## Contraintes

- Ne modifiez pas le contenu de `original.txt`.
- Tout se fait dans le dossier de travail du lab.

`dsoxlab reset l1-links-hard-sym` vous rend le dossier de départ.

## Validation

```bash
dsoxlab check l1-links-hard-sym
```

Bloqué ? `dsoxlab hint l1-links-hard-sym` donne un indice, qui coûte des
points.
