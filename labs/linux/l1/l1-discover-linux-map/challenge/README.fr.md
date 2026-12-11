# Cartographier Linux : noyau, distribution et répertoires clés

## La situation

Vous découvrez une machine Linux. Avant d'y toucher, vous relevez quatre
faits : la version du noyau qui tourne, l'identifiant de la distribution, un
fichier de configuration et un fichier de journal.

La validation compare vos réponses à l'état réel de la machine. Pour la
version du noyau, une valeur recopiée d'un tutoriel échoue.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/notions/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-discover-linux-map
```

Ce dossier contient le fichier `notions.md`. Ouvrez-le dans un éditeur et
remplacez chaque `<value>` :

1. `KERNEL` : la version du noyau qui tourne.
2. `DISTRO_ID` : l'identifiant de la distribution, c'est-à-dire la valeur de
   la ligne `ID=` du fichier `/etc/os-release`, sans `ID=`.
3. `ETC_FILE` : le nom d'**un fichier ordinaire** présent dans `/etc` : sa
   ligne dans `ls -l` commence par `-`. Un dossier ou un lien ne compte pas.
4. `LOG_FILE` : le nom d'**un fichier ordinaire** présent dans `/var/log` :
   sa ligne dans `ls -l` commence par `-`. Un dossier ou un lien ne compte
   pas.

## Contraintes

- Chaque valeur vient de votre machine, pas d'un exemple.
- Gardez les lignes qui commencent par `#`.
- Il ne doit plus rester aucun `<value>`.

Si vous abîmez le fichier, `dsoxlab reset l1-discover-linux-map` vous rend le
fichier de départ.

## Validation

```bash
dsoxlab check l1-discover-linux-map
```

Bloqué ? `dsoxlab hint l1-discover-linux-map` donne un indice, qui coûte des
points.
