# Premiers pas dans le terminal

Votre invite dit déjà qui vous êtes, sur quelle machine et dans quel dossier.
Ce cours vous apprend à la lire, à la vérifier avec une commande, à gagner du
temps au clavier, puis à modifier un fichier sans quitter le terminal.

Page associée : [Ouvrir un terminal et comprendre le prompt](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/decouvrir-linux/prompt-terminal/).

La structure d'une commande et la recherche d'aide viennent dans les labs
suivants, `l1-read-a-command` et `l1-get-help`.

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà lancé : le
terminal est ouvert dans son dossier de travail. Sinon, lancez le lab :

```bash
dsoxlab run l1-first-terminal
```

Dans les deux cas, vous êtes dans le dossier de travail du lab. `pwd` affiche
son chemin complet :

```bash
pwd
```

```text
/home/student/.local/share/dsoxlab/catalogs/linux/labs/linux/l1/l1-first-terminal/challenge/work
```

Gardez ce chemin sous les yeux : vous y reviendrez à la fin, pour le
challenge. Le cours, lui, se fait dans votre répertoire personnel et dans
`/tmp`. Allez dans votre répertoire personnel avec `cd`, sans rien derrière :

```bash
cd
```

Dans les exemples, le compte s'appelle `student` et la machine `ubuntu-lab`.
Chez vous, vous verrez votre nom et celui de votre machine.

## 📚 1. Lire son invite, puis la vérifier

Regardez votre invite :

```text
student@ubuntu-lab:~$
```

Repérez trois choses : le mot avant `@`, le mot après `@`, et le dernier
caractère.

Le mot avant `@` est votre nom d'utilisateur. La commande `whoami` (« qui
suis-je ») le confirme :

```bash
whoami
```

```text
student
```

La commande `hostname` affiche le nom de la machine. Avant de la lancer,
prédisez sa réponse en lisant votre invite. Puis lancez-la.

**Réponse :**

```text
ubuntu-lab
```

C'est le mot après `@`. Si votre machine a un nom avec un domaine (par exemple
`serveur.exemple.com`), l'invite n'en montre que la première partie, et
`hostname` peut afficher le nom complet.

Votre invite finit par `$` ou par `#` ? `$` veut dire compte ordinaire. `#`
veut dire que vous êtes `root`, l'administrateur : le système ne vous
protège plus de vos erreurs. Prenez le réflexe de regarder ce caractère avant
toute commande qui supprime ou modifie quelque chose.

Sur AlmaLinux et RHEL, l'invite est entre crochets, avec un espace à la place
du `:` :

```text
[student@alma-lab ~]$
```

## 📚 2. Voir l'invite suivre vos déplacements

La partie après `:` dit dans quel dossier vous êtes. `~` désigne votre
répertoire personnel, celui où vous arrivez en ouvrant le terminal.

`cd` change de dossier. Tapez la commande suivante, mais avant d'appuyer sur
Entrée, prédisez ce que deviendra la fin de l'invite :

```bash
cd /tmp
```

Puis `pwd` affiche le chemin complet du dossier où vous êtes :

```bash
pwd
```

```text
student@ubuntu-lab:~$ cd /tmp
student@ubuntu-lab:/tmp$ pwd
/tmp
```

`~` a été remplacé par `/tmp`. Sur AlmaLinux et RHEL, l'invite n'affiche que
le dernier nom du chemin : `[student@alma-lab tmp]$`.

Maintenant, sans commande donnée : revenez dans votre répertoire personnel
avec `cd` sans rien derrière, et regardez l'invite. Puis trouvez le chemin
complet qui se cache derrière `~`.

**Réponse :**

```text
student@ubuntu-lab:/tmp$ cd
student@ubuntu-lab:~$ pwd
/home/student
```

`~` revient, et `pwd` montre ce qu'il veut dire : `/home/student`.

## 📚 3. Lire une variable

Le shell, le programme qui lit ce que vous tapez, garde des informations sous
des noms. Ce sont des **variables**. `echo` affiche du texte, et un `$` devant
un nom affiche la valeur de la variable.

La variable `SHELL` contient le shell prévu pour votre compte :

```bash
echo $SHELL
```

```text
/bin/bash
```

À vous : la variable `USER` contient votre nom d'utilisateur. Affichez-la, et
comparez avec la sortie de `whoami` de l'exercice 1.

**Réponse :**

```text
student@ubuntu-lab:~$ echo $USER
student
```

Même nom, obtenu par deux chemins différents.

## 📚 4. Relancer une commande avec la flèche Haut

Le shell garde la liste de ce que vous avez tapé. Vous n'avez pas besoin de
retaper une commande.

Lancez `date`. Attendez quelques secondes, appuyez sur la flèche **Haut** :
la commande revient sur la ligne. Appuyez sur Entrée.

```text
student@ubuntu-lab:~$ date
Fri Dec 11 09:31:39 AM UTC 2026
student@ubuntu-lab:~$ date
Fri Dec 11 09:31:43 AM UTC 2026
```

Les secondes ont changé : `date` lit l'horloge à chaque fois. Le format peut
être différent chez vous, en français par exemple.

Question : pourquoi le challenge refuse-t-il une date recopiée d'un exemple ?

**Réponse :**

La validation compare la date à l'horloge de la machine. Il faut au moins
l'année en cours. Une date tirée d'un exemple peut être fausse.

Pour retrouver une commande plus ancienne, appuyez plusieurs fois sur Haut.
**Ctrl+R** permet aussi de chercher dans cette liste en tapant un morceau de la
commande. C'est facultatif ici.

## 📚 5. Compléter avec Tab, reprendre la main avec Ctrl+C

Tab complète un nom à votre place et évite les fautes de frappe.

Tapez `hostn`, sans Entrée, puis appuyez sur **Tab**. La ligne devient :

```text
student@ubuntu-lab:~$ hostname
```

Effacez la ligne avec **Ctrl+C**. Tapez maintenant `who` puis Tab. Rien ne
se passe. Appuyez une deuxième fois sur Tab :

```text
student@ubuntu-lab:~$ who
who     whoami
student@ubuntu-lab:~$ who
```

Question : pourquoi `hostn` s'est complété tout seul, et pas `who` ?

**Réponse :**

Une seule commande commence par `hostn`, donc Tab la complète. Plusieurs
commandes commencent par `who` (`who` et `whoami`). Tab ne sait pas laquelle
vous voulez. Au deuxième appui, il affiche la liste.

Effacez la ligne avec Ctrl+C. Ctrl+C sert aussi à arrêter une commande qui
tourne. `sleep 30` attend 30 secondes sans rien faire. Lancez-la, puis
appuyez sur Ctrl+C sans attendre la fin :

```text
student@ubuntu-lab:~$ sleep 30
^C
student@ubuntu-lab:~$
```

L'invite revient tout de suite.

| Touche | Effet |
|---|---|
| Tab | complète un nom ; deux fois, liste les choix |
| Flèche Haut | rappelle la commande précédente |
| Ctrl+C | arrête la commande en cours, ou efface la ligne |
| Ctrl+D sur une ligne vide | signale la fin de la saisie : le shell n'a plus rien à lire et se ferme, comme avec `exit` |

N'essayez pas Ctrl+D maintenant : le shell se fermerait, et votre terminal avec.

## 📚 6. Créer un fichier avec nano

Un serveur n'a souvent pas d'interface graphique. Pour modifier un fichier,
on utilise un éditeur qui tourne dans le terminal. `nano` est le plus simple.

Ouvrez un nouveau fichier, le carnet du cours :

```bash
nano /tmp/carnet.txt
```

```text
  GNU nano 7.2                     /tmp/carnet.txt




                                  [ New File ]
^G Help      ^O Write Out ^W Where Is  ^K Cut       ^T Execute   ^C Location
^X Exit      ^R Read File ^\ Replace   ^U Paste     ^J Justify   ^/ Go To Line
```

Le bandeau du bas liste les raccourcis. `^` veut dire **Ctrl** : `^O` se lit
Ctrl+O. Votre système peut afficher ces libellés en français. Les touches
restent les mêmes.

Tapez ces trois lignes :

```text
# Ne pas effacer cette ligne
SHELL: <à remplir>
TERMINAL: <à remplir>
```

Enregistrez avec **Ctrl+O**. nano propose le nom du fichier en bas :
confirmez avec **Entrée**. Le message `[ Wrote 3 lines ]` s'affiche. Quittez
avec **Ctrl+X**.

`cat` affiche le contenu d'un fichier. Vérifiez votre carnet :

```bash
cat /tmp/carnet.txt
```

```text
# Ne pas effacer cette ligne
SHELL: <à remplir>
TERMINAL: <à remplir>
```

Si le terminal répond `nano: command not found`, nano n'est pas installé. Les
images minimales ne l'ont pas. Installez-le avec `sudo apt install nano` sur
Debian ou Ubuntu, `sudo dnf install nano` sur AlmaLinux ou RHEL. Ou passez à
vi, à l'exercice 8.

## 📚 7. Modifier un fichier sans casser sa structure

C'est le geste du challenge, appris ici sur le carnet.

Il vous faut deux valeurs. La première s'obtient avec une commande déjà vue :
le shell de votre compte. La seconde est nouvelle : `tty` affiche le nom du
terminal dans lequel vous tapez.

```bash
tty
```

```text
/dev/pts/1
```

Le terminal et le shell sont deux choses différentes. Le terminal affiche le
texte. Le shell lit vos commandes.

À vous, sans commande donnée : rouvrez le carnet avec le même éditeur.
Remplacez chaque `<à remplir>` par la vraie valeur. Ne touchez pas à la ligne
qui commence par `#`. Enregistrez, quittez, puis affichez le carnet.

Pour reprendre une valeur, sélectionnez-la dans le terminal et copiez-la avec
Ctrl+Maj+C, puis collez-la dans nano avec Ctrl+Maj+V, comme dans la leçon. Si
le collage ne marche pas dans votre terminal, retapez la valeur : elle est
courte.

**Réponse :**

```text
student@ubuntu-lab:~$ cat /tmp/carnet.txt
# Ne pas effacer cette ligne
SHELL: /bin/bash
TERMINAL: /dev/pts/1
```

La ligne `#` est toujours là, il ne reste aucun `<à remplir>`, et
`TERMINAL` vaut un `/dev/pts/` suivi d'un numéro. Le vôtre peut être différent.

Si `cat` montre encore `<à remplir>`, que s'est-il passé ?

**Réponse :**

Les modifications n'ont pas été enregistrées. En quittant avec Ctrl+X sans
Ctrl+O, nano demande :

```text
Save modified buffer?
 Y Yes
 N No           ^C Cancel
```

Avec `N`, il quitte sans rien écrire. Rouvrez le carnet, refaites les
modifications, puis enregistrez avec Ctrl+O et Entrée avant Ctrl+X. Vous
pouvez aussi répondre `Y` à cette question, puis Entrée pour garder le nom.

## 📚 8. Sortir de vi sans rien abîmer

`vi` est installé presque partout, même quand nano manque. Certaines commandes
l'ouvrent aussi toutes seules. Il faut donc savoir en sortir.

vi démarre en **mode commande** : les lettres que vous tapez sont des ordres,
pas du texte. Les quatre gestes à connaître :

| Vous voulez | Tapez |
|---|---|
| écrire du texte | `i`, puis votre texte (`-- INSERT --` s'affiche en bas) |
| revenir au mode commande | Échap |
| enregistrer et quitter | Échap, puis `:wq` et Entrée |
| quitter sans enregistrer | Échap, puis `:q!` et Entrée |

Ouvrez le carnet avec vi :

```bash
vi /tmp/carnet.txt
```

Tapez le mot `bonjour`, sans rien faire d'autre. Regardez l'écran :

```text
# Ne pas effacer cette ligne
njour
SHELL: /bin/bash
TERMINAL: /dev/pts/1
~
-- INSERT --                                                  2,6           All
```

Le mot n'est pas écrit en entier. `b` a déplacé le curseur, `o` a ouvert une
nouvelle ligne et fait passer vi en mode insertion. Seul `njour` a été écrit.

À vous : sortez de vi sans enregistrer ce qui vient de se passer. Puis vérifiez
que le carnet est intact.

**Réponse :**

Échap, puis `:q!` et Entrée. Le carnet n'a pas changé :

```text
student@ubuntu-lab:~$ cat /tmp/carnet.txt
# Ne pas effacer cette ligne
SHELL: /bin/bash
TERMINAL: /dev/pts/1
```

Les commandes qui ouvrent un éditeur toutes seules lisent la variable
`EDITOR`. Quand elle est vide, elles prennent souvent vi.

## 🧹 Nettoyage

Supprimez le carnet. `rm` supprime un fichier sans demander de confirmation,
et rien ne part dans une corbeille.

```bash
rm /tmp/carnet.txt
```

```text
student@ubuntu-lab:~$ cat /tmp/carnet.txt
cat: /tmp/carnet.txt: No such file or directory
```

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : tapez `cd`, une espace, puis le
chemin relevé au début avec `pwd`. Collez-le avec Ctrl+Maj+V, ou tapez-le en
vous aidant de Tab à chaque nom de dossier. L'invite change : le dossier
affiché se termine maintenant par `work`.

Affichez le fichier du challenge, sans le modifier pour l'instant :

```bash
cat premiers-pas.txt
```

Vous y voyez des lignes d'en-tête qui commencent par `#`, puis quatre lignes
`USER`, `MACHINE`, `HOME` et `DATE` qui attendent leur valeur. Suivez
maintenant l'énoncé du challenge (`dsoxlab challenge`). Si vous abîmez le
fichier, `dsoxlab reset l1-first-terminal` vous rend le fichier de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| l'invite finit par `#` | vous êtes `root` | si vous êtes passé root avec `sudo -i`, tapez `exit` pour revenir à votre compte |
| Tab ne complète rien | aucune commande ne commence ainsi, ou il y en a plusieurs | appuyez une deuxième fois sur Tab pour voir la liste |
| `nano: command not found` | nano n'est pas installé | installez-le (exercice 6), ou utilisez vi |
| impossible de sortir de vi | vi attend une commande | Échap, puis `:q!` et Entrée |
| dans vi, les lettres font des actions bizarres | vi est en mode commande | Échap, puis `i` pour écrire |
| `cat` montre l'ancien contenu | le fichier n'a pas été enregistré | rouvrez-le, puis Ctrl+O et Entrée dans nano |
