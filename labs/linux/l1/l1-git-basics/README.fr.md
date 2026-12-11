# Initialiser un dépôt Git : commit, historique et branche

Git garde l'historique d'un dossier : chaque **commit** enregistre l'état des
fichiers suivis à un moment donné, avec un message et un auteur. Une
**branche** est une étiquette posée sur un commit, qui avance à chaque nouveau
commit fait sur elle. Tout se passe en local : un dépôt n'a pas besoin de
serveur.

Le cours vous fait pratiquer chaque geste sur un dépôt d'essai, à côté du
dossier de travail du lab. Le challenge vous demande ensuite de les enchaîner
seul.

Page associée : [Enregistrer ses modifications](https://www.stephane-robert.info/docs/developper/version/git/enregistrer-modifications/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-git-basics
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Vérifier Git et créer l'atelier

```bash
git --version
```

Une ligne comme `git version 2.43.0` doit s'afficher. Si la commande n'existe
pas, installez Git avec le gestionnaire de paquets : `sudo apt install git`
sur Debian ou Ubuntu, `sudo dnf install git` sur RHEL ou AlmaLinux. La leçon
[Installer et configurer Git](https://www.stephane-robert.info/docs/developper/version/git/installer-configurer-git/)
détaille cette étape.

Question : la commande `git switch`, utilisée plus loin, existe depuis Git
2.23. Votre version suffit-elle ?

**Réponse :**

Oui si le nombre affiché est 2.23 ou plus, ce qui est le cas des
distributions actuelles.

Créez ensuite le dossier d'essai et placez-vous dedans :

```bash
mkdir -p ~/atelier-git
cd ~/atelier-git
```

## 📚 2. Créer un dépôt et demander sa branche

```bash
git init carnet-demo
cd carnet-demo
ls -a
```

`git init` crée le dossier et y range un sous-dossier caché, `.git` : c'est
là que Git garde tout l'historique. Le supprimer efface l'historique. Les
lignes qui commencent par `hint:` sont des conseils, pas des erreurs.

Prédisez : la branche de départ s'appelle-t-elle `master` ou `main` ?

```bash
git branch --show-current
```

**Réponse :**

`master` si Git n'a jamais été réglé, `main` si vous avez réglé
`init.defaultBranch` en suivant la leçon d'installation. Les deux fonctionnent
de la même façon. Retenez le réflexe : demandez la branche, ne la supposez
pas.

## 📚 3. Suivre un fichier

```bash
echo "Carnet de bord de l atelier" > notes.txt
```

`git status -s` affiche l'état de chaque fichier sur deux colonnes : à gauche,
ce qui est prêt pour le prochain commit (on appelle cette zone l'**index**) ; à
droite, ce qui a changé dans le dossier. Prédisez le code affiché devant
`notes.txt` :

```bash
git status -s
```

**Réponse :**

```text
?? notes.txt
```

`??` : Git voit le fichier mais ne le suit pas encore.

`git add` place un fichier dans l'index. Prédisez le code après ces deux
commandes :

```bash
git add notes.txt
git status -s
```

**Réponse :**

```text
A  notes.txt
```

`A` dans la colonne de gauche : le fichier est ajouté à l'index, prêt à être
enregistré.

## 📚 4. Le premier commit et l'identité

```bash
git commit -m "Ajoute le carnet de bord"
```

Lisez la réponse de Git. Question : que lui manque-t-il ?

**Réponse :**

Votre identité, le nom et l'adresse de l'auteur du commit :

```text
Author identity unknown

*** Please tell me who you are.

Run

  git config --global user.email "you@example.com"
  git config --global user.name "Your Name"

to set your account's default identity.
Omit --global to set the identity only in this repository.
```

Si le commit passe du premier coup, une identité est déjà réglée sur votre
machine : passez à l'exercice 5.

À vous : la dernière phrase du message dit comment régler l'identité pour ce
seul dépôt. Tapez les deux commandes en conséquence, avec votre nom et une
adresse en `example.com`. Relisez-les, puis relancez le commit.

**Réponse :**

Sans `--global` :

```bash
git config user.name "Camille Martin"
git config user.email "camille@example.com"
git config user.name
git config user.email
git commit -m "Ajoute le carnet de bord"
```

Le réglage va dans `.git/config` et ne touche pas le reste de votre machine.
Le commit répond une ligne comme `[master (root-commit) 7d91b67] Ajoute le
carnet de bord`. `root-commit` dit que ce commit n'a pas de parent. Le code de
sept caractères est son empreinte, différente chez chacun.

## 📚 5. Ignorer un fichier, relire avant de commiter

```bash
echo "verifier les sauvegardes" > taches.txt
echo "sortie temporaire" > sortie.log
git status -s
```

```text
?? sortie.log
?? taches.txt
```

`sortie.log` est un fichier temporaire qui n'a rien à faire dans
l'historique. Un fichier `.gitignore` liste les motifs que Git doit ignorer.
À vous : complétez cette commande pour que `sortie.log` disparaisse de
`git status -s`.

```text
echo '*.___' > .gitignore
```

**Réponse :**

`echo '*.log' > .gitignore`. Le motif `*.log` couvre tout fichier qui finit
par `.log`. `git status -s` n'affiche plus que `.gitignore` et `taches.txt`.

À vous : ajoutez `taches.txt` et `.gitignore` à l'index, relisez ce qui va être
enregistré avec `git diff --staged`, puis commitez avec votre propre message.

**Réponse :**

`git add taches.txt .gitignore`, puis `git diff --staged` montre les lignes
ajoutées, précédées d'un `+`. `git commit -m "Ajoute les taches et ignore les
journaux"` enregistre le tout. Relire avant de commiter évite d'enregistrer un
mot de passe ou une clé : une fois dans l'historique, il y reste.

## 📚 6. Lire l'historique

```bash
git log --oneline
git ls-files
```

Questions : combien de commits ? Lequel est le plus récent ? `sortie.log`
est-il dans la liste des fichiers suivis ?

**Réponse :**

Deux commits, le plus récent en haut. `(HEAD -> master)`, ou `main`, marque
la branche où vous êtes. `git ls-files` affiche `.gitignore`, `notes.txt` et
`taches.txt` : `sortie.log` est sur le disque, mais Git ne le suit pas.

## 📚 7. Ouvrir une branche et y travailler

```bash
git branch brouillon
git branch
```

Prédisez : devant quelle branche s'affiche l'astérisque `*` ?

**Réponse :**

Devant la branche principale. `git branch brouillon` crée la branche sans
s'y placer. `git switch brouillon` vous y place, et `git switch -c nom` fait
les deux d'un coup.

À vous : placez-vous sur `brouillon`, ajoutez une ligne à `notes.txt` avec
`>>`, et commitez-la sur cette branche.

**Réponse :**

```bash
git switch brouillon
echo "une idee a creuser" >> notes.txt
git commit -am "Note une idee"
```

`-a` ajoute à l'index les fichiers déjà suivis qui ont changé, avant le
commit.

`git log --oneline --all` montre `brouillon` un commit plus loin que la
branche principale. Revenez sur la branche principale avec `git switch -`,
le tiret désignant la branche précédente. Prédisez ce qu'affiche
`cat notes.txt`.

**Réponse :**

```text
Carnet de bord de l atelier
```

La ligne ajoutée n'existe que sur `brouillon`. Git a remis le fichier dans
l'état du commit de la branche principale.

Prédisez maintenant : `git branch -d brouillon` va-t-il supprimer la
branche ?

**Réponse :**

Non. Git refuse avec une erreur qui dit que la branche `brouillon` est
`not fully merged` : elle porte un commit qui n'existe nulle part ailleurs. `-D` forcerait la suppression et
perdrait ce commit. Ne le faites pas ici.

## 📚 8. Rendre l'arbre propre

```bash
echo "relire le journal" >> taches.txt
echo "idee" > memo.txt
git status --porcelain
```

```text
 M taches.txt
?? memo.txt
```

Question : que veut dire l'espace au début de la première ligne ?

**Réponse :**

La colonne de gauche est vide : rien n'est dans l'index. Le `M` de droite dit
que `taches.txt` a changé dans le dossier.

Lancez `git commit -am "Complete les taches"`, puis `git status --porcelain`.
À vous : faites en sorte que cette dernière commande n'affiche plus rien.

**Réponse :**

Après `commit -am`, `?? memo.txt` reste : `-a` ne prend que les fichiers déjà
suivis. `git add memo.txt`, puis un commit. `git status --porcelain` n'affiche
alors plus rien : l'arbre de travail est propre. C'est ce que vérifie le
challenge.

## 🧹 Nettoyage

```bash
cd
rm -rf ~/atelier-git
```

Git range ses données internes en lecture seule. Sans `-f`, `rm -r`
demanderait une confirmation pour chacune d'elles.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Regardez ce qu'il contient :

```bash
ls -a
```

Le dossier est vide : c'est là que le dépôt `monprojet` du challenge doit
naître, directement. Attention : ce dossier se trouve dans le dossier du
catalogue, qui est lui-même un dépôt Git. Tant que vous n'êtes pas dans
`monprojet`, `git status` vous parle du catalogue.

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-git-basics`. `dsoxlab reset l1-git-basics` remet le dossier
dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `not a git repository` | vous êtes hors du dépôt | placez-vous dans le dossier du dépôt |
| `git status` parle d'un autre dépôt | vous êtes dans le catalogue, pas dans votre dépôt | placez-vous dans `monprojet` |
| `Author identity unknown` | aucune identité n'est réglée | `git config user.name` et `git config user.email` dans le dépôt |
| `git add` refuse un fichier ignoré | son nom correspond à un motif de `.gitignore` | changez le motif, ou ne suivez pas ce fichier |
| `git diff` n'affiche rien | les changements sont déjà dans l'index | `git diff --staged` |
| `not fully merged` à la suppression d'une branche | la branche porte un commit unique | gardez-la, ou fusionnez-la d'abord |
| `git branch` n'affiche rien | le dépôt n'a encore aucun commit | faites un premier commit |
| `Reinitialized existing Git repository` | `git init` relancé dans un dépôt existant | sans effet sur l'historique, rien à faire |
