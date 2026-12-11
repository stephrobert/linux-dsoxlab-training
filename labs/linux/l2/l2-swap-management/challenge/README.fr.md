# Ajouter et gérer le swap

## La situation

Vous administrez `alma-rhcsa-1.lab`. Un traitement par lots fait grimper la
mémoire par moments, et le noyau l'a déjà arrêté deux fois faute de mémoire.
En attendant la correction du traitement, il vous faut une soupape : un petit
espace de swap qui absorbe les pics, sans que la machine swappe en
permanence. Cette soupape doit être là après un redémarrage, et le noyau ne
doit s'en servir qu'en dernier recours.

La validation lit l'état de la machine : fichier, droits, swap actif,
`/etc/fstab` et réglage du noyau.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/swap/

## Mission

Lancez le lab depuis votre poste. Dans l'espace de formation (TUI), il est
déjà lancé ; en ligne de commande :

```bash
dsoxlab run l2-swap-management
```

Le terminal reste sur votre poste. Entrez sur `alma-rhcsa-1.lab` et
obtenez cet état :

1. Un fichier de swap `/swapfile` de 256 MiB, qui appartient à `root:root`
   et que seul root peut lire et écrire.
2. Ce fichier est un swap actif.
3. `/etc/fstab` le déclare, avec le type `swap`, pour qu'il revienne après un
   redémarrage.
4. `vm.swappiness` vaut 10, et cette valeur est posée par un fichier de
   `/etc/sysctl.d/`, pour qu'elle revienne elle aussi après un redémarrage.

## Contraintes

- Tout se fait sur `alma-rhcsa-1.lab`, rien sur votre poste.
- La validation ne redémarre pas la machine : elle vérifie la configuration
  que le démarrage relira.

Revenez sur votre poste (`exit`) avant de lancer la validation.
`dsoxlab reset l2-swap-management` remet la machine dans son état de départ.

## Validation

```bash
dsoxlab check l2-swap-management
```

Bloqué ? `dsoxlab hint l2-swap-management` donne un indice, qui coûte des
points.
