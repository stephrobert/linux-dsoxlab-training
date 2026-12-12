"""Tests pytest+testinfra — l3-boot-target.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'ÉTAT, en quatre faits distincts :
  1. la cible par défaut (prochain démarrage) est multi-user.target ;
  2. graphical.target ne tourne plus (cible en cours) ;
  3. la machine a redémarré depuis le setup (identifiant de démarrage noté
     par le setup, différent maintenant) ;
  4. elle a démarré directement en multi-user.target et tourne sans erreur.

Chacun échoue sur l'état posé par le setup. Un `isolate` sans `set-default`
échoue en 1 ; un `set-default` sans redémarrage échoue en 3 ; un redémarrage
fait avant `set-default` échoue en 4.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
BOOT_ID_DU_SETUP = "/var/lib/dsoxlab-l3-boot-target.boot_id"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def test_la_cible_par_defaut_est_multi_user(host):
    """Le prochain démarrage se fera en multi-user.target."""
    defaut = host.check_output("systemctl get-default").strip()
    assert defaut == "multi-user.target", message(
        en=f"On alma-rhcsa-1.lab, the default target is still {defaut}: the next boot "
        "would not start the server in multi-user.target.",
        fr=f"Sur alma-rhcsa-1.lab, la cible par défaut est encore {defaut} : le prochain "
        "démarrage ne lancerait pas le serveur en multi-user.target.",
    )


def test_la_cible_graphique_ne_tourne_plus(host):
    """La machine ne tourne plus en graphical.target."""
    etat = host.run("systemctl is-active graphical.target").stdout.strip()
    assert etat != "active", message(
        en="On alma-rhcsa-1.lab, graphical.target is still running: the machine is "
        "still in the graphical target right now.",
        fr="Sur alma-rhcsa-1.lab, graphical.target tourne encore : la machine est "
        "toujours dans la cible graphique en ce moment.",
    )


def test_la_machine_a_redemarre_depuis_le_setup(host):
    """Un redémarrage a eu lieu après le setup : seule preuve que le réglage tient."""
    note = host.file(BOOT_ID_DU_SETUP)
    assert note.exists, message(
        en="The lab was not prepared on alma-rhcsa-1.lab: run dsoxlab run "
        "l3-boot-target from your workstation first.",
        fr="Le lab n'a pas été préparé sur alma-rhcsa-1.lab : lancez d'abord dsoxlab "
        "run l3-boot-target depuis votre poste.",
    )
    actuel = host.file("/proc/sys/kernel/random/boot_id").content_string.strip()
    assert actuel != note.content_string.strip(), message(
        en="alma-rhcsa-1.lab has not rebooted since the lab was prepared: nothing yet "
        "proves that the setting survives a boot.",
        fr="alma-rhcsa-1.lab n'a pas redémarré depuis la préparation du lab : rien ne "
        "prouve encore que le réglage tient au démarrage.",
    )


def test_la_machine_a_demarre_en_multi_user_et_tourne_sans_erreur(host):
    """Démarrée directement en multi-user.target (runlevel N 3), et sans unité en échec."""
    niveaux = host.check_output("runlevel").strip()
    assert niveaux == "N 3", message(
        en=f"On alma-rhcsa-1.lab, runlevel says {niveaux!r}: the machine did not boot "
        "straight into multi-user.target. A first letter other than N means a switch "
        "since the boot; a final 5 means the graphical target.",
        fr=f"Sur alma-rhcsa-1.lab, runlevel répond {niveaux!r} : la machine n'a pas démarré "
        "directement en multi-user.target. Une première valeur autre que N signale une "
        "bascule depuis le démarrage ; un 5 final, la cible graphique.",
    )
    systeme = host.run("systemctl is-system-running").stdout.strip()
    assert systeme == "running", message(
        en=f"On alma-rhcsa-1.lab, systemctl is-system-running says {systeme!r}: a unit "
        "failed at boot. systemctl list-units --failed names it.",
        fr=f"Sur alma-rhcsa-1.lab, systemctl is-system-running répond {systeme!r} : une "
        "unité a échoué au démarrage. systemctl list-units --failed la nomme.",
    )
