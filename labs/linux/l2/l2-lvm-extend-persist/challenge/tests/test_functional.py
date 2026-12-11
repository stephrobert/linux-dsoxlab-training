"""Tests pytest+testinfra — l2-lvm-extend-persist.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue
solution/linux/l2/l2-lvm-extend-persist/solution.yaml (chiffré) avant les
tests en mode formateur. En `dsoxlab check`, elle est désactivée
(LAB_NO_REPLAY=1).

Trois tâches : le XFS de /data a suivi l'extension, /etc/fstab déclare /data
par l'UUID de lvdata, et /data se remonte depuis /etc/fstab. Trois
garde-fous : /data monté en XFS, lvdata d'au moins 3 Gio, et le même système
de fichiers qu'au départ, données comprises.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
MOUNT = "/data"
LV = "/dev/vgdata/lvdata"
GIB = 1024 ** 3


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _uuid_lv(host) -> str:
    return host.run("blkid -s UUID -o value %s", LV).stdout.strip()


def _ligne_fstab(host) -> list[str] | None:
    for ligne in host.file("/etc/fstab").content_string.splitlines():
        champs = ligne.split()
        if champs and not champs[0].startswith("#") and len(champs) >= 2 and champs[1] == MOUNT:
            return champs
    return None


def test_xfs_a_suivi(host):
    """Le système de fichiers de /data offre au moins 2,8 Gio (le LV de 3 Gio, moins XFS)."""
    sortie = host.run("df -B1 --output=size %s", MOUNT).stdout.split()
    taille = int(sortie[-1]) if sortie and sortie[-1].isdigit() else 0
    assert taille >= 2.8 * GIB, message(
        en=f"The filesystem of {MOUNT} offers {taille / GIB:.2f} GiB according to df.",
        fr=f"Le système de fichiers de {MOUNT} offre {taille / GIB:.2f} Gio selon df.",
    )


def test_ligne_fstab_par_uuid(host):
    """/etc/fstab déclare /data par l'UUID de lvdata, en xfs."""
    champs = _ligne_fstab(host)
    assert champs is not None, message(
        en=f"/etc/fstab has no active line for {MOUNT}: the mount would not come back "
        "after a reboot.",
        fr=f"/etc/fstab n'a aucune ligne active pour {MOUNT} : le montage ne reviendrait "
        "pas après un redémarrage.",
    )
    source = champs[0]
    assert source.startswith("UUID="), message(
        en=f"The {MOUNT} line names the volume by {source!r}, not by its UUID.",
        fr=f"La ligne {MOUNT} désigne le volume par {source!r}, pas par son UUID.",
    )
    assert source.split("=", 1)[1].strip('"') == _uuid_lv(host), message(
        en=f"The UUID of the {MOUNT} line is not the one of the filesystem of lvdata.",
        fr=f"L'UUID de la ligne {MOUNT} n'est pas celui du système de fichiers de lvdata.",
    )
    type_declare = champs[2] if len(champs) >= 3 else ""
    assert type_declare == "xfs", message(
        en=f"The {MOUNT} line declares the type {type_declare or 'nothing'!r}.",
        fr=f"La ligne {MOUNT} déclare le type {type_declare or 'rien'!r}.",
    )


def test_remonte_depuis_fstab(host):
    """Démonté puis remonté par son seul point de montage, /data revient sur lvdata."""
    host.run("umount %s", MOUNT)
    remonte = host.run("mount %s", MOUNT)
    source = host.run("findmnt -no SOURCE %s", MOUNT).stdout.strip()
    # On rend la machine dans l'état où on l'a trouvée, même en cas d'échec.
    host.run("mountpoint -q %s || mount %s %s", MOUNT, LV, MOUNT)
    # La connexion SSH de testinfra peut ajouter ses propres avertissements.
    erreur = " ".join(
        ligne for ligne in remonte.stderr.splitlines()
        if ligne.strip() and not ligne.startswith("Warning: Permanently added")
    )
    assert remonte.rc == 0, message(
        en=f"`mount {MOUNT}` fails: {erreur}",
        fr=f"`mount {MOUNT}` échoue : {erreur}",
    )
    assert source == "/dev/mapper/vgdata-lvdata", message(
        en=f"Mounted again from /etc/fstab, {MOUNT} comes from {source or 'nothing'}.",
        fr=f"Remonté depuis /etc/fstab, {MOUNT} vient de {source or 'rien'}.",
    )


@pytest.mark.garde_fou
def test_monte_en_xfs(host):
    """/data est monté, en XFS."""
    mp = host.mount_point(MOUNT)
    assert mp.exists and mp.filesystem == "xfs", message(
        en=f"{MOUNT} must be mounted as XFS (seen: {mp.filesystem if mp.exists else 'not mounted'}).",
        fr=f"{MOUNT} doit être monté en XFS (vu : {mp.filesystem if mp.exists else 'non monté'}).",
    )


@pytest.mark.garde_fou
def test_lv_de_3_gio(host):
    """Le volume logique lvdata fait au moins 3 Gio."""
    sortie = host.run("lvs --noheadings --units b --nosuffix -o lv_size vgdata/lvdata").stdout.strip()
    taille = int(sortie) if sortie.isdigit() else 0
    assert taille >= 3 * GIB, message(
        en=f"The logical volume vgdata/lvdata is {taille / GIB:.2f} GiB.",
        fr=f"Le volume logique vgdata/lvdata fait {taille / GIB:.2f} Gio.",
    )


@pytest.mark.garde_fou
def test_meme_systeme_de_fichiers(host):
    """lvdata porte le système de fichiers du départ, et ses données."""
    depart = ""
    for ligne in host.check_output("cat /root/lvm-disk.env").splitlines():
        if ligne.startswith("UUID_DEPART="):
            depart = ligne.split("=", 1)[1].strip()
    assert depart and _uuid_lv(host) == depart, message(
        en="The filesystem of lvdata is not the one prepared by the lab: it was recreated.",
        fr="Le système de fichiers de lvdata n'est pas celui préparé par le lab : il a été recréé.",
    )
    assert host.file(f"{MOUNT}/commandes.txt").exists, message(
        en=f"{MOUNT}/commandes.txt has disappeared.",
        fr=f"{MOUNT}/commandes.txt a disparu.",
    )
