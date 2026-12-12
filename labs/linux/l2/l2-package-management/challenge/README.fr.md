# Amener la machine à l'état logiciel validé

## La situation

Sur `alma-rhcsa-1.lab`, l'équipe a validé un état logiciel précis pour le
serveur :

- `tree` est nécessaire, et il manque ;
- `zip` ne doit pas être là, et il est installé ;
- `rsync` a été validé en version **3.5.0-3.el10_2**. Le serveur a reçu une
  version plus récente, que personne n'a validée. Il doit revenir à la version
  validée, et y rester tant que l'équipe n'en a pas décidé autrement, même si
  quelqu'un lance une mise à jour.

## Ce qui est demandé

1. Le paquet `tree` est installé, et la commande `tree` fonctionne.
2. Le paquet `zip` n'est plus installé.
3. `rsync` est en version `3.5.0-3.el10_2`.
4. Une mise à jour de `rsync` ne trouve rien à faire.

## Contraintes

- La validation lit la base RPM et lance une mise à jour de `rsync` en
  répondant non : elle ne lit pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-package-management
```
