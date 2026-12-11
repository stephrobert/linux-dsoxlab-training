# Initialiser un dépôt Git : commit, historique et branche

## La situation

Vous démarrez un petit projet et voulez garder l'historique de chaque
version. Le projet doit être enregistré dans Git, en au moins deux étapes, avec
une branche ouverte pour une future fonctionnalité, sans rien laisser en
attente.

La validation interroge l'état du dépôt lui-même : commits, fichiers suivis,
branches, modifications en attente.

Leçon associée :
https://www.stephane-robert.info/docs/developper/version/git/enregistrer-modifications/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-git-basics
```

Ce dossier est vide. Obtenez cet état :

1. `monprojet` est un dépôt Git, créé directement dans le dossier de travail.
2. Le dépôt porte au moins deux commits.
3. Les fichiers `README.md` et `app.sh` sont suivis par Git. Leur contenu est
   libre.
4. Une branche nommée `feature` existe.
5. Rien n'est en attente : aucun fichier nouveau, modifié ou non commité.

La branche principale peut s'appeler `master` ou `main`.

## Contraintes

- Aucun dépôt distant : tout reste local.
- Si Git vous demande une identité, réglez-la pour ce dépôt seulement.

`dsoxlab reset l1-git-basics` vous rend le dossier de départ.

## Validation

```bash
dsoxlab check l1-git-basics
```

Bloqué ? `dsoxlab hint l1-git-basics` donne un indice, qui coûte des points.
