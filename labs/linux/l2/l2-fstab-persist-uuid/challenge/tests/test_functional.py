"""Tests pytest+testinfra : l2-fstab-persist-uuid.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` du formateur sur la VM avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1) pour tester le travail
de l'apprenant.

On prouve l'ÉTAT réel : montage actif, type ext4, et surtout une entrée fstab
par UUID dont l'UUID est celui de la partition montée : c'est ce qui garantit
que le montage se refera au démarrage. `dsoxlab check` ne redémarre pas la VM.

Le montage actif ne prouve rien à lui seul : il peut venir d'un `mount` tapé à
la main. `mount -a` non plus : il sort en 0 sur une ligne fautive déjà montée,
couverte par `nofail`, ou marquée `noauto`. D'où les contrôles sur la ligne
elle-même (type, options) et sur `findmnt --verify`, qui relit fstab sans rien
monter et dit aussi quand systemd n'a pas relu le fichier. Mesuré sur
AlmaLinux 10 (util-linux 2.40). Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import re

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
MOUNT = "/srv/data"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _ligne(host) -> list[str]:
    """Les champs de la ligne fstab active qui monte /srv/data ; échoue si elle manque."""
    for brute in host.file("/etc/fstab").content_string.splitlines():
        champs = brute.split()
        if champs and not champs[0].startswith("#") and len(champs) >= 2 and champs[1] == MOUNT:
            return champs
    raise AssertionError(message(
        en=f"/etc/fstab has no active line for {MOUNT}: the mount would not come "
        "back after a reboot.",
        fr=f"/etc/fstab n'a aucune ligne active pour {MOUNT} : le montage ne "
        "reviendrait pas après un redémarrage.",
    ))


def _verify(host) -> str:
    res = host.run("findmnt --verify")
    return f"{res.stdout}\n{res.stderr}".strip()


def test_monte(host):
    """/srv/data est un point de montage actif."""
    assert host.mount_point(MOUNT).exists, message(
        en=f"{MOUNT} is not mounted right now.",
        fr=f"{MOUNT} n'est pas monté en ce moment.",
    )


def test_systeme_de_fichiers_ext4(host):
    """Le système de fichiers monté sur /srv/data est ext4."""
    assert host.mount_point(MOUNT).exists, message(
        en=f"{MOUNT} is not mounted right now.",
        fr=f"{MOUNT} n'est pas monté en ce moment.",
    )
    vu = host.mount_point(MOUNT).filesystem
    assert vu == "ext4", message(
        en=f"{MOUNT} holds a {vu} file system: it must be the ext4 partition "
        "prepared for the challenge, unchanged.",
        fr=f"{MOUNT} porte un système de fichiers {vu} : ce doit être la "
        "partition ext4 préparée pour le challenge, sans la reformater.",
    )


def test_ligne_par_uuid(host):
    """La ligne fstab désigne la partition par son UUID, pas par un nom /dev/."""
    source = _ligne(host)[0]
    assert source.upper().startswith("UUID="), message(
        en=f"The fstab line designates the partition by {source!r}. A device "
        "name can change at the next boot; an UUID follows the file system.",
        fr=f"La ligne fstab désigne la partition par {source!r}. Un nom de "
        "périphérique peut changer au prochain démarrage ; un UUID suit le "
        "système de fichiers.",
    )


def test_uuid_de_la_partition_montee(host):
    """L'UUID écrit dans fstab est celui de la partition réellement montée."""
    m = re.fullmatch(r'UUID=("?)([^"\s]+)\1', _ligne(host)[0], re.IGNORECASE)
    assert m, message(
        en="The UUID of the fstab line cannot be read.",
        fr="L'UUID de la ligne fstab est illisible.",
    )
    source = host.run("findmnt -no SOURCE %s", MOUNT).stdout.strip()
    reel = host.run("blkid -s UUID -o value %s", source).stdout.strip() if source else ""
    assert m.group(2).lower() == reel.lower() and reel, message(
        en="The UUID written in fstab is not the one of the partition mounted on "
        f"{MOUNT}: at boot, another file system, or none, would be mounted.",
        fr="L'UUID écrit dans fstab n'est pas celui de la partition montée sur "
        f"{MOUNT} : au démarrage, un autre système de fichiers serait monté, "
        "ou aucun.",
    )


def test_type_declare(host):
    """Le troisième champ de la ligne déclare le bon type."""
    champs = _ligne(host)
    assert len(champs) >= 4, message(
        en="The fstab line is incomplete: it needs at least the source, the "
        "mount point, the type and the options.",
        fr="La ligne fstab est incomplète : il faut au moins la source, le "
        "point de montage, le type et les options.",
    )
    assert champs[2] in ("ext4", "auto"), message(
        en=f"The fstab line declares the type {champs[2]!r} for an ext4 file "
        "system. While the mount is active nothing shows it, but the mount "
        "fails at boot.",
        fr=f"La ligne fstab déclare le type {champs[2]!r} pour un système de "
        "fichiers ext4. Tant que le montage est actif rien ne le montre, mais "
        "le montage échoue au démarrage.",
    )


def test_pas_de_noauto(host):
    """Les options n'empêchent pas le montage au démarrage."""
    champs = _ligne(host)
    options = champs[3].split(",") if len(champs) >= 4 else []
    assert "noauto" not in options, message(
        en="The options of the fstab line contain noauto: the partition is "
        "never mounted at boot, even if a manual mount works now.",
        fr="Les options de la ligne fstab contiennent noauto : la partition "
        "n'est jamais montée au démarrage, même si un montage à la main marche "
        "maintenant.",
    )


def test_systemd_a_relu_fstab(host):
    """systemd a relu /etc/fstab depuis sa dernière modification.

    Exige d'abord la ligne de /srv/data : sans elle, fstab n'a pas bougé et le
    test serait vrai avant tout travail.
    """
    _ligne(host)
    assert "systemd still uses the old version" not in _verify(host), message(
        en="/etc/fstab was changed but systemd still uses the old version: the "
        "mount units it generates at boot do not match the file yet.",
        fr="/etc/fstab a été modifié mais systemd utilise encore l'ancienne "
        "version : les unités de montage qu'il génère ne correspondent pas "
        "encore au fichier.",
    )


@pytest.mark.garde_fou
def test_findmnt_verify_sans_erreur(host):
    """`findmnt --verify` ne signale ni parse error ni error.

    Les warnings sont tolérés : un autre exercice peut en avoir laissé un, et
    les deux qui comptent ici (type faux, systemd pas relu) ont leur test.
    """
    sortie = _verify(host)
    if "Success, no errors or warnings detected" in sortie:
        return
    m = re.search(r"(\d+)\s+parse errors?,\s*(\d+)\s+errors?", sortie)
    assert m, message(
        en="The summary of findmnt --verify cannot be read:\n" + sortie,
        fr="Le résumé de findmnt --verify est illisible :\n" + sortie,
    )
    assert int(m.group(1)) == 0 and int(m.group(2)) == 0, message(
        en="findmnt --verify reports errors in /etc/fstab: the machine would not "
        f"mount everything at boot.\n{sortie}",
        fr="findmnt --verify signale des erreurs dans /etc/fstab : la machine ne "
        f"monterait pas tout au démarrage.\n{sortie}",
    )
