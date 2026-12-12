# Ajouter un paramètre noyau persistant

Le noyau reçoit au démarrage une ligne de paramètres : où trouver la racine,
sur quelle console écrire, que faire en cas de panne. Cette ligne ne s'écrit
pas à un seul endroit. Le cours vous fait trouver ce qui la produit, la
modifier de trois façons différentes, et constater laquelle compte vraiment.

Le cours travaille avec `audit=1`, qui active l'audit du noyau dès le
démarrage, et `rd.timeout=30`, le délai en secondes pendant lequel le démarrage
attend ses disques. Le challenge porte sur `panic=10` : n'y touchez pas
pendant le cours.

Page associée : [Paramètres du noyau au démarrage](https://www.stephane-robert.info/docs/admin-serveurs/linux/exploiter/parametres-noyau-demarrage/).

> **Une erreur peut rendre la machine impossible à démarrer.** Une ligne de
> paramètres sans `root=` ou sans `ro` laisse le noyau sans racine. Le cours
> vous fait relire la ligne avant chaque redémarrage : ne sautez jamais cette
> étape.

## 🔧 Avant de commencer

Le cours part d'une machine dont la ligne de commande n'a été touchée par
personne. Si le lab est déjà lancé, dans l'espace de formation par exemple,
remettez-le dans cet état depuis votre poste :

```bash
dsoxlab clean l3-grub-kernel-args
```

Le terminal reste sur votre poste.

## 📚 1. Où taper, et de quoi revenir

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

L'invite affiche maintenant `alma-rhcsa-1`. Tout ce qui suit se tape **là** :
une commande `sudo grubby` tapée sur votre poste modifierait son propre
démarrage.

Gardez de quoi revenir. Copiez la ligne de démarrage actuelle dans un fichier
de votre dossier, et sauvegardez le fichier que vous allez modifier :

```bash
cat /proc/cmdline > ~/cmdline-depart.txt
sudo cp /etc/default/grub /root/grub.bak
```

`/proc/cmdline` est la ligne que le noyau a reçue à ce démarrage. On la lit,
on ne l'édite jamais. Lisez maintenant ce que le prochain démarrage utilisera :

```bash
sudo grubby --info=DEFAULT
```

```text
index=0
kernel="/boot/vmlinuz-6.12.0-264.24.1.el10_3.x86_64"
args="ro console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0"
root="UUID=128f6b47-dbb9-4656-bf00-21d3d9cfb2c4"
initrd="/boot/initramfs-6.12.0-264.24.1.el10_3.x86_64.img $tuned_initrd"
title="AlmaLinux (6.12.0-264.24.1.el10_3.x86_64) 10.3 (Mauve Lion)"
id="1a5f28aa79404928bb278ba8e6c59184-6.12.0-264.24.1.el10_3.x86_64"
```

Votre noyau et votre `UUID` auront d'autres valeurs. `panic=10` figure-t-il
dans `args` ?

**Réponse :** non. Le challenge vous demandera de le poser ; le cours n'y
touche pas.

## 📚 2. Ce qui produit /proc/cmdline

Chaque noyau installé a son **entrée de démarrage**, un petit fichier rangé
dans `/boot/loader/entries`. Le dossier n'est lisible qu'en root :

```bash
sudo ls /boot/loader/entries/
```

```text
1a5f28aa79404928bb278ba8e6c59184-6.12.0-264.24.1.el10_3.x86_64.conf
```

Combien de noyaux sont installés ? Affichez ce fichier avec `sudo cat`, en
recopiant son nom depuis votre sortie, puis cherchez la ligne qui ressemble à
`/proc/cmdline`.

**Réponse :** un seul noyau, une seule entrée. La ligne `options` devient
`/proc/cmdline` :

```text
options root=UUID=128f6b47-dbb9-4656-bf00-21d3d9cfb2c4 ro console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0
```

La ligne `initrd` porte `$tuned_initrd`, une variable que le service `tuned`
remplit : ne la supprimez pas.

Le menu de démarrage, lui, se trouve dans un fichier `grub.cfg`. Prédisez :
combien la commande suivante en trouvera-t-elle ?

```bash
sudo find /boot -name grub.cfg
```

```text
/boot/efi/EFI/almalinux/grub.cfg
/boot/grub2/grub.cfg
```

Deux. La machine démarre en UEFI : `ls -d /sys/firmware/efi` répond
`/sys/firmware/efi`. Le fichier de `/boot/efi` ne fait que charger le vrai,
`/boot/grub2/grub.cfg`. Retenez la règle : localisez `grub.cfg` avec `find`
avant de le régénérer, ne devinez pas son chemin.

## 📚 3. Modifier /etc/default/grub seul

`/etc/default/grub` contient `GRUB_CMDLINE_LINUX`, la liste des paramètres à
mettre dans le menu. Ouvrez-le dans `vi` :

```bash
sudo vi /etc/default/grub
```

Sur la ligne `GRUB_CMDLINE_LINUX`, ajoutez ` audit=1` juste avant le guillemet
fermant, puis enregistrez. Relisez :

```bash
grep GRUB_CMDLINE_LINUX /etc/default/grub
```

```text
GRUB_CMDLINE_LINUX="console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0 audit=1"
```

**Avant de redémarrer, vérifiez toujours** que l'entrée de démarrage porte
`root=` et `ro`. Lisez `args` et `root` dans `sudo grubby --info=ALL`.

Prédisez : `audit=1` sera-t-il dans `/proc/cmdline` après le redémarrage ? Puis
redémarrez. La session se ferme, et vous revenez sur votre poste :

```bash
sudo systemctl reboot
```

```text
Connection to 10.10.30.11 closed by remote host.
```

Attendez une trentaine de secondes, puis entrez à nouveau sur la machine et
lisez la ligne reçue :

```bash
dsoxlab ssh alma-rhcsa-1
cat /proc/cmdline
```

```text
BOOT_IMAGE=(hd0,gpt3)/vmlinuz-6.12.0-264.24.1.el10_3.x86_64 root=UUID=128f6b47-dbb9-4656-bf00-21d3d9cfb2c4 ro console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0
```

**Réponse :** non. Personne ne lit `/etc/default/grub` au démarrage : c'est un
fichier d'entrée, pour un outil qu'il faut lancer.

## 📚 4. Régénérer le menu ne suffit pas

L'outil qui lit `/etc/default/grub` est `grub2-mkconfig`. Lancez-le sur le
vrai `grub.cfg`, celui de l'exercice 2 :

```bash
sudo grub2-mkconfig -o /boot/grub2/grub.cfg
```

```text
Generating grub configuration file ...
Adding boot menu entry for UEFI Firmware Settings ...
done
```

Prédisez : `audit=1` est-il maintenant dans l'entrée de démarrage ? Vérifiez
sans redémarrer, avec `sudo grubby --info=DEFAULT`, puis lisez un troisième
fichier :

```bash
cat /etc/kernel/cmdline
```

```text
root=UUID=128f6b47-dbb9-4656-bf00-21d3d9cfb2c4 ro console=tty0 console=ttyS0,115200n8 no_timer_check biosdevname=0 net.ifnames=0
```

**Réponse :** non, ni dans l'entrée, ni dans `/etc/kernel/cmdline`. Sur ce
système, chaque entrée garde sa propre ligne `options`, et c'est elle que
GRUB lit : régénérer le menu ne la réécrit pas. `/etc/kernel/cmdline` est le
modèle que reçoivent les noyaux installés plus tard. Pas besoin de redémarrer
pour le voir : la ligne `options` est exactement ce que le prochain démarrage
utilisera.

## 📚 5. grubby sur tous les noyaux

`grubby` modifie les entrées de démarrage. La cible `ALL` vise tous les
noyaux installés :

```bash
sudo grubby --update-kernel=ALL --args=audit=1
```

`audit=1` est déjà dans `GRUB_CMDLINE_LINUX` depuis l'exercice 3. Sera-t-il en
double ? Relisez la ligne avec `grep`, puis `/etc/kernel/cmdline` avec `cat`.

**Réponse :** pas de doublon. Et `/etc/kernel/cmdline` porte maintenant
`audit=1` : avec la cible `ALL`, `grubby` écrit les trois emplacements,
l'entrée, `GRUB_CMDLINE_LINUX` et `/etc/kernel/cmdline`.

Avant de redémarrer, faites vous-même la vérification de l'exercice 3. Puis
redémarrez, attendez, entrez à nouveau sur la machine et lisez
`/proc/cmdline` : `audit=1` est en fin de ligne. Lisez enfin ce que le noyau a
dit de sa ligne de commande à ce démarrage :

```bash
sudo journalctl -k -b -o cat --grep="Unknown kernel"
```

```text
Unknown kernel command line parameters "BOOT_IMAGE=(hd0,gpt3)/vmlinuz-6.12.0-264.24.1.el10_3.x86_64 biosdevname=0", will be passed to user space.
```

`audit=1` figure-t-il dans cette ligne ?

**Réponse :** non. Le noyau l'a reconnu et consommé. Un paramètre mal
orthographié, lui, se retrouverait dans cette liste : c'est le premier endroit
où regarder quand un réglage semble ignoré.

## 📚 6. Un seul noyau

Ajoutez `rd.timeout=30` au seul noyau par défaut. La cible `DEFAULT` remplace
`ALL` : composez la commande.

Prédisez : `GRUB_CMDLINE_LINUX` va-t-il changer ? Vérifiez avec `grep`, puis
lisez `sudo grubby --info=DEFAULT`.

**Réponse :** `sudo grubby --update-kernel=DEFAULT --args=rd.timeout=30`.
`GRUB_CMDLINE_LINUX` ne change pas, et `args` se termine par
`audit=1 rd.timeout=30`. Seule l'entrée visée change, et ni le modèle de
`/etc/default/grub`, ni celui des futurs noyaux. D'où la règle : après un
`grubby`, relisez toujours les trois emplacements.

Une cible qui ne correspond à aucun noyau est refusée, et rien n'est modifié :

```text
The param /boot/vmlinuz-0.0.0-absent is incorrect
```

## 📚 7. Retirer partout

Retirez `rd.timeout=30` du noyau par défaut, puis `audit=1` de tous les
noyaux. L'option qui retire porte le nom inverse de `--args` : trouvez-la dans
`grubby --help`, et gardez le même ciblage que pour l'ajout. Relisez ensuite
les deux modèles :

```bash
grep -c audit=1 /etc/default/grub /etc/kernel/cmdline
```

```text
/etc/default/grub:0
/etc/kernel/cmdline:0
```

**Réponse :** `--remove-args`, avec `DEFAULT` pour `rd.timeout=30` et `ALL`
pour `audit=1`. Les deux comptes valent 0, et `sudo grubby --info=ALL` montre
une ligne `args` revenue à celle de l'exercice 1.

## 📚 8. Revenir au départ et ouvrir le challenge

Remettez le fichier sauvegardé à l'exercice 1, faites la vérification
d'avant redémarrage, puis redémarrez :

```bash
sudo cp /root/grub.bak /etc/default/grub
sudo grubby --info=ALL
sudo systemctl reboot
```

Entrez à nouveau sur la machine, puis comparez la ligne de départ et la ligne
reçue à ce démarrage :

```bash
dsoxlab ssh alma-rhcsa-1
cat ~/cmdline-depart.txt
cat /proc/cmdline
```

Les deux lignes sont-elles identiques ?

**Réponse :** oui. Si elles différaient, `sudo grubby --info=ALL` montrerait
l'entrée restée modifiée.

Retirez les deux sauvegardes, revenez sur votre poste, puis remettez le lab à
neuf :

```bash
rm ~/cmdline-depart.txt
sudo rm /root/grub.bak
exit
dsoxlab clean l3-grub-kernel-args
dsoxlab run l3-grub-kernel-args
```

## 🎯 Le challenge

Entrez à nouveau sur `alma-rhcsa-1.lab` avec `dsoxlab ssh alma-rhcsa-1` et
suivez l'énoncé du challenge (`dsoxlab challenge`, à lancer depuis votre
poste). Quand vous avez fini, revenez sur votre poste avec `exit`, puis
cliquez sur **4 Valider** dans l'espace de formation, ou lancez
`dsoxlab check l3-grub-kernel-args`.

## Dépannage

| Symptôme | Cause | Que faire |
|---|---|---|
| Le paramètre n'est pas dans `/proc/cmdline` après redémarrage | seul `/etc/default/grub` a été modifié | `sudo grubby --info=ALL` : l'entrée porte-t-elle le paramètre ? |
| `The param … is incorrect` | la cible de `--update-kernel` ne correspond à aucun noyau | visez `ALL` ou `DEFAULT`, ou lisez le chemin dans `sudo grubby --info=ALL` |
| `grep: /boot/loader/entries/*.conf: No such file or directory` | le joker est développé par votre shell, qui ne peut pas lire le dossier | `sudo grubby --info=ALL` lit les entrées pour vous |
| Le réglage semble ignoré par le noyau | paramètre mal orthographié | `sudo journalctl -k -b -o cat --grep="Unknown kernel"` le liste |
| La machine ne revient pas après deux minutes | une entrée a perdu `root=` ou `ro` | seule la console de la VM permet de la réparer : relisez toujours avant de redémarrer |
