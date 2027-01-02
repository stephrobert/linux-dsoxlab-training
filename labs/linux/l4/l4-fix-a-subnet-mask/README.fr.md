# Corriger un masque de sous-réseau

Une adresse comme `192.168.1.10/24` porte deux informations : l'adresse de la
machine, et après la barre, son masque. Le masque dit jusqu'où s'étend son
réseau. Avant chaque envoi, la machine s'en sert pour choisir : livrer
elle-même à une voisine, ou confier le message au routeur. Un masque faux, et
une imprimante posée à deux mètres devient « injoignable » pour un seul
ordinateur.

Le cours se joue dans une salle simulée. Le challenge porte sur un autre
réseau : n'y touchez pas pendant le cours.

Page associée : [Adressage IP : masque et sous-réseaux](https://www.stephane-robert.info/docs/reseaux/fondamentaux/ip-sous-reseaux/).

## 🔧 Avant de commencer

Si vous suivez ce cours dans l'espace d'apprentissage (TUI), le lab est déjà
lancé. Sinon, lancez-le depuis votre poste :

```bash
dsoxlab run l4-fix-a-subnet-mask
```

Dans les deux cas, le terminal reste sur votre poste.

## 📚 1. La salle

Le lab tient dans une seule machine virtuelle. Dedans, des machines simulées
ont chacune leur interface `eth0`. Les voici :

| Machine | Rôle |
|---|---|
| `desk` | l'ordinateur de bureau, celui qui a un souci |
| `laptop` | un portable |
| `printer` | l'imprimante |
| `router` | le routeur, entre la salle et l'autre salle |
| `server` | un serveur, dans l'autre salle |

Ouvrez une session sur la machine virtuelle :

```bash
dsoxlab ssh debian-linux-1
```

Puis entrez dans l'ordinateur de bureau :

```bash
entrer desk
```

L'invite affiche le nom de la machine : `student@desk:~$`. Pour changer de
machine, tapez `exit`, puis `entrer laptop`. Se tromper de masque dans une
machine simulée ne coupe pas votre session.

## 📚 2. Relever adresse et masque

```bash
ip -br addr
```

```text
lo               UNKNOWN        127.0.0.1/8
eth0@if55        UP             192.168.1.10/25
```

La ligne `eth0` donne l'adresse `192.168.1.10` et le masque `/25`. Le numéro
après `@if` change d'un lancement à l'autre : ignorez-le.

**Exercice 1.** Entrez tour à tour dans les cinq machines et complétez ce
tableau.

| Machine | Adresse | Masque |
|---|---|---|
| `desk` | 192.168.1.10 | /25 |
| `laptop` | | |
| `printer` | | |
| `router` | | |
| `server` | | |

<details>
<summary>Réponse</summary>

| Machine | Adresse | Masque |
|---|---|---|
| `desk` | 192.168.1.10 | /25 |
| `laptop` | 192.168.1.20 | /24 |
| `printer` | 192.168.1.200 | /24 |
| `router` | 192.168.1.1 (eth0) et 192.168.2.1 (eth1) | /24 et /24 |
| `server` | 192.168.2.30 | /24 |

Le routeur a deux interfaces, une par salle. Seul `desk` n'a pas `/24`.

</details>

## 📚 3. Voisin, ou pas ?

`ip route get` montre la décision que prend la machine pour une adresse, sans
rien envoyer.

**Exercice 2.** Revenez dans `desk`. Pour le portable (`192.168.1.20`) puis
pour l'imprimante (`192.168.1.200`), écrivez votre réponse avant de taper :
directement, par le routeur, ou ni l'un ni l'autre ? Puis vérifiez :

```bash
ip route get 192.168.1.20
```

<details>
<summary>Réponse</summary>

```text
192.168.1.20 dev eth0 src 192.168.1.10 uid 1000
    cache
```

```text
RTNETLINK answers: Network is unreachable
```

Pour le portable : `dev eth0` sans `via`, donc directement. Pour
l'imprimante : la machine ne sait pas où l'envoyer. Avec `/25`, le réseau de
`desk` s'arrête à `192.168.1.127`, et `192.168.1.200` est au-delà. `desk`
n'a pas de routeur à qui la confier :

```bash
ip route
```

```text
192.168.1.0/25 dev eth0 proto kernel scope link src 192.168.1.10
```

Une seule ligne, pas de `default`. `ping -c 3 192.168.1.200` répond aussitôt
`ping: connect: Network is unreachable` : rien n'est parti.

</details>

## 📚 4. Lire la plage d'un réseau

`ipcalc` donne les limites d'un réseau à partir d'une adresse et d'un masque :

```bash
ipcalc -b 192.168.1.10/25
```

```text
Address:   192.168.1.10
Netmask:   255.255.255.128 = 25
Wildcard:  0.0.0.127
=>
Network:   192.168.1.0/25
HostMin:   192.168.1.1
HostMax:   192.168.1.126
Broadcast: 192.168.1.127
Hosts/Net: 126                   Class C, Private Internet
```

`HostMin` et `HostMax` sont la première et la dernière adresse qu'une machine
peut porter. `Hosts/Net` en donne le nombre. `255.255.255.128` est le même
masque que `/25`, écrit autrement.

**Exercice 3.** Donnez la première et la dernière adresse utilisables pour
`172.16.8.70/26`, puis pour `10.8.6.9/22`.

<details>
<summary>Réponse</summary>

| Réseau | HostMin | HostMax | Hosts/Net |
|---|---|---|---|
| `172.16.8.70/26` | 172.16.8.65 | 172.16.8.126 | 62 |
| `10.8.6.9/22` | 10.8.4.1 | 10.8.7.254 | 1022 |

Avec `/22`, le troisième nombre change à l'intérieur du même réseau : de 4 à
7. Deux adresses peuvent être voisines sans commencer par les trois mêmes
nombres.

</details>

## 📚 5. Remplacer un masque

Le masque fait partie de l'adresse : on ne le modifie pas, on pose l'adresse
avec le bon masque, puis on retire l'ancienne. Dans `desk` :

```bash
sudo ip addr add 192.168.1.10/24 dev eth0
ip -br addr
```

```text
eth0@if55        UP             192.168.1.10/25 192.168.1.10/24
```

Les deux cohabitent un moment, sans aucun message.

**Exercice 4.** Écrivez vous-même la commande qui retire l'ancienne adresse.
Vérifiez qu'il n'en reste qu'une, puis que l'imprimante répond.

<details>
<summary>Réponse</summary>

```bash
sudo ip addr del 192.168.1.10/25 dev eth0
ip -br addr
ping -c 3 192.168.1.200
```

```text
eth0@if55        UP             192.168.1.10/24
```

```text
3 packets transmitted, 3 received, 0% packet loss, time 2055ms
```

</details>

## 📚 6. Un masque trop étroit, avec un routeur

Donnez maintenant à `desk` son routeur, et vérifiez qu'il mène à l'autre
salle :

```bash
sudo ip route add default via 192.168.1.1
ping -c 3 192.168.2.30
```

Le serveur répond.

**Exercice 5.** Remettez le masque `/25` sur `desk`, avec les deux commandes
de l'exercice 4 dans l'ordre : le nouveau d'abord, l'ancien ensuite. Puis
relancez `ip route get` et `ping` vers l'imprimante. Comparez avec
l'exercice 2.

<details>
<summary>Réponse</summary>

```bash
sudo ip addr add 192.168.1.10/25 dev eth0
sudo ip addr del 192.168.1.10/24 dev eth0
ip route get 192.168.1.200
ping -c 3 192.168.1.200
```

```text
192.168.1.200 via 192.168.1.1 dev eth0 src 192.168.1.10 uid 1000
    cache
```

```text
3 packets transmitted, 0 received, 100% packet loss, time 2056ms
```

La cause est la même : avec `/25`, l'imprimante n'est pas une voisine. Mais
cette fois, `desk` a un routeur, donc il lui confie le message (`via
192.168.1.1`). Ce routeur ne renvoie rien dans la salle d'où le message vient.
Résultat : plus de message d'erreur, juste le silence, et `ping` attend une
dizaine de secondes avant d'abandonner.

</details>

## 📚 7. Un masque trop large

Remettez `/24` sur `desk`, comme à l'exercice 4.

**Exercice 6.** Remplacez `/24` par `/16`. Avant de taper quoi que ce soit
d'autre, prédisez : quelle machine cesse de répondre ? Testez-la, puis
vérifiez que l'imprimante répond toujours.

<details>
<summary>Réponse</summary>

```bash
sudo ip addr add 192.168.1.10/16 dev eth0
sudo ip addr del 192.168.1.10/24 dev eth0
ip route get 192.168.2.30
ping -c 3 192.168.2.30
```

```text
192.168.2.30 dev eth0 src 192.168.1.10 uid 1000
    cache
```

```text
From 192.168.1.10 icmp_seq=1 Destination Host Unreachable
From 192.168.1.10 icmp_seq=2 Destination Host Unreachable
From 192.168.1.10 icmp_seq=3 Destination Host Unreachable
```

C'est le serveur de l'autre salle. Avec `/16`, `desk` croit que tout ce qui
commence par `192.168.` est dans sa salle. Il cherche le serveur autour de lui
au lieu de passer par le routeur (plus de `via`), et personne ne répond. La
route par défaut est toujours là, mais elle n'est plus consultée pour cette
adresse. L'imprimante, elle, répond toujours : elle est bien dans la salle.

</details>

L'ordre des deux commandes compte. Si vous retirez d'abord la seule adresse
de `desk`, sa route par défaut disparaît avec elle, et il faut la reposer.

## 📚 8. Remettre la salle au départ

Dans `desk`, remettez `/25` et retirez le routeur :

```bash
sudo ip addr add 192.168.1.10/25 dev eth0
sudo ip addr del 192.168.1.10/16 dev eth0
sudo ip route del default
```

Tapez `exit` deux fois : une pour quitter `desk`, une pour quitter la machine
virtuelle.

Version dans ce lab : `ipcalc` 0.51 sur Debian 13. Sur AlmaLinux et Fedora,
le programme nommé `ipcalc` est un autre outil, avec d'autres options et une
autre sortie.

## 🎯 Le challenge

Vous savez relever un masque, prédire une route, lire une plage et remplacer
un masque. Ouvrez la mission :

```bash
dsoxlab challenge l4-fix-a-subnet-mask
```

## Dépannage

| Symptôme | Cause probable | Vérification |
|---|---|---|
| `entrer: command not found` | vous êtes sur votre poste, pas sur la machine virtuelle | `dsoxlab ssh debian-linux-1` |
| `entrer desk` répond par la liste des machines | le nom est mal tapé, ou le lab a été nettoyé | `dsoxlab run l4-fix-a-subnet-mask` |
| `Error: ipv4: Address already assigned.` après `ip addr add` | cette adresse, avec ce masque, est déjà posée | `ip -br addr` |
| `RTNETLINK answers: Operation not permitted` | `sudo` manque devant `ip addr` ou `ip route add` | relancer avec `sudo` |
| `ping` ne rend la main qu'après une dizaine de secondes | aucune réponse n'arrive : c'est le silence de l'exercice 5 | `ip route get <adresse>` |
