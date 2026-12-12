# Un dossier partagé qui partage vraiment

## La situation

Sur `alma-rhcsa-1.lab`, le groupe `devteam` (`alice` et `bob`) a besoin d'un
dossier commun, `/srv/partage`. Aujourd'hui, il appartient à `root:root` en
`0755`, et contient déjà `plan.txt`, déposé par `alice` avant la mise en place.

L'équipe veut que chacun puisse reprendre le travail des autres, sans pouvoir
effacer le travail des autres.

## Ce qui est demandé

1. `/srv/partage` appartient au groupe `devteam`, et tout ce qui y est créé
   reçoit le groupe `devteam`.
2. Un fichier créé dans le dossier par `alice`, depuis un shell de connexion
   ordinaire, peut être modifié par `bob`. L'inverse aussi.
3. `plan.txt` appartient au groupe `devteam`, et `bob` peut le modifier.
4. `bob` ne peut pas supprimer un fichier créé par `alice`.
5. Un compte hors de `devteam`, comme `eve`, ne peut rien écrire dans le
   dossier.

## Contraintes

- La validation fait agir `alice`, `bob` et `eve` : elle crée des fichiers en
  tant qu'`alice`, tente de les modifier et de les supprimer en tant que `bob`.
  Elle ne lit pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-collaborative-setgid
```
