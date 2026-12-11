# Optimiser un montage avec noatime, de façon persistante

À chaque lecture, Linux peut noter dans le fichier la date du dernier accès,
l'atime. Noter une date, c'est écrire sur le disque : sur un serveur qui lit
beaucoup de petits fichiers, les lectures finissent par coûter des écritures.
L'option de montage `noatime` supprime ces écritures. Elle s'applique à chaud
avec un remontage, et se déclare dans `/etc/fstab` pour revenir au démarrage.

Le cours travaille sur `/mnt/essai`, un XFS préparé par le lab avec 3000
petits fichiers. Le challenge porte sur `/srv/data` : n'y touchez pas pendant
le cours.

Page associée : [Analyser les performances disques sous Linux](https://www.stephane-robert.info/docs/admin-serveurs/linux/stockage/performances-disques/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace de formation (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l2-storage-performance
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. Où taper

`dsoxlab` tourne sur votre poste, mais les montages sont sur la machine du lab.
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

Regardez les deux montages :

```bash
findmnt /srv/data
findmnt /mnt/essai
```

```text
TARGET    SOURCE    FSTYPE OPTIONS
/srv/data /dev/vdb1 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
TARGET     SOURCE    FSTYPE OPTIONS
/mnt/essai /dev/vdb2 xfs    rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`/srv/data` est celui du challenge. `/mnt/essai` est à vous. Vous allez
modifier `/etc/fstab` : gardez-en une copie.

```bash
sudo cp -a /etc/fstab /etc/fstab.bak
```

Une ligne de `fstab` fautive peut bloquer le démarrage. Après chaque
modification, contrôlez-la avec `sudo findmnt --verify`, comme au lab
`l2-fstab-persist-uuid`.

## 📚 2. Lire les options d'un montage

```bash
findmnt -no OPTIONS /mnt/essai
grep essai /etc/fstab
```

```text
rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

```text
UUID=a50f217e-7131-43b1-a7ca-665187d8d041 /mnt/essai xfs defaults,nofail 0 0
```

Question : laquelle de ces options règle la date d'accès ? Personne ne l'a
écrite dans `fstab` : d'où vient-elle ?

**Réponse :**

`relatime`. Le noyau l'applique par défaut quand rien d'autre n'est demandé.
Avec `relatime`, l'atime n'est mis à jour que s'il est plus ancien que la date
de modification, ou s'il a plus de 24 heures. C'est déjà moins d'écritures
qu'avec `atime`, qui note chaque lecture, mais ce n'est pas zéro.

## 📚 3. Observer l'atime

`stat -c %x` affiche la date du dernier accès, `stat -c %y` la date de
modification. Choisissez un fichier :

```bash
stat -c %x /mnt/essai/petits/f42.txt
stat -c %y /mnt/essai/petits/f42.txt
```

```text
2026-12-11 17:30:47.632686223 +0000
2026-12-11 17:30:47.632686223 +0000
```

Les deux dates sont égales. Lisez le fichier. Prédisez : l'atime va-t-il
changer ?

```bash
cat /mnt/essai/petits/f42.txt
stat -c %x /mnt/essai/petits/f42.txt
```

**Réponse :**

```text
2026-12-11 17:30:58.740492203 +0000
```

Oui : l'atime n'était pas plus récent que la date de modification, `relatime`
l'a donc mis à jour. Lisez le fichier une deuxième fois, puis relancez
`stat -c %x` : la date ne bouge plus. Chaque fichier coûte une écriture à sa
première lecture.

## 📚 4. Mesurer les écritures provoquées par une lecture

`iostat -d` affiche ce que fait un disque. La colonne `kB_wrtn` compte les
kilo-octets écrits depuis le démarrage. Pour que la lecture aille vraiment au
disque, videz d'abord le cache de pages, où le noyau garde ce qu'il a déjà lu.
`sync` écrit d'abord ce qui attendait en mémoire. Vider le cache ne détruit
rien, mais on ne le fait pas sur un serveur en production :

```bash
sync
sudo sysctl vm.drop_caches=3
iostat -d vdb2
```

```text
Device             tps    kB_read/s    kB_wrtn/s    kB_dscd/s    kB_read    kB_wrtn    kB_dscd
vdb2              0.55         6.71       128.40      1622.38       4336      82985    1048576
```

Relevez `kB_wrtn`. Lisez maintenant les 3000 petits fichiers. Prédisez : la
colonne des écritures va-t-elle bouger ?

```bash
cat /mnt/essai/petits/* > /dev/null
sync
iostat -d vdb2
```

**Réponse :**

```text
Device             tps    kB_read/s    kB_wrtn/s    kB_dscd/s    kB_read    kB_wrtn    kB_dscd
vdb2              5.41        27.77       131.87      1622.00      17952      85251    1048576
```

Oui : de 82985 à 85251, soit environ 2,2 Mo écrits pour une simple lecture.
Ce sont les atimes. Vos chiffres seront différents, l'écart sera du même
ordre.

## 📚 5. Appliquer `noatime` à chaud

À vous : cherchez dans `man mount` l'option qui change les options d'un
montage sans le démonter (`/remount` pour chercher). Appliquez `noatime` à
`/mnt/essai` avec elle, puis vérifiez les options.

**Réponse :**

```bash
sudo mount -o remount,noatime /mnt/essai
findmnt -no OPTIONS /mnt/essai
```

```text
rw,noatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`noatime` a remplacé `relatime`. Prédisez : en refaisant la mesure de
l'étape 4, combien de kilo-octets la lecture va-t-elle écrire ?

```bash
sync
sudo sysctl vm.drop_caches=3
iostat -d vdb2
cat /mnt/essai/petits/* > /dev/null
sync
iostat -d vdb2
```

**Réponse :**

Zéro : `kB_wrtn` reste à 85251 avant et après la lecture, alors que
`kB_read` augmente. La lecture ne coûte plus aucune écriture.

## 📚 6. Le réglage perdu

Démontez puis remontez `/mnt/essai`, et relisez les options :

```bash
sudo umount /mnt/essai
sudo mount /mnt/essai
findmnt -no OPTIONS /mnt/essai
```

Question : où est passé `noatime` ? Qu'est-ce que `mount` a relu pour
remonter ?

**Réponse :**

```text
rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`relatime` est revenu. `mount /mnt/essai`, sans autre précision, relit la ligne
de `/etc/fstab`, qui ne parle pas de `noatime`. Un remontage ne change que le
montage en cours : un redémarrage ferait perdre le réglage de la même façon.

## 📚 7. Rendre le réglage persistant

Ouvrez `/etc/fstab` et complétez le quatrième champ de la ligne de
`/mnt/essai` :

```bash
sudo vi /etc/fstab
```

```text
UUID=a50f217e-7131-43b1-a7ca-665187d8d041 /mnt/essai xfs defaults,nofail,________ 0 0
```

Rechargez et contrôlez dans l'ordre vu au lab `l2-fstab-persist-uuid` :

```bash
sudo systemctl daemon-reload
sudo findmnt --verify
```

Le montage en cours n'a pas encore l'option. À vous : appliquez-la par un
remontage **sans** écrire l'option, puis vérifiez qu'elle reste après un
démontage et un remontage.

**Réponse :**

Le champ devient `defaults,nofail,noatime`. `findmnt --verify` affiche
`Success, no errors or warnings detected`. Sans option, `remount` relit celles
de `fstab` :

```bash
sudo mount -o remount /mnt/essai
findmnt -no OPTIONS /mnt/essai
sudo umount /mnt/essai
sudo mount /mnt/essai
findmnt -no OPTIONS /mnt/essai
```

Les deux `findmnt` affichent `noatime` : le réglage tient maintenant au
remontage, donc au démarrage.

## 📚 8. Retirer `noatime`

Retirez `,noatime` de la ligne de `/etc/fstab`, puis rechargez :

```bash
sudo vi /etc/fstab
sudo systemctl daemon-reload
```

Prédisez : après la commande suivante, quelle option de date d'accès le
montage aura-t-il ?

```bash
sudo mount -o remount,relatime /mnt/essai
findmnt -no OPTIONS /mnt/essai
```

**Réponse :**

```text
rw,relatime,seclabel,attr2,inode64,logbufs=8,logbsize=32k,noquota
```

`relatime` remplace `noatime`. Essayez aussi `remount,atime` : `findmnt`
affiche encore `relatime`. Le noyau ne repasse pas en `atime` strict par un
remontage. Ne devinez pas l'effet d'un remontage : lisez-le avec `findmnt`.

## 📚 9. Nettoyer et ouvrir le challenge

Restaurez `fstab`, rechargez, contrôlez, puis remontez `/mnt/essai` avec ses
options d'origine :

```bash
sudo cp -a /etc/fstab.bak /etc/fstab
sudo rm /etc/fstab.bak
sudo systemctl daemon-reload
sudo findmnt --verify
sudo umount /mnt/essai
sudo mount /mnt/essai
```

`findmnt --verify` affiche `Success, no errors or warnings detected`, et
`findmnt -no OPTIONS /mnt/essai` montre de nouveau `relatime`.

## 🎯 Le challenge

Restez sur `alma-rhcsa-1.lab` et suivez l'énoncé du challenge
(`dsoxlab challenge`, à lancer depuis votre poste). Quand vous avez fini,
revenez sur votre poste avec `exit`, puis cliquez sur **4 Valider** dans
l'espace de formation, ou lancez `dsoxlab check l2-storage-performance`.
`dsoxlab reset l2-storage-performance` remet la machine dans son état de
départ.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| `findmnt /mnt/essai` ne rend rien | les commandes sont tapées sur votre poste | `hostname`, puis `dsoxlab ssh alma-rhcsa-1` |
| `noatime` disparaît après un remontage ou un redémarrage | l'option n'est pas dans `/etc/fstab` | ajoutez-la au quatrième champ, puis `daemon-reload` |
| `noatime` est dans `fstab` mais pas dans `findmnt` | le montage en cours n'a pas relu `fstab` | `sudo mount -o remount <point>` |
| `findmnt --verify` signale une erreur | ligne de `fstab` mal écrite | corrigez-la avant tout redémarrage |
| un débit de lecture irréaliste | les données venaient du cache | `sync`, puis `sudo sysctl vm.drop_caches=3` avant de mesurer |
