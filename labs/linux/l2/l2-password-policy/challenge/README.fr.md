# Une politique de mots de passe qui s'applique vraiment

## La situation

Un audit de `alma-rhcsa-1.lab` relève trois écarts : le mot de passe de `bob`
n'expire jamais, les comptes créés à l'avenir hériteront de la même absence
d'expiration, et un mot de passe de 6 caractères est accepté.

## Ce qui est demandé

1. Le mot de passe de `bob` doit changer au plus tous les **60 jours**, ne peut
   pas être changé moins de **7 jours** après le précédent, et `bob` est
   prévenu **7 jours** avant l'expiration.
2. Un compte créé à partir de maintenant reçoit un âge maximal de **60 jours**.
3. Un mot de passe de moins de **12 caractères** est refusé, même s'il mélange
   majuscules, minuscules, chiffres et symboles.

## Contraintes

- La validation mesure l'effet : elle lit `/etc/shadow`, crée puis retire un
  compte d'essai, et soumet un mot de passe de 11 caractères à `pwscore`.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-password-policy
```
