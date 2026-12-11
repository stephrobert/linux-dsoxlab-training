# Construire une arborescence de fichiers

## La situation

On vous confie le squelette d'un nouveau projet à préparer : des dossiers, des
fichiers vides, et deux fichiers déjà écrits à ranger au bon endroit.

La validation compare l'arborescence obtenue à la cible, au fichier près.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/se-reperer-fichiers/navigation-fichiers/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-navigate-filesystem
```

Ce dossier contient deux fichiers fournis, `brouillon.txt` et `modele.conf`.
Construisez cette arborescence dans le dossier de travail :

```text
projet/
├── src/
│   ├── app.py
│   └── utils.py
├── tests/
│   └── test_app.py
├── docs/
│   └── README.txt
└── config/
    └── settings.conf
```

- `app.py`, `utils.py` et `test_app.py` sont des fichiers vides.
- `README.txt` est le fichier `brouillon.txt`, déplacé et renommé.
- `settings.conf` est une copie de `modele.conf`, qui reste aussi à sa place.

## Contraintes

- Rien d'autre dans `projet/` : ni fichier, ni dossier en plus.
- Tout se fait avec des commandes du shell.

Si vous vous trompez, `dsoxlab reset l1-navigate-filesystem` vous rend le
dossier de départ.

## Validation

```bash
dsoxlab check l1-navigate-filesystem
```

Bloqué ? `dsoxlab hint l1-navigate-filesystem` donne un indice, qui coûte des
points.
