# Identifier sa machine Linux

## La situation

Une machine d'étude se casse et se recrée. Avant de travailler dessus, vous
relevez de quoi elle dispose : combien de processeurs, quelle architecture,
combien de mémoire, et quel disque.

La validation compare vos réponses à l'état réel de la machine. Une valeur
recopiée d'un exemple échoue.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/installer-vm/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-prepare-vm
```

Ce dossier contient le fichier `vm-info.txt`. Ouvrez-le dans un éditeur et
remplacez chaque `<value>` :

1. `CPU_COUNT` : le nombre de processeurs.
2. `ARCH` : l'architecture du processeur.
3. `MEM_TOTAL_KB` : la mémoire totale, en kilo-octets, sans l'unité.
4. `BLOCK_DEVICE` : le nom d'un **disque**, sans `/dev/`. Une partition ne
   compte pas.

## Contraintes

- Chaque valeur vient de votre machine, pas d'un exemple.
- Gardez les lignes qui commencent par `#`.
- Il ne doit plus rester aucun `<value>`.

Si vous abîmez le fichier, `dsoxlab reset l1-prepare-vm` vous rend le fichier
de départ.

## Validation

```bash
dsoxlab check l1-prepare-vm
```

Bloqué ? `dsoxlab hint l1-prepare-vm` donne un indice, qui coûte des points.
