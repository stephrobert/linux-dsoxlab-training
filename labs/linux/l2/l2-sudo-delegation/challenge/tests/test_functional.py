"""Tests pytest+testinfra : l2-sudo-delegation.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve le COMPORTEMENT : `ops`, puis `nadia`, l'autre membre d'operators,
lancent systemctl par `sudo -n`, qui échoue dès qu'un mot de passe serait
demandé. La règle vit dans /etc/sudoers.d : /etc/sudoers garde l'empreinte que
la préparation a relevée. Deux garde-fous : ops n'obtient rien d'autre, et la
politique sudo reste lisible par visudo.

Mesuré sur AlmaLinux 10 (sudo 1.9.15). Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
EMPREINTE = "/root/.sudo-lab-sudoers.sha256"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _systemctl_sans_mot_de_passe(host, compte: str):
    return host.run("sudo -u %s sudo -n /usr/bin/systemctl --version", compte)


def test_ops_lance_systemctl_sans_mot_de_passe(host):
    res = _systemctl_sans_mot_de_passe(host, "ops")
    assert res.rc == 0, message(
        en="`ops` cannot run /usr/bin/systemctl through sudo without a password:\n"
        + res.stderr.strip(),
        fr="`ops` ne peut pas lancer /usr/bin/systemctl par sudo sans mot de passe :\n"
        + res.stderr.strip(),
    )


def test_tout_le_groupe_operators_en_profite(host):
    res = _systemctl_sans_mot_de_passe(host, "nadia")
    assert res.rc == 0, message(
        en="`nadia`, the other member of `operators`, cannot run /usr/bin/systemctl "
        "through sudo without a password: the right is not given to the group.",
        fr="`nadia`, l'autre membre d'`operators`, ne peut pas lancer /usr/bin/systemctl "
        "par sudo sans mot de passe : le droit n'est pas donné au groupe.",
    )


def test_la_regle_vit_dans_un_fragment(host):
    inchange = host.run("sudo sha256sum -c --quiet %s", EMPREINTE)
    assert inchange.rc == 0, message(
        en="/etc/sudoers was modified: the delegation belongs in its own file under "
        "/etc/sudoers.d.",
        fr="/etc/sudoers a été modifié : la délégation se range dans son propre fichier, "
        "sous /etc/sudoers.d.",
    )
    fragments = host.run("sudo grep -l -r %s /etc/sudoers.d", "%operators")
    assert fragments.rc == 0, message(
        en="No file of /etc/sudoers.d mentions the `operators` group.",
        fr="Aucun fichier de /etc/sudoers.d ne mentionne le groupe `operators`.",
    )


@pytest.mark.garde_fou
def test_ops_n_obtient_rien_d_autre(host):
    res = host.run("sudo -u ops sudo -n /usr/bin/id -u")
    assert res.rc != 0, message(
        en="`ops` can run /usr/bin/id as root without a password: the delegation goes "
        "beyond systemctl.",
        fr="`ops` peut lancer /usr/bin/id en root sans mot de passe : la délégation va "
        "au-delà de systemctl.",
    )
    for ligne in host.check_output("sudo -l -U ops").splitlines():
        brute = ligne.strip()
        assert not (brute.endswith(") ALL") and "systemctl" not in brute), message(
            en=f"`ops` may run every command through sudo: {brute!r}",
            fr=f"`ops` peut lancer toutes les commandes par sudo : {brute!r}",
        )


@pytest.mark.garde_fou
def test_la_politique_sudo_reste_lisible(host):
    res = host.run("sudo visudo -c")
    assert res.rc == 0, message(
        en="visudo -c rejects the sudo policy: a broken file can block every sudo "
        "on the machine.\n" + (res.stdout + res.stderr).strip(),
        fr="visudo -c refuse la politique sudo : un fichier cassé peut bloquer tout "
        "sudo sur la machine.\n" + (res.stdout + res.stderr).strip(),
    )
