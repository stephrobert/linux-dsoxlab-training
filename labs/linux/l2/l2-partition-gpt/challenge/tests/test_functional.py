"""Tests pytest+testinfra — l2-partition-gpt.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue
solution/linux/l2/l2-partition-gpt/solution.yaml sur la VM avant les tests
(mode formateur). En `dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1)
pour tester le travail de l'apprenant.

On prouve l'ÉTAT du disque : table GPT réelle, deux partitions, et leurs
tailles — lues via lsblk/blkid, pas la commande tapée.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
MIB = 1024 * 1024


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


@pytest.fixture(scope="module")
def disk(host) -> str:
    """Chemin du disque additionnel, lu depuis l'env posé par le setup."""
    out = host.check_output("cat /root/part-disk.env")
    for line in out.splitlines():
        if line.startswith("DISK="):
            return line.split("=", 1)[1].strip()
    pytest.fail(message(
        en="/root/part-disk.env cannot be found, or has no DISK= (setup not played?)",
        fr="/root/part-disk.env introuvable ou sans DISK= (setup non joué ?)",
    ))


def _partitions(host, disk: str) -> list[str]:
    base = disk.rsplit("/", 1)[-1]
    names = host.check_output("lsblk -lno NAME %s", disk).split()
    return [n for n in names if n != base]


def test_gpt_label(host, disk):
    """Le disque doit porter une table de partition GPT."""
    pttype = host.check_output("blkid -s PTTYPE -o value %s || true", disk)
    assert pttype == "gpt", message(
        en=f"{disk} must have a GPT partition table (seen: {pttype!r}).",
        fr=f"{disk} doit porter une table de partitions GPT (vu : {pttype!r}).",
    )


def test_two_partitions(host, disk):
    """Le disque doit avoir exactement deux partitions, vues par le noyau."""
    parts = _partitions(host, disk)
    assert len(parts) == 2, message(
        en=f"The disk must have exactly 2 partitions, the kernel sees {len(parts)}: {parts}.",
        fr=f"Le disque doit avoir exactement 2 partitions, le noyau en voit {len(parts)} : {parts}.",
    )


def test_partition1_is_512mib(host, disk):
    """La 1re partition doit faire ~512 Mio."""
    parts = _partitions(host, disk)
    assert parts, message(
        en="No partition found.",
        fr="Aucune partition trouvée.",
    )
    size = int(host.check_output("lsblk -bno SIZE /dev/%s", parts[0]))
    assert 509 * MIB <= size <= 515 * MIB, message(
        en=f"The 1st partition must be 512 MiB (seen: {size // MIB} MiB). "
        "Its size is the gap between its two boundaries.",
        fr=f"La 1re partition doit faire 512 Mio (vu : {size // MIB} Mio). "
        "Sa taille est l'écart entre ses deux bornes.",
    )


def test_partition2_is_1gib(host, disk):
    """La 2e partition doit faire ~1 Gio."""
    parts = _partitions(host, disk)
    assert len(parts) >= 2, message(
        en="Second partition missing.",
        fr="Deuxième partition absente.",
    )
    size = int(host.check_output("lsblk -bno SIZE /dev/%s", parts[1]))
    assert 1021 * MIB <= size <= 1027 * MIB, message(
        en=f"The 2nd partition must be 1 GiB (seen: {size // MIB} MiB). "
        "Its size is the gap between its two boundaries.",
        fr=f"La 2e partition doit faire 1 Gio (vu : {size // MIB} Mio). "
        "Sa taille est l'écart entre ses deux bornes.",
    )
