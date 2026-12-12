# Une arrivée, une mutation, un départ

## La situation

Sur `alma-rhcsa-1.lab`, l'équipe bouge cette semaine :

- **alice** arrive, comme développeuse ;
- **marc**, déjà membre des groupes `projets` et `audit`, rejoint aussi les
  développeurs ;
- **paul** quitte l'équipe. Ses fichiers doivent rester disponibles pour son
  responsable.

## Ce qui est demandé

1. Le compte `alice` existe, avec l'**UID 1500**, le dossier personnel
   `/home/alice` (créé, et à elle) et le shell `/bin/bash`.
2. Le groupe **primaire** d'`alice` est `staff`.
3. `alice` est membre du groupe `developers`.
4. `marc` est membre de `developers`, et l'est **toujours** de `projets` et
   d'`audit`.
5. `paul` ne peut plus se connecter, ni par mot de passe, ni par clé SSH, ni
   par un shell ouvert depuis un autre compte. Son compte reste présent.
6. `/home/paul` et `/home/paul/rapport-annuel.txt` restent en place, à `paul`.

Les groupes `staff` et `developers` n'existent pas encore.

## Contraintes

- La validation lit l'état de la machine (`getent`, `id`, `/etc/shadow`), pas
  les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-user-lifecycle
```
