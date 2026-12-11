"""Tests pytest+testinfra — l2-autofs-ondemand.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue
solution/linux/l2/l2-autofs-ondemand/solution.yaml (chiffré) avant les tests
en mode formateur. En `dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'ÉTAT : une carte maître active associe /autofs à /etc/auto.lab ;
/etc/auto.lab est un fichier avec une ligne active pour la clé data ; et
accéder à /autofs/data déclenche réellement le montage de la partition
préparée, par autofs. Garde-fou : le service autofs tourne.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
PARENT = "/autofs"
CARTE = "/etc/auto.lab"
CLE = "/autofs/data"
# Témoin écrit par setup.yaml sur la partition du challenge.
TEMOIN = "monte par autofs\n"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _lignes_actives(texte: str) -> list[list[str]]:
    return [
        ligne.split()
        for ligne in texte.splitlines()
        if ligne.strip() and not ligne.lstrip().startswith("#")
    ]


def test_carte_maitre(host):
    """Une carte maître active associe /autofs à /etc/auto.lab."""
    sortie = host.run(
        "cat /etc/auto.master /etc/auto.master.d/*.autofs 2>/dev/null"
    ).stdout
    lignes = [c for c in _lignes_actives(sortie) if c and c[0] == PARENT]
    assert lignes, message(
        en=f"No active master map line declares {PARENT}.",
        fr=f"Aucune ligne active d'une carte maître ne déclare {PARENT}.",
    )
    cartes = [c[1] for c in lignes if len(c) >= 2]
    assert CARTE in cartes, message(
        en=f"The master map line of {PARENT} points to {', '.join(cartes) or 'no map'}.",
        fr=f"La ligne de carte maître de {PARENT} renvoie à {', '.join(cartes) or 'aucune carte'}.",
    )


def test_carte_de_montage(host):
    """/etc/auto.lab est un fichier qui porte une ligne active pour la clé data."""
    f = host.file(CARTE)
    assert f.is_file, message(
        en=f"{CARTE} is not a file.",
        fr=f"{CARTE} n'est pas un fichier.",
    )
    cles = [c[0] for c in _lignes_actives(f.content_string) if c]
    assert "data" in cles, message(
        en=f"{CARTE} has no active line for the data key (keys seen: {', '.join(cles) or 'none'}).",
        fr=f"{CARTE} n'a aucune ligne active pour la clé data (clés vues : {', '.join(cles) or 'aucune'}).",
    )


def test_montage_a_la_demande(host):
    """Accéder à /autofs/data monte la partition préparée, par autofs."""
    lu = host.run("cat %s/marker.txt", CLE)
    assert lu.rc == 0 and lu.stdout == TEMOIN, message(
        en=f"Accessing {CLE} does not make the marker of the prepared partition readable.",
        fr=f"Accéder à {CLE} ne rend pas lisible le témoin de la partition préparée.",
    )
    parent = host.run("findmnt -no FSTYPE %s", PARENT).stdout.strip()
    assert parent == "autofs", message(
        en=f"{PARENT} is not an autofs mount point (seen: {parent or 'nothing'}): the mount "
        "is not on demand.",
        fr=f"{PARENT} n'est pas un point de montage autofs (vu : {parent or 'rien'}) : le "
        "montage n'est pas à la demande.",
    )
    fstype = host.run("findmnt -no FSTYPE %s", CLE).stdout.strip()
    assert fstype == "xfs", message(
        en=f"Once triggered, {CLE} is mounted as {fstype or 'nothing'}.",
        fr=f"Une fois déclenché, {CLE} est monté en {fstype or 'rien'}.",
    )


@pytest.mark.garde_fou
def test_service_actif(host):
    """Le service autofs tourne."""
    assert host.service("autofs").is_running, message(
        en="The autofs service is not running.",
        fr="Le service autofs ne tourne pas.",
    )
