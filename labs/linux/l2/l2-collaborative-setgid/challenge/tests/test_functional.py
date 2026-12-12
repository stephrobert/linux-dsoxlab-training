"""Tests pytest+testinfra : l2-collaborative-setgid.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve la COLLABORATION, en faisant agir les membres :
- le dossier est au groupe devteam, avec le bit set-GID ;
- un fichier créé par alice, dans un shell de connexion ordinaire, est au
  groupe devteam et bob peut l'écrire : le bon groupe ne suffit pas, il faut
  aussi que le groupe reçoive l'écriture (umask ou ACL par défaut) ;
- plan.txt, déposé avant la mise en place, est rattrapé ;
- bob ne peut pas supprimer un fichier d'alice ;
- garde-fou : eve, hors du groupe, n'écrit rien dans le dossier.

Mesuré sur AlmaLinux 10. Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
DOSSIER = "/srv/partage"
PLAN = "/srv/partage/plan.txt"
SONDE = "/srv/partage/.sonde-alice"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _cree_par_alice(host) -> int:
    """alice crée la sonde dans un shell de connexion, comme elle le ferait."""
    host.run("sudo rm -f %s", SONDE)
    return host.run("sudo -u alice bash -lc %s", f"touch {SONDE}").rc


def test_le_dossier_est_au_groupe_avec_le_set_gid(host):
    infos = host.run("stat -c %%G:%%a %s", DOSSIER).stdout.strip()
    groupe, _, mode = infos.partition(":")
    assert groupe == "devteam", message(
        en=f"{DOSSIER} belongs to group {groupe}, not devteam.",
        fr=f"{DOSSIER} appartient au groupe {groupe}, pas à devteam.",
    )
    assert mode and int(mode, 8) & 0o2000, message(
        en=f"{DOSSIER} does not carry the set-GID bit (mode {mode}): new files would "
        "keep the group of their author.",
        fr=f"{DOSSIER} ne porte pas le bit set-GID (mode {mode}) : les nouveaux "
        "fichiers garderaient le groupe de leur auteur.",
    )


def test_un_fichier_d_alice_est_modifiable_par_bob(host):
    try:
        cree = _cree_par_alice(host)
        groupe = host.run("stat -c %%G %s", SONDE).stdout.strip()
        ecrit = host.run("sudo -u bob test -w %s", SONDE).rc
    finally:
        host.run("sudo rm -f %s", SONDE)
    assert cree == 0, message(
        en=f"`alice` cannot create a file in {DOSSIER}.",
        fr=f"`alice` ne peut pas créer de fichier dans {DOSSIER}.",
    )
    assert groupe == "devteam", message(
        en=f"A file created by `alice` gets the group {groupe}, not devteam.",
        fr=f"Un fichier créé par `alice` reçoit le groupe {groupe}, pas devteam.",
    )
    assert ecrit == 0, message(
        en="A file created by `alice` has the right group, but `bob` cannot write it: "
        "the group gets no write permission on new files.",
        fr="Un fichier créé par `alice` a le bon groupe, mais `bob` ne peut pas "
        "l'écrire : le groupe ne reçoit pas l'écriture sur les nouveaux fichiers.",
    )


def test_le_plan_existant_est_rattrape(host):
    groupe = host.run("stat -c %%G %s", PLAN).stdout.strip()
    assert groupe == "devteam", message(
        en=f"{PLAN}, created before, still belongs to group {groupe}.",
        fr=f"{PLAN}, créé avant, appartient toujours au groupe {groupe}.",
    )
    assert host.run("sudo -u bob test -w %s", PLAN).rc == 0, message(
        en=f"`bob` cannot write {PLAN}.",
        fr=f"`bob` ne peut pas écrire dans {PLAN}.",
    )


def test_bob_ne_supprime_pas_le_fichier_d_alice(host):
    try:
        cree = _cree_par_alice(host)
        host.run("sudo -u bob rm -f %s", SONDE)
        reste = host.run("sudo test -e %s", SONDE).rc == 0
    finally:
        host.run("sudo rm -f %s", SONDE)
    assert cree == 0, message(
        en=f"`alice` cannot create a file in {DOSSIER}.",
        fr=f"`alice` ne peut pas créer de fichier dans {DOSSIER}.",
    )
    assert reste, message(
        en=f"`bob` deleted a file created by `alice` in {DOSSIER}.",
        fr=f"`bob` a supprimé un fichier créé par `alice` dans {DOSSIER}.",
    )


@pytest.mark.garde_fou
def test_eve_n_ecrit_rien(host):
    assert host.run("sudo -u eve test -w %s", DOSSIER).rc != 0, message(
        en=f"`eve`, outside devteam, can write in {DOSSIER}.",
        fr=f"`eve`, hors de devteam, peut écrire dans {DOSSIER}.",
    )
