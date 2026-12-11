# Obtenir de l'aide en ligne de commande

## La situation

Personne ne connaît toutes les commandes. Ce qui compte, c'est de savoir
trouver la bonne avec `apropos`, puis son option avec `--help` ou `man`, et
enfin de s'en servir.

La validation compare les fichiers produits au fichier de départ.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/obtenir-aide/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-get-help
```

Ce dossier contient `donnees.txt`, un petit fichier de log. À partir de lui,
produisez trois fichiers :

1. `fin.txt` : les trois dernières lignes de `donnees.txt`.
2. `compte.txt` : le nombre de lignes de `donnees.txt`.
3. `erreurs.txt` : les seules lignes de `donnees.txt` qui contiennent `ERROR`.

Pour chaque besoin, cherchez la commande avec `apropos`, puis son option avec
`--help` ou `man`.

## Contraintes

- Ne modifiez pas `donnees.txt`.
- Chaque fichier est produit par une commande, pas tapé à la main.

Si vous abîmez `donnees.txt`, `dsoxlab reset l1-get-help` vous rend le fichier
de départ.

## Validation

```bash
dsoxlab check l1-get-help
```

Bloqué ? `dsoxlab hint l1-get-help` donne un indice, qui coûte des points.
