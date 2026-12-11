# Monter seulement quand c'est nécessaire

## La situation

Sur `alma-rhcsa-1.lab`, le disque de réserve porte une partition XFS que
l'équipe consulte rarement. Elle ne doit pas rester montée en permanence : on
veut qu'elle se monte au moment où quelqu'un ouvre `/autofs/data`. La
partition à utiliser est indiquée dans `/root/autofs-disk.env`.

## Ce qui est demandé

1. Une carte maître active associe `/autofs` à la carte de montage
   `/etc/auto.lab`.
2. `/etc/auto.lab` porte une ligne pour la clé `data`, qui décrit la
   partition du challenge.
3. Accéder à `/autofs/data` monte cette partition, par autofs : son fichier
   `marker.txt` devient lisible.
4. Le service autofs tourne.

## Contraintes

- Ne montez pas la partition à la main, et ne la déclarez pas dans
  `/etc/fstab`.
- La validation déclenche elle-même l'accès à `/autofs/data` et lit l'état de
  la machine.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-autofs-ondemand
```
