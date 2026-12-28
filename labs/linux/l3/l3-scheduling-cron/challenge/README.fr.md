# Lancer le rapport de nuit avec cron

## La situation

Sur `alma-rhcsa-1.lab`, l'équipe de supervision a livré
`/usr/local/bin/report.sh`. Il ajoute une ligne à `/var/log/rapport/report.log`
avec l'espace occupé sur `/`, mesuré par l'outil `/usr/local/bin/collecte`.
L'équipe l'a essayé depuis sa propre session, où il marche. Personne ne l'a
encore planifié.

## Ce qui est demandé

1. `/usr/local/bin/report.sh` tourne **tous les jours à 02:30**.
2. Il tourne sous le compte `rapport`, à partir d'un fichier de
   `/etc/cron.d`.
3. crond lit vraiment ce fichier.
4. La tâche réussit quand **cron** la lance, pas seulement quand vous la
   lancez vous-même : elle écrit sa ligne dans le rapport.
5. Après un redémarrage de la machine, la tâche part toujours.

## Contraintes

- `report.sh` et `collecte` appartiennent à l'équipe de supervision : ne les
  modifiez pas. Ce qu'il faut régler se règle dans votre fichier cron.
- Vous ne pouvez pas attendre 02:30 pour vérifier. Le cours montre comment
  savoir à l'avance si une tâche réussira sous cron.
- La validation lit les fichiers de cron, lance la commande comme cron la
  lancerait, et lit l'état de crond. Elle ne lit pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l3-scheduling-cron
```
