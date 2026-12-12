# Appliquer une politique d'expiration et de complexité des mots de passe

Une politique de mots de passe se règle à trois endroits, qui n'ont pas la
même portée :

| Réglage | Où | Pour qui |
|---|---|---|
| durées d'un compte existant | `/etc/shadow`, par `chage` | ce compte seul |
| durées par défaut | `/etc/login.defs` | les comptes créés **après** le changement |
| complexité | `/etc/security/pwquality.conf` | tout mot de passe choisi ensuite |

Le cours travaille avec les comptes `zoe` et `yann`. Le challenge porte sur
`bob` : n'y touchez pas pendant le cours.

Page associée : [Gérer les utilisateurs et les groupes](https://www.stephane-robert.info/docs/admin-serveurs/linux/securiser/utilisateurs-groupes/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-password-policy
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

Relevez d'abord le nom de votre poste :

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

## 📚 2. Les durées d'un compte

Créez `zoe`, puis lisez sa ligne de `/etc/shadow`. `cut -d: -f1,4-6` garde le
nom et les champs 4 à 6 : l'âge minimal, l'âge maximal et l'avertissement, en
jours.

```bash
sudo useradd -m zoe
sudo getent shadow zoe | cut -d: -f1,4-6
```

```text
zoe:0:99999:7
```

Question : au bout de combien de jours `zoe` devra-t-elle changer de mot de
passe ?

**Réponse :** 99999 jours, soit jamais en pratique. Un âge minimal de 0 lui
permet aussi de changer de mot de passe autant de fois qu'elle veut, d'affilée.

`chage` règle ces durées : `-M` l'âge maximal, `-m` l'âge minimal, `-W`
l'avertissement avant expiration. Posez 90, 1 et 14, puis relisez :

```bash
sudo chage -M 90 -m 1 -W 14 zoe
sudo getent shadow zoe | cut -d: -f1,4-6
```

```text
zoe:1:90:14
```

`chage -l` affiche les mêmes valeurs en clair :

```bash
sudo chage -l zoe
```

Extrait :

```text
Minimum number of days between password change		: 1
Maximum number of days between password change		: 90
Number of days of warning before password expires	: 14
```

Question : à quoi sert un âge minimal de 1 jour ?

**Réponse :** sans lui, une utilisatrice obligée de changer de mot de passe
pourrait en changer plusieurs fois de suite, jusqu'à revenir à l'ancien.

## 📚 3. Le défaut système

Les comptes créés reçoivent leur âge maximal de `/etc/login.defs` :

```bash
grep ^PASS_MAX_DAYS /etc/login.defs
```

```text
PASS_MAX_DAYS	99999
```

Avec `sudo vi /etc/login.defs`, passez cette valeur à `45`. Créez ensuite
`yann`.

Prédisez : quel âge maximal aura `yann` ? Et `zoe` ?

```bash
sudo useradd -m yann
sudo getent shadow yann | cut -d: -f1,4-6
sudo getent shadow zoe | cut -d: -f1,4-6
```

**Réponse :**

```text
yann:0:45:7
```

```text
zoe:1:90:14
```

`yann`, créé après le changement, reçoit 45. `zoe` garde ses 90 jours :
`login.defs` ne sert qu'à la création. Un compte existant se règle avec
`chage`.

Remettez `PASS_MAX_DAYS` à `99999` dans `/etc/login.defs`.

## 📚 4. La complexité

`pwscore` lit un mot de passe sur son entrée et le juge avec les règles de
`/etc/security/pwquality.conf`, celles que `passwd` applique. Lisez la longueur
minimale en place, puis essayez un mot trop court :

```bash
grep minlen /etc/security/pwquality.conf
echo court | pwscore
```

```text
minlen = 6
```

```text
Password quality check failed:
 The password is shorter than 6 characters
```

Prédisez la réponse pour un mot de passe de 11 caractères, qui mélange les
quatre types de caractères :

```bash
echo Kx9-mQ2_vLp | pwscore
```

**Réponse :**

```text
100
```

Accepté, avec le meilleur score. À vous : avec `sudo vi`, exigez au moins 12
caractères dans `/etc/security/pwquality.conf`, puis relancez la même
commande, et essayez un mot de passe de 12 caractères.

**Réponse :** `minlen = 12`.

```bash
echo Kx9-mQ2_vLp | pwscore
echo Kx9-mQ2_vLp7 | pwscore
```

```text
Password quality check failed:
 The password is shorter than 12 characters
```

```text
40
```

Les 11 caractères sont refusés, les 12 acceptés. Le score baisse, parce que le
mot de passe ne dépasse plus guère le minimum.

## 📚 5. Le piège des fragments

Beaucoup d'outils lisent un dossier de fragments où chaque fichier ajoute ou
remplace un réglage. `pwquality` en a un :

```bash
ls /etc/security/pwquality.conf.d/
```

Il est vide. Déposez-y un fragment qui exige 30 caractères :

```bash
echo minlen = 30 | sudo tee /etc/security/pwquality.conf.d/99-demo.conf
```

Prédisez : le mot de passe de 12 caractères passe-t-il encore ?

```bash
echo Kx9-mQ2_vLp7 | pwscore
```

**Réponse :**

```text
40
```

Oui : le fragment est ignoré. `man pwquality.conf` dit que les fragments sont
lus **en premier**, puis le fichier principal, qui écrase ce qu'ils ont posé.
C'est l'inverse de `sysctl.d` ou de systemd, où le fragment l'emporte.

À vous : avec `sudo vi`, commentez la ligne `minlen` du fichier principal en
ajoutant `#` devant, puis relancez la même commande.

**Réponse :**

```text
Password quality check failed:
 The password is shorter than 30 characters
```

Le fragment était lu, il perdait l'arbitrage. Un `minlen` posé dans un fragment
ne compte que si le fichier principal n'en a pas. Un audit qui trouve un
fragment conforme et un fichier principal laxiste doit conclure que c'est le
laxiste qui s'applique.

Retirez le fragment, et remettez la ligne `minlen = 6`, sans `#`, dans le
fichier principal :

```bash
sudo rm /etc/security/pwquality.conf.d/99-demo.conf
```

## 📚 6. Nettoyer et ouvrir le challenge

Retirez les comptes du cours :

```bash
sudo userdel -r zoe
sudo userdel -r yann
```

Revenez sur votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-password-policy
dsoxlab run l2-password-policy
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-password-policy`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| un compte existant garde 99999 jours après un changement de `login.defs` | `login.defs` ne sert qu'à la création | `chage -M` sur ce compte |
| `pwscore` accepte un mot plus court que le `minlen` d'un fragment | le fichier principal a son propre `minlen`, qui l'emporte | changez `minlen` dans `/etc/security/pwquality.conf` |
| `bash: !…: event not found` | un `!` dans une commande est pris par l'historique de bash | évitez `!` dans les mots de passe d'essai, ou entourez-les de `'…'` |
