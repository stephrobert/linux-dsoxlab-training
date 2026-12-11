# Lire et décoder une commande

## La situation

Toute commande suit le même schéma : la commande, ses options, ses arguments.
Ce lab vous demande de composer vous-même trois lignes de commande à partir
d'un petit fichier, puis de vérifier le résultat.

La validation compare les fichiers produits au fichier de départ, au caractère
près.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/anatomie-commande/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-read-a-command
```

Ce dossier contient `source.txt`, un fichier de cinq lignes. À partir de lui,
produisez trois fichiers :

1. `copie.txt` : une copie exacte de `source.txt`.
2. `debut.txt` : les trois premières lignes de `source.txt`, et elles seules.
3. `numerote.txt` : `source.txt` avec un numéro devant chaque ligne, produit
   par la commande `cat`.

## Contraintes

- Ne modifiez pas `source.txt`.
- Chaque commande décrit ses options dans `<commande> --help`.

Si vous abîmez `source.txt`, `dsoxlab reset l1-read-a-command` vous rend le
fichier de départ.

## Validation

```bash
dsoxlab check l1-read-a-command
```

Bloqué ? `dsoxlab hint l1-read-a-command` donne un indice, qui coûte des
points.
