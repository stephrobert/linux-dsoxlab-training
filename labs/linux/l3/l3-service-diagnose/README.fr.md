# Diagnostiquer un service systemd qui redémarre en boucle

Un service dont le programme s'arrête dès son lancement, et que la directive
`Restart=` relance, tourne en rond : il démarre, s'arrête, redémarre. Le
dépannage suit toujours le même ordre : lire l'état, lire le journal, trouver
le premier message d'erreur, corriger, puis vérifier que le service tourne et
qu'il démarrera avec la machine.

Le cours se joue sur un service d'exercice, `releve-metriques`. Le challenge
porte sur un autre service : n'y touchez pas pendant le cours.

Page associée : [Dépanner un service Linux qui ne démarre pas avec systemd](https://www.stephane-robert.info/docs/admin-serveurs/linux/depanner/service-ne-demarre-pas/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace d'apprentissage (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l3-service-diagnose
```

Le lab tourne sur AlmaLinux par défaut. Pour Ubuntu, ajoutez
`--target ubuntu`. Le terminal reste sur votre poste : ouvrez une session
sur la machine du lab.

```bash
dsoxlab ssh alma-rhcsa-1
```

Sur Ubuntu, la machine s'appelle `ubuntu-lfcs-1`. Toutes les commandes du
cours se tapent dans cette session.

## 📚 1. Démarrer et lire l'état

Le lab a installé le service `releve-metriques`, sans le démarrer.

**Exercice 1.** Démarrez-le :

```bash
sudo systemctl start releve-metriques
```

La commande ne répond rien. Avant d'aller plus loin, notez votre réponse :
le service tourne-t-il ? Puis lisez son état :

```bash
systemctl status releve-metriques
```

<details>
<summary>Réponse</summary>

```text
● releve-metriques.service - Releve de metriques (exercices du cours)
     Loaded: loaded (/etc/systemd/system/releve-metriques.service; disabled; preset: disabled)
     Active: activating (auto-restart) (Result: exit-code) since …
    Process: 12584 ExecStart=/usr/local/sbin/releve-metriques (code=exited, status=203/EXEC)
   Main PID: 12584 (code=exited, status=203/EXEC)
```

Non, il ne tourne pas. `start` ne signale pas l'échec : il rend la main dès
que systemd a lancé le démarrage. Trois éléments de la ligne `Active:` et des
suivantes le disent :

- `activating (auto-restart)` : le programme s'est arrêté, et systemd attend
  avant de le relancer ;
- `Result: exit-code` : le programme est sorti avec un code d'erreur ;
- `status=203/EXEC` : c'est ce code.

Sur Ubuntu, la ligne `Loaded:` se termine par `preset: enabled`. Le preset
est le réglage par défaut de la distribution, pas l'état du service.

</details>

**Exercice 2.** Attendez une dizaine de secondes et relancez
`systemctl status releve-metriques`. Qu'est-ce qui a changé ?

<details>
<summary>Réponse</summary>

```text
× releve-metriques.service - Releve de metriques (exercices du cours)
     Active: failed (Result: exit-code) since …
```

```text
releve-metriques.service: Scheduled restart job, restart counter is at 5.
releve-metriques.service: Start request repeated too quickly.
releve-metriques.service: Failed with result 'exit-code'.
Failed to start releve-metriques.service - Releve de metriques (exercices du cours).
```

Le service est passé en `failed`, et systemd ne le relance plus. Par défaut,
il accepte 5 démarrages en 10 secondes. Au-delà, il abandonne et l'écrit :
`Start request repeated too quickly`.

Ces lignes décrivent la fin de la boucle. Elles ne disent rien de sa cause.

</details>

## 📚 2. Trouver le premier message

La cause est au début du journal, pas à la fin. `journalctl -u` affiche les
lignes d'un seul service, et `-b` se limite au démarrage en cours de la
machine :

```bash
sudo journalctl -u releve-metriques -b --no-pager | head -20
```

**Exercice 3.** Lisez les premières lignes. Le code `203/EXEC` est-il
produit par le programme, ou par systemd ?

<details>
<summary>Réponse</summary>

Sur AlmaLinux, le journal nomme la cause :

```text
releve-metriques.service: Unable to locate executable '/usr/local/sbin/releve-metriques': Permission denied
releve-metriques.service: Failed at step EXEC spawning /usr/local/sbin/releve-metriques: Permission denied
releve-metriques.service: Main process exited, code=exited, status=203/EXEC
```

Sur Ubuntu 24.04, seule la ligne `status=203/EXEC` apparaît.

Les codes à partir de 200 viennent de systemd : il n'a pas réussi à lancer
le programme. Le programme lui-même n'a jamais tourné. `EXEC` désigne
l'étape qui a échoué, celle du lancement du fichier nommé par `ExecStart=`.

</details>

**Exercice 4.** Trouvez pourquoi systemd ne peut pas lancer le programme,
et corrigez. Le chemin du programme est dans la ligne `Process:` du statut.

<details>
<summary>Aide</summary>

Regardez les droits du fichier :

```bash
ls -l /usr/local/sbin/releve-metriques
```

</details>

<details>
<summary>Réponse</summary>

```text
-rw-r--r--. 1 root root 521 … /usr/local/sbin/releve-metriques
```

Aucun `x` : le fichier n'est pas exécutable. C'est le `Permission denied`
d'AlmaLinux. Un chemin faux donnerait le même code `203/EXEC`, avec
`No such file or directory` à la place.

```bash
sudo chmod 755 /usr/local/sbin/releve-metriques
```

</details>

## 📚 3. Relancer un service qui a abandonné

**Exercice 5.** Le service est en `failed` depuis l'exercice 2. Avant de
taper la commande, notez votre réponse : systemd va-t-il accepter de le
relancer, et le service va-t-il tourner ?

```bash
sudo systemctl restart releve-metriques
systemctl status releve-metriques
```

<details>
<summary>Réponse</summary>

`restart` ne répond rien : il est accepté. Le service ne tourne pas pour
autant :

```text
     Active: activating (auto-restart) (Result: exit-code) since …
    Process: 7032 ExecStart=/usr/local/sbin/releve-metriques (code=exited, status=78)
```

Le code a changé : ce n'est plus `203`. Le `chmod` a bien réglé la première
panne, et le programme démarre. Mais il s'arrête encore, et quelques
secondes plus tard le service repasse en `failed`.

</details>

La limite de 5 démarrages vaut pour une fenêtre de 10 secondes. Pendant ces
10 secondes, systemd refuse tout nouveau démarrage. Pour le voir, tapez
`sudo systemctl start releve-metriques` dès que le service repasse en
`failed` :

```text
Job for releve-metriques.service failed because the control process exited with error code.
See "systemctl status releve-metriques.service" and "journalctl -xeu releve-metriques.service" for details.
```

Le journal dit pourquoi : `Start request repeated too quickly`. Le refus ne
dure que quelques secondes : le même `start` est accepté une fois la fenêtre
passée. `sudo systemctl reset-failed releve-metriques` remet les compteurs à
zéro sans attendre.

## 📚 4. Compter les relances

`systemctl show` donne une valeur précise au lieu de tout le statut.
`NRestarts` compte les relances faites par systemd.

**Exercice 6.** Relancez le service, puis tapez trois fois la commande
`systemctl show`, à quelques secondes d'écart :

```bash
sudo systemctl restart releve-metriques
systemctl show releve-metriques -p NRestarts -p ActiveState -p SubState
```

Le service est-il réparé ?

<details>
<summary>Réponse</summary>

```text
NRestarts=0
ActiveState=activating
SubState=auto-restart
```

```text
NRestarts=2
ActiveState=activating
SubState=auto-restart
```

```text
NRestarts=5
ActiveState=failed
SubState=failed
```

Non. Le compteur monte, puis le service repasse en `failed`. Un service qui
ne redémarre plus n'est pas forcément réparé : il peut avoir abandonné.

</details>

**Exercice 7.** La boucle a changé de cause. Trouvez le nouveau premier
message d'erreur, et dites qui l'a écrit : systemd ou le programme.

<details>
<summary>Aide</summary>

Le journal contient maintenant une ligne qui ne commence pas par
`releve-metriques.service:`.

</details>

<details>
<summary>Réponse</summary>

```text
    Process: 14485 ExecStart=/usr/local/sbin/releve-metriques (code=exited, status=78)
```

```text
erreur: fichier de configuration illisible: /etc/releve-metriques.conf
```

Le code `78` est inférieur à 200 : le programme a bien démarré, puis s'est
arrêté lui-même. La ligne d'erreur est la sienne, elle ne porte pas le
préfixe `releve-metriques.service:` des messages de systemd. Cette fois, la
cause est dans ce que le programme attend, pas dans l'unité.

</details>

## 📚 5. Corriger la configuration

Le message nomme le fichier, mais pas son contenu. Le programme est un
script : lisez-le.

```bash
cat /usr/local/sbin/releve-metriques
```

**Exercice 8.** Créez le fichier de configuration attendu, avec un intervalle
de 30 secondes. Ouvrez-le avec un éditeur, par exemple `sudo vi`. Puis
relancez le service et vérifiez qu'il tourne.

<details>
<summary>Réponse</summary>

Le script lit la clé `intervalle` et refuse une valeur non numérique. Le
fichier contient une seule ligne :

```text
intervalle=30
```

```bash
sudo systemctl restart releve-metriques
systemctl is-active releve-metriques
```

```text
active
```

Le programme écrit sa première ligne normale dans le journal :

```text
releve toutes les 30 s
```

Regardez aussi le fichier créé :

```bash
ls -l /etc/releve-metriques.conf
```

```text
-rw-r--r--. 1 root root 14 … /etc/releve-metriques.conf
```

Un fichier créé par root avec `sudo` appartient à root, en mode `644` :
tout le monde peut le lire, seul root peut le modifier. C'est ce qu'on
attend d'une configuration système. Un `chmod 777` laisserait n'importe quel
compte changer le comportement du service.

</details>

Ici, `restart` était nécessaire, parce que le service était en `failed`.
Tant qu'un service est en `activating (auto-restart)`, systemd le relance
seul après la pause fixée par `RestartSec=` : une fois la cause corrigée, il
repart sans rien taper. `restart` évite seulement d'attendre.

## 📚 6. Actif n'est pas activé

**Exercice 9.** Le service tourne. Démarrera-t-il après un redémarrage de la
machine ? Notez votre réponse, puis vérifiez :

```bash
systemctl is-enabled releve-metriques
```

<details>
<summary>Réponse</summary>

```text
disabled
```

Non. `is-active` décrit l'instant présent, `is-enabled` le prochain
démarrage de la machine. `enable` crée le lien qui manque :

```bash
sudo systemctl enable releve-metriques
```

```text
Created symlink '/etc/systemd/system/multi-user.target.wants/releve-metriques.service' → '/etc/systemd/system/releve-metriques.service'.
```

La ligne `Loaded:` du statut affiche maintenant `enabled`.
`sudo systemctl enable --now <service>` active et démarre en une seule
commande.

</details>

## 📚 7. Les autres codes de systemd

Quand systemd échoue avant de lancer le programme, le nom de l'étape désigne
la directive de l'unité à vérifier. Relevés sur le même service, avec une
unité modifiée :

| Code | Message du journal | Directive à vérifier |
|---|---|---|
| `203/EXEC` | `Failed at step EXEC … Permission denied` | droits du fichier d'`ExecStart=` |
| `203/EXEC` | `Failed at step EXEC … No such file or directory` | chemin d'`ExecStart=` |
| `200/CHDIR` | `Failed at step CHDIR … No such file or directory` | `WorkingDirectory=` |
| `217/USER` | `Failed at step USER … No such process` | `User=` |

Sur Ubuntu 24.04, seule la ligne `status=…` apparaît dans le journal : le
code suffit à choisir la directive.

Le journal n'est pas toujours gardé après un redémarrage. Sur AlmaLinux,
`/var/log/journal` n'existe pas : le journal vit en mémoire, et un
redémarrage efface les messages. Lisez le journal avant de redémarrer la
machine.

## 📚 8. Remettre le service au départ

Arrêtez et désactivez le service, puis défaites les deux corrections :

```bash
sudo systemctl disable --now releve-metriques
sudo rm /etc/releve-metriques.conf
sudo chmod 644 /usr/local/sbin/releve-metriques
```

Le service est revenu à son état du début : installé, arrêté, avec ses deux
pannes. `dsoxlab reset l3-service-diagnose` fait la même chose, mais remet
aussi le challenge au départ.

Tapez `exit` pour quitter la machine du lab.

## 🎯 Le challenge

Vous savez lire l'état, trouver le premier message, distinguer un code de
systemd d'un code du programme, et rendre un service durable. Ouvrez la
mission :

```bash
dsoxlab challenge l3-service-diagnose
```

## Dépannage

| Symptôme | Cause probable | Vérification |
|---|---|---|
| `Active: activating (auto-restart)` | le programme s'arrête, systemd le relance | premières lignes de `journalctl -u <service> -b` |
| `Start request repeated too quickly` | la limite de 5 démarrages en 10 s est atteinte | `sudo systemctl reset-failed <service>` |
| `start` ou `restart` répond `Job for … failed` dans les secondes qui suivent l'échec | la fenêtre de 10 s de la limite n'est pas passée | attendre quelques secondes, ou `sudo systemctl reset-failed <service>` |
| code inférieur à 200 | le programme s'est arrêté lui-même | ses propres lignes dans le journal |
| code à partir de 200 | systemd n'a pas pu lancer le programme | l'étape nommée (`EXEC`, `CHDIR`, `USER`) |
| `journalctl` répond `Hint: You are currently not seeing messages from other users and the system.` | le compte n'a pas le droit de lire le journal système | relancer avec `sudo` |
| l'unité modifiée ne change rien | `daemon-reload` oublié | `sudo systemctl daemon-reload` |
