# Écrire un premier script Bash : variables, boucle et condition

## La situation

Un fichier de supervision liste des hôtes et leur état, un par ligne :
`nom up` ou `nom down`. L'équipe veut un script qui en tire un bilan, et un
code de retour qu'un autre programme peut lire pour savoir si tout va bien.

La validation lance votre script, lit sa sortie et son code de retour, puis
le relance sur un autre fichier.

Leçon associée :
https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/efficace-shell/premier-script/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-bash-script
```

Ce dossier contient `serveurs.txt`. Écrivez-y un script `rapport.sh` qui,
lancé sous la forme `./rapport.sh serveurs.txt` :

1. lit le fichier reçu en premier argument, quel que soit son nom ;
2. affiche exactement deux lignes, et rien d'autre : `UP=<n>`, puis
   `DOWN=<n>`, avec le nombre d'hôtes dans chaque état ;
3. sort avec un code d'erreur (différent de 0) quand au moins un hôte est
   `down`, et avec le code 0 sinon.

Le script se lance directement avec `./rapport.sh`.

## Contraintes

- Ne modifiez pas `serveurs.txt`.
- La validation relance le script sur un fichier où tous les hôtes sont `up` :
  le comptage et le code de retour doivent dépendre du fichier lu.

`dsoxlab reset l1-bash-script` vous rend le dossier de départ.

## Validation

```bash
dsoxlab check l1-bash-script
```

Bloqué ? `dsoxlab hint l1-bash-script` donne un indice, qui coûte des points.
