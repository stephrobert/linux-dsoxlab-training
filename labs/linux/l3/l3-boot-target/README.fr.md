# La cible de démarrage par défaut

systemd démarre le système dans une **cible** (target), c'est-à-dire un
ensemble d'unités à activer. Deux réglages cohabitent : la cible du **prochain
démarrage**, écrite sur le disque, et la cible **en cours**, celle qui tourne
maintenant. Ce cours vous fait lire les deux, changer la première, basculer la
seconde, puis prouver le réglage par un redémarrage.

Page associée : [Démarrage et redémarrage](https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/demarrage-reboot/).

## 🔧 Avant de commencer

Ce cours change la cible de démarrage de la machine du lab, puis la
redémarre. Il part d'une machine en `multi-user.target`. Si le lab est déjà
lancé, dans l'espace de formation par exemple, remettez-le dans cet état
depuis votre poste :

```bash
dsoxlab clean l3-boot-target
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
jamais sur votre poste : une commande `sudo systemctl reboot` tapée au mauvais
endroit redémarre votre propre machine.

Lisez la cible du prochain démarrage, puis demandez si la cible graphique
tourne :

```bash
systemctl get-default
systemctl is-active graphical.target
```

```text
multi-user.target
inactive
```

La machine tourne-t-elle dans sa cible par défaut ?

**Réponse :** oui, ici les deux réglages disent la même chose. Ils peuvent
différer : un changement de cible par défaut ne s'applique qu'au prochain
démarrage, et une bascule à chaud ne touche pas la cible par défaut. Les
exercices 4 et 5 le montrent.

## 📚 2. Les runlevels ne sont que des liens

Les **runlevels** viennent de SysVinit : des niveaux numérotés de `0` à `6`.
systemd ne s'en sert plus, mais il garde une couche de compatibilité. Listez
les fichiers `runlevel*.target` :

```bash
ls -l /usr/lib/systemd/system/runlevel*.target
```

La fin de chaque ligne dit vers quoi pointe le lien :

```text
runlevel0.target -> poweroff.target
runlevel1.target -> rescue.target
runlevel2.target -> multi-user.target
runlevel3.target -> multi-user.target
runlevel4.target -> multi-user.target
runlevel5.target -> graphical.target
runlevel6.target -> reboot.target
```

Combien de cibles différentes se cachent derrière ces sept liens ?

**Réponse :** cinq. Les niveaux `2`, `3` et `4` tombent tous sur
`multi-user.target` : la correspondance est historique, elle n'est pas
un pour un.

La commande `runlevel` répond encore. Elle affiche deux valeurs, le niveau
**précédent** puis le niveau **courant** :

```bash
runlevel
```

```text
N 3
```

`N` veut dire « aucun niveau précédent depuis le démarrage ». Ne raisonnez pas
sur ce chiffre : c'est une traduction approximative de l'état de systemd, pas
la source de vérité.

## 📚 3. La cible par défaut est un lien

`systemctl get-default` lit un lien : `/etc/systemd/system/default.target`.
Avant de l'afficher, prédisez vers quel fichier il pointe.

```bash
ls -l /etc/systemd/system/default.target
```

La fin de la ligne :

```text
/etc/systemd/system/default.target -> /usr/lib/systemd/system/multi-user.target
```

Retrouvez la même réponse avec `readlink`, qui affiche la cible d'un lien.
Cherchez dans `readlink --help` l'option qui suit les liens jusqu'au fichier
final, puis lancez-la sur `default.target`.

**Réponse :** l'option `-f`. `readlink -f /etc/systemd/system/default.target`
affiche `/usr/lib/systemd/system/multi-user.target`. `get-default` ne fait rien
d'autre que lire ce lien.

## 📚 4. Changer la cible par défaut

Vous voulez que la machine démarre en mode graphique. Tapez cette commande,
avec une faute volontaire dans le nom :

```bash
sudo systemctl set-default graphic.target
```

```text
Failed to set default target: Unit graphic.target does not exist
```

Rien n'a été modifié. Trouvez le nom exact dans la liste des cibles connues,
qui est longue : cherchez la ligne qui commence par `graphical`.

```bash
systemctl list-unit-files --type=target
```

**Réponse :** `graphical.target`. Posez-la, puis relancez exactement la même
commande :

```bash
sudo systemctl set-default graphical.target
sudo systemctl set-default graphical.target
```

```text
Removed '/etc/systemd/system/default.target'.
Created symlink '/etc/systemd/system/default.target' → '/usr/lib/systemd/system/graphical.target'.
```

La première fois, `systemctl` remplace le lien et le dit. La seconde fois, il
n'affiche rien : le lien pointe déjà au bon endroit. Vérifiez avec
`systemctl get-default`, qui répond maintenant `graphical.target`.

Le lien vit dans `/etc`, pas dans `/usr/lib` : il survit aux mises à jour des
paquets, qui ne réécrivent que `/usr/lib`.

## 📚 5. Basculer maintenant

> **Prudence sur une machine distante.** Une bascule à chaud arrête les unités
> absentes de la cible visée. Basculer vers une cible plus pauvre que celle en
> cours peut couper le réseau, donc votre propre session SSH, sans moyen de
> revenir. Sur une machine dont vous n'avez pas la console, ne basculez que
> vers une cible qui contient tout ce dont vous dépendez.

`set-default` ne change rien à la cible en cours : `graphical.target` est
toujours inactive. `isolate` bascule maintenant, sans rien écrire sur le
disque :

```bash
sudo systemctl isolate graphical.target
systemctl is-active graphical.target
runlevel
```

```text
active
3 5
```

Que veulent dire les deux valeurs de `runlevel` ?

**Réponse :** le niveau précédent est `3`, le niveau courant `5` : une bascule
a eu lieu depuis le démarrage. Après un redémarrage, la première valeur
redeviendrait `N`.

Toutes les cibles n'acceptent pas qu'on bascule vers elles. Essayez :

```bash
sudo systemctl isolate basic.target
```

```text
Failed to start basic.target: Operation refused, unit may not be isolated.
See system logs and 'systemctl status basic.target' for details.
```

Une propriété de l'unité autorise ou refuse la bascule. Son nom commence comme
la sous-commande. Lisez-la avec `systemctl show -p <propriété> basic.target`.

**Réponse :** `AllowIsolate`. `systemctl show -p AllowIsolate basic.target`
répond `AllowIsolate=no`.

## 📚 6. Pourquoi la cible graphique tourne sans écran

La machine du lab n'a ni écran ni interface graphique, et pourtant
`graphical.target` est active. Lisez ses dépendances :

```bash
systemctl show -p Requires -p Wants graphical.target
systemctl status display-manager.service
```

```text
Requires=multi-user.target
Wants=systemd-update-utmp-runlevel.service display-manager.service
Unit display-manager.service could not be found.
```

Deux relations différentes :

- **`Requires=`** : dépendance **forte**. Si l'unité requise échoue, la cible
  échoue avec elle.
- **`Wants=`** : dépendance **souple**. L'unité démarre si elle existe ; son
  absence ou son échec n'empêche pas la cible d'aboutir.

Pourquoi la cible graphique est-elle atteinte sans gestionnaire d'affichage ?

**Réponse :** `display-manager.service` est en `Wants=`. Son absence n'empêche
rien. Une cible graphique par défaut sur un serveur n'est donc pas une panne
bruyante : c'est un réglage silencieusement inutile, que seul `get-default`
révèle.

## 📚 7. Prouver par un redémarrage

Poser le lien ne prouve rien : seul un démarrage réel prouve qu'il est lu.
Avant de redémarrer, relevez les unités en échec. Un service déjà en échec le
restera après le redémarrage, et vous ne saurez plus qui l'a causé.

```bash
systemctl list-units --failed
```

```text
  UNIT LOAD ACTIVE SUB DESCRIPTION

0 loaded units listed.
```

Le redémarrage coupe votre session SSH : vous revenez sur votre poste. Prédisez
d'abord ce que répondra `runlevel` après le redémarrage, puis lancez-le :

```bash
sudo systemctl reboot
```

```text
The system will reboot now!

Connection to 10.10.30.11 closed by remote host.
Connection to 10.10.30.11 closed.
```

Attendez une quinzaine de secondes, puis, depuis votre poste, entrez à nouveau
sur la machine. Si la connexion est refusée, attendez encore un peu :

```bash
dsoxlab ssh alma-rhcsa-1
runlevel
systemctl is-system-running
```

```text
N 5
running
```

**Réponse :** `N 5`. Aucun niveau précédent : c'est un démarrage, pas une
bascule, et la machine a démarré directement dans la cible graphique, celle de
l'exercice 4. `running` dit qu'aucune unité n'a échoué.

## 📚 8. Rescue et emergency, sans les déclencher

Deux cibles de dépannage existent :

| Cible | Ce qu'elle exige | État obtenu |
|---|---|---|
| `rescue.target` | `rescue.service` et `sysinit.target` | initialisation faite, systèmes de fichiers locaux montés, un shell root, ni services applicatifs ni réseau |
| `emergency.target` | `emergency.service` | un shell root, aucun autre système de fichiers monté, aucun service ; la racine peut être en lecture seule |

Lisez l'unité du shell de secours. Dans la section `[Service]`, une ligne
décide d'où viennent les frappes du clavier :

```bash
systemctl cat rescue.service
```

```text
[Service]
Environment=HOME=/root
WorkingDirectory=-/root
ExecStartPre=-plymouth --wait quit
ExecStart=-/usr/lib/systemd/systemd-sulogin-shell rescue
Type=idle
StandardInput=tty-force
```

Quelle ligne attache le shell de secours à un terminal, et pourquoi une
bascule vers `rescue.target` lancée par SSH vous laisserait dehors ?

**Réponse :** `StandardInput=tty-force` : le shell attend une console
physique. Et la cible n'a ni réseau ni `sshd` : la bascule couperait votre
session, et le shell vous attendrait sur une console où personne n'est assis.

Les deux shells passent par `sulogin` (la ligne `ExecStart`), qui demande le
mot de passe root. Si le compte root est verrouillé, cas courant sur une image
cloud, il refuse le shell avec le message
`Cannot open access to console, the root account is locked.`

On atteint ces cibles par le chargeur de démarrage : au menu GRUB, touche `e`,
on ajoute `systemd.unit=rescue.target` en fin de ligne `linux`, puis
`Ctrl+X`. Ce paramètre ne vaut que pour ce démarrage : il ne touche pas au lien
`default.target`. Ne posez jamais `rescue.target`, `emergency.target` ni
`poweroff.target` comme cible **par défaut** d'une machine distante : vous ne
la reverriez pas.

## 📚 9. Nettoyer et ouvrir le challenge

Revenez sur votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l3-boot-target
dsoxlab run l3-boot-target
```

La machine repart dans l'état que le challenge décrit.

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l3-boot-target`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `Unit … does not exist` | nom mal orthographié, ou suffixe `.target` oublié | `systemctl list-unit-files --type=target` donne le nom exact |
| `Operation refused, unit may not be isolated` | la cible n'autorise pas la bascule | lisez `AllowIsolate` avec `systemctl show -p` |
| `dsoxlab ssh` refusé juste après un redémarrage | la machine n'a pas fini de démarrer | attendez quelques secondes, puis recommencez |
| La session tombe après une bascule | la cible visée n'a ni réseau ni `sshd` | seule la console permet de revenir : à éviter à distance |
| La cible change au démarrage sans qu'on ait rien fait | un `systemd.unit=` traîne dans les paramètres du noyau | `cat /proc/cmdline`, puis la configuration de GRUB |
