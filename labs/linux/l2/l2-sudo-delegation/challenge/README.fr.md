# Redémarrer des services sans devenir root

## La situation

Sur `alma-rhcsa-1.lab`, l'équipe d'exploitation, le groupe `operators`, doit
pouvoir piloter les services. Elle ne doit rien obtenir d'autre en root. Ses
membres sont `ops` et `nadia`. Pour l'instant, le groupe n'a aucun droit sudo.

## Ce qui est demandé

1. Tout membre d'`operators` lance `/usr/bin/systemctl` en root par `sudo`,
   **sans mot de passe**.
2. Le droit est donné au **groupe**, pas compte par compte : `ops` et `nadia`
   l'ont tous les deux.
3. La règle vit dans son propre fichier sous `/etc/sudoers.d`. `/etc/sudoers`
   ne change pas.
4. `ops` ne peut lancer **aucune autre** commande en root.
5. La politique sudo reste valide : `visudo -c` l'accepte en entier.

## Contraintes

- Une politique sudo cassée peut bloquer tout `sudo` sur la machine : vérifiez
  la vôtre avant de quitter la session.
- La validation fait lancer `systemctl` par `ops` et par `nadia`, et lit la
  politique effective : elle ne lit pas les commandes tapées.

## Validation

Depuis votre poste :

```bash
dsoxlab check l2-sudo-delegation
```
