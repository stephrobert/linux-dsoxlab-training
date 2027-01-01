# Systemd, contre la montre

## La situation

`systemd`, c'est là qu'un administrateur Linux passe ses journées : un service
qui doit revenir, une tâche qui doit tourner au bon moment, une unité qui ne
doit plus jamais démarrer. À l'examen, rien de tout ça n'est la question : c'est
l'**outillage** avec lequel vous répondez.

Ce drill est un **chrono** : 5 tâches, 25 minutes, aucun indice. Les mêmes
compétences servent RHCSA et LFCS, car systemd est systemd, sur RHEL comme sur
Debian.

Lisez le sujet : `dsoxlab challenge drill-systemd`.

## Drill : systemd, timers et planification

**Format** : 5 tâches, 100 points, 25 minutes. **Aucun indice.**

```bash
dsoxlab check drill-systemd                  # AlmaLinux (défaut)
dsoxlab check drill-systemd --target ubuntu  # Ubuntu
```

---

### Tâche 1 : un service qui survit (20 pts)

Créez **`labapi.service`**, qui exécute `/usr/local/bin/labapi.sh`. Il doit être
**activé**, **démarré**, et **redémarrer automatiquement, uniquement en cas
d'échec** : pas quand le programme se termine normalement.

### Tâche 2 : un timer hebdomadaire (20 pts)

Créez **`labclean.timer`**, qui déclenche **`labclean.service`** tous les **lundis
à 04:00**. `labclean.service` doit exécuter `/usr/local/bin/labclean.sh`. Le
timer doit être activé et actif.

### Tâche 3 : une tâche cron (20 pts)

Pour l'utilisateur **`opsuser`**, planifiez `/usr/local/bin/labclean.sh` avec
**cron**, **toutes les 15 minutes**.

### Tâche 4 : la bonne cible de démarrage (20 pts)

Ce serveur démarre en **`graphical.target`**, alors qu'il n'a pas d'écran.
Faites en sorte qu'il démarre par défaut en **`multi-user.target`**.

### Tâche 5 : plus jamais (20 pts)

**`labdanger.service`** ne doit plus jamais démarrer, ni à la main, ni par
dépendance. Le désactiver ne suffit pas.

---

## Valider

```bash
dsoxlab check drill-systemd
```
