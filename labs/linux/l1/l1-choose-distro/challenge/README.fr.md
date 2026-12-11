# Reconnaître la famille de sa distribution

## La situation

Deux grandes familles se partagent les serveurs Linux, Debian et Red Hat. Elles
n'installent pas les logiciels avec la même commande. Une procédure écrite pour
l'autre famille échoue dès la première ligne, sur « commande introuvable ».

Avant d'installer quoi que ce soit, vous relevez donc sur votre machine sa
famille, son gestionnaire de paquets et la commande qui installe un paquet. La
validation compare vos réponses à ce que la machine expose.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/distributions-serveur/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-choose-distro
```

Ce dossier contient le fichier `choix-distro.txt`. Ouvrez-le dans un éditeur
et remplacez chaque `<value>` :

1. `FAMILY` : la famille de votre distribution, en minuscules. Les valeurs
   possibles sont `debian`, `rhel`, `suse`, `arch` et `alpine`.
2. `PACKAGE_MANAGER` : le nom du gestionnaire de paquets installé, sans son
   chemin.
3. `INSTALL_CMD` : la commande qui installe un paquet avec ce gestionnaire,
   par exemple pour le paquet `tree`. Écrivez-la, ne la lancez pas.

## Contraintes

- Chaque valeur vient de votre machine, pas d'une supposition.
- Gardez les lignes qui commencent par `#`.
- Il ne doit plus rester aucun `<value>`.

Si vous abîmez le fichier, `dsoxlab reset l1-choose-distro` vous rend le
fichier de départ.

## Validation

```bash
dsoxlab check l1-choose-distro
```

Bloqué ? `dsoxlab hint l1-choose-distro` donne un indice, qui coûte des
points.

Choisir une distribution selon votre objectif est traité dans la leçon et son
quiz.
