# The bookshop's DNS report

## The situation

The `librairie.test` domain has just changed its website address, and its
list of names has been reworked. You are asked for a report: what the domain
really publishes, and what the workstation gets instead. The servers are the
same as in the course. You do not change them: you read them.

The values are drawn at random every time the lab starts.

## What is asked

### Mission

On the `alma-rhcsa-1` workstation, fill in `/srv/librairie/releve.txt`. One
value per line, after the colon. For lists, separate the names with spaces.

### Goal (expected state)

| Line | What it holds |
|---|---|
| `adresse_publiee` | the address the domain publishes for `www.librairie.test` |
| `duree_origine` | the lifetime, in seconds, the domain gives to that address |
| `serveur_du_domaine` | the name of the server in charge of `librairie.test` |
| `noms_inexistants` | the names in `noms.txt` that do not exist |
| `noms_sans_ipv4` | the names in `noms.txt` that exist, without an IPv4 address |
| `noms_non_resolus` | the names in `noms.txt` the resolver could not resolve |
| `serveur_muet` | the address in `serveurs.txt` that never answers |
| `premier_serveur_de_courrier` | the domain's mail server that is tried first |

### Constraints

- The challenge files are in `/srv/librairie/`: `noms.txt`, `serveurs.txt`
  and `releve.txt`.
- Do not change the DNS servers or the workstation's network settings.
- A report made during another lab start does not pass: the values change.

### Validation

From your workstation:

```bash
dsoxlab check l4-read-dns-answers
```
