# Découper un disque en GPT

## La situation

Le disque de réserve de `alma-rhcsa-1.lab` est vierge : il n'a aucune table
de partitions. L'équipe veut y préparer deux zones, l'une pour des journaux,
l'autre pour des données. Avant de porter un système de fichiers ou un volume
LVM, un disque a besoin d'une table de partitions, et les systèmes récents
utilisent GPT.

## Ce qui est demandé

1. Le disque de réserve porte une table de partitions **GPT**.
2. Il a exactement **deux** partitions.
3. La première fait **512 Mio**.
4. La seconde fait **1 Gio**.
5. Le noyau voit les deux partitions : elles apparaissent dans `lsblk`.

## Contraintes

- Ne touchez qu'au disque de réserve, celui qui n'a ni partition ni point de
  montage. Le disque du système reste intact.
- La validation lit l'état du disque : sa table, ses partitions et leurs
  tailles.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-partition-gpt
```
