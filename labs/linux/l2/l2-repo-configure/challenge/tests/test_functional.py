"""Tests pytest+testinfra : l2-repo-configure.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

La préparation construit /srv/depot-interne : un dépôt local qui contient le
paquet outil-interne, signé par une clé GPG propre au lab, dont la clé publique
est publiée dans le même dossier. On prouve l'USAGE du dépôt, pas le texte du
fichier .repo :
- dnf voit le dépôt interne et y compte des paquets ;
- outil-interne est installé, et vient du dépôt interne ;
- la clé du lab est entrée dans la base RPM, ce que seul un contrôle de
  signature fait (avec gpgcheck=0, dnf installe sans importer la clé) ;
- la configuration effective du dépôt, lue par dnf, garde gpgcheck=1.

Mesuré sur AlmaLinux 10 (dnf 4.20.0, rpm 4.19.1.1). Les messages ne donnent pas
la commande.
"""
from __future__ import annotations

import re

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
DEPOT = "interne"
PAQUET = "outil-interne"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def test_dnf_voit_le_depot_et_ses_paquets(host):
    sortie = host.run("dnf repolist -v --repo %s", DEPOT).stdout
    m = re.search(r"Repo-pkgs\s*:\s*(\d+)", sortie)
    assert m and int(m.group(1)) >= 1, message(
        en=f"dnf sees no package in a repository named `{DEPOT}`: it is not declared, "
        "not enabled, or its address does not lead to the repository.",
        fr=f"dnf ne voit aucun paquet dans un dépôt nommé `{DEPOT}` : il n'est pas "
        "déclaré, pas activé, ou son adresse ne mène pas au dépôt.",
    )


def test_l_outil_vient_du_depot_interne(host):
    assert host.package(PAQUET).is_installed, message(
        en=f"The `{PAQUET}` package is not installed.",
        fr=f"Le paquet `{PAQUET}` n'est pas installé.",
    )
    origine = host.run("dnf -q repoquery --installed --qf %s %s", "%{from_repo}", PAQUET)
    assert origine.stdout.strip() == DEPOT, message(
        en=f"`{PAQUET}` was installed from {origine.stdout.strip() or 'an unknown source'}, "
        f"not from the `{DEPOT}` repository.",
        fr=f"`{PAQUET}` a été installé depuis {origine.stdout.strip() or 'une source inconnue'}, "
        f"pas depuis le dépôt `{DEPOT}`.",
    )


def test_la_cle_du_depot_est_reconnue(host):
    cles = host.run("rpm -q gpg-pubkey --qf %s", "%{SUMMARY}\\n").stdout
    assert "Depot interne du lab" in cles, message(
        en="The public key of the internal repository is not in the RPM database: "
        "the signature of the package was not checked.",
        fr="La clé publique du dépôt interne n'est pas dans la base RPM : la signature "
        "du paquet n'a pas été vérifiée.",
    )


def test_le_depot_exige_la_signature(host):
    dump = host.run("dnf config-manager --dump %s", DEPOT).stdout
    m = re.search(r"^gpgcheck\s*=\s*(\S+)", dump, re.MULTILINE)
    assert m and m.group(1) in ("1", "True", "true"), message(
        en=f"The `{DEPOT}` repository does not check signatures: any modified package "
        "would be installed.",
        fr=f"Le dépôt `{DEPOT}` ne vérifie pas les signatures : n'importe quel paquet "
        "modifié serait installé.",
    )
