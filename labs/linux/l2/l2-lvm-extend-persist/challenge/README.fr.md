# /data manque d'espace

## La situation

Sur `alma-rhcsa-1.lab`, une application écrit dans `/data`, un système de
fichiers XFS de 1 Gio porté par le volume logique `vgdata/lvdata`. Le groupe
de volumes a encore de l'espace libre. `/data` est monté, mais personne ne
l'a déclaré pour le démarrage.

## Ce qui est demandé

1. Le système de fichiers de `/data` offre l'espace d'un volume de 3 Gio :
   `df` doit le montrer.
2. `/etc/fstab` déclare `/data` par l'UUID de son système de fichiers, en
   `xfs`.
3. Démonté puis remonté par son seul point de montage, `/data` revient sur
   `vgdata/lvdata`.
4. `vgdata/lvdata` fait au moins 3 Gio, et porte toujours le système de
   fichiers et les données du départ : ne le reformatez pas.

## Contraintes

- Agrandissez `/data` sans le démonter.
- Ne redémarrez pas la machine.
- La validation lit l'état de la machine, pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-lvm-extend-persist
```
