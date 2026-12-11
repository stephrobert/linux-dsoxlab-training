"""Tests pytest+testinfra — l2-filesystem-create-xfs.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue
solution/linux/l2/l2-filesystem-create-xfs/solution.yaml (chiffré) avant les
tests en mode formateur. En `dsoxlab check`, elle est désactivée
(LAB_NO_REPLAY=1).

On prouve l'ÉTAT : la partition porte réellement un XFS, avec le bon label, et
elle est montée — lu via blkid/testinfra, pas la commande tapée.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
MOUNT = "/srv/xfs"
LABEL = "DATA"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


@pytest.fixture(scope="module")
def part(host) -> str:
    """Partition cible, lue depuis l'env posé par le setup."""
    out = host.check_output("cat /root/xfs-disk.env")
    for line in out.splitlines():
        if line.startswith("PART="):
            return line.split("=", 1)[1].strip()
    pytest.fail(message(
        en="/root/xfs-disk.env has no PART= (setup not played?)",
        fr="/root/xfs-disk.env sans PART= (setup non joué ?)",
    ))


def test_filesystem_is_xfs(host, part):
    """La partition doit porter un filesystem XFS."""
    fstype = host.check_output("blkid -s TYPE -o value %s || true", part)
    assert fstype == "xfs", message(
        en=f"{part} must carry an XFS filesystem (seen: {fstype!r}).",
        fr=f"{part} doit porter un système de fichiers XFS (vu : {fstype!r}).",
    )


def test_filesystem_label(host, part):
    """Le filesystem doit porter le label DATA."""
    label = host.check_output("blkid -s LABEL -o value %s || true", part)
    assert label == LABEL, message(
        en=f"The filesystem of {part} must have the label {LABEL!r} (seen: {label!r}).",
        fr=f"Le système de fichiers de {part} doit porter l'étiquette {LABEL!r} (vu : {label!r}).",
    )


def test_mounted_at_target(host):
    """Le filesystem doit être monté sur /srv/xfs."""
    assert host.mount_point(MOUNT).exists, message(
        en=f"Nothing is mounted on {MOUNT}.",
        fr=f"Rien n'est monté sur {MOUNT}.",
    )


def test_mount_type_is_xfs(host):
    """Le montage sur /srv/xfs doit être de type xfs."""
    mp = host.mount_point(MOUNT)
    assert mp.exists and mp.filesystem == "xfs", message(
        en=f"{MOUNT} must be an XFS mount (seen: {mp.filesystem if mp.exists else 'not mounted'}).",
        fr=f"{MOUNT} doit être un montage XFS (vu : {mp.filesystem if mp.exists else 'non monté'}).",
    )


def test_partition_montee(host, part):
    """C'est bien la partition préparée qui est montée sur /srv/xfs."""
    source = host.run("findmnt -no SOURCE %s", MOUNT).stdout.strip()
    assert source == part, message(
        en=f"{MOUNT} must be the mount of {part} (seen: {source or 'nothing'}).",
        fr=f"{MOUNT} doit être le montage de {part} (vu : {source or 'rien'}).",
    )
