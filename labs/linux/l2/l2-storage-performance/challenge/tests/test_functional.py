"""Tests pytest+testinfra — l2-storage-performance.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue
solution/linux/l2/l2-storage-performance/solution.yaml (chiffré) avant les
tests en mode formateur. En `dsoxlab check`, elle est désactivée
(LAB_NO_REPLAY=1).

On prouve l'ÉTAT : noatime actif sur le montage réel de /srv/data et déclaré
dans /etc/fstab. Trois garde-fous : /srv/data reste monté, le système de
fichiers est celui posé par le setup (même UUID), et /etc/fstab passe
findmnt --verify sans erreur ni avertissement.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
MOUNT = "/srv/data"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _ligne_fstab(host) -> list[str] | None:
    for ligne in host.file("/etc/fstab").content_string.splitlines():
        champs = ligne.split()
        if champs and not champs[0].startswith("#") and len(champs) >= 2 and champs[1] == MOUNT:
            return champs
    return None


def test_noatime_actif(host):
    """Le montage en cours de /srv/data porte l'option noatime."""
    options = host.run("findmnt -no OPTIONS %s", MOUNT).stdout.strip()
    assert "noatime" in options.split(","), message(
        en=f"The current mount of {MOUNT} does not have noatime (options: {options or 'none'}).",
        fr=f"Le montage en cours de {MOUNT} n'a pas noatime (options : {options or 'aucune'}).",
    )


def test_noatime_dans_fstab(host):
    """La ligne /srv/data de /etc/fstab déclare noatime."""
    champs = _ligne_fstab(host)
    assert champs is not None, message(
        en=f"/etc/fstab has no active line for {MOUNT}.",
        fr=f"/etc/fstab n'a aucune ligne active pour {MOUNT}.",
    )
    options = champs[3] if len(champs) >= 4 else ""
    assert "noatime" in options.split(","), message(
        en=f"The {MOUNT} line of /etc/fstab does not declare noatime (options: "
        f"{options or 'none'}): the setting would be lost at the next boot.",
        fr=f"La ligne {MOUNT} de /etc/fstab ne déclare pas noatime (options : "
        f"{options or 'aucune'}) : le réglage se perdrait au prochain démarrage.",
    )


@pytest.mark.garde_fou
def test_toujours_monte(host):
    """/srv/data reste monté."""
    assert host.mount_point(MOUNT).exists, message(
        en=f"{MOUNT} is no longer mounted.",
        fr=f"{MOUNT} n'est plus monté.",
    )


@pytest.mark.garde_fou
def test_meme_systeme_de_fichiers(host):
    """Le système de fichiers de /srv/data est celui posé par le setup."""
    depart = ""
    for ligne in host.check_output("cat /root/perf-disk.env").splitlines():
        if ligne.startswith("UUID_DEPART="):
            depart = ligne.split("=", 1)[1].strip()
    source = host.run("findmnt -no SOURCE %s", MOUNT).stdout.strip()
    actuel = host.run("blkid -s UUID -o value %s", source).stdout.strip() if source else ""
    assert depart and actuel == depart, message(
        en=f"The filesystem on {MOUNT} is not the one prepared by the lab "
        f"(UUID seen: {actuel or 'none'}): it was recreated.",
        fr=f"Le système de fichiers de {MOUNT} n'est pas celui préparé par le lab "
        f"(UUID vu : {actuel or 'aucun'}) : il a été recréé.",
    )


@pytest.mark.garde_fou
def test_fstab_verifie(host):
    """findmnt --verify ne signale ni erreur ni avertissement."""
    sortie = host.run("findmnt --verify").stdout.strip()
    assert "Success, no errors or warnings detected" in sortie, message(
        en="findmnt --verify reports a problem in /etc/fstab:\n" + sortie,
        fr="findmnt --verify signale un problème dans /etc/fstab :\n" + sortie,
    )
