# Le réseau 10.40

## La situation

Sur la même machine virtuelle, un autre réseau attend. Il a trois machines,
`north`, `south` et `west`, un routeur, `gateway`, et au-delà du routeur un
serveur, `backend` (`10.40.9.30`). Un utilisateur se plaint : depuis sa
machine, une autre machine du même réseau ne répond pas. Aucun message
d'erreur, rien.

Une des trois machines est mal réglée. Trouvez laquelle, et corrigez-la.

## Ce qui est demandé

### Mission

Entrez dans les machines avec `entrer <machine>`, comme dans le cours.
Corrigez le réglage fautif, puis complétez `/srv/reseau/releve.txt` : une
valeur par ligne, après les deux points.

### Objectif (état attendu)

- La machine mal réglée porte le bon masque, et une seule adresse IPv4 sur
  `eth0`.
- Depuis cette machine, la machine qu'elle ne joignait pas est une voisine
  directe, et le serveur `backend` répond toujours.
- Le relevé contient :

| Ligne | Ce qu'elle contient |
|---|---|
| `premiere_adresse` | la première adresse utilisable du réseau de `north`, `south` et `west` |
| `derniere_adresse` | la dernière adresse utilisable de ce réseau |
| `machine_mal_reglee` | le nom de la machine mal réglée |
| `machine_injoignable` | le nom de la machine qu'elle ne joignait pas |

### Contraintes

- Ne changez ni l'adresse de la machine fautive, ni les deux autres machines,
  ni le routeur.
- Gardez la route par défaut de la machine que vous corrigez.

### Validation

Depuis votre poste :

```bash
dsoxlab check l4-fix-a-subnet-mask
```
