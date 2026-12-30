# Rediriger les flux et chaîner des commandes avec des pipes

Une commande écrit sur deux canaux : la sortie standard (le canal 1) et la
sortie d'erreur (le canal 2). Les redirections envoient l'un ou l'autre dans
un fichier, et le tube `|` passe la sortie d'une commande à la suivante. C'est
le shell qui fait ces branchements, pas la commande.

Page associée : [Redirections et pipes](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/manipuler-fichiers-texte/redirections-pipes/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-redirections-pipes
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Créer un fichier avec `>`, le compléter avec `>>`

Travaillez dans un dossier d'essai :

```bash
mkdir -p ~/demo-flux
cd ~/demo-flux
```

`>` écrit la sortie d'une commande dans un fichier :

```bash
echo "2026-07-20 OK sauvegarde quotidienne" > releve.txt
echo "2026-07-20 WARN espace disque faible" > releve.txt
```

Avant d'afficher le fichier, prédisez : combien de lignes contient-il ?

**Réponse :**

```text
student@ubuntu-vm:~/demo-flux$ cat releve.txt
2026-07-20 WARN espace disque faible
```

Une seule : `>` remplace le contenu du fichier à chaque fois.

À vous : complétez le fichier jusqu'à cinq lignes, dont deux `WARN`, sans rien
perdre. `>>` ajoute à la fin du fichier au lieu de le remplacer.

**Réponse :**

Avec `>>` à chaque ligne. Par exemple :

```text
2026-07-20 WARN espace disque faible
2026-07-20 OK sauvegarde quotidienne
2026-07-21 OK rotation des journaux
2026-07-21 WARN certificat bientot expire
2026-07-22 OK sauvegarde quotidienne
```

## 📚 2. Écrire un nombre dans un fichier

```bash
wc -l releve.txt
```

```text
5 releve.txt
```

```bash
wc -l < releve.txt
```

```text
5
```

`<` donne le fichier comme entrée de la commande : `wc` ne connaît alors pas
son nom.

Question : laquelle des deux formes met seulement le nombre dans un fichier ?

**Réponse :**

La seconde. À vous : écrivez le nombre de lignes de `releve.txt` dans
`nombre.txt`. `wc -l < releve.txt > nombre.txt` le fait.

## 📚 3. Voir `>` vider un fichier

```bash
echo "ligne A" > important.txt
cat important.txt
```

`grep WARN fichier` affiche les lignes du fichier qui contiennent le mot `WARN`.
Ici, le fichier `absent.txt` n'existe pas. Avant de lancer la ligne suivante,
prédisez : que contiendra `important.txt` après ?

```bash
grep WARN absent.txt > important.txt
cat important.txt
```

**Réponse :**

```text
grep: absent.txt: No such file or directory
```

`cat` n'affiche plus rien : `important.txt` est vide. Le shell ouvre et vide
le fichier **avant** de lancer `grep`, et `grep` a échoué. Ne redirigez
jamais vers un fichier que vous voulez garder, ni vers celui que vous lisez.

## 📚 4. Envoyer la sortie d'erreur dans un fichier

```bash
ls releve.txt absent.txt
```

```text
ls: cannot access 'absent.txt': No such file or directory
releve.txt
```

Une ligne d'erreur, une ligne de résultat. Prédisez ce qu'affiche l'écran
avec cette commande :

```bash
ls releve.txt absent.txt > ok.txt
```

**Réponse :**

```text
ls: cannot access 'absent.txt': No such file or directory
```

L'erreur reste à l'écran : `>` ne prend que le canal 1. Pour le canal 2, on
écrit `2>` :

```bash
ls releve.txt absent.txt > ok.txt 2> ko.txt
```

L'écran reste vide. `ok.txt` contient `releve.txt`, et `ko.txt` le message
d'erreur.

À vous : faites échouer `head absent.txt` et gardez seulement son message dans
`message.txt`.

**Réponse :**

`head absent.txt 2> message.txt`, puis `cat message.txt` :

```text
head: cannot open 'absent.txt' for reading: No such file or directory
```

## 📚 5. Fusionner les deux sorties, dans le bon ordre

Complétez la commande pour que l'écran reste vide et que les deux lignes
aillent dans le fichier :

```text
ls releve.txt absent.txt > tout-ls.txt ____
```

**Réponse :**

`2>&1` : « envoie le canal 2 au même endroit que le canal 1 ». Le fichier
contient alors les deux lignes :

```text
ls: cannot access 'absent.txt': No such file or directory
releve.txt
```

Maintenant, cette version laisse l'erreur à l'écran :

```bash
ls releve.txt absent.txt 2>&1 > tout-ls.txt
```

```text
ls: cannot access 'absent.txt': No such file or directory
```

Question : que faut-il changer ?

**Réponse :**

L'ordre. `2>&1` copie l'endroit où va le canal 1 au moment où il est lu. Écrit
avant `> tout-ls.txt`, il envoie l'erreur vers l'écran, où était encore le
canal 1. Écrivez toujours `> fichier` d'abord, puis `2>&1`.

## 📚 6. Enchaîner deux commandes avec un tube

Le tube `|` passe la sortie d'une commande à l'entrée de la suivante, sans
fichier entre les deux. `grep` garde les lignes qui contiennent un mot :

```bash
grep WARN releve.txt | wc -l
```

```text
2
```

À vous : écrivez dans `nb-ok.txt` le nombre de lignes `OK`, en une seule
commande.

**Réponse :**

`grep OK releve.txt | wc -l > nb-ok.txt`. Le fichier contient `3`.

## 📚 7. Le tube ignore la sortie d'erreur

Avant de lancer cette commande, prédisez : `wc` affichera-t-il `1` ou `2` ?

```bash
ls releve.txt absent.txt | wc -l
```

**Réponse :**

```text
ls: cannot access 'absent.txt': No such file or directory
1
```

Le tube ne transporte que le canal 1. L'erreur s'affiche à l'écran, et `wc` ne
compte que la ligne `releve.txt`.

À vous : faites compter les deux lignes, avec ce que vous avez vu à
l'exercice 5.

**Réponse :**

`ls releve.txt absent.txt 2>&1 | wc -l` affiche `2` : `2>&1`, écrit avant le
`|`, envoie aussi l'erreur dans le tube.

## 🧹 Nettoyage

```bash
cd
rm -r ~/demo-flux
```

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Affichez le fichier du challenge sans le
modifier :

```bash
cat journal.log
```

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-redirections-pipes`. Si un `>` malheureux a vidé
`journal.log`, `dsoxlab reset l1-redirections-pipes` le remet.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| un fichier vide après `>` | la commande a échoué, ou elle lisait ce même fichier | redirigez vers un autre fichier |
| l'erreur reste à l'écran | `>` seul ne prend que le canal 1 | `2>` pour l'erreur, `> fichier 2>&1` pour les deux |
| l'erreur reste à l'écran avec `2>&1` | `2>&1` est écrit avant `> fichier` | `> fichier` d'abord, puis `2>&1` |
| `wc -l fichier` affiche aussi le nom | `wc` connaît le nom du fichier | `wc -l < fichier`, ou un tube |
| un compte au bout d'un tube oublie l'erreur | le tube ne transporte que le canal 1 | `2>&1` avant le tube |
