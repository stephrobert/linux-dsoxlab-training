# Le relevé DNS de la librairie

## La situation

Le domaine `librairie.test` vient de changer l'adresse de son site, et sa
liste de noms a été remaniée. On vous demande un relevé : ce que le domaine
publie vraiment, et ce que le poste reçoit à la place. Les serveurs sont les
mêmes que dans le cours. Vous ne les modifiez pas : vous les lisez.

Les valeurs sont tirées au hasard à chaque lancement du lab.

## Ce qui est demandé

### Mission

Sur le poste `alma-rhcsa-1`, complétez `/srv/librairie/releve.txt`. Une
valeur par ligne, après les deux points. Pour les listes, séparez les noms
par des espaces.

### Objectif (état attendu)

| Ligne | Ce qu'elle contient |
|---|---|
| `adresse_publiee` | l'adresse que le domaine publie pour `www.librairie.test` |
| `duree_origine` | la durée, en secondes, que le domaine donne à cette adresse |
| `serveur_du_domaine` | le nom du serveur chargé de `librairie.test` |
| `noms_inexistants` | les noms de `noms.txt` qui n'existent pas |
| `noms_sans_ipv4` | les noms de `noms.txt` qui existent, sans adresse IPv4 |
| `noms_non_resolus` | les noms de `noms.txt` que le résolveur n'a pas pu résoudre |
| `serveur_muet` | l'adresse de `serveurs.txt` qui ne répond jamais |
| `premier_serveur_de_courrier` | le serveur de courrier du domaine essayé en premier |

### Contraintes

- Les fichiers du défi sont dans `/srv/librairie/` : `noms.txt`,
  `serveurs.txt` et `releve.txt`.
- Ne modifiez ni les serveurs DNS, ni la configuration réseau du poste.
- Un relevé fait lors d'un autre lancement ne passe pas : les valeurs changent.

### Validation

Depuis votre poste :

```bash
dsoxlab check l4-read-dns-answers
```
