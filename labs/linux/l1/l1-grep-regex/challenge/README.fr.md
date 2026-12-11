# Filtrer un journal avec grep et les expressions régulières

## La situation

Un même fichier donne des réponses différentes selon la question qu'on lui
pose à `grep` : garder des lignes, en exclure, n'extraire qu'un morceau de
chaque ligne, ou ne rendre qu'un nombre. Ce lab vous fait poser ces quatre
questions à un journal d'accès web.

La validation lit le contenu des fichiers produits.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/regex-base/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-grep-regex
```

Ce dossier contient `acces.log`, dix lignes de la forme
`IP - MÉTHODE /chemin CODE`, par exemple `10.0.0.5 - GET /admin 403`. Le code
HTTP est toujours le dernier élément de la ligne. Produisez quatre fichiers :

1. `erreurs5xx.txt` : les lignes dont le code HTTP commence par 5 (500, 502…),
   telles quelles et dans l'ordre du journal.
2. `sans-200.txt` : toutes les lignes sauf celles dont le code HTTP vaut 200,
   telles quelles et dans l'ordre du journal.
3. `ips.txt` : les adresses IP du journal, une par ligne, chacune une seule
   fois, triées.
4. `nb-post.txt` : le nombre de requêtes `POST`, seul dans le fichier.

## Contraintes

- Ne modifiez pas `acces.log` : vos résultats vont dans de nouveaux fichiers.
- Aucun éditeur : `grep`, les redirections, et `sort -u` pour dédoublonner les
  adresses.

Si vous abîmez `acces.log`, `dsoxlab reset l1-grep-regex` vous rend le fichier
de départ.

## Validation

```bash
dsoxlab check l1-grep-regex
```

Bloqué ? `dsoxlab hint l1-grep-regex` donne un indice, qui coûte des points.
