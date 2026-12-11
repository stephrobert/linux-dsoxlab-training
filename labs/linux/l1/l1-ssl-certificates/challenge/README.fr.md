# Inspecter un certificat TLS avec openssl

## La situation

On vous remet `serveur.crt`, le certificat d'un serveur, et on vous pose les
questions de base : pour qui est-il, de quand à quand est-il valide, quelle
est son empreinte, et quelle clé publique contient-il. Vous répondez hors
ligne, sur le fichier, sans qu'aucun serveur ne tourne.

La validation compare vos fichiers à ce qu'`openssl` affiche pour le
certificat de départ, sur votre machine.

Leçon associée :
https://www.stephane-robert.info/docs/reseaux/fondamentaux/tls-diagnostic/

## Mission

Placez-vous dans le dossier de travail du lab. Dans l'espace de formation
(TUI), le lab est déjà lancé et le terminal s'ouvre dans ce dossier. En ligne
de commande, lancez le lab, il vous y place :

```bash
dsoxlab run l1-ssl-certificates
```

Ce dossier contient `serveur.crt`, et trois certificats qui servent au cours.
À partir de `serveur.crt`, produisez quatre fichiers, chacun avec la sortie
d'`openssl` telle quelle, et rien d'autre :

1. `sujet.txt` : le sujet du certificat, c'est-à-dire pour qui il est émis.
2. `dates.txt` : ses deux dates de validité, de début et de fin.
3. `empreinte.txt` : son empreinte SHA-256.
4. `cle-publique.pem` : la clé publique qu'il contient.

## Contraintes

- Ne modifiez pas `serveur.crt`.
- Aucun fichier ne doit contenir le bloc codé du certificat.
- Si `openssl` manque, installez-le avec le gestionnaire de paquets, comme le
  montre le cours.

`dsoxlab reset l1-ssl-certificates` vous rend le dossier de départ.

## Validation

```bash
dsoxlab check l1-ssl-certificates
```

Bloqué ? `dsoxlab hint l1-ssl-certificates` donne un indice, qui coûte des
points.
