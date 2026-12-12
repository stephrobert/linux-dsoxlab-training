# Terminer une intervention sur la ligne de commande du noyau

## La situation

Sur `alma-rhcsa-1.lab`, quelqu'un devait faire redémarrer la machine dix
secondes après un *kernel panic*, avec le paramètre noyau `panic=10`. Il s'est
arrêté en route : une faute de frappe dans un fichier, rien ailleurs. Il a
aussi laissé `audit=0`, qui coupe l'audit du noyau, et qui n'a rien à faire
sur ce serveur.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/parametres-noyau-demarrage/

## Ce qui est demandé

Sur `alma-rhcsa-1.lab`, la ligne de commande du noyau vit à trois endroits.
Dans chacun :

1. Chaque entrée de démarrage porte `panic=10`, exactement, et garde `root=`
   et `ro`.
2. `GRUB_CMDLINE_LINUX`, dans `/etc/default/grub`, porte `panic=10`, et aucune
   autre valeur de `panic`.
3. `/etc/kernel/cmdline`, le modèle des noyaux installés plus tard, porte
   `panic=10`.
4. `audit=0` n'apparaît plus dans aucun des trois.

## Contraintes

- Une entrée de démarrage sans `root=` ou sans `ro` rend la machine
  impossible à démarrer : relisez les trois emplacements avant de quitter la
  session.
- Aucun redémarrage n'est demandé. Si vous redémarrez quand même, attendez une
  trentaine de secondes, puis reconnectez-vous depuis votre poste avec
  `dsoxlab ssh alma-rhcsa-1`.
- La validation lit les trois emplacements, pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l3-grub-kernel-args
```

Bloqué ? `dsoxlab hint l3-grub-kernel-args` donne un indice, qui coûte des
points.
