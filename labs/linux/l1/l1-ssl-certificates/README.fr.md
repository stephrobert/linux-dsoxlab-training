# Inspecter un certificat TLS avec openssl

Un certificat TLS est la carte d'identité d'un serveur : il dit pour qui il
est émis, qui l'a signé, de quand à quand il est valide, et il porte la clé
publique du serveur. Il se range dans un fichier texte, mais ce texte est
codé. `openssl x509` le décode et en affiche chaque information, hors ligne,
sur le fichier.

Le cours travaille sur trois certificats d'exercice fournis avec le lab. Le
challenge porte sur un quatrième.

Page associée : [Diagnostic TLS](https://www.stephane-robert.info/docs/reseaux/fondamentaux/tls-diagnostic/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé : le terminal est ouvert dans son dossier de travail. Sinon, lancez le
lab :

```bash
dsoxlab run l1-ssl-certificates
```

Affichez le chemin du dossier de travail avec `pwd` et gardez-le sous les
yeux : vous y reviendrez pour le challenge.

## 📚 1. Vérifier openssl et préparer l'atelier

```bash
command -v openssl
```

Si la commande n'affiche rien, `openssl` manque : c'est le cas d'une
installation minimale d'AlmaLinux. Installez-le avec
`sudo dnf install openssl` sur RHEL ou AlmaLinux, ou `sudo apt install openssl`
sur Debian ou Ubuntu.

Depuis le dossier de travail du lab, copiez les trois certificats d'exercice
dans un dossier à part, puis placez-vous dedans :

```bash
mkdir -p ~/atelier-tls
cp atelier.crt vitrine.crt ancien.crt ~/atelier-tls/
cd ~/atelier-tls
ls
```

```text
ancien.crt
atelier.crt
vitrine.crt
```

## 📚 2. Un certificat est un texte codé

Prédisez : `cat atelier.crt` affiche-t-il le nom du serveur ?

**Réponse :**

Non. `cat` affiche un bloc de lettres et de chiffres entre
`-----BEGIN CERTIFICATE-----` et `-----END CERTIFICATE-----`. C'est le format
PEM : le contenu est codé.

`openssl x509` décode le certificat donné après `-in`. `-subject` affiche son
sujet, c'est-à-dire pour qui il est émis :

```bash
openssl x509 -in atelier.crt -noout -subject
```

```text
subject=C = FR, O = DSOXLab, CN = atelier.lab
```

Selon la version d'`openssl`, les espaces autour des `=` peuvent manquer :
`subject=C=FR, O=DSOXLab, CN=atelier.lab`. `CN` est le nom du serveur.

Relancez la commande sans `-noout`. Question : que fait cette option ?

**Réponse :**

Sans `-noout`, `openssl` affiche en plus le bloc codé du certificat, après la
ligne `subject=`. `-noout` le retire de la sortie.

## 📚 3. Qui l'a signé

Le signataire d'un certificat s'appelle l'émetteur, *issuer* en anglais. À
vous : affichez l'émetteur d'`atelier.crt`.

**Réponse :**

```bash
openssl x509 -in atelier.crt -noout -issuer
```

```text
issuer=C = FR, O = DSOXLab, CN = Autorite Atelier
```

Une autorité, `Autorite Atelier`, a signé ce certificat.

`vitrine.crt` est auto-signé : le serveur a signé sa propre carte. Prédisez ce
que vous verrez en affichant son sujet et son émetteur, avec les deux options
dans la même commande.

**Réponse :**

```text
subject=C = FR, O = DSOXLab, CN = vitrine.lab
issuer=C = FR, O = DSOXLab, CN = vitrine.lab
```

Le sujet et l'émetteur sont identiques.

## 📚 4. Jusqu'à quand

`-dates` affiche les deux dates de validité. À vous : affichez celles
d'`ancien.crt`.

**Réponse :**

```bash
openssl x509 -in ancien.crt -noout -dates
```

```text
notBefore=Mar  1 00:00:00 2020 GMT
notAfter=Mar  1 00:00:00 2021 GMT
```

Question : ce certificat est-il encore valide aujourd'hui ? `date` donne la
date du jour.

**Réponse :**

Non. `notBefore` veut dire « pas avant », `notAfter` « pas après ». La date
de `notAfter` est passée : le certificat est expiré, et un client le refuse.
`openssl` le lit quand même : lire un certificat ne dit rien de sa validité.

## 📚 5. L'empreinte

L'empreinte est un résumé calculé sur tout le certificat. Deux copies
identiques ont la même empreinte ; un seul octet changé la change entièrement.

```bash
openssl x509 -in atelier.crt -noout -fingerprint -sha256
```

```text
sha256 Fingerprint=0E:C6:55:6D:88:2E:48:11:13:2F:05:E3:7A:4E:40:6F:8C:60:8D:2E:D1:FC:61:2E:69:3E:9B:F9:6E:94:D8:FA
```

`-sha256` choisit l'algorithme. Faites une copie du certificat :

```bash
cp atelier.crt copie.crt
```

Prédisez l'empreinte de `copie.crt`, puis celle de `vitrine.crt`.

**Réponse :**

`copie.crt` a exactement la même empreinte qu'`atelier.crt`. `vitrine.crt` en
a une tout autre, qui commence par `88:D5:54`. C'est ainsi qu'on vérifie que
le certificat déployé est bien celui qu'on attend.

## 📚 6. Trouver l'option de la clé publique

Le certificat contient la clé publique du serveur. À vous : trouvez dans
l'aide d'`openssl x509` l'option qui l'affiche, puis lancez-la sur
`atelier.crt`.

```bash
openssl x509 -help
```

**Réponse :**

La ligne `-pubkey  Print the public key in PEM format` la décrit.

```bash
openssl x509 -in atelier.crt -noout -pubkey
```

La sortie est un bloc entre `-----BEGIN PUBLIC KEY-----` et
`-----END PUBLIC KEY-----`.

## 📚 7. La redirection qui laisse un fichier vide

Le nom du certificat est mal tapé dans cette commande :

```bash
openssl x509 -in atelier.cert -noout -subject > qui.txt
```

Prédisez : `qui.txt` existe-t-il ? Que contient-il ? Vérifiez avec `ls -l`
et `cat`.

**Réponse :**

Un message d'erreur s'affiche dans le terminal. Il commence par
`Could not open file or uri for loading certificate from atelier.cert`.
`qui.txt` existe pourtant, et il est vide : le shell crée le fichier du `>`
avant de lancer la commande, qui échoue ensuite.

À vous : corrigez la commande, puis vérifiez le contenu de `qui.txt`.

**Réponse :**

Avec `atelier.crt`, `qui.txt` contient la ligne `subject=…`. Un fichier qui
existe ne prouve rien : vérifiez toujours son contenu.

## 🧹 Nettoyage

```bash
cd
rm -r ~/atelier-tls
```

`-r` supprime le dossier et tout ce qu'il contient.

## 🎯 Le challenge

Revenez dans le dossier de travail du lab : `cd`, une espace, puis le chemin
relevé au début avec `pwd`. Le challenge porte sur `serveur.crt`, que vous
lisez sans le modifier.

Suivez maintenant l'énoncé du challenge (`dsoxlab challenge`). Quand vous avez
fini, cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l1-ssl-certificates`. `dsoxlab reset l1-ssl-certificates` remet
le dossier dans son état de départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `openssl: command not found` | `openssl` n'est pas installé | installez-le (exercice 1) |
| `Could not open file … for loading certificate` | le fichier n'existe pas sous ce nom | vérifiez le nom avec `ls` |
| le bloc codé s'affiche avec l'information | `-noout` manque | ajoutez `-noout` |
| un fichier de sortie vide | la commande a échoué avant d'écrire | relancez-la et lisez son message |
| l'empreinte est plus courte qu'attendu | l'algorithme par défaut n'est pas SHA-256 | ajoutez `-sha256` |
| la date `notAfter` est passée | le certificat est expiré | il se lit, mais un client le refuse |
