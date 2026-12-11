# Poser les permissions exactes avec chmod

## La situation

Chaque fichier porte trois jeux de droits : pour son propriétaire, pour son
groupe, pour les autres. Le bon réglage donne à chacun exactement ce dont il a
besoin, et rien de plus. Ce lab vous fait traduire des besoins écrits en mots
en permissions exactes.

La validation lit les droits réels des fichiers, pas la commande tapée.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/utilisateurs-droits-processus/modifier-droits/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-permissions-ugo
```

Ce dossier contient trois fichiers qui vous appartiennent, tous en
`-rw-r--r--` : vous les lisez et les modifiez, tout le monde les lit.
Réglez leurs droits selon ces besoins :

1. `secret.txt` : vous seul le lisez et le modifiez. Votre groupe et les
   autres n'ont aucun droit.
2. `deploy.sh` : vous le lisez, le modifiez et l'exécutez. Votre groupe le lit
   et l'exécute, sans le modifier. Les autres n'ont aucun droit.
3. `notes.txt` : vous le lisez et le modifiez. Votre groupe le lit seulement.
   Les autres n'ont aucun droit.
4. `prive` : créez ce dossier. Vous seul pouvez le lister, y ajouter des
   fichiers et y entrer. Votre groupe et les autres n'ont aucun droit.

Personne ne doit avoir de droit d'exécution sur `secret.txt` ni sur
`notes.txt`.

## Contraintes

- `chmod` et `mkdir` suffisent : vous êtes propriétaire des fichiers, `sudo`
  n'est pas nécessaire.
- Notation en chiffres ou en lettres, au choix : seul le résultat compte.

`dsoxlab reset l1-permissions-ugo` vous rend les fichiers de départ.

## Validation

```bash
dsoxlab check l1-permissions-ugo
```

Bloqué ? `dsoxlab hint l1-permissions-ugo` donne un indice, qui coûte des
points.
