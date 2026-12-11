# Un stockage qui survit à la panne d'un disque

## La situation

Sur `alma-rhcsa-1.lab`, un service range des données qui doivent survivre à
la panne d'un disque. La machine n'a pas de contrôleur RAID : vous utilisez le
RAID logiciel. Les deux partitions à employer sont nommées dans
`/root/raid-disks.env`, et ce sont les seules que vous avez le droit de
toucher. La grappe doit revenir d'elle-même au prochain démarrage.

## Ce qui est demandé

1. `/dev/md0` est un RAID 1 sain, avec deux membres actifs.
2. Ses deux membres sont les partitions nommées dans `/root/raid-disks.env`.
3. `/dev/md0` est monté en XFS sur `/mnt/raid`.
4. `/etc/mdadm.conf` déclare la grappe par son UUID.
5. `/etc/fstab` monte `/mnt/raid` par l'UUID de son système de fichiers, et
   une grappe absente au démarrage ne bloque pas la machine.
6. Arrêtée puis réassemblée par `mdadm`, la grappe revient sous le même nom, et
   `/mnt/raid` se remonte par sa ligne de `/etc/fstab`.

## Contraintes

- Ne touchez à aucune autre partition.
- Ne redémarrez pas la machine.
- La validation lit l'état de la machine, pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-raid-mdadm
```
