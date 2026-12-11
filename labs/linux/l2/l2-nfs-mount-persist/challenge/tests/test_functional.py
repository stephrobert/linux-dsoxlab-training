"""Tests pytest+testinfra — l2-nfs-mount-persist (lab sur deux machines).

Les tests tournent sur le CLIENT (alma-rhcsa-1). La fixture autouse
`_apply_lab_state` (conftest.py racine) joue
solution/linux/l2/l2-nfs-mount-persist/solution.yaml (chiffré) avant les tests
en mode formateur. En `dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'ÉTAT : l'export du serveur est monté sur /mnt/nfs et sert son
fichier ; /etc/fstab déclare ce même montage, en nfs, avec nofail et sans
noauto. _netdev est accepté sans être exigé : pour le type nfs, systemd attend
déjà le réseau.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

CLIENT_HOST = "alma-rhcsa-1.lab"
MOUNT = "/mnt/nfs"
FICHIER_SERVI = "fichier servi par le serveur NFS\n"


@pytest.fixture(scope="module")
def host():
    return lab_host(CLIENT_HOST)


def _ligne(host) -> list[str]:
    for ligne in host.file("/etc/fstab").content_string.splitlines():
        champs = ligne.split()
        if champs and not champs[0].startswith("#") and len(champs) >= 2 and champs[1] == MOUNT:
            return champs
    raise AssertionError(message(
        en=f"/etc/fstab has no active line for {MOUNT}: the mount would not come back "
        "after a reboot.",
        fr=f"/etc/fstab n'a aucune ligne active pour {MOUNT} : le montage ne reviendrait "
        "pas après un redémarrage.",
    ))


def _options(champs: list[str]) -> list[str]:
    return champs[3].split(",") if len(champs) >= 4 else []


def test_monte(host):
    """/mnt/nfs est monté."""
    assert host.mount_point(MOUNT).exists, message(
        en=f"Nothing is mounted on {MOUNT}.",
        fr=f"Rien n'est monté sur {MOUNT}.",
    )


def test_type_nfs(host):
    """Le montage de /mnt/nfs est de type NFS."""
    fstype = host.run("findmnt -no FSTYPE %s", MOUNT).stdout.strip()
    assert fstype.startswith("nfs"), message(
        en=f"{MOUNT} is not an NFS mount (seen: {fstype or 'not mounted'}).",
        fr=f"{MOUNT} n'est pas un montage NFS (vu : {fstype or 'non monté'}).",
    )


def test_fichier_servi_lisible(host):
    """Le fichier servi par le serveur se lit à travers le montage."""
    f = host.file(f"{MOUNT}/hello.txt")
    assert f.exists and f.content_string == FICHIER_SERVI, message(
        en=f"{MOUNT}/hello.txt cannot be read: the mount does not serve the content of "
        "the expected export.",
        fr=f"{MOUNT}/hello.txt est illisible : le montage ne sert pas le contenu de "
        "l'export attendu.",
    )


def test_ligne_fstab_type_nfs(host):
    """La ligne /mnt/nfs de /etc/fstab déclare le type nfs."""
    champs = _ligne(host)
    type_declare = champs[2] if len(champs) >= 3 else ""
    assert type_declare in ("nfs", "nfs4"), message(
        en=f"The {MOUNT} line declares the type {type_declare or 'nothing'!r}.",
        fr=f"La ligne {MOUNT} déclare le type {type_declare or 'rien'!r}.",
    )


def test_ligne_fstab_nofail(host):
    """La ligne porte nofail : un serveur absent ne dégrade pas le démarrage."""
    options = _options(_ligne(host))
    assert "nofail" in options, message(
        en=f"The options of the {MOUNT} line ({','.join(options) or 'none'}) do not "
        "protect the boot if the server is missing.",
        fr=f"Les options de la ligne {MOUNT} ({','.join(options) or 'aucune'}) ne "
        "protègent pas le démarrage si le serveur est absent.",
    )


def test_ligne_fstab_sans_noauto(host):
    """Rien dans la ligne n'empêche le montage au démarrage."""
    options = _options(_ligne(host))
    assert "noauto" not in options, message(
        en=f"The options of the {MOUNT} line contain noauto: the share would not be "
        "mounted at boot.",
        fr=f"Les options de la ligne {MOUNT} contiennent noauto : le partage ne serait "
        "pas monté au démarrage.",
    )


def test_source_fstab_egale_montage(host):
    """La source déclarée dans /etc/fstab est celle du montage en cours."""
    declaree = _ligne(host)[0]
    montee = host.run("findmnt -no SOURCE %s", MOUNT).stdout.strip()
    assert declaree == montee, message(
        en=f"/etc/fstab declares {declaree}, but {MOUNT} is mounted from "
        f"{montee or 'nothing'}.",
        fr=f"/etc/fstab déclare {declaree}, mais {MOUNT} est monté depuis "
        f"{montee or 'rien'}.",
    )
