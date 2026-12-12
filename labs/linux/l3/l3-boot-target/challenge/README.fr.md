# Un serveur démarre sans interface

## La situation

Sur `alma-rhcsa-1.lab`, quelqu'un a laissé la cible de démarrage **graphique**
par défaut, et la machine tourne en ce moment dans cette cible. Un serveur sans
écran n'a rien à y faire : il doit démarrer et tourner en mode
multi-utilisateur, avec le réseau et les services, sans interface graphique.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/demarrage-reboot/

## Ce qui est demandé

Sur `alma-rhcsa-1.lab` :

1. Le prochain démarrage se fait en `multi-user.target`.
2. La machine ne tourne plus dans la cible graphique.
3. La preuve est faite par un **redémarrage** : la machine a redémarré depuis la
   préparation du lab.
4. Après ce redémarrage, elle a démarré directement en `multi-user.target`, et
   aucune unité n'est en échec.

## Contraintes

- Le redémarrage coupe votre session SSH. Attendez une quinzaine de secondes,
  puis reconnectez-vous depuis votre poste avec `dsoxlab ssh alma-rhcsa-1`.
- La validation lit l'état de la machine, pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l3-boot-target
```

Bloqué ? `dsoxlab hint l3-boot-target` donne un indice, qui coûte des points.
