# Monter un partage NFS qui revient au démarrage

## La situation

Le serveur `alma-rhcsa-2.lab` exporte `/srv/export` vers le réseau du lab.
L'équipe veut retrouver ce partage sur le client `alma-rhcsa-1.lab`, sous
`/mnt/nfs`, à chaque démarrage. Si le serveur est absent au démarrage, le
client doit démarrer normalement quand même.

## Ce qui est demandé

1. `/mnt/nfs` est monté, en NFS, depuis l'export `/srv/export` du serveur.
2. Le fichier `hello.txt` du partage se lit à travers le montage.
3. `/etc/fstab` du client porte une ligne pour `/mnt/nfs`, de type `nfs`, qui
   désigne la même source que le montage en cours.
4. Un serveur absent au démarrage ne dégrade pas le démarrage du client.
5. Rien dans la ligne n'empêche le montage au démarrage.

## Contraintes

- Tout le travail se fait sur le client. Ne modifiez pas le serveur.
- Ne redémarrez pas les machines.
- La validation lit l'état du client : le montage et le contenu de
  `/etc/fstab`.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-nfs-mount-persist
```
