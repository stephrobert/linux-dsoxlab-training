"""Tests pytest+testinfra — l2-raid-mdadm.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue
solution/linux/l2/l2-raid-mdadm/solution.yaml (chiffré) avant les tests en mode
formateur. En `dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

Six contrôles, tous lus sur l'état de la machine : /dev/md0 est un RAID 1 sain
de deux membres ; ses membres sont les deux partitions du challenge ; il est
monté en XFS sur /mnt/raid ; /etc/mdadm.conf le déclare par son UUID ;
/etc/fstab monte /mnt/raid par l'UUID de son système de fichiers, avec nofail ;
et, arrêtée puis réassemblée, la grappe revient et se remonte par fstab.
"""
from __future__ import annotations

import re

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
MD = "/dev/md0"
MOUNT = "/mnt/raid"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _champs(sortie: str) -> dict[str, str]:
    """Les lignes « clé : valeur » de `mdadm --detail`, en dictionnaire."""
    champs = {}
    for ligne in sortie.splitlines():
        if ":" in ligne:
            cle, valeur = ligne.split(":", 1)
            champs[cle.strip()] = valeur.strip()
    return champs


def _detail(host) -> str:
    sortie = host.run("mdadm --detail %s", MD)
    assert sortie.rc == 0, message(
        en=f"{MD} does not exist, or is not running.",
        fr=f"{MD} n'existe pas, ou ne tourne pas.",
    )
    return sortie.stdout


def _uuid_grappe(host) -> str:
    return _champs(_detail(host)).get("UUID", "")


def test_raid1_sain(host):
    """/dev/md0 est un RAID 1 sain, avec deux membres actifs."""
    champs = _champs(_detail(host))
    niveau = champs.get("Raid Level", "")
    assert niveau == "raid1", message(
        en=f"{MD} is at level {niveau or 'unknown'}.",
        fr=f"{MD} est au niveau {niveau or 'inconnu'}.",
    )
    actifs = champs.get("Active Devices", "")
    assert actifs == "2", message(
        en=f"{MD} counts {actifs or 'no'} active members.",
        fr=f"{MD} compte {actifs or 'aucun'} membre(s) actif(s).",
    )
    etat = champs.get("State", "")
    fautifs = [m for m in ("degraded", "failed", "inactive") if m in etat.lower()]
    assert etat and not fautifs, message(
        en=f"The state of {MD} is \"{etat or 'unreadable'}\": it is not healthy.",
        fr=f"L'état de {MD} est « {etat or 'illisible'} » : la grappe n'est pas saine.",
    )


def test_membres(host):
    """Les membres actifs de /dev/md0 sont les deux partitions du challenge."""
    attendus = set()
    for ligne in host.check_output("cat /root/raid-disks.env").splitlines():
        if ligne.startswith(("DISK1=", "DISK2=")):
            attendus.add(ligne.split("=", 1)[1].strip())
    actifs = set(re.findall(r"active sync\s+(/dev/\S+)", _detail(host)))
    assert actifs == attendus, message(
        en=f"The active members of {MD} are {', '.join(sorted(actifs)) or 'none'}, "
        "not the two partitions of the challenge.",
        fr=f"Les membres actifs de {MD} sont {', '.join(sorted(actifs)) or 'aucun'}, "
        "pas les deux partitions du challenge.",
    )


def test_monte_en_xfs(host):
    """/dev/md0 est monté en XFS sur /mnt/raid."""
    sortie = host.run("findmnt -no SOURCE,FSTYPE %s", MOUNT).stdout.split()
    assert sortie == [MD, "xfs"], message(
        en=f"{MOUNT} must be the XFS mount of {MD} (seen: {' '.join(sortie) or 'nothing'}).",
        fr=f"{MOUNT} doit être le montage XFS de {MD} (vu : {' '.join(sortie) or 'rien'}).",
    )


def test_ligne_array(host):
    """/etc/mdadm.conf déclare la grappe par son UUID."""
    conf = host.file("/etc/mdadm.conf")
    texte = conf.content_string if conf.exists else ""
    uuids = re.findall(r"^ARRAY\s.*\bUUID=(\S+)", texte, re.MULTILINE)
    assert _uuid_grappe(host) in uuids, message(
        en=f"No ARRAY line of /etc/mdadm.conf carries the UUID of {MD}.",
        fr=f"Aucune ligne ARRAY de /etc/mdadm.conf ne porte l'UUID de {MD}.",
    )


def test_ligne_fstab(host):
    """/etc/fstab monte /mnt/raid par l'UUID du système de fichiers, avec nofail."""
    champs = None
    for ligne in host.file("/etc/fstab").content_string.splitlines():
        morceaux = ligne.split()
        if morceaux and not morceaux[0].startswith("#") and len(morceaux) >= 4 and morceaux[1] == MOUNT:
            champs = morceaux
    assert champs is not None, message(
        en=f"/etc/fstab has no active line for {MOUNT}.",
        fr=f"/etc/fstab n'a aucune ligne active pour {MOUNT}.",
    )
    uuid_fs = host.run("blkid -s UUID -o value %s", MD).stdout.strip()
    assert champs[0] == f"UUID={uuid_fs}", message(
        en=f"The {MOUNT} line names {champs[0]}, not the UUID of the filesystem of {MD}.",
        fr=f"La ligne {MOUNT} désigne {champs[0]}, pas l'UUID du système de fichiers de {MD}.",
    )
    assert "nofail" in champs[3].split(","), message(
        en=f"The options of the {MOUNT} line ({champs[3]}) do not protect the boot if the "
        "array is missing.",
        fr=f"Les options de la ligne {MOUNT} ({champs[3]}) ne protègent pas le démarrage si "
        "la grappe manque.",
    )


def test_revient_apres_arret(host):
    """Arrêtée puis réassemblée, la grappe revient et /mnt/raid se remonte par fstab.

    C'est ce que fait un démarrage pour une grappe de données : assembler les
    grappes déclarées, puis monter ce que déclare /etc/fstab. On rend la machine
    dans l'état trouvé, même en cas d'échec.
    """
    host.run("umount %s", MOUNT)
    arret = host.run("mdadm --stop %s", MD)
    host.run("mdadm --assemble --scan")
    remonte = host.run("mount %s", MOUNT)
    source = host.run("findmnt -no SOURCE %s", MOUNT).stdout.strip()
    host.run("test -b %s || mdadm --assemble --scan", MD)
    host.run("mountpoint -q %s || mount %s %s", MOUNT, MD, MOUNT)
    assert arret.rc == 0, message(
        en=f"{MD} could not be stopped to test its return.",
        fr=f"{MD} n'a pas pu être arrêté pour tester son retour.",
    )
    assert remonte.rc == 0 and source == MD, message(
        en=f"Stopped then assembled again, the array does not come back on {MOUNT} "
        f"through /etc/fstab (seen: {source or 'nothing mounted'}).",
        fr=f"Arrêtée puis réassemblée, la grappe ne revient pas sur {MOUNT} par "
        f"/etc/fstab (vu : {source or 'rien de monté'}).",
    )
