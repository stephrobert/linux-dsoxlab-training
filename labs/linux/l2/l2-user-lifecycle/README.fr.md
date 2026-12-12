# Créer, modifier et retirer un compte local

Un compte local tient en quelques lignes : une dans `/etc/passwd` (nom, UID,
groupe primaire, dossier personnel, shell), une dans `/etc/shadow` (mot de passe
et dates), et une mention dans `/etc/group` pour chaque groupe secondaire. Créer,
modifier ou retirer un compte, c'est changer ces lignes avec `useradd`,
`usermod` et `userdel`, sans les éditer à la main.

Le cours travaille avec les comptes `lea` et `tom` et les groupes `labo`,
`revue` et `docs`. Le challenge porte sur `alice`, `marc` et `paul` : n'y
touchez pas pendant le cours.

Page associée : [Gérer les utilisateurs et les groupes](https://www.stephane-robert.info/docs/admin-serveurs/linux/securiser/utilisateurs-groupes/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-user-lifecycle
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Les comptes se créent sur la machine du lab, pas sur votre poste. Relevez
d'abord le nom de votre poste :

```bash
hostname
```

Entrez ensuite sur la machine du lab, puis relevez son nom :

```bash
dsoxlab ssh alma-rhcsa-1
hostname
```

```text
alma-rhcsa-1.lab
```

L'invite affiche maintenant `alma-rhcsa-1`. Tout ce qui suit se tape **là**.
`id` affiche l'UID et les groupes d'un compte. Question : à quels groupes
appartient le compte avec lequel vous êtes connecté ?

```bash
id student
```

**Réponse :**

```text
uid=1000(student) gid=1000(student) groups=1000(student),10(wheel)
```

Son groupe primaire est `student`, et il est membre secondaire de `wheel`, le
groupe qui a le droit d'utiliser `sudo` sur AlmaLinux.

## 📚 2. D'où viennent les valeurs par défaut

Ce que `useradd` ne reçoit pas en option, il le prend dans ses valeurs par
défaut :

```bash
useradd -D
```

```text
GROUP=100
GROUPS=
HOME=/home
INACTIVE=-1
EXPIRE=
SHELL=/bin/bash
SKEL=/etc/skel
USRSKEL=/usr/etc/skel
CREATE_MAIL_SPOOL=yes
LOG_INIT=yes
```

Le dossier personnel se crée sous `/home`, avec le contenu de `/etc/skel`, et
le shell par défaut est `/bin/bash`. Le premier UID attribué vient d'un autre
fichier :

```bash
grep UID_MIN /etc/login.defs
```

```text
UID_MIN                  1000
SYS_UID_MIN               201
SUB_UID_MIN		   524288
```

Sans option, un compte reçoit le premier UID libre à partir de 1000. Quand
l'UID est imposé, par exemple pour qu'il soit le même sur plusieurs machines,
on le donne à `useradd`.

## 📚 3. Créer un compte avec des attributs imposés

Créez d'abord les groupes, puis le compte. `-u` fixe l'UID, `-g` le groupe
primaire, `-G` les groupes secondaires, `-s` le shell, `-m` crée le dossier
personnel :

```bash
sudo groupadd labo
sudo groupadd revue
sudo groupadd docs
sudo useradd -u 2001 -g labo -G revue -s /bin/bash -m lea
id lea
getent passwd lea
```

```text
uid=2001(lea) gid=1006(labo) groups=1006(labo),1007(revue)
```

```text
lea:x:2001:1006::/home/lea:/bin/bash
```

Vos numéros de groupe sont différents. Question : dans la ligne de `getent`,
quels champs donnent l'UID, le groupe primaire, le dossier et le shell ?

**Réponse :** les champs sont séparés par `:`. Le troisième est l'UID (2001),
le quatrième le numéro du groupe primaire (`labo`), le sixième le dossier, le
septième le shell. Le `x` du deuxième indique que le mot de passe est dans
`/etc/shadow`.

Prédisez : que répond `useradd` si l'UID est déjà pris ?

```bash
sudo useradd -u 2001 tom
echo $?
```

**Réponse :**

```text
useradd: UID 2001 is not unique
```

```text
4
```

Le compte `tom` n'est pas créé.

## 📚 4. `-G` ou `-aG` : la nuance qui efface des groupes

`lea` doit aussi rejoindre `docs`. Ajoutez-le avec `-G`, puis relisez ses
groupes :

```bash
sudo usermod -G docs lea
id lea
```

```text
uid=2001(lea) gid=1006(labo) groups=1006(labo),1008(docs)
```

Question : qu'est-il arrivé à `revue` ?

**Réponse :** il a disparu. Avec `usermod`, `-G` **remplace** la liste des
groupes secondaires par celle qu'on lui donne. Le groupe primaire, lui, ne
bouge pas.

À vous : remettez `lea` dans `revue` sans la retirer de `docs`. Une option de
`usermod` fait ajouter au lieu de remplacer : cherchez-la dans `man usermod`.

**Réponse :**

```bash
sudo usermod -aG revue lea
id lea
```

```text
uid=2001(lea) gid=1006(labo) groups=1006(labo),1007(revue),1008(docs)
```

`-a`, pour *append*, ajoute à la liste. Il ne s'emploie qu'avec `-G`.

## 📚 5. Rendre un compte inutilisable

Quand quelqu'un part, on désactive souvent son compte plutôt que de le
supprimer : ses fichiers restent, et l'UID n'est pas réattribué par erreur.
Créez `tom` avec un mot de passe d'exemple. `chpasswd` lit `nom:mot de passe`
sur son entrée :

```bash
sudo useradd -m tom
echo tom:Exemple-tom-2026 | sudo chpasswd
```

`getent shadow` lit la ligne de `/etc/shadow` ; `cut -c1-6` n'en garde que les
6 premiers caractères, pour ne pas afficher le mot de passe chiffré :

```bash
sudo getent shadow tom | cut -c1-6
```

```text
tom:$y
```

Le mot de passe chiffré commence par `$y`. Verrouillez-le, puis relisez :

```bash
sudo usermod -L tom
sudo getent shadow tom | cut -c1-6
```

```text
tom:!$
```

`-L` place un `!` devant le mot de passe chiffré : plus aucun mot de passe ne
correspond. Question : `tom` peut-il encore se connecter avec une clé SSH ?

**Réponse :** oui. Une clé SSH ne passe pas par le mot de passe. Il faut aussi
faire expirer le compte. `chage -E 0` fixe l'expiration au jour 0, soit le
1ᵉʳ janvier 1970 :

```bash
sudo chage -E 0 tom
sudo chage -l tom
```

Extrait :

```text
Account expires						: Jan 01, 1970
```

Un compte expiré refuse toute connexion, clé comprise. Avec une clé SSH, le
refus ressemble à ceci :

```text
Your account has expired; please contact your system administrator.
```

Reste un dernier
chemin : root ou un administrateur qui ouvre un shell à son nom. À vous :
donnez à `tom` le shell `/sbin/nologin`, puis essayez d'ouvrir un shell à son
nom avec `sudo su - tom`.

**Réponse :**

```bash
sudo usermod -s /sbin/nologin tom
sudo su - tom
```

```text
This account is currently not available.
```

Mot de passe verrouillé, compte expiré, shell `nologin` : trois portes
fermées, et le compte existe toujours.

## 📚 6. Supprimer un compte, et ce qu'il reste après

Laissez un fichier au nom de `tom` hors de son dossier, comme un programme
l'aurait fait. `sudo -u tom` lance une commande sous son identité :

```bash
sudo -u tom touch /tmp/fichier-de-tom
```

Supprimez le compte **sans** option, puis demandez à qui appartient son ancien
dossier :

```bash
sudo userdel tom
stat -c %U /home/tom
```

```text
UNKNOWN
```

Le dossier est resté, et son propriétaire n'a plus de nom : les fichiers
gardent un UID qui ne correspond plus à aucun compte. Le prochain compte qui
recevrait cet UID en hériterait. `find -nouser` liste ces fichiers orphelins,
et `-xdev` reste sur le système de fichiers de `/` :

```bash
sudo find / -xdev -nouser
```

```text
/tmp/fichier-de-tom
/var/spool/mail/tom
/home/tom
/home/tom/.bash_logout
/home/tom/.bash_profile
/home/tom/.bashrc
```

Retirez-les :

```bash
sudo rm -r /home/tom /var/spool/mail/tom /tmp/fichier-de-tom
```

Prédisez : que reste-t-il de `lea` après `userdel -r` ?

```bash
sudo userdel -r lea
ls -d /home/lea
```

**Réponse :**

```text
ls: cannot access '/home/lea': No such file or directory
```

`-r` retire aussi le dossier personnel et la boîte aux lettres. Les fichiers de
`lea` ailleurs sur le disque, eux, resteraient : `find -nouser` les
trouverait.

## 📚 7. Nettoyer et ouvrir le challenge

Retirez les groupes du cours :

```bash
sudo groupdel labo
sudo groupdel revue
sudo groupdel docs
```

Revenez sur votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-user-lifecycle
dsoxlab run l2-user-lifecycle
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-user-lifecycle`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `useradd: UID … is not unique` | l'UID est déjà attribué | `getent passwd <uid>` pour savoir à qui |
| un groupe secondaire a disparu après `usermod` | `-G` sans `-a` remplace la liste | remettez les groupes perdus avec `usermod -aG` |
| `This account is currently not available.` | le shell du compte est `nologin` | c'est voulu pour un compte désactivé |
| `stat` donne `UNKNOWN` comme propriétaire | le compte a été supprimé, ses fichiers sont restés | `find / -xdev -nouser`, puis décider : réattribuer ou supprimer |
