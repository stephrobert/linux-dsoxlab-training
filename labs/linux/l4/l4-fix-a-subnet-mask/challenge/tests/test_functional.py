"""Tests pytest+testinfra — l4-fix-a-subnet-mask.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'ÉTAT des machines simulées du réseau 10.40.0.0/23, lu dans leur
espace de noms réseau, puis le relevé de l'apprenant. Cinq contrôles, tous
faux au départ. Un masque trop large (/16) échoue au troisième : le serveur
au-delà du routeur devient injoignable.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

HOTE = "debian-linux-1.lab"
RELEVE = "/srv/reseau/releve.txt"
ATTENDU = {"north": "10.40.0.15/23", "south": "10.40.1.20/23", "west": "10.40.0.80/23"}
RESET = "`dsoxlab reset l4-fix-a-subnet-mask`"


@pytest.fixture(scope="module")
def hote():
    return lab_host(HOTE)


def _dans(hote, machine: str, commande: str):
    """Joue une commande dans l'espace de noms réseau d'une machine simulée."""
    return hote.run(f"sudo -n ip netns exec {machine} {commande}")


def _adresses(hote, machine: str) -> list[str]:
    sortie = _dans(hote, machine, "ip -4 -o addr show dev eth0")
    assert sortie.rc == 0, message(
        en=f"The {machine} machine is missing. Run {RESET} to get the lab back.",
        fr=f"La machine {machine} est absente. Lancez {RESET} pour retrouver le lab.",
    )
    return [ligne.split()[3] for ligne in sortie.stdout.splitlines() if " inet " in ligne]


def _releve(hote) -> dict[str, str]:
    fichier = hote.file(RELEVE)
    assert fichier.exists, message(
        en=f"{RELEVE} is missing. Run {RESET} to get it back.",
        fr=f"{RELEVE} est absent. Lancez {RESET} pour le retrouver.",
    )
    valeurs: dict[str, str] = {}
    for ligne in fichier.content_string.splitlines():
        if ":" in ligne and not ligne.lstrip().startswith("#"):
            cle, _, valeur = ligne.partition(":")
            valeurs[cle.strip()] = valeur.strip().lower()
    return valeurs


def test_adresses_du_reseau(hote):
    """west porte 10.40.0.80/23 et rien d'autre ; north et south n'ont pas changé."""
    for machine, attendu in ATTENDU.items():
        adresses = _adresses(hote, machine)
        assert adresses == [attendu], message(
            en=f"{machine} carries {', '.join(adresses) or 'no IPv4 address'} on eth0. "
            f"Expected exactly {attendu}.",
            fr=f"{machine} porte {', '.join(adresses) or 'aucune adresse IPv4'} sur eth0. "
            f"Attendu : {attendu}, et rien d'autre.",
        )


def test_south_joint_directement(hote):
    """Depuis west, la route vers south ne passe plus par un routeur."""
    route = _dans(hote, "west", "ip route get 10.40.1.20")
    assert route.rc == 0 and " via " not in route.stdout, message(
        en="From west, `ip route get 10.40.1.20` still goes through a router "
        f"({route.stdout.strip() or route.stderr.strip()}). south is a neighbour of west.",
        fr="Depuis west, `ip route get 10.40.1.20` passe encore par un routeur "
        f"({route.stdout.strip() or route.stderr.strip()}). south est une voisine de west.",
    )


def test_west_joint_south_et_le_serveur(hote):
    """Depuis west, south et le serveur au-delà du routeur répondent."""
    for cible, nom in (("10.40.1.20", "south"), ("10.40.9.30", "backend")):
        ping = _dans(hote, "west", f"ping -c 2 -W 1 {cible}")
        assert ping.rc == 0, message(
            en=f"From west, {nom} ({cible}) does not answer `ping`.",
            fr=f"Depuis west, {nom} ({cible}) ne répond pas à `ping`.",
        )


def test_releve_plage(hote):
    """Le relevé donne la première et la dernière adresse utilisables du réseau."""
    releve = _releve(hote)
    for cle in ("premiere_adresse", "derniere_adresse"):
        assert releve.get(cle), message(
            en=f"The `{cle}` line of {RELEVE} is empty.",
            fr=f"La ligne `{cle}` de {RELEVE} est vide.",
        )
    assert (releve["premiere_adresse"], releve["derniere_adresse"]) == ("10.40.0.1", "10.40.1.254"), message(
        en="The first and last usable addresses of the report are not those of the network "
        "north, south and west share.",
        fr="La première et la dernière adresse utilisables du relevé ne sont pas celles du "
        "réseau que partagent north, south et west.",
    )


def test_releve_machines(hote):
    """Le relevé nomme la machine mal réglée et celle qu'elle ne joignait pas."""
    releve = _releve(hote)
    assert releve.get("machine_mal_reglee") == "west", message(
        en="`machine_mal_reglee`: this is not the machine whose mask was wrong.",
        fr="`machine_mal_reglee` : ce n'est pas la machine dont le masque était faux.",
    )
    assert releve.get("machine_injoignable") == "south", message(
        en="`machine_injoignable`: this is not the machine it could not reach.",
        fr="`machine_injoignable` : ce n'est pas la machine qu'elle ne joignait pas.",
    )
