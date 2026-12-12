# Un accès que les droits ugo ne savent pas exprimer

## La situation

Sur `alma-rhcsa-1.lab`, `root` possède le dossier `/srv/projet` (`0750`) et le
fichier `/srv/projet/report.txt` (`0640`). Deux besoins arrivent :

- `carol` doit pouvoir modifier le rapport ;
- le groupe `auditors`, dont `dora` est membre, doit pouvoir parcourir le
  dossier et lire le rapport, ainsi que tout fichier créé plus tard dans le
  dossier.

Ni le propriétaire, ni le groupe propriétaire ne doivent changer, et le reste
du monde ne doit rien voir. Les droits `ugo` ne savent pas exprimer ces besoins
à eux seuls.

## Ce qui est demandé

1. `carol` peut écrire dans `/srv/projet/report.txt`.
2. Un membre d'`auditors` peut lister `/srv/projet`.
3. Un fichier créé à partir de maintenant dans `/srv/projet` est lisible par un
   membre d'`auditors`, sans autre intervention.
4. Un membre d'`auditors` peut lire `/srv/projet/report.txt`.
5. `/srv/projet` et `report.txt` restent à `root:root`, et un compte qui n'est
   ni `carol` ni membre d'`auditors` ne lit pas le rapport.

## Contraintes

- La validation fait agir les comptes eux-mêmes : `carol`, `dora`, et un
  compte hors du groupe. Elle ne lit pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-acl-posix
```
