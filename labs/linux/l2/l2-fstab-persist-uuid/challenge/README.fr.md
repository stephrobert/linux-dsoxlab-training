# Rendre un montage résistant au redémarrage

## La situation

Le second disque de `alma-rhcsa-1.lab` porte une partition déjà formatée en
ext4. Elle n'est ni montée ni déclarée. L'équipe veut y ranger ses données
sous `/srv/data`, et ce montage doit revenir après chaque redémarrage.

Deux pièges font échouer cette tâche à l'examen RHCSA : un montage tapé à la
main, qui disparaît au redémarrage, et une partition désignée par un nom de
périphérique, qui peut changer d'un démarrage à l'autre.

## Ce qui est demandé

1. `/srv/data` est monté en ce moment.
2. Le système de fichiers monté est l'ext4 déjà présent : ne reformatez pas la
   partition.
3. `/etc/fstab` porte une ligne pour `/srv/data` qui désigne la partition par
   son UUID, jamais par `/dev/...`.
4. Cet UUID est celui de la partition montée sur `/srv/data`.
5. Le type déclaré dans la ligne est `ext4` (ou `auto`).
6. Rien dans la ligne n'empêche la partition de se monter au démarrage.
7. systemd a relu `/etc/fstab` depuis votre modification.
8. `sudo findmnt --verify` ne signale aucune erreur dans `/etc/fstab`.

## Contraintes

- Ne touchez qu'à cette partition : l'autre partition du second disque sert à
  d'autres exercices.
- Ne redémarrez pas la machine. C'est `findmnt --verify` qui prouve que la
  ligne remontera au démarrage.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-fstab-persist-uuid
```
