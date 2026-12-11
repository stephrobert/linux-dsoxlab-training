# Hiérarchie du système de fichiers Linux (FHS)

Sous Linux, tout part d'un seul point, la racine `/`, et chaque répertoire a un
rôle fixé par une norme, la FHS. Ce cours vous fait lire la racine, trouver où
est rangé un programme, puis repérer la configuration, les données qui
changent et les dossiers à part.

Page associée : [L'arborescence Linux (FHS)](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/se-reperer-fichiers/arborescence-fhs/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-linux-filesystem
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge. Le cours ne crée rien et ne
modifie rien.

## 📚 1. Lire la racine et reconnaître un lien

Tout chemin absolu commence par `/`. Avant de lancer la commande, prédisez :
par quelle lettre commence la ligne d'une entrée qui est un raccourci vers un
autre endroit ?

```bash
ls -l /
```

```text
total 72
lrwxrwxrwx   1 root root     7 Apr 22  2024 bin -> usr/bin
drwxr-xr-x   4 root root  4096 Dec 10 07:46 boot
drwxr-xr-x  20 root root  4000 Dec 11 09:59 dev
drwxr-xr-x  72 root root  4096 Dec 11 12:38 etc
drwxr-xr-x   4 root root  4096 Dec 11 09:53 home
lrwxrwxrwx   1 root root     7 Apr 22  2024 lib -> usr/lib
...
dr-xr-xr-x 131 root root     0 Dec 11 09:59 proc
drwx------   3 root root  4096 Dec 10 07:44 root
lrwxrwxrwx   1 root root     8 Apr 22  2024 sbin -> usr/sbin
drwxrwxrwt  10 root root  4096 Dec 11 12:38 tmp
drwxr-xr-x  12 root root  4096 Dec 10 07:43 usr
drwxr-xr-x  12 root root  4096 Dec 11 09:52 var
```

**Réponse :**

Par `l`, pour lien. Un lien est un raccourci vers un autre fichier ou dossier.
La flèche dit vers quoi il pointe.

À vous : vers quoi pointe `/bin` ?

**Réponse :**

`bin -> usr/bin` : `/bin` est un raccourci vers `/usr/bin`. Les distributions
récentes ont regroupé les programmes sous `/usr`. La leçon explique pourquoi.

## 📚 2. Trouver où est rangé un programme

Une commande comme `cp` est un fichier, rangé dans un répertoire `bin`.
`type -P` affiche le chemin de ce fichier :

```bash
type -P cp
```

```text
/usr/bin/cp
```

Maintenant, essayez avec `command -v`, une autre façon de demander :

```bash
command -v grep
```

```text
alias grep='grep --color=auto'
```

Question : est-ce un chemin ?

**Réponse :**

Non. `grep` est ici un alias, un raccourci que le shell remplace par
`grep --color=auto`. `type -a` montre toutes les réponses, dans l'ordre :

```text
grep is aliased to `grep --color=auto'
grep is /usr/bin/grep
grep is /bin/grep
```

À vous : affichez seulement le chemin du fichier `grep`.

**Réponse :**

`type -P grep` affiche `/usr/bin/grep`. `type -P` ignore les alias et ne
donne que le fichier. La commande `which` donne souvent le même résultat, mais
elle manque sur certaines installations minimales, alors que `type` est
intégré au shell.

## 📚 3. Trouver un fichier de configuration dans `/etc`

La configuration de la machine vit dans `/etc`, sous forme de fichiers texte.

À vous : trouvez le fichier qui contient le nom de votre machine, puis
affichez-le. Listez `/etc` avec `ls` et cherchez un nom qui parle.

**Réponse :**

C'est `/etc/hostname` :

```text
student@ubuntu-vm:~$ cat /etc/hostname
ubuntu-vm
```

## 📚 4. Ce que la machine produit, dans `/var`

`/var` range ce qui change pendant que le système tourne :

```bash
ls /var
```

```text
backups  cache  lib  local  lock  log  mail  opt  run  spool  tmp
```

Question : dans quel sous-dossier un service range-t-il ses données durables ?
Et où mettre un fichier temporaire qui doit survivre à un redémarrage ?

**Réponse :**

Les données durables d'un service vont dans `/var/lib`. Un fichier temporaire
qui doit survivre au redémarrage va dans `/var/tmp`.

`/tmp`, lui, ne se comporte pas pareil partout : sur Ubuntu 24.04 et Debian 12,
il se vide au redémarrage, pas sur AlmaLinux 10. Ne comptez pas dessus pour
garder un fichier.

## 📚 5. Ne pas confondre `/root` et `/`

`/root` porte un nom trompeur. Avant de lancer la commande, prédisez :
`ls /root` va-t-il afficher son contenu ?

```bash
ls /root
```

```text
ls: cannot open directory '/root': Permission denied
```

Regardez ses droits :

```bash
ls -ld /root
```

```text
drwx------ 3 root root 4096 Dec 10 07:44 /root
```

**Réponse :**

`/root` est le dossier personnel de l'administrateur, et seul lui peut y
entrer. Ce n'est pas la racine `/`. Les dossiers personnels des comptes
ordinaires sont rangés ailleurs.

## 📚 6. Un fichier qui n'est pas sur le disque

`/proc` est fabriqué par le noyau au moment où vous le lisez.

```bash
ls -l /proc/uptime
```

```text
-r--r--r-- 1 root root 0 Dec 11 09:59 /proc/uptime
```

Question : le fichier fait 0 octet. Que va afficher `cat` ?

```bash
cat /proc/uptime
```

**Réponse :**

```text
10576.87 21108.93
```

Deux nombres, alors que la taille annonce 0. Le premier est le temps écoulé
depuis le démarrage, en secondes. Le contenu est calculé à chaque lecture :
rien n'est écrit sur le disque, et ces fichiers ne se sauvegardent pas.

## 🎯 Le challenge

Le cours n'a rien créé : il n'y a rien à nettoyer.

Si vous êtes sorti du dossier de travail du lab, revenez-y : `cd`, une
espace, puis le chemin relevé au début avec `pwd`. Affichez le fichier du
challenge sans le modifier :

```bash
cat fhs.txt
```

Vous y voyez quatre champs qui attendent un chemin absolu. Suivez maintenant
l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez fini, cliquez sur
**4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-linux-filesystem`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `command -v` affiche `alias …` | la commande est un alias | `type -P <commande>` pour le fichier seul |
| `which: command not found` | `which` n'est pas installé | `type -P`, intégré au shell |
| `Permission denied` sur `/root` | c'est le dossier de l'administrateur | normal, ce n'est pas la racine |
| un fichier de `/proc` fait 0 octet | il est calculé à la lecture | lisez-le avec `cat` |
