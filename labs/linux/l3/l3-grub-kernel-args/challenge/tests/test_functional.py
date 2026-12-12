"""Tests pytest+testinfra — l3-grub-kernel-args.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'ÉTAT des trois emplacements de la ligne de commande du noyau, au
mot exact (panic=100 n'est pas panic=10) :
  1. chaque entrée de démarrage porte panic=10, et garde root= et ro ;
  2. GRUB_CMDLINE_LINUX (modèle de grub2-mkconfig) porte panic=10, et lui seul ;
  3. /etc/kernel/cmdline (modèle des noyaux installés plus tard) porte panic=10 ;
  4. audit=0 n'est plus nulle part.
Chacun échoue sur l'état posé par le setup.
"""
from __future__ import annotations

import re

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _mots(ligne: str) -> list[str]:
    return ligne.replace('"', " ").split()


def _panics(ligne: str) -> list[str]:
    return [m for m in _mots(ligne) if m.startswith("panic=")]


def _entrees(host) -> list[str]:
    """La ligne args de chaque entrée de démarrage, lue par grubby."""
    sortie = host.check_output("sudo grubby --info=ALL")
    return re.findall(r'^args="(.*)"$', sortie, re.MULTILINE)


def _grub_cmdline_linux(host) -> str:
    contenu = host.file("/etc/default/grub").content_string
    lignes = [ligne for ligne in contenu.splitlines() if ligne.startswith("GRUB_CMDLINE_LINUX=")]
    return lignes[-1] if lignes else ""


def test_chaque_entree_porte_panic_10_et_reste_demarrable(host):
    """Toutes les entrées : panic=10 au mot exact, root= et ro toujours là."""
    entrees = _entrees(host)
    assert entrees, message(
        en="grubby lists no boot entry on alma-rhcsa-1.lab.",
        fr="grubby ne liste aucune entrée de démarrage sur alma-rhcsa-1.lab.",
    )
    for args in entrees:
        assert _panics(args) == ["panic=10"], message(
            en=f"A boot entry of alma-rhcsa-1.lab does not carry exactly panic=10 (seen: "
            f"{_panics(args) or 'nothing'}). The next boot would not use it.",
            fr=f"Une entrée de démarrage d'alma-rhcsa-1.lab ne porte pas exactement panic=10 "
            f"(vu : {_panics(args) or 'rien'}). Le prochain démarrage ne l'utiliserait pas.",
        )
        assert "ro" in _mots(args), message(
            en="A boot entry of alma-rhcsa-1.lab lost ro: put it back before any reboot.",
            fr="Une entrée de démarrage d'alma-rhcsa-1.lab a perdu ro : remettez-le avant tout "
            "redémarrage.",
        )
    sortie = host.check_output("sudo grubby --info=ALL")
    noyaux = re.findall(r"^kernel=", sortie, re.MULTILINE)
    racines = re.findall(r"^root=\S", sortie, re.MULTILINE)
    assert len(racines) >= len(noyaux), message(
        en="A boot entry of alma-rhcsa-1.lab has no root= any more: it would not boot.",
        fr="Une entrée de démarrage d'alma-rhcsa-1.lab n'a plus de root= : elle ne démarrerait "
        "plus.",
    )


def test_grub_cmdline_linux_porte_panic_10(host):
    """Le modèle de /etc/default/grub : panic=10, et aucune autre valeur de panic."""
    ligne = _grub_cmdline_linux(host)
    assert _panics(ligne) == ["panic=10"], message(
        en=f"GRUB_CMDLINE_LINUX in /etc/default/grub carries {_panics(ligne) or 'no panic'}, "
        "not exactly panic=10: grub2-mkconfig would bring the wrong value back.",
        fr=f"GRUB_CMDLINE_LINUX dans /etc/default/grub porte {_panics(ligne) or 'aucun panic'}, "
        "et non exactement panic=10 : grub2-mkconfig ramènerait la mauvaise valeur.",
    )


def test_le_modele_des_futurs_noyaux_porte_panic_10(host):
    """/etc/kernel/cmdline : le modèle des noyaux installés plus tard."""
    ligne = host.file("/etc/kernel/cmdline").content_string
    assert _panics(ligne) == ["panic=10"], message(
        en=f"/etc/kernel/cmdline carries {_panics(ligne) or 'no panic'}, not exactly panic=10: "
        "the next kernel installed would boot without it.",
        fr=f"/etc/kernel/cmdline porte {_panics(ligne) or 'aucun panic'}, et non exactement "
        "panic=10 : le prochain noyau installé démarrerait sans lui.",
    )


def test_audit_0_n_est_plus_nulle_part(host):
    """audit=0, laissé par l'intervention précédente, a disparu des trois emplacements."""
    restes = []
    if any("audit=0" in _mots(args) for args in _entrees(host)):
        restes.append("une entrée de démarrage / a boot entry")
    if "audit=0" in _mots(_grub_cmdline_linux(host)):
        restes.append("GRUB_CMDLINE_LINUX")
    if "audit=0" in _mots(host.file("/etc/kernel/cmdline").content_string):
        restes.append("/etc/kernel/cmdline")
    assert not restes, message(
        en=f"audit=0 is still in: {', '.join(restes)}. It switches kernel auditing off.",
        fr=f"audit=0 est encore dans : {', '.join(restes)}. Il coupe l'audit du noyau.",
    )
