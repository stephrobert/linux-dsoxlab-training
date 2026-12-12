"""Tests pytest+testinfra : l2-acl-posix.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'ACCÈS, en faisant agir les comptes eux-mêmes (`sudo -u`) :
- carol écrit dans report.txt : il lui faut aussi traverser /srv/projet ;
- dora, membre d'auditors, liste /srv/projet ;
- dora lit un fichier créé maintenant dans /srv/projet (ACL par défaut) ;
- dora lit aussi report.txt, qui existait avant : une ACL par défaut ne
  s'applique pas aux fichiers déjà là ;
- garde-fou : le propriétaire ne change pas, et eve, hors du groupe, ne lit
  rien.

Mesuré sur AlmaLinux 10 (acl 2.4.0). Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
DOSSIER = "/srv/projet"
RAPPORT = "/srv/projet/report.txt"
SONDE = "/srv/projet/.sonde-correcteur"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def test_carol_ecrit_dans_le_rapport(host):
    res = host.run("sudo -u carol test -w %s", RAPPORT)
    assert res.rc == 0, message(
        en=f"`carol` cannot write {RAPPORT}.",
        fr=f"`carol` ne peut pas écrire dans {RAPPORT}.",
    )


def test_les_auditeurs_listent_le_dossier(host):
    res = host.run("sudo -u dora ls %s", DOSSIER)
    assert res.rc == 0, message(
        en=f"`dora`, member of `auditors`, cannot list {DOSSIER}:\n{res.stderr.strip()}",
        fr=f"`dora`, membre d'`auditors`, ne peut pas lister {DOSSIER} :\n"
        f"{res.stderr.strip()}",
    )


def test_les_auditeurs_lisent_les_nouveaux_fichiers(host):
    host.run("sudo rm -f %s", SONDE)
    creation = host.run("sudo touch %s", SONDE)
    try:
        assert creation.rc == 0, f"le correcteur n'a pas pu créer {SONDE} : {creation.stderr}"
        res = host.run("sudo -u dora cat %s", SONDE)
    finally:
        host.run("sudo rm -f %s", SONDE)
    assert res.rc == 0, message(
        en=f"A file created now in {DOSSIER} is not readable by `auditors`: new files "
        "do not inherit their access.",
        fr=f"Un fichier créé maintenant dans {DOSSIER} n'est pas lisible par "
        "`auditors` : les nouveaux fichiers n'héritent pas de leur accès.",
    )


def test_les_auditeurs_lisent_le_rapport_existant(host):
    res = host.run("sudo -u dora cat %s", RAPPORT)
    assert res.rc == 0, message(
        en=f"`dora`, member of `auditors`, cannot read {RAPPORT}, which existed before.",
        fr=f"`dora`, membre d'`auditors`, ne peut pas lire {RAPPORT}, qui existait déjà.",
    )


@pytest.mark.garde_fou
def test_le_reste_ne_change_pas(host):
    for chemin in (DOSSIER, RAPPORT):
        proprio = host.run("sudo stat -c %%U:%%G %s", chemin).stdout.strip()
        assert proprio == "root:root", message(
            en=f"The owner of {chemin} changed: {proprio}.",
            fr=f"Le propriétaire de {chemin} a changé : {proprio}.",
        )
    res = host.run("sudo -u eve cat %s", RAPPORT)
    assert res.rc != 0, message(
        en=f"`eve`, who is not an auditor, can read {RAPPORT}: access was opened to "
        "everyone.",
        fr=f"`eve`, qui n'est pas auditrice, peut lire {RAPPORT} : l'accès a été "
        "ouvert à tout le monde.",
    )
