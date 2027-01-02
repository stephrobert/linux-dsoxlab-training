"""Tests pytest+testinfra — l4-read-dns-answers.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve le RELEVÉ : chaque ligne de /srv/librairie/releve.txt est comparée à
la vérité, recalculée à chaque passage en interrogeant les serveurs eux-mêmes.
La zone librairie.test est tirée au hasard à chaque lancement du lab : un relevé
copié d'un autre lancement ne passe pas. Les serveurs doivent être restés tels
que la préparation les a posés (empreintes prises par setup.yaml).
"""
from __future__ import annotations

import re

import pytest

from conftest import lab_host, message

POSTE = "alma-rhcsa-1.lab"
SERVEUR = "alma-rhcsa-2.lab"
DOMAINE = "librairie.test"
AUTORITE = "192.0.2.13"
RELEVE = "/srv/librairie/releve.txt"


@pytest.fixture(scope="module")
def poste():
    return lab_host(POSTE)


@pytest.fixture(scope="module")
def serveur():
    return lab_host(SERVEUR)


@pytest.fixture(scope="module")
def releve(poste, serveur) -> dict[str, str]:
    """Le relevé de l'apprenant, clé -> valeur brute. Vérifie d'abord les serveurs."""
    integre = serveur.run("sudo -n sha256sum --quiet -c /root/.dsoxlab-dns/empreintes")
    assert integre.rc == 0, message(
        en="The DNS servers were changed after the lab started: the report must be read "
        "from the servers as they are. Run `dsoxlab reset l4-read-dns-answers`.",
        fr="Les serveurs DNS ont été modifiés depuis le lancement : le relevé se lit sur "
        "les serveurs tels qu'ils sont. Lancez `dsoxlab reset l4-read-dns-answers`.",
    )
    fichier = poste.file(RELEVE)
    assert fichier.exists, message(
        en=f"{RELEVE} is missing. Run `dsoxlab reset l4-read-dns-answers` to get it back.",
        fr=f"{RELEVE} est absent. Lancez `dsoxlab reset l4-read-dns-answers` pour le retrouver.",
    )
    valeurs: dict[str, str] = {}
    for ligne in fichier.content_string.splitlines():
        if ":" in ligne and not ligne.lstrip().startswith("#"):
            cle, _, valeur = ligne.partition(":")
            valeurs[cle.strip()] = valeur.strip()
    return valeurs


def _nom(brut: str) -> str:
    """Un nom tel que l'apprenant l'écrit : casse, point final et suffixe libres."""
    nom = brut.strip().strip(",;").lower().rstrip(".")
    if nom and "." not in nom:
        nom = f"{nom}.{DOMAINE}"
    return nom


def _noms(brut: str) -> set[str]:
    return {_nom(n) for n in re.split(r"[\s,;]+", brut) if n.strip(",; ")}


def _noms_du_defi(poste) -> list[str]:
    return [_nom(n) for n in poste.file("/srv/librairie/noms.txt").content_string.split()]


def _dig(poste, args: str) -> str:
    return poste.run(f"dig +time=3 +tries=1 {args}").stdout


def _statut(sortie: str) -> str:
    trouve = re.search(r"status: ([A-Z]+)", sortie)
    return trouve.group(1) if trouve else "SILENCE"


def _vu(releve: dict[str, str], cle: str) -> str:
    return releve.get(cle, "") or "(vide)"


def test_adresse_publiee(poste, releve):
    """L'adresse que le domaine publie pour www, pas celle que garde le résolveur."""
    attendu = _dig(poste, f"@{AUTORITE} +short www.{DOMAINE} A").strip()
    vu = releve.get("adresse_publiee", "")
    assert vu == attendu, message(
        en=f"adresse_publiee: {vu or '(empty)'} is not the address the domain publishes for "
        f"www.{DOMAINE}. The resolver may still hold an older copy: ask the domain's server.",
        fr=f"adresse_publiee : {_vu(releve, 'adresse_publiee')} n'est pas l'adresse que le domaine "
        f"publie pour www.{DOMAINE}. Le résolveur garde peut-être une ancienne copie : "
        "interrogez le serveur du domaine.",
    )


def test_duree_origine(poste, releve):
    """La durée complète, telle que le domaine la donne, pas le reste du compte à rebours."""
    ligne = _dig(poste, f"@{AUTORITE} +noall +answer www.{DOMAINE} A").split()
    attendu = ligne[1] if len(ligne) > 1 else "?"
    vu = releve.get("duree_origine", "").removesuffix("s").strip()
    assert vu == attendu, message(
        en=f"duree_origine: {vu or '(empty)'} is not the lifetime the domain gives to www.{DOMAINE}. "
        "The resolver shows what is left of it, not the full value.",
        fr=f"duree_origine : {_vu(releve, 'duree_origine')} n'est pas la durée que le domaine donne à "
        f"www.{DOMAINE}. Le résolveur affiche ce qu'il en reste, pas la valeur entière.",
    )


def test_serveur_du_domaine(poste, releve):
    """Le serveur chargé du domaine : son nom, ou son adresse."""
    nom = _nom(_dig(poste, f"@{AUTORITE} +short NS {DOMAINE}"))
    vu = releve.get("serveur_du_domaine", "")
    assert _nom(vu) in {nom, AUTORITE}, message(
        en=f"serveur_du_domaine: {vu or '(empty)'} is not the server in charge of {DOMAINE}. "
        "Ask for the record type that names it.",
        fr=f"serveur_du_domaine : {_vu(releve, 'serveur_du_domaine')} n'est pas le serveur chargé de "
        f"{DOMAINE}. Demandez le type d'enregistrement qui le nomme.",
    )


def test_noms_inexistants(poste, releve):
    """Les noms de noms.txt pour lesquels le domaine répond NXDOMAIN."""
    attendu = {n for n in _noms_du_defi(poste) if _statut(_dig(poste, f"@{AUTORITE} +norecurse {n}")) == "NXDOMAIN"}
    vu = _noms(releve.get("noms_inexistants", ""))
    assert vu == attendu, message(
        en=f"noms_inexistants: {len(vu & attendu)} right out of {len(attendu)}, "
        f"{len(vu - attendu)} wrong. Read the status line of each answer.",
        fr=f"noms_inexistants : {len(vu & attendu)} justes sur {len(attendu)}, "
        f"{len(vu - attendu)} en trop. Lisez la ligne status de chaque réponse.",
    )


def test_noms_sans_ipv4(poste, releve):
    """Les noms qui existent, mais sans adresse IPv4."""
    attendu = set()
    for n in _noms_du_defi(poste):
        sortie = _dig(poste, f"@{AUTORITE} +norecurse {n} A")
        if _statut(sortie) == "NOERROR" and re.search(r"flags:[^;]* aa", sortie) and "ANSWER: 0" in sortie:
            attendu.add(n)
    vu = _noms(releve.get("noms_sans_ipv4", ""))
    assert vu == attendu, message(
        en=f"noms_sans_ipv4: {len(vu & attendu)} right out of {len(attendu)}, "
        f"{len(vu - attendu)} wrong. A name can exist with an empty answer.",
        fr=f"noms_sans_ipv4 : {len(vu & attendu)} justes sur {len(attendu)}, "
        f"{len(vu - attendu)} en trop. Un nom peut exister avec une réponse vide.",
    )


def test_noms_non_resolus(poste, releve):
    """Les noms que le résolveur n'a pas pu résoudre (SERVFAIL)."""
    attendu = {n for n in _noms_du_defi(poste) if _statut(_dig(poste, n)) == "SERVFAIL"}
    vu = _noms(releve.get("noms_non_resolus", ""))
    assert vu == attendu, message(
        en=f"noms_non_resolus: {len(vu & attendu)} right out of {len(attendu)}, "
        f"{len(vu - attendu)} wrong. +short hides this status: read the full answer.",
        fr=f"noms_non_resolus : {len(vu & attendu)} justes sur {len(attendu)}, "
        f"{len(vu - attendu)} en trop. +short cache ce statut : lisez la réponse entière.",
    )


def test_serveur_muet(poste, releve):
    """Parmi serveurs.txt, celui qui ne répond pas du tout."""
    muets = set()
    for s in poste.file("/srv/librairie/serveurs.txt").content_string.split():
        if _statut(poste.run(f"dig @{s} +time=1 +tries=1 www.{DOMAINE}").stdout) == "SILENCE":
            muets.add(s)
    vu = releve.get("serveur_muet", "").strip()
    assert {vu} == muets, message(
        en=f"serveur_muet: {vu or '(empty)'} is not the server that never answers. "
        "Shorten the wait to test the three quickly.",
        fr=f"serveur_muet : {_vu(releve, 'serveur_muet')} n'est pas le serveur qui ne répond jamais. "
        "Raccourcissez l'attente pour tester les trois vite.",
    )


def test_premier_serveur_de_courrier(poste, releve):
    """Le serveur de courrier essayé en premier : la plus petite priorité."""
    lignes = [l.split() for l in _dig(poste, f"@{AUTORITE} +short MX {DOMAINE}").splitlines() if l.strip()]
    attendu = _nom(min(lignes, key=lambda l: int(l[0]))[1]) if lignes else "?"
    vu = releve.get("premier_serveur_de_courrier", "")
    assert _nom(vu) == attendu, message(
        en=f"premier_serveur_de_courrier: {vu or '(empty)'} is not the mail server tried first. "
        "The smallest number wins, whatever the order of the lines.",
        fr=f"premier_serveur_de_courrier : {_vu(releve, 'premier_serveur_de_courrier')} n'est pas le "
        "serveur de courrier essayé en premier. Le plus petit nombre passe d'abord, quel que soit "
        "l'ordre des lignes.",
    )
