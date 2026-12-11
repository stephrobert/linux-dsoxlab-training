# Écrire un premier script Bash : variables, boucle et condition

Un script Bash est un fichier texte qui contient des commandes, lues et
lancées l'une après l'autre. Il peut recevoir des arguments, garder des
valeurs dans des variables, répéter une action sur chaque ligne d'un fichier
et décider de son code de retour. Ce code dit aux autres programmes si le
script a réussi.

Page associée : [Écrire un premier script](https://www.stephane-robert.info/docs/admin-serveurs/linux/fondamentaux/efficace-shell/premier-script/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-bash-script
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Installer et prendre en main l'éditeur nano

Un script de plusieurs lignes s'écrit dans un éditeur de texte. Ce cours
utilise `nano`. Vérifiez qu'il est installé :

```bash
command -v nano
```

Si la commande n'affiche rien, `nano` manque : c'est fréquent sur une
installation minimale. Installez-le. `sudo` demande votre mot de passe.

Sur Debian ou Ubuntu :

```bash
sudo apt install nano
```

Sur RHEL ou AlmaLinux :

```bash
sudo dnf install nano
```

`nano fichier` ouvre le fichier, ou le crée s'il n'existe pas. Vous tapez
votre texte directement. En bas de l'écran, `^` veut dire la touche `Ctrl` :
`Ctrl+O` puis `Entrée` enregistre, `Ctrl+X` quitte.

Si vous ne pouvez pas installer `nano`, `vi` est présent sur toutes ces
distributions : `i` pour écrire, puis `Échap` et `:wq` suivi d'`Entrée` pour
enregistrer et quitter.

## 📚 2. Construire les journaux d'essai

Créez un dossier d'essai et placez-vous dedans :

```bash
mkdir -p ~/atelier-scripts
cd ~/atelier-scripts
```

Les exercices travaillent sur un journal de sauvegardes, au format
`date site état`. La première ligne est donnée :

```bash
echo '2026-07-19 comptabilite ok' > journal.txt
```

À vous : ajoutez trois lignes avec `>>`, dont une dont l'état vaut `echec`.
Créez ensuite `journal-propre.txt` avec deux lignes en `ok`.

**Réponse :**

Par exemple :

```bash
echo '2026-07-19 messagerie ok' >> journal.txt
echo '2026-07-20 comptabilite echec' >> journal.txt
echo '2026-07-20 messagerie ok' >> journal.txt
echo '2026-07-21 comptabilite ok' > journal-propre.txt
echo '2026-07-21 messagerie ok' >> journal-propre.txt
```

Question : combien de lignes `ok` et `echec` contient `journal.txt` ?

**Réponse :**

Trois `ok` et un `echec`, quatre lignes en tout. Notez ces nombres : vos
scripts devront les retrouver.

## 📚 3. Écrire et lancer un premier script

Ouvrez `nano bonjour.sh` et tapez ces deux lignes, puis enregistrez et
quittez :

```bash
#!/usr/bin/env bash
echo "Bonjour $USER"
```

La première ligne s'appelle le **shebang** : elle dit quel programme doit
lire le fichier, ici `bash`.

Prédisez : `./bonjour.sh` va-t-il se lancer ?

```bash
./bonjour.sh
echo $?
```

**Réponse :**

Non : le shell répond `Permission denied`, et `echo $?` affiche `126`. `$?`
contient le code de retour de la dernière commande : `126` veut dire « trouvé,
mais pas exécutable ». Un fichier neuf n'a jamais le droit `x`.

À vous : rendez le script exécutable, puis relancez-le.

**Réponse :**

`chmod +x bonjour.sh`, puis `./bonjour.sh` affiche `Bonjour` suivi de votre
nom d'utilisateur.

Lancez-le maintenant sans `./` :

```bash
bonjour.sh
echo $?
```

**Réponse :**

Le shell répond `command not found`, et `$?` vaut `127` : « pas trouvé ». Le
shell ne cherche pas les commandes dans le dossier courant. `./` lui donne le
chemin exact.

## 📚 4. Ranger une valeur dans une variable

Prédisez ce que répond le shell à cette ligne, tapée dans le terminal :

```bash
nom = alice
```

**Réponse :**

`nom: command not found`. Avec des espaces, le shell lit une commande `nom`
suivie de deux arguments. `echo "[$nom]"` affiche alors `[]` : la variable
est vide.

À vous : corrigez l'affectation pour que `echo "[$nom]"` affiche `[alice]`.

**Réponse :**

`nom=alice`, sans espace autour du `=`. `$nom` lit ensuite la valeur.

## 📚 5. Recevoir un argument

Écrivez `args.sh` avec `nano`, puis rendez-le exécutable :

```bash
#!/usr/bin/env bash
echo "premier : $1"
echo "nombre : $#"
```

`$1` contient le premier argument du script, `$#` le nombre d'arguments.
Prédisez ce qu'affichent ces deux lancements :

```bash
./args.sh journal.txt
./args.sh
```

**Réponse :**

```text
premier : journal.txt
nombre : 1
premier : 
nombre : 0
```

Sans argument, `$1` est vide et le script continue sans erreur. Un script qui
attend un fichier doit penser à ce cas.

## 📚 6. Lire un fichier ligne par ligne

`while read` lit une ligne à chaque tour de boucle et range ses mots dans des
variables, dans l'ordre. `< "$1"` après `done` donne le fichier reçu en
argument à toute la boucle. Écrivez `lire.sh` en complétant le troisième nom
de variable :

```text
#!/usr/bin/env bash
while read -r date site ____; do
  echo "site=$site etat=$etat"
done < "$1"
```

Rendez-le exécutable. Prédisez : combien de lignes affichera
`./lire.sh journal.txt` ?

**Réponse :**

Le troisième nom est `etat`, puisque la ligne `echo` le lit. Le script
affiche quatre lignes, une par ligne du journal :

```text
site=comptabilite etat=ok
site=messagerie etat=ok
site=comptabilite etat=echec
site=messagerie etat=ok
```

## 📚 7. Compter avec une condition

Copiez le script, puis ouvrez la copie :

```bash
cp lire.sh echecs.sh
nano echecs.sh
```

Le script doit afficher `ECHECS=<n>` et `TOTAL=<n>`. Avant la boucle,
ajoutez `echecs=0` et `total=0`. `$(( ))` fait un calcul entier : dans la
boucle, remplacez la ligne `echo` par `total=$((total + 1))`, puis complétez
cette ligne :

```text
  if [ "$etat" = ____ ]; then echecs=____; fi
```

Après `done`, ajoutez deux lignes `echo` qui affichent `ECHECS=` et `TOTAL=`
suivis des compteurs.

**Réponse :**

```bash
#!/usr/bin/env bash
echecs=0
total=0
while read -r date site etat; do
  total=$((total + 1))
  if [ "$etat" = echec ]; then echecs=$((echecs + 1)); fi
done < "$1"
echo "ECHECS=$echecs"
echo "TOTAL=$total"
```

`./echecs.sh journal.txt` affiche `ECHECS=1` et `TOTAL=4`, les nombres de
l'exercice 2. `=` compare le mot exact : une majuscule ou une faute de frappe
dans le journal laisse le compteur à 0.

## 📚 8. Choisir le code de retour

`exit` termine le script avec le code qu'on lui donne. `[ "$echecs" -gt 0 ]`
est vrai quand le compteur est plus grand que 0.

À vous : terminez `echecs.sh` pour qu'il sorte avec le code `1` s'il y a au
moins un échec, et `0` sinon, avec un `exit` dans chaque cas.

**Réponse :**

Ajoutez à la fin :

```bash
if [ "$echecs" -gt 0 ]; then
  exit 1
fi
exit 0
```

Prédisez le code de retour de chaque lancement, puis vérifiez :

```bash
./echecs.sh journal.txt
echo $?
./echecs.sh journal-propre.txt
echo $?
```

**Réponse :**

`1` pour `journal.txt`, `0` pour `journal-propre.txt`. Tapez `echo $?` une
seconde fois : il affiche `0`, car `$?` donne le code de la dernière commande,
qui est maintenant le premier `echo`.

Testez toujours les deux cas. Un script qui écrirait `exit 1` sans condition
passerait le test sur `journal.txt` et échouerait sur `journal-propre.txt`.

Dernière vérification : mettez un `#` au début des quatre lignes ajoutées,
pour les transformer en commentaires. Prédisez le code de retour sur
`journal.txt`, qui contient un échec.

**Réponse :**

`0`. Sans `exit`, le script rend le code de sa dernière commande, le dernier
`echo`, qui a réussi. Il annonce un succès malgré l'échec. Retirez les `#`.

## 📚 9. Le compteur resté à zéro

Écrivez `panne.sh` et rendez-le exécutable :

```bash
#!/usr/bin/env bash
total=0
cat "$1" | while read -r date site etat; do
  total=$((total + 1))
done
echo "TOTAL=$total"
```

Prédisez ce qu'affiche `./panne.sh journal.txt`.

**Réponse :**

`TOTAL=0`, alors que le journal a quatre lignes.

`bash -x` affiche chaque commande avant de la lancer, précédée d'un `+`.
Lancez `bash -x ./panne.sh journal.txt`. Question : `total` augmente-t-il
dans la boucle ? Que vaut-il à la dernière ligne ?

**Réponse :**

La trace montre `+ total=1` jusqu'à `+ total=4`, puis `+ echo TOTAL=0`.
Derrière un tube `|`, la boucle tourne dans une copie du shell. Cette copie
disparaît à la fin du tube, avec son compteur.

À vous : corrigez le script sans changer l'intérieur de la boucle.

**Réponse :**

Retirez `cat "$1" |` et donnez le fichier après `done`, comme à
l'exercice 6 : `done < "$1"`. Le script affiche `TOTAL=4`.

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-scripts
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Affichez le fichier du challenge sans le
modifier :

```bash
cat serveurs.txt
```

Chaque ligne contient un nom et un état. Suivez maintenant l'énoncé du
challenge (`dsoxlab challenge`). Quand vous avez fini, cliquez sur
**4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-bash-script`. `dsoxlab reset l1-bash-script` remet le
dossier dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `Permission denied`, code 126 | le script n'a pas le droit `x` | `chmod +x` sur le script |
| `command not found`, code 127 | le script est lancé sans `./` | lancez `./script.sh` |
| `nom: command not found` | des espaces autour du `=` d'une affectation | `nom=valeur`, sans espace |
| un compteur reste à 0 | la boucle est derrière un tube, ou le mot comparé diffère | `done < fichier` ; vérifiez le mot exact |
| le script sort avec 0 malgré une erreur | aucun `exit` ne dépend du comptage | terminez par un `exit` conditionnel |
| `nano: command not found` | `nano` n'est pas installé | installez-le (exercice 1) ou utilisez `vi` |
