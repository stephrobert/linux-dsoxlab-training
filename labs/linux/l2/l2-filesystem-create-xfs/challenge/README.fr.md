# Poser un système de fichiers XFS sur une partition

## La situation

Le disque de réserve de `alma-rhcsa-1.lab` porte une partition vierge, sans
système de fichiers. L'équipe veut y ranger des données sous `/srv/xfs`, et
la reconnaître d'un coup d'œil grâce à son étiquette.

## Ce qui est demandé

1. La partition préparée porte un système de fichiers **XFS**.
2. Son étiquette est `DATA`.
3. C'est elle qui est montée sur `/srv/xfs`.
4. Le montage de `/srv/xfs` est de type **xfs**.

## Contraintes

- Repérez la partition prévue pour vous, sans toucher au disque du système.
- La validation lit l'état de la machine : le type, l'étiquette et le
  montage, pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-filesystem-create-xfs
```
