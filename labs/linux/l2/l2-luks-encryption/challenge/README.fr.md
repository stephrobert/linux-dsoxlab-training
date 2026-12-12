# Un coffre chiffré qui s'ouvre seul au démarrage

## La situation

Sur `alma-rhcsa-1.lab`, des exports sensibles vont être rangés sur la partition
1 du disque de réserve, étiquetée `coffre`. Si le disque quitte la salle, son
contenu doit rester illisible. La machine redémarre sans personne devant
l'écran : le volume doit se déverrouiller et se monter seul.

Un fichier-clé est déjà déposé sur la machine : `/root/coffre.key`, lisible par
root seul.

## Ce qui est demandé

1. La partition `coffre` est chiffrée en **LUKS2**, et `/root/coffre.key`
   l'ouvre.
2. Le volume est ouvert sous le nom `coffre`, porte un système de fichiers XFS,
   et ce système de fichiers est monté sur `/mnt/coffre`.
3. Au démarrage, le volume se déverrouille avec `/root/coffre.key`, sans
   demander de phrase de passe, et se remonte sur `/mnt/coffre`. systemd a pris
   en compte vos changements.
4. L'en-tête LUKS de la partition est sauvegardé dans `/root/coffre-entete.img`.

## Contraintes

- Ne touchez pas à la partition 2 du disque, étiquetée `essai` : elle sert au
  cours.
- Ne redémarrez pas la machine : la validation lit les fichiers que le
  démarrage utilisera.
- La validation lit l'état de la machine, pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-luks-encryption
```
