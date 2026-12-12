# Créer un service systemd

Un programme lancé à la main dans un terminal s'arrête quand il plante, quand
on ferme le terminal ou quand la machine redémarre. Une **unité** systemd
(un fichier `.service`) dit à systemd comment lancer ce programme, quoi faire
s'il meurt, et à quel moment du démarrage le lancer. Ce cours vous fait écrire
une unité pour un petit programme, la démarrer, l'activer au démarrage, la
faire tomber, la faire relever, puis la prouver par un redémarrage.

Page associée : [Services systemd](https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/systemd/services/).

## 🔧 Avant de commencer

Ce cours crée un service `horodateur` sur la machine du lab, puis la
redémarre. Si le lab est déjà lancé, dans l'espace de formation par exemple,
remettez-le à neuf depuis votre poste :

```bash
dsoxlab clean l3-service-create-unit
```

Le terminal reste sur votre poste.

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

L'invite affiche maintenant `alma-rhcsa-1`. Tout ce qui suit se tape **là**,
jamais sur votre poste : un `sudo systemctl reboot` tapé au mauvais endroit
redémarre votre propre machine.

Demandez à systemd s'il connaît un service `horodateur` :

```bash
systemctl status horodateur
```

```text
Unit horodateur.service could not be found.
```

Le nom que vous avez tapé ne porte pas de suffixe. Lequel systemd a-t-il
ajouté ?

**Réponse :** `.service`. Sans suffixe, `systemctl` suppose un service. Les
autres types d'unité (`.timer`, `.target`, `.mount`) se nomment en entier.

## 📚 2. Le programme d'abord

Une unité ne fait que lancer un programme. Si le programme ne se lance pas à
la main, il ne se lancera pas sous systemd non plus. Créez le script avec
`vi` :

```bash
sudo vi /usr/local/bin/horodateur.sh
```

Tapez ce contenu, puis enregistrez et quittez avec `:wq` :

```bash
#!/bin/bash
echo "horodateur demarre, PID $$"
while true; do
  echo "tic $(date +%T)"
  sleep 5
done
```

Lancez-le par son chemin complet :

```bash
/usr/local/bin/horodateur.sh
```

```text
-bash: /usr/local/bin/horodateur.sh: Permission denied
```

Le fichier existe et vous avez le droit de le lire. Que lui manque-t-il ?
Vérifiez avec `ls -l`.

```text
-rw-r--r--. 1 root root 101 Dec 12 17:34 /usr/local/bin/horodateur.sh
```

**Réponse :** le bit d'exécution. Aucun `x` dans `rw-r--r--`. Un fichier créé
par un éditeur n'est jamais exécutable. C'est aussi ce qui arrive à un script
copié depuis un autre poste. Posez les droits `0755` avec `chmod`, vérifiez
avec `ls -l`, puis relancez le script :

```text
-rwxr-xr-x. 1 root root 101 Dec 12 17:34 /usr/local/bin/horodateur.sh
```

```text
horodateur demarre, PID 1972
tic 17:34:30
tic 17:34:35
```

Le programme reste au premier plan et écrit une ligne toutes les cinq
secondes. Arrêtez-le avec `Ctrl+C`.

## 📚 3. Écrire l'unité

Les unités de l'administrateur vivent dans `/etc/systemd/system/`. Celles de
`/usr/lib/systemd/system/` appartiennent aux paquets et sont réécrites à
chaque mise à jour : on n'y touche pas. Créez l'unité :

```bash
sudo vi /etc/systemd/system/horodateur.service
```

```ini
[Unit]
Description=Horodateur de demonstration

[Service]
Type=exec
ExecStart=/usr/local/bin/horodateur.sh

[Install]
WantedBy=multi-user.target
```

Trois sections, trois questions. `[Unit]` dit ce qu'est le service.
`[Service]` dit quel processus lancer et comment systemd sait qu'il a
démarré : avec `Type=exec`, le service est démarré quand le programme a bien
été exécuté. `[Install]` dit à quelle cible le rattacher quand on l'active au
démarrage.

Avant de lancer la commande suivante, prédisez ce qu'elle va répondre sur la
ligne `Active:`.

```bash
systemctl status horodateur
```

```text
○ horodateur.service - Horodateur de demonstration
     Loaded: loaded (/etc/systemd/system/horodateur.service; disabled; preset: disabled)
     Active: inactive (dead)
```

**Réponse :** `inactive (dead)`. Écrire le fichier ne lance rien. La ligne
`Loaded:` dit deux choses : quel fichier systemd a chargé, et `disabled`,
c'est-à-dire pas activé au démarrage.

## 📚 4. Démarrer, puis activer au démarrage

Démarrez le service avec `sudo systemctl start horodateur`, puis posez deux
questions à systemd :

```bash
systemctl is-active horodateur
systemctl is-enabled horodateur
```

```text
active
disabled
```

Le service tourne. Reviendra-t-il au prochain démarrage ?

**Réponse :** non. `start` agit sur maintenant, `enable` sur le prochain
démarrage. Ce sont deux gestes distincts. Activez-le :

```bash
sudo systemctl enable horodateur
```

```text
Created symlink '/etc/systemd/system/multi-user.target.wants/horodateur.service' → '/etc/systemd/system/horodateur.service'.
```

Ce lien **est** l'activation. `enable` lit `WantedBy=multi-user.target` dans
la section `[Install]`, puis crée un lien dans le répertoire `.wants` de
cette cible. Au démarrage, systemd lance tout ce que contient ce répertoire.
Vérifiez le lien avec `ls -l`, puis relancez `systemctl is-enabled
horodateur` : la réponse est maintenant `enabled`.

`sudo systemctl enable --now horodateur` fait les deux gestes d'un coup.

Lisez l'état complet :

```text
● horodateur.service - Horodateur de demonstration
     Loaded: loaded (/etc/systemd/system/horodateur.service; enabled; preset: disabled)
     Active: active (running) since Sat 2026-12-12 17:34:38 UTC; 2s ago
   Main PID: 2073 (horodateur.sh)
     CGroup: /system.slice/horodateur.service
             ├─2073 /bin/bash /usr/local/bin/horodateur.sh
             └─2075 sleep 5

Dec 12 17:34:38 alma-rhcsa-1.lab horodateur.sh[2073]: horodateur demarre, PID 2073
Dec 12 17:34:38 alma-rhcsa-1.lab horodateur.sh[2073]: tic 17:34:38
```

Où sont passées les lignes `tic` que le script écrivait dans le terminal ?

**Réponse :** dans le journal. Un service n'a pas de terminal : systemd envoie
sa sortie au journal, que `status` affiche en bas, et que
`journalctl -u horodateur` affiche en entier.

## 📚 5. Faire tomber le service

Un service qu'on n'a jamais fait tomber n'a rien prouvé. Relevez le numéro de
son processus principal :

```bash
systemctl show -p MainPID --value horodateur
```

```text
2073
```

Tuez ce processus avec `sudo kill -9` suivi du numéro relevé. Attendez deux
secondes, puis demandez l'état avec `systemctl is-active horodateur`.

Avant de regarder : le service est-il revenu ?

```text
failed
```

**Réponse :** non. Par défaut, systemd laisse un service mort à terre.
`systemctl status horodateur` et `sudo journalctl -u horodateur -n 4` disent
pourquoi :

```text
Dec 12 17:34:41 alma-rhcsa-1.lab systemd[1]: horodateur.service: Main process exited, code=killed, status=9/KILL
Dec 12 17:34:41 alma-rhcsa-1.lab systemd[1]: horodateur.service: Failed with result 'signal'.
```

## 📚 6. Le faire relever, et recharger systemd

La directive `Restart=` décide de ce qui se passe quand le processus meurt.
Ouvrez l'unité avec `sudo vi`, puis ajoutez ces deux lignes à la section
`[Service]` :

```ini
Restart=on-failure
RestartSec=2s
```

Demandez ensuite à systemd quelle politique il applique :

```bash
systemctl show -p Restart --value horodateur
```

```text
no
```

Le fichier dit `on-failure`, et systemd répond `no`. Pourquoi ?

**Réponse :** systemd travaille sur une copie de l'unité gardée en mémoire. Il
ne relit pas le fichier tout seul. Rechargez-le avec
`sudo systemctl daemon-reload`, puis posez la même question : la réponse
devient `on-failure`. Oublier ce rechargement, c'est modifier un fichier
« sans effet ».

Redémarrez le service avec `sudo systemctl restart horodateur`, relevez son
`MainPID`, puis tuez-le comme à l'exercice 5. Attendez quatre secondes, puis
relevez à nouveau l'état et le `MainPID` :

```text
active
2536
```

Le numéro a changé : systemd a lancé un nouveau processus. Le journal raconte
la scène, et la ligne à savoir reconnaître est `Scheduled restart job` :

```text
Dec 12 17:34:48 alma-rhcsa-1.lab systemd[1]: horodateur.service: Scheduled restart job, restart counter is at 1.
Dec 12 17:34:48 alma-rhcsa-1.lab systemd[1]: Started horodateur.service - Horodateur de demonstration.
```

`systemctl show -p NRestarts --value horodateur` compte ces relances. Il
répond `1` ici.

`on-failure` relance après un code de sortie non nul, un signal ou un délai
dépassé. `always` relance aussi après une sortie normale, ce qui cache un
programme qui s'arrête de lui-même pour une bonne raison.

## 📚 7. Changer un réglage sans toucher au fichier

Pour changer un seul réglage, on ne réécrit pas l'unité : on ajoute un
**drop-in**, un petit fichier qui ne contient que les lignes à changer.
C'est la seule façon propre de modifier une unité fournie par un paquet.
`systemctl edit` le crée pour vous :

```bash
sudo systemctl edit horodateur
```

L'éditeur s'ouvre sur un fichier presque vide. Entre les deux lignes de
commentaire indiquées en haut, tapez :

```ini
[Service]
RestartSec=10s
```

Enregistrez et quittez. `systemctl edit` fait lui-même le `daemon-reload`.
Affichez l'unité telle que systemd la voit :

```bash
systemctl cat horodateur
```

```text
# /etc/systemd/system/horodateur.service
[Unit]
Description=Horodateur de demonstration

[Service]
Type=exec
ExecStart=/usr/local/bin/horodateur.sh
Restart=on-failure
RestartSec=2s

[Install]
WantedBy=multi-user.target

# /etc/systemd/system/horodateur.service.d/override.conf
[Service]
RestartSec=10s
```

Le fichier principal dit `2s`, le drop-in dit `10s`. Lequel gagne ? Vérifiez
avec `systemctl show -p RestartUSec --value horodateur`.

**Réponse :** le drop-in. La commande répond `10s`. systemd lit le fichier
principal, puis les drop-ins par-dessus. `systemctl status horodateur` le
signale sur une ligne `Drop-In:`.

## 📚 8. Lire une panne au démarrage

Retirez le bit d'exécution du script avec `sudo chmod 0644`, puis redémarrez
le service :

```bash
sudo systemctl restart horodateur
```

```text
Job for horodateur.service failed because the control process exited with error code.
See "systemctl status horodateur.service" and "journalctl -xeu horodateur.service" for details.
```

Lisez la ligne `Process:` de `systemctl status horodateur` :

```text
     Active: activating (auto-restart) (Result: exit-code) since Sat 2026-12-12 17:34:54 UTC; 584ms ago
    Process: 2815 ExecStart=/usr/local/bin/horodateur.sh (code=exited, status=203/EXEC)
```

Le code `203/EXEC` veut dire que systemd n'a pas pu exécuter le programme :
fichier absent, sans bit d'exécution, ou faute de frappe dans le chemin.
C'est la panne la plus fréquente. `activating (auto-restart)` montre que
`Restart=on-failure` réessaie, toutes les dix secondes maintenant, sans plus
de succès.

`systemd-analyze verify` lit une unité comme systemd, et trouve ce genre de
faute avant le premier démarrage :

```bash
sudo systemd-analyze verify /etc/systemd/system/horodateur.service
```

```text
horodateur.service: Command /usr/local/bin/horodateur.sh is not executable: Permission denied
```

Rendez le script exécutable à nouveau, relancez la vérification, puis
redémarrez le service. Que répond `systemd-analyze verify` sur une unité
saine ?

**Réponse :** rien, avec le code de retour `0`. Le service redevient
`active`.

## 📚 9. Prouver par un redémarrage

`enabled` est une promesse. Seul un redémarrage la tient ou non :

```bash
sudo systemctl reboot
```

La session SSH se coupe. Attendez une quinzaine de secondes, puis
reconnectez-vous depuis votre poste avec `dsoxlab ssh alma-rhcsa-1`.

Qui a démarré le service cette fois, vous ou le démarrage ? Lisez
`systemctl status horodateur` et `uptime` :

```text
     Active: active (running) since Sat 2026-12-12 17:35:09 UTC; 8s ago
   Main PID: 729 (horodateur.sh)
```

```text
 17:35:18 up 0 min,  1 user,  load average: 0.29, 0.06, 0.02
```

**Réponse :** le démarrage. La machine tourne depuis moins d'une minute, et le
service est actif depuis huit secondes, sans que personne l'ait lancé. Son
petit numéro de processus le confirme : il a été lancé tôt pendant le
démarrage.

Retirez maintenant le service. Supprimer le fichier ne suffit pas : le lien
d'activation survit. Dans l'ordre :

```bash
sudo systemctl disable --now horodateur
sudo rm -r /etc/systemd/system/horodateur.service.d
sudo rm /etc/systemd/system/horodateur.service /usr/local/bin/horodateur.sh
sudo systemctl daemon-reload
```

```text
Removed '/etc/systemd/system/multi-user.target.wants/horodateur.service'.
```

`systemctl status horodateur` répond de nouveau
`Unit horodateur.service could not be found.`

Revenez sur votre poste, puis préparez le challenge :

```bash
exit
dsoxlab run l3-service-create-unit
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l3-service-create-unit`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| Une modification de l'unité reste sans effet | systemd garde son ancienne copie | `sudo systemctl daemon-reload`, puis `restart` |
| `failed` avec `status=203/EXEC` | programme absent ou sans bit d'exécution | `ls -l` sur le chemin d'`ExecStart=` |
| `enable` ne crée aucun lien, `is-enabled` répond `static` | pas de section `[Install]` | ajoutez `WantedBy=multi-user.target`, rechargez, réactivez |
| Le service reste à terre après un crash | pas de `Restart=` | ajoutez `Restart=on-failure` dans `[Service]` |
| Le service tourne mais disparaît au redémarrage | jamais activé | `systemctl enable`, puis `is-enabled` |
| `dsoxlab ssh` refusé juste après un redémarrage | la machine n'a pas fini de démarrer | attendez quelques secondes, puis recommencez |
