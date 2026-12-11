# Archiver, compresser et extraire sélectivement avec tar, gzip et xz

## La situation

`tar` regroupe des fichiers en une seule archive. Il ne compresse pas
lui-même : il confie ce travail à un programme, `gzip` ou `xz`, selon la
lettre que vous lui donnez. Ce lab vous fait créer deux archives, lister l'une
et en ressortir un seul fichier.

La validation ouvre réellement les archives : un nom juste ne suffit pas.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/manipuler-fichiers-texte/archives-compression/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-tar-archives
```

Ce dossier contient trois fichiers : `rapport.txt`, `config.yaml` et
`notes.txt`. Produisez, dans ce même dossier :

1. `docs.tar.gz` : une archive compressée avec gzip qui contient les trois
   fichiers, rangés sans dossier devant leur nom.
2. `liste.txt` : le listing de `docs.tar.gz`, tel que `tar` l'affiche (forme
   courte ou détaillée).
3. `extrait/rapport.txt` : `rapport.txt`, et lui seul, extrait de
   `docs.tar.gz` dans un dossier `extrait`.
4. `docs.tar.xz` : une archive compressée avec xz qui contient les trois
   mêmes fichiers.

## Contraintes

- Ne modifiez pas les trois fichiers de départ.
- `tar` et `mkdir` suffisent. Si `tar` ou `xz` manque sur votre machine,
  installez-le avec le gestionnaire de paquets, comme le montre le cours.

`dsoxlab reset l1-tar-archives` vous rend le dossier de départ.

## Validation

```bash
dsoxlab check l1-tar-archives
```

Bloqué ? `dsoxlab hint l1-tar-archives` donne un indice, qui coûte des
points.
