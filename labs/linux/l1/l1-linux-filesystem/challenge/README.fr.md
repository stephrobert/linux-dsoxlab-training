# Hiérarchie du système de fichiers Linux (FHS)

## La situation

La plupart des distributions Linux rangent leurs fichiers selon la même
norme, la FHS. Avant d'administrer une machine, vous vérifiez que vous savez
où trouver quatre éléments.

La validation vérifie que chaque chemin existe sur votre machine, à l'endroit
que fixe la FHS.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/se-reperer-fichiers/arborescence-fhs/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-linux-filesystem
```

Ce dossier contient le fichier `fhs.txt`. Ouvrez-le dans un éditeur et
remplacez chaque `<value>` par un chemin absolu, qui commence par `/` :

1. `LS_PATH` : le chemin complet du programme `ls`.
2. `USER_DB` : le fichier qui liste les comptes locaux.
3. `LOG_DIR` : le répertoire des journaux du système.
4. `HOME_PARENT` : le répertoire qui contient les dossiers personnels des
   utilisateurs ordinaires.

## Contraintes

- Vérifiez chaque chemin sur votre machine avant de l'écrire.
- Gardez les lignes qui commencent par `#`.
- Il ne doit plus rester aucun `<value>`.

Si vous abîmez le fichier, `dsoxlab reset l1-linux-filesystem` vous rend le
fichier de départ.

## Validation

```bash
dsoxlab check l1-linux-filesystem
```

Bloqué ? `dsoxlab hint l1-linux-filesystem` donne un indice, qui coûte des
points.
