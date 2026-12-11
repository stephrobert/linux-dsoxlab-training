# Rediriger les flux et chaîner des commandes avec des pipes

## La situation

Une commande écrit sur deux canaux : sa sortie normale et sa sortie d'erreur.
Ce lab vous fait diriger chacun vers un fichier, les fusionner, et passer le
résultat d'une commande à une autre par un tube.

La validation lit le contenu des fichiers produits.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/manipuler-fichiers-texte/redirections-pipes/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-redirections-pipes
```

Ce dossier contient `journal.log`, un petit journal. Produisez quatre
fichiers :

1. `nb-erreurs.txt` : le nombre de lignes de `journal.log` qui contiennent
   `ERROR`, obtenu avec un tube.
2. `erreurs.txt` : les seules lignes de `journal.log` qui contiennent `ERROR`.
3. `stderr.txt` : le message d'erreur d'une commande qui essaie de lire le
   fichier absent `inexistant.txt`.
4. `tout.txt` : la sortie et l'erreur d'une même commande, fusionnées. Listez
   `journal.log`, qui existe, et `inexistant.txt`, qui n'existe pas : `tout.txt`
   doit contenir les deux noms.

Le nom `inexistant.txt` compte : la validation le cherche dans le message
d'erreur, dont le reste change avec la langue du système.

## Contraintes

- Ne modifiez pas `journal.log`.
- Aucun éditeur : seulement des redirections (`>`, `2>`, `2>&1`) et des tubes
  (`|`).

Si vous abîmez `journal.log`, `dsoxlab reset l1-redirections-pipes` vous rend le
fichier de départ.

## Validation

```bash
dsoxlab check l1-redirections-pipes
```

Bloqué ? `dsoxlab hint l1-redirections-pipes` donne un indice, qui coûte des
points.
