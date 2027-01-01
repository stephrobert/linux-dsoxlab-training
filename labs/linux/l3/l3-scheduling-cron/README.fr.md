# Planifier une tâche avec cron

cron lance des commandes à heure fixe, sans personne devant l'écran. Le démon
`crond` lit ses tables, et lance chaque minute les lignes dont l'horaire
correspond. Écrire la ligne ne suffit pas : il faut aussi que crond lise le
fichier, que la commande marche avec le peu d'environnement que cron lui
donne, et que crond redémarre avec la machine.

Le cours travaille avec le compte `veille` et le script
`/usr/local/sbin/inventaire`, que la préparation du lab a posés. Le challenge
porte sur le compte `rapport` et le script `report.sh` : n'y touchez pas
pendant le cours.

Page associée : [Planifier des tâches avec cron](https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/planification/cron/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l3-scheduling-cron
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Relevez d'abord le nom de votre poste :

```bash
hostname
```

Entrez ensuite sur la machine du lab, puis relevez son nom :

```bash
dsoxlab ssh alma-rhcsa-1
hostname
```

```text
alma-rhcsa-1.lab
```

L'invite affiche maintenant `alma-rhcsa-1`. Tout ce qui suit se tape **là**.

## 📚 2. Le démon d'abord

Sans `crond`, une table parfaite ne lance rien. Deux questions se posent :
tourne-t-il maintenant, et redémarrera-t-il avec la machine ?

```bash
systemctl is-active crond
systemctl is-enabled crond
```

```text
active
disabled
```

`active` : crond tourne en ce moment. `disabled` : il ne démarrera pas au
prochain boot. Sur cette machine, les tâches partiraient donc jusqu'au premier
redémarrage, puis plus aucune.

Activez crond au démarrage, puis relisez les deux états :

```bash
sudo systemctl enable crond
systemctl is-enabled crond
systemctl is-active crond
```

```text
Created symlink '/etc/systemd/system/multi-user.target.wants/crond.service' → '/usr/lib/systemd/system/crond.service'.
enabled
active
```

`enable` pose un lien dans `multi-user.target.wants/`. C'est ce lien que
systemd suit au démarrage. `enable` ne démarre pas le service : sur un crond
arrêté, `is-active` répondrait encore `inactive`. Pour démarrer et activer d'un
coup, ajoutez `--now` : `sudo systemctl enable --now crond`.

## 📚 3. Lire une ligne cron

Une ligne commence par cinq champs de temps, puis vient la commande :

| Champ | Valeurs | Exemple `30 6 * * 1-5` |
|---|---|---|
| minute | 0 à 59 | `30` |
| heure | 0 à 23 | `6` |
| jour du mois | 1 à 31 | `*` : tous |
| mois | 1 à 12 | `*` : tous |
| jour de la semaine | 0 à 7 (0 et 7 : dimanche) | `1-5` : du lundi au vendredi |

`*` veut dire « toutes les valeurs ». Dans le champ des minutes, `*/10` veut
dire « toutes les dix minutes ». L'exemple se lit : à 06:30, du lundi au
vendredi.

À vous : écrivez les cinq champs pour « chaque samedi à 04:15 », puis pour
« toutes les 10 minutes ».

**Réponse :**

```text
15 4 * * 6
*/10 * * * *
```

La commande `crontab`, qui installe la table d'un compte, vérifie la syntaxe
avant d'installer. Donnez-lui une ligne à quatre champs de temps :

```bash
echo "* * * * /bin/true" | crontab -
```

```text
"-":1: bad day-of-week
Invalid crontab file, can't install.
```

Il manque un champ : `/bin/true` est lu comme le jour de la semaine. Prédisez
la réponse pour `0 25 * * * /bin/true`.

**Réponse :**

```text
"-":1: bad hour
Invalid crontab file, can't install.
```

Une ligne cron se range à deux endroits, et sa forme change de l'un à l'autre :

| Où | Qui l'écrit | Champs avant la commande |
|---|---|---|
| table d'un compte (`crontab -e`, fichier sous `/var/spool/cron/`) | le compte lui-même | 5 champs de temps |
| fichier de `/etc/cron.d/` | root | 5 champs de temps, **puis le compte** qui lance la commande |

Un fichier de `/etc/cron.d` dit donc lui-même sous quel compte tourne chaque
ligne. C'est ce qu'on utilise pour une tâche système. Le compte `veille` n'a
pas de table à lui :

```bash
sudo crontab -l -u veille
```

```text
no crontab for veille
```

## 📚 4. Le script du cours

Lisez le script, et l'outil qu'il appelle :

```bash
cat /usr/local/sbin/inventaire
cat /usr/local/sbin/horodatage
```

```text
#!/bin/bash
echo "$(horodatage) inventaire lancé" >> /var/tmp/atelier/battement.log
```

```text
#!/bin/bash
date +%H:%M:%S
```

Lancez-le en tant que `veille`, avec sa session de connexion (`-i`), puis lisez
le fichier qu'il remplit :

```bash
sudo -iu veille /usr/local/sbin/inventaire
cat /var/tmp/atelier/battement.log
```

```text
10:34:07 inventaire lancé
```

L'heure sera la vôtre. À la main, le script marche. Videz le fichier avant de
passer à cron :

```bash
sudo rm /var/tmp/atelier/battement.log
```

## 📚 5. Planifier dans /etc/cron.d

Créez un fichier qui lance le script **chaque minute**, en tant que `veille`.
Chaque minute, c'est seulement le temps de vérifier : on remet le vrai horaire
une fois la preuve faite.

```bash
echo '* * * * * veille /usr/local/sbin/inventaire' | sudo tee /etc/cron.d/atelier
stat -c '%a %U:%G %n' /etc/cron.d/atelier
```

```text
* * * * * veille /usr/local/sbin/inventaire
```

```text
644 root:root /etc/cron.d/atelier
```

Attendez deux minutes. Prédisez ce que contiendra
`/var/tmp/atelier/battement.log`.

```bash
cat /var/tmp/atelier/battement.log
```

**Réponse :**

```text
 inventaire lancé
 inventaire lancé
```

La tâche est bien partie deux fois, mais l'heure manque. Le journal de crond
dit pourquoi :

```bash
sudo journalctl _COMM=crond -n 3 -o cat
```

```text
(veille) CMD (/usr/local/sbin/inventaire)
(veille) CMDOUT (/usr/local/sbin/inventaire: line 2: horodatage: command not found)
(veille) CMDEND (/usr/local/sbin/inventaire)
```

`CMD` : crond a lancé la commande. `CMDOUT` : ce qu'elle a écrit à l'écran, que
personne ne lit. `CMDEND` : elle est finie. Le script s'est exécuté, mais
`horodatage` est introuvable.

Le filtre compte. `journalctl -u crond` ne montre que les messages du démon
lui-même, comme `RELOAD` ; aucune ligne `CMD` n'y apparaît. Utilisez
`_COMM=crond`, ou le fichier `/var/log/cron`, qui contient les mêmes lignes.

## 📚 6. L'environnement de cron

Faites écrire son environnement par cron lui-même :

```bash
echo '* * * * * veille /usr/bin/env > /var/tmp/atelier/env-cron.txt' | sudo tee /etc/cron.d/atelier-env
```

Une minute plus tard, extrait :

```bash
cat /var/tmp/atelier/env-cron.txt
```

```text
SHELL=/bin/sh
HOME=/home/veille
USER=veille
PATH=/usr/bin:/bin:/usr/sbin:/sbin
```

Comparez avec le `PATH` de la session de connexion de `veille` :

```bash
sudo -iu veille printenv PATH
```

```text
/home/veille/.local/bin:/home/veille/bin:/sbin:/bin:/usr/sbin:/usr/bin:/usr/local/sbin
```

Le `PATH` de cron n'a ni `/usr/local/sbin` ni `/usr/local/bin`, là où se rangent
justement les scripts maison. À la main, `horodatage` était trouvé ; sous cron,
non. Retirez le fichier de test :

```bash
sudo rm /etc/cron.d/atelier-env
```

Attendre une minute à chaque essai coûte cher. On peut lancer la commande
**comme cron la lancera** : `env -i` part d'un environnement vide, et on ne lui
donne que le `PATH` de cron.

```bash
sudo -u veille env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin /bin/sh -c /usr/local/sbin/inventaire
```

```text
/usr/local/sbin/inventaire: line 2: horodatage: command not found
```

Même erreur que dans le journal, sans attendre. À vous : prédisez ce que donne
la même commande avec le nom seul, `inventaire`, à la place du chemin complet.

**Réponse :**

```text
/bin/sh: line 1: inventaire: command not found
```

Première règle : dans une ligne cron, la commande s'écrit avec son **chemin
complet**. Ici, ça ne suffit pas, puisque c'est le script qui appelle
`horodatage` sans chemin. Quand on ne peut pas modifier le script, on donne un
`PATH` au fichier cron, sur une ligne à lui, en tête :

```text
PATH=/usr/local/sbin:/usr/bin:/bin
* * * * * veille /usr/local/sbin/inventaire
```

À vous : vérifiez d'abord, avec `env -i`, que ce `PATH` suffit, puis réécrivez
`/etc/cron.d/atelier` avec ces deux lignes.

**Réponse :**

```bash
sudo -u veille env -i PATH=/usr/local/sbin:/usr/bin:/bin /bin/sh -c /usr/local/sbin/inventaire
echo $?
printf 'PATH=/usr/local/sbin:/usr/bin:/bin\n* * * * * veille /usr/local/sbin/inventaire\n' | sudo tee /etc/cron.d/atelier
```

La commande de test n'affiche rien et rend `0`. Une minute plus tard :

```bash
tail -3 /var/tmp/atelier/battement.log
sudo journalctl _COMM=crond -n 3 -o cat
```

```text
 inventaire lancé
10:37:06 inventaire lancé
10:38:02 inventaire lancé
```

```text
(*system*) RELOAD (/etc/cron.d/atelier)
(veille) CMD (/usr/local/sbin/inventaire)
(veille) CMDEND (/usr/local/sbin/inventaire)
```

La ligne de 10:37:06 vient de votre test, celle de 10:38:02 de cron. Plus de
`CMDOUT` : le script n'écrit plus d'erreur. `RELOAD` montre que crond a vu
le fichier changer, sans redémarrage.

## 📚 7. Les fichiers que crond refuse

Un geste courant consiste à rendre exécutable tout ce qu'on écrit. Faites-le
sur le fichier cron, puis prédisez ce que devient la tâche :

```bash
sudo chmod 755 /etc/cron.d/atelier
```

Attendez deux minutes, puis :

```bash
tail -2 /var/tmp/atelier/battement.log
sudo journalctl _COMM=crond --since "-3min" -o cat
```

**Réponse :** le fichier `battement.log` ne grandit plus, et le journal dit
pourquoi. Extrait :

```text
(root) BAD FILE MODE (/etc/cron.d/atelier)
```

crond ignore un fichier de `/etc/cron.d` que d'autres que root pourraient
modifier, ou qui est exécutable. Ce message-là apparaît aussi avec
`journalctl -u crond`. Voici ce que crond fait de chaque cas, essayé un par un :

| Fichier de `/etc/cron.d` | Résultat |
|---|---|
| propriétaire root, droits `644`, `640`, `600` ou `444` | lu et exécuté |
| droits `664`, `646`, `744` ou `755` | ignoré, `BAD FILE MODE` |
| propriétaire autre que root, droits `644` | ignoré, `WRONG FILE OWNER` |

À vous : rendez au fichier des droits que crond accepte, et vérifiez que la
tâche repart.

**Réponse :**

```bash
sudo chmod 644 /etc/cron.d/atelier
```

Deux minutes plus tard, `battement.log` a deux lignes de plus, et le journal
montre de nouveau des paires `CMD` et `CMDEND`.

## 📚 8. Le signe % dans une ligne cron

Dans une ligne cron, `%` veut dire « fin de la commande ». Ce qui suit part sur
l'entrée standard. Comparez ces deux lignes, à poser dans
`/etc/cron.d/atelier-date`.

Ouvrez le fichier avec `sudo vi /etc/cron.d/atelier-date` et écrivez-y ces deux
lignes. N'utilisez pas `printf` ici : il interprète lui aussi le signe `%`.

```text
* * * * * veille /bin/date +%F >> /var/tmp/atelier/brut.log
* * * * * veille /bin/date +\%F >> /var/tmp/atelier/echappe.log
```

Une minute plus tard, extrait du journal :

```text
(veille) CMD (/bin/date +%F >> /var/tmp/atelier/echappe.log)
(veille) CMD (/bin/date +)
```

La première commande est coupée au `%` : la redirection a disparu avec, et
`brut.log` n'est jamais créé. La seconde, écrite `\%`, remplit `echappe.log`
avec la date du jour. Dans un fichier cron, écrivez **tous** les `%` en `\%`.

## 📚 9. Nettoyer et ouvrir le challenge

Retirez les fichiers cron du cours, puis vérifiez qu'il ne reste que celui du
système :

```bash
sudo rm -f /etc/cron.d/atelier /etc/cron.d/atelier-date
ls /etc/cron.d/
sudo rm /var/tmp/atelier/*
```

```text
0hourly
```

Une tâche oubliée qui tourne chaque minute est un mauvais héritage pour un
serveur : ne sautez pas cette vérification.

Revenez sur votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l3-scheduling-cron
dsoxlab run l3-scheduling-cron
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l3-scheduling-cron`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| aucune ligne `CMD` dans le journal | crond arrêté, ou fichier ignoré | `systemctl is-active crond`, puis cherchez `BAD FILE MODE` dans le journal |
| `journalctl -u crond` ne montre aucun `CMD` | mauvais filtre | `journalctl _COMM=crond`, ou `/var/log/cron` |
| `Invalid crontab file, can't install.` | moins de cinq champs de temps, ou une valeur hors bornes | relisez les cinq champs |
| `command not found` dans une ligne `CMDOUT` | le `PATH` de cron est réduit | chemin complet dans la ligne, ou une ligne `PATH=` en tête du fichier |
| la tâche marche à la main, pas sous cron | environnement différent | testez avec `env -i` et le `PATH` de cron |
| la commande est coupée dans `CMD (...)` | un `%` non échappé | écrivez `\%` |
| `BAD FILE MODE` ou `WRONG FILE OWNER` | droits ou propriétaire du fichier cron | `chown root:root` et `chmod 644` |
| plus rien après un redémarrage | crond n'est pas activé au démarrage | `sudo systemctl enable --now crond` |
