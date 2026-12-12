# Transformer un programme en service géré

## La situation

Sur `alma-rhcsa-1.lab`, un développeur vient de copier son programme
`/usr/local/bin/labapp.sh` depuis son poste. Aujourd'hui, quelqu'un le lance à
la main dans un terminal, et il s'arrête dès qu'il plante ou que la machine
redémarre. Il doit devenir un vrai service systemd.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/systemd/services/

## Ce qui est demandé

Sur `alma-rhcsa-1.lab`, un service `labapp.service` :

1. tourne, et son processus principal exécute `/usr/local/bin/labapp.sh` ;
2. est activé au démarrage de la machine ;
3. se relève seul quand son processus principal meurt. La vérification le tue
   pour s'en assurer ;
4. a tourné depuis un **redémarrage** de la machine fait après la préparation
   du lab.

## Contraintes

- Ne modifiez pas le contenu de `/usr/local/bin/labapp.sh`.
- Le redémarrage coupe votre session SSH. Attendez une trentaine de secondes,
  puis reconnectez-vous depuis votre poste avec `dsoxlab ssh alma-rhcsa-1`.
- La validation lit l'état de la machine, pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l3-service-create-unit
```

Bloqué ? `dsoxlab hint l3-service-create-unit` donne un indice, qui coûte des
points.
