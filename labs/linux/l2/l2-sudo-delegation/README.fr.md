# Déléguer des droits sudo limités avec un fichier de /etc/sudoers.d

`sudo` lance une commande sous une autre identité, root le plus souvent, si sa
politique l'autorise. Cette politique se lit dans `/etc/sudoers` et dans les
fichiers de `/etc/sudoers.d`. Une règle dit **qui** peut lancer **quelle**
commande, **en tant que qui**, et si un mot de passe est demandé. Déléguer au
plus juste, c'est écrire une règle qui ne donne que la commande utile.

Le cours travaille avec le groupe `astreinte` et le compte `veilleur`, qui
reçoivent `journalctl`. Le challenge porte sur le groupe `operators` : n'y
touchez pas pendant le cours.

Page associée : [Déléguer avec sudo](https://www.stephane-robert.info/docs/admin-serveurs/linux/securiser/sudo/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-sudo-delegation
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

## 📚 2. Le point de départ

Créez le groupe et son membre, puis demandez à sudo ce que `veilleur` a le
droit de faire. `sudo -l -U` lit la politique d'un autre compte :

```bash
sudo groupadd astreinte
sudo useradd -m -G astreinte veilleur
sudo -l -U veilleur
```

```text
User veilleur is not allowed to run sudo on alma-rhcsa-1.
```

Aucun droit. Le compte `ops` du challenge est dans le même état.

## 📚 3. Écrire la règle, et la valider

On n'édite jamais un fichier de sudo avec un éditeur ordinaire : une faute de
syntaxe peut bloquer tout `sudo` sur la machine. `visudo` ouvre le fichier dans
`vi`, et refuse de l'enregistrer si la syntaxe est fausse. `-f` désigne un
fichier de `/etc/sudoers.d` :

```bash
sudo visudo -f /etc/sudoers.d/astreinte
```

Écrivez une seule ligne, puis enregistrez :

```text
%astreinte ALL=(root) /usr/bin/journalctl
```

Lue de gauche à droite : les membres du groupe `astreinte` (le `%` désigne un
groupe), sur toutes les machines (`ALL`), peuvent lancer en tant que `root`
la commande `/usr/bin/journalctl`. Le chemin est complet : un nom sans chemin
serait refusé.

`visudo -c` relit toute la politique. Prédisez son verdict :

```bash
sudo visudo -c
echo $?
```

**Réponse :**

```text
/etc/sudoers.d/astreinte: bad permissions, should be mode 0440
/etc/sudoers: parsed OK
/etc/sudoers.d/90-cloud-init-users: parsed OK
```

```text
1
```

La syntaxe est bonne, les droits du fichier non. Lisez-les :

```bash
sudo stat -c %a /etc/sudoers.d/astreinte
```

```text
640
```

`visudo -f` a créé le fichier en `640`. À vous : donnez-lui les droits que
`visudo -c` attend, puis relancez la vérification.

**Réponse :**

```bash
sudo chmod 0440 /etc/sudoers.d/astreinte
sudo visudo -c
```

```text
/etc/sudoers: parsed OK
/etc/sudoers.d/90-cloud-init-users: parsed OK
/etc/sudoers.d/astreinte: parsed OK
```

## 📚 4. Lire la politique effective

Demandez de nouveau ce que `veilleur` peut faire :

```bash
sudo -l -U veilleur
```

Extrait :

```text
User veilleur may run the following commands on alma-rhcsa-1:
    (root) /usr/bin/journalctl
```

`sudo -l -U` montre ce que sudo appliquera vraiment, toutes règles et tous
fichiers réunis. C'est lui qu'on lit pour vérifier une délégation, pas le
fichier qu'on vient d'écrire.

## 📚 5. Le mot de passe, et le refus

`sudo -u veilleur` lance une commande en tant que `veilleur`. Faites-lui lancer
`journalctl` par sudo. `-n` interdit à sudo de demander un mot de passe : il
échoue au lieu d'attendre.

```bash
sudo -u veilleur sudo -n /usr/bin/journalctl --version
```

```text
sudo: a password is required
```

Question : pourquoi, alors que la règle autorise `journalctl` ?

**Réponse :** la règle l'autorise **avec** le mot de passe de `veilleur`. Une
tâche automatique ou un script n'aurait personne pour le taper.

À vous : avec `sudo visudo -f /etc/sudoers.d/astreinte`, modifiez la règle pour
qu'aucun mot de passe ne soit demandé, puis relancez la même commande. Le mot
à ajouter se place juste avant la commande : cherchez-le dans `man sudoers`.

**Réponse :**

```text
%astreinte ALL=(root) NOPASSWD: /usr/bin/journalctl
```

```bash
sudo -u veilleur sudo -n /usr/bin/journalctl --version
```

Extrait :

```text
systemd 257 (257-33.el10.alma.2-g6a45444)
```

Prédisez : `veilleur` peut-il lire `/etc/shadow` ?

```bash
sudo -u veilleur sudo -n /usr/bin/cat /etc/shadow
```

**Réponse :**

```text
sudo: a password is required
```

Non. Aucune règle sans mot de passe ne couvre `cat`, et `-n` interdit d'en
demander un. Sans `-n`, sudo demanderait le mot de passe de `veilleur`, puis
refuserait.

## 📚 6. Ce que déléguer un programme donne vraiment

Une règle donne une commande, mais tout ce que cette commande sait faire vient
avec. Un pager comme `less` sait lancer un autre programme : `!` suivi d'une
commande, dans `less`, l'exécute. Donnez `less` à `veilleur`, dans un fichier à
part :

```bash
sudo visudo -f /etc/sudoers.d/zz-less
```

```text
veilleur ALL=(root) NOPASSWD: /usr/bin/less
```

Donnez-lui les droits `0440`, puis faites ouvrir un fichier anodin à
`veilleur` :

```bash
sudo -u veilleur sudo /usr/bin/less /etc/hostname
```

Dans `less`, tapez `!id` puis Entrée. Prédisez ce que `id` va répondre.

**Réponse :**

```text
uid=0(root) gid=0(root) groups=0(root) context=unconfined_u:unconfined_r:unconfined_t:s0-s0:c0.c1023
```

`id` a tourné en root : `veilleur` peut lancer n'importe quoi. Appuyez sur
Entrée, puis `q` pour quitter, et retirez cette règle :

```bash
sudo rm /etc/sudoers.d/zz-less
```

`journalctl` ouvre aussi un pager. Lancé par sudo, il le met en mode
sécurisé : le même `!id` y répond `Command not available`. Ce n'est pas vrai de
tout programme. Avant de déléguer, on se demande si la
commande peut en lancer une autre : un éditeur, un pager, un interpréteur
donnent root.

## 📚 7. Nettoyer et ouvrir le challenge

Retirez la règle, le compte et le groupe du cours, puis vérifiez que la
politique reste valide :

```bash
sudo rm /etc/sudoers.d/astreinte
sudo userdel -r veilleur
sudo groupdel astreinte
sudo visudo -c
```

```text
/etc/sudoers: parsed OK
/etc/sudoers.d/90-cloud-init-users: parsed OK
```

Revenez sur votre poste, puis remettez le lab à neuf :

```bash
exit
dsoxlab clean l2-sudo-delegation
dsoxlab run l2-sudo-delegation
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l2-sudo-delegation`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `bad permissions, should be mode 0440` | le fichier n'a pas les droits que sudo attend | `chmod 0440` sur le fichier |
| `sudo: a password is required` avec `-n` | la règle demande un mot de passe, ou aucune règle ne couvre la commande | `sudo -l -U <compte>` pour lire ce qui est autorisé |
| `User … is not allowed to run sudo` | aucune règle pour ce compte ni ses groupes | vérifiez le `%` devant un nom de groupe, et l'appartenance au groupe avec `id` |
