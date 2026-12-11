# Transformer et agréger du texte avec cut, sort, uniq, sed et awk

## La situation

Chaque outil texte du shell fait une seule chose : `cut` découpe une colonne,
`sort` trie, `uniq` compte, `awk` calcule, `tr` et `sed` remplacent. Ce lab vous
fait tirer quatre faits d'un fichier de ventes en choisissant le bon outil pour
chaque question.

La validation lit le contenu des fichiers produits.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/manipuler-fichiers-texte/filtrer-texte/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-text-processing
```

Ce dossier contient `ventes.csv`, huit lignes de la forme
`date;region;produit;montant`, par exemple `2026-01-05;nord;clavier;45`.
Produisez quatre fichiers :

1. `regions.txt` : les régions, une par ligne, chacune une seule fois, triées.
2. `nb-par-region.txt` : le nombre de ventes de chaque région, une ligne par
   région de la forme `<nombre> <region>`, par exemple `4 ouest`. Les espaces
   en début de ligne sont acceptées.
3. `total.txt` : la somme de la colonne `montant`, seule dans le fichier.
4. `en-csv.txt` : `ventes.csv` ligne à ligne, avec chaque `;` remplacé par `,`.

## Contraintes

- Ne modifiez pas `ventes.csv` : vos résultats vont dans de nouveaux fichiers.
- Aucun éditeur ni tableur : les outils texte et les redirections. Vous
  pouvez passer par des fichiers intermédiaires.

Si vous abîmez `ventes.csv`, `dsoxlab reset l1-text-processing` vous rend le
fichier de départ.

## Validation

```bash
dsoxlab check l1-text-processing
```

Bloqué ? `dsoxlab hint l1-text-processing` donne un indice, qui coûte des
points.
