"""Tests pytest+testinfra — l2-disk-space-troubleshoot.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue
solution/linux/l2/l2-disk-space-troubleshoot/solution.yaml (chiffré) avant les
tests en mode formateur. En `dsoxlab check`, elle est désactivée
(LAB_NO_REPLAY=1).

On prouve l'ÉTAT : /srv/data toujours monté, occupation redescendue sous 50 %,
app.log intact, service `collecteur` toujours actif, et plus aucun fichier
supprimé encore ouvert sur /srv/data.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
MOUNT = "/srv/data"
SERVICE = "collecteur"
# Contenu posé par setup.yaml : l'apprenant doit le retrouver à l'identique.
APP_LOG = (
    "2026-12-01 commande 4512 validee\n"
    "2026-12-02 commande 4513 validee\n"
    "2026-12-03 commande 4514 annulee\n"
)


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


@pytest.mark.garde_fou
def test_toujours_monte(host):
    """/srv/data doit rester monté : on libère de l'espace, on ne démonte pas."""
    assert host.mount_point(MOUNT).exists, message(
        en=f"{MOUNT} must stay mounted: the point is to free space on it.",
        fr=f"{MOUNT} doit rester monté : le but est d'y libérer de l'espace.",
    )


def test_occupation_sous_50(host):
    """L'occupation de /srv/data, vue par df, doit être sous 50 %."""
    sortie = host.check_output("df --output=pcent %s", MOUNT)
    chiffres = "".join(c for c in sortie.splitlines()[-1] if c.isdigit())
    pct = int(chiffres) if chiffres else 100
    assert pct < 50, message(
        en=f"{MOUNT} is still {pct}% full, as df counts it.",
        fr=f"{MOUNT} est encore occupé à {pct} %, selon df.",
    )


@pytest.mark.garde_fou
def test_app_log_intact(host):
    """Le fichier légitime app.log doit être conservé, contenu compris."""
    f = host.file(f"{MOUNT}/app.log")
    assert f.exists, message(
        en=f"{MOUNT}/app.log has disappeared: it is legitimate data.",
        fr=f"{MOUNT}/app.log a disparu : ce sont des données légitimes.",
    )
    assert f.content_string == APP_LOG, message(
        en=f"{MOUNT}/app.log is still there, but its content has changed.",
        fr=f"{MOUNT}/app.log est toujours là, mais son contenu a changé.",
    )


@pytest.mark.garde_fou
def test_service_actif(host):
    """Le service collecteur doit toujours tourner."""
    etat = host.run("systemctl is-active %s", SERVICE).stdout.strip()
    assert etat == "active", message(
        en=f"The {SERVICE} service is {etat or 'unknown'}: it must keep running.",
        fr=f"Le service {SERVICE} est {etat or 'inconnu'} : il doit continuer de tourner.",
    )


def test_aucun_fichier_supprime_ouvert(host):
    """Plus aucun processus ne tient un fichier supprimé sur /srv/data."""
    sortie = host.run("lsof -nP -a +L1 %s", MOUNT).stdout
    tenus = sorted({
        ligne.split(None, 9)[-1]
        for ligne in sortie.splitlines()[1:]
        if ligne.strip()
    })
    assert not tenus, message(
        en=f"Processes still hold deleted files on {MOUNT}: {', '.join(tenus)}.",
        fr=f"Des processus tiennent encore des fichiers supprimés sur {MOUNT} : "
        f"{', '.join(tenus)}.",
    )
