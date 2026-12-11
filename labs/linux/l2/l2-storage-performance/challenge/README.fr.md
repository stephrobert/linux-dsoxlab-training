# Arrêter de gaspiller des écritures sur les dates d'accès

## La situation

Sur `alma-rhcsa-1.lab`, `/srv/data` sert une charge qui lit beaucoup de petits
fichiers. Chaque lecture peut coûter une écriture pour noter la date d'accès.
L'équipe veut supprimer ces écritures, tout de suite et après chaque
redémarrage.

## Ce qui est demandé

1. Le montage en cours de `/srv/data` porte l'option `noatime`.
2. La ligne de `/srv/data` dans `/etc/fstab` déclare `noatime`.
3. `/srv/data` reste monté, sur le même système de fichiers : ne le
   reformatez pas.
4. `sudo findmnt --verify` ne signale ni erreur ni avertissement.

## Contraintes

- Ne redémarrez pas la machine.
- La validation lit l'état de la machine : les options du montage et le
  contenu de `/etc/fstab`.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-storage-performance
```
