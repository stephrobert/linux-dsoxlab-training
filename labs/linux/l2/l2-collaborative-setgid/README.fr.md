# Monter un dossier collaboratif avec le bit set-GID

Un dossier partagé par une équipe pose trois questions, et chacune a sa
réponse :

| Question | Réponse |
|---|---|
| À quel groupe appartient un nouveau fichier ? | le bit **set-GID** du dossier |
| Le groupe peut-il l'écrire ? | l'**umask** de celui qui le crée |
| Qui peut le supprimer ? | le **sticky bit** du dossier |

Le cours travaille dans `/srv/chantier`, avec le groupe `redaction` et ses
membres `nadia` et `pierre`. Le challenge porte sur `/srv/partage` et le groupe
`devteam` : n'y touchez pas pendant le cours.

Page associée : [Permissions et propriété des fichiers](https://www.stephane-robert.info/docs/securiser/durcissement/permissions-ownership/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-collaborative-setgid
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

## 📚 2. Le décor

Créez le groupe, ses deux membres, et un dossier qui appartient au groupe et
lui donne tous les droits :

```bash
sudo groupadd redaction
sudo useradd -m -G redaction nadia
sudo useradd -m -G redaction pierre
sudo mkdir /srv/chantier
sudo chgrp redaction /srv/chantier
sudo chmod 770 /srv/chantier
stat -c %A /srv/chantier
```

```text
drwxrwx---
```

`stat -c %A` affiche les droits sous la forme de `ls -l`.

## 📚 3. Le problème : chaque fichier garde le groupe de son auteur

`sudo -u nadia` lance une commande en tant que `nadia`. Faites-lui créer un
fichier, puis demandez son groupe avec `stat -c %G` :

```bash
sudo -u nadia touch /srv/chantier/note.md
sudo stat -c %G /srv/chantier/note.md
```

```text
nadia
```

Question : pourquoi pas `redaction` ?

**Réponse :** un nouveau fichier prend le groupe **primaire** de son auteur.
Celui de `nadia` est `nadia`, son groupe personnel. Le groupe `redaction`
n'est qu'un groupe secondaire.

## 📚 4. Poser le bit set-GID

Sur un dossier, le bit set-GID fait prendre à chaque nouveau fichier le groupe
du **dossier**. Posez-le, puis relisez les droits :

```bash
sudo chmod g+s /srv/chantier
stat -c %A /srv/chantier
```

```text
drwxrws---
```

Le `x` du groupe est devenu `s`. Prédisez le groupe d'un fichier créé
maintenant par `nadia` :

```bash
sudo -u nadia touch /srv/chantier/agenda.md
sudo stat -c %G /srv/chantier/agenda.md
```

**Réponse :**

```text
redaction
```

`note.md`, créé avant, garde le groupe `nadia` : le bit n'agit qu'à la
création.

## 📚 5. Le `S` majuscule

Retirez au groupe le droit de traverser le dossier, puis relisez :

```bash
sudo chmod g-x /srv/chantier
stat -c %A /srv/chantier
```

```text
drwxrwS---
```

Un `S` majuscule veut dire : bit set-GID posé, **sans** le `x` en dessous. Les
membres ne peuvent plus entrer dans le dossier, le bit ne sert à rien. Remettez
le `x` :

```bash
sudo chmod g+x /srv/chantier
```

## 📚 6. Le bon groupe ne suffit pas : l'umask

`agenda.md` est au groupe `redaction`. `test -w` dit si un compte peut écrire,
sans rien écrire : un code 0 veut dire oui. Prédisez la réponse pour `pierre` :

```bash
sudo -u pierre test -w /srv/chantier/agenda.md
echo $?
sudo stat -c %A /srv/chantier/agenda.md
```

**Réponse :**

```text
1
```

```text
-rw-r--r--
```

Non : le groupe peut lire, pas écrire. Le set-GID donne le groupe, aucun
droit. Les droits d'un nouveau fichier viennent de l'**umask** de son auteur,
la liste des droits retirés à la création.

Ouvrez un shell de connexion en tant que `nadia`, et lisez son umask :

```bash
sudo -iu nadia
umask
```

```text
0022
```

`022` retire l'écriture au groupe et aux autres. `007` ne retire rien au
groupe et tout aux autres. Toujours dans le shell de `nadia`, changez l'umask,
créez un fichier, puis revenez à votre compte :

```bash
umask 007
touch /srv/chantier/compte-rendu.md
exit
```

À vous : lisez les droits de `compte-rendu.md`, puis vérifiez que `pierre`
peut l'écrire.

**Réponse :**

```bash
sudo stat -c %A /srv/chantier/compte-rendu.md
sudo -u pierre test -w /srv/chantier/compte-rendu.md
echo $?
```

```text
-rw-rw----
```

```text
0
```

Un `umask` tapé dans un shell disparaît avec lui. Pour qu'il revienne à chaque
connexion de `nadia`, ajoutez-le à son `~/.bashrc`, lu à chaque shell :

```bash
sudo -iu nadia
echo umask 007 >> ~/.bashrc
exit
```

Ouvrez un nouveau shell de `nadia` et lisez son umask : il vaut `0007`.

## 📚 7. Rattraper ce qui existait déjà

`note.md` date d'avant le set-GID : il est au groupe `nadia`, en `-rw-r--r--`.
À vous : donnez-le au groupe `redaction`, avec l'écriture pour le groupe, puis
vérifiez que `pierre` peut l'écrire.

**Réponse :**

```bash
sudo chgrp redaction /srv/chantier/note.md
sudo chmod g+w /srv/chantier/note.md
sudo -u pierre test -w /srv/chantier/note.md
echo $?
```

```text
0
```

## 📚 8. Empêcher les suppressions croisées : le sticky bit

`pierre` ne peut pas écrire dans `agenda.md`, qui est en `-rw-r--r--`.
Prédisez : peut-il le supprimer ?

```bash
sudo -u pierre rm /srv/chantier/agenda.md
sudo ls /srv/chantier
```

**Réponse :**

```text
compte-rendu.md
note.md
```

Oui, il l'a supprimé. Supprimer un fichier, c'est modifier le **dossier** qui
le liste, et le groupe a l'écriture sur le dossier. Le **sticky bit** ne laisse
supprimer un fichier qu'à son propriétaire, au propriétaire du dossier et à
root. Posez-le :

```bash
sudo chmod +t /srv/chantier
stat -c %A /srv/chantier
```

```text
drwxrws--T
```

Le `T` en dernière position est le sticky bit. Il est en majuscule parce que
les autres n'ont pas le `x`, ce qui est voulu ici. À vous : faites recréer
`agenda.md` par `nadia`, puis essayez de nouveau de le supprimer en tant que
`pierre`.

**Réponse :**

```bash
sudo -u nadia touch /srv/chantier/agenda.md
sudo -u pierre rm /srv/chantier/agenda.md
```

```text
rm: cannot remove '/srv/chantier/agenda.md': Operation not permitted
```

## 📚 9. Nettoyer et ouvrir le challenge

Retirez le dossier, les comptes et le groupe du cours :

```bash
sudo rm -r /srv/chantier
sudo userdel -r nadia
sudo userdel -r pierre
sudo groupdel redaction
```

Revenez sur votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-collaborative-setgid
dsoxlab run l2-collaborative-setgid
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-collaborative-setgid`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| un nouveau fichier garde le groupe de son auteur | pas de bit set-GID sur le dossier | `chmod g+s` sur le dossier |
| `S` majuscule dans les droits du groupe | set-GID sans le droit de traverser | `chmod g+x` sur le dossier |
| le bon groupe, mais un membre ne peut pas écrire | l'umask de l'auteur retire l'écriture au groupe | `umask 007` dans le `~/.bashrc` des membres |
| un membre supprime les fichiers des autres | pas de sticky bit | `chmod +t` sur le dossier |
| `Operation not permitted` sur `rm` | le sticky bit protège ce fichier | seul son propriétaire, celui du dossier ou root le supprime |
