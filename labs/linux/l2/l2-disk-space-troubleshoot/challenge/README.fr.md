# Le disque est plein

## La situation

Une alerte tombe sur `alma-rhcsa-1.lab` : les écritures dans `/srv/data`
échouent. Le système de fichiers est presque plein. Le service `collecteur`
écrit dans ce dossier, et l'équipe a besoin qu'il continue de tourner. Le
fichier `/srv/data/app.log` contient des données de production.

## Ce qui est demandé

1. `/srv/data` est toujours monté.
2. Son occupation, telle que `df` la compte, est sous 50 %.
3. `/srv/data/app.log` est conservé, avec son contenu intact.
4. Le service `collecteur` est toujours actif.
5. Plus aucun processus ne tient de fichier supprimé sur `/srv/data`.

## Contraintes

- Ne démontez pas `/srv/data` et ne le reformatez pas.
- La validation lit l'état de la machine, pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-disk-space-troubleshoot
```
