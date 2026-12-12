# Installer depuis le dépôt interne, signature vérifiée

## La situation

Sur `alma-rhcsa-1.lab`, l'équipe outillage publie ses paquets dans un dépôt
interne : `/srv/depot-interne`. Les paquets y sont signés par la clé de
l'équipe, dont la clé publique est publiée dans le même dossier,
`RPM-GPG-KEY-interne`. `dnf` ne connaît pas encore ce dépôt.

Le serveur a besoin du paquet `outil-interne`. La politique de sécurité est
claire : aucun paquet ne s'installe sans que sa signature soit vérifiée.

## Ce qui est demandé

1. `dnf` connaît un dépôt nommé `interne`, activé, et y voit des paquets.
2. `outil-interne` est installé, depuis le dépôt `interne`.
3. La clé publique du dépôt interne est reconnue par la base RPM.
4. Le dépôt `interne` exige la vérification des signatures.

## Contraintes

- La validation interroge `dnf` et la base RPM : elle ne lit pas les commandes
  tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-repo-configure
```
