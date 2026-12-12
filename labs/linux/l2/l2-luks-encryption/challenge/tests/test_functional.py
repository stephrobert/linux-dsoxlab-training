"""Tests pytest+testinfra : l2-luks-encryption.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` du formateur sur la VM avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1) pour tester le travail
de l'apprenant.

La partition à chiffrer porte l'étiquette GPT `coffre` (la partition 1 du disque
de réserve). On prouve l'ÉTAT réel : un en-tête LUKS2 sur cette partition, que
le fichier-clé fourni ouvre ; le volume ouvert sous `coffre`, en XFS, monté sur
/mnt/coffre ; une ligne de /etc/crypttab qui désigne cette partition avec ce
fichier-clé, relue par systemd ; une ligne de /etc/fstab qui remonte le volume ;
une sauvegarde de l'en-tête qui porte le même UUID.

`dsoxlab check` ne redémarre pas la VM. Le redémarrage a été mesuré une fois sur
AlmaLinux 10 (cryptsetup 2.8.6, systemd 257) : avec ces deux lignes et l'unité
générée, le volume se déverrouille sans saisie et se remonte. Les messages ne
donnent pas la commande.
"""
from __future__ import annotations

import re

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
PARTITION = "/dev/disk/by-partlabel/coffre"
NOM = "coffre"
CLE = "/root/coffre.key"
MONTAGE = "/mnt/coffre"
SAUVEGARDE = "/root/coffre-entete.img"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _uuid_luks(host) -> str:
    """L'UUID LUKS de la partition coffre ; échoue si elle n'est pas chiffrée."""
    res = host.run("sudo cryptsetup luksUUID %s", PARTITION)
    assert res.rc == 0 and res.stdout.strip(), message(
        en="The `coffre` partition (partition 1 of the spare disk) carries no LUKS "
        "header: it is not encrypted.",
        fr="La partition `coffre` (partition 1 du disque de réserve) ne porte aucun "
        "en-tête LUKS : elle n'est pas chiffrée.",
    )
    return res.stdout.strip()


def _ligne(host, chemin: str, cle: int, valeur: str) -> list[str] | None:
    contenu = host.run("sudo cat %s", chemin).stdout
    for brute in contenu.splitlines():
        champs = brute.split()
        if champs and not champs[0].startswith("#") and len(champs) > cle and champs[cle] == valeur:
            return champs
    return None


def _resout(host, source: str) -> str:
    """Le chemin réel désigné par une source de crypttab ou de fstab."""
    if "=" in source:
        res = host.run("sudo findfs %s", source)
        return host.run("realpath %s", res.stdout.strip()).stdout.strip() if res.rc == 0 else ""
    return host.run("realpath -e %s", source).stdout.strip()


def test_partition_en_luks2(host):
    _uuid_luks(host)
    dump = host.run("sudo cryptsetup luksDump %s", PARTITION).stdout
    version = re.search(r"^Version:\s*(\d+)", dump, re.MULTILINE)
    assert version and version.group(1) == "2", message(
        en=f"The `coffre` partition is LUKS version {version.group(1) if version else '?'}, "
        "not LUKS2.",
        fr=f"La partition `coffre` est en LUKS version "
        f"{version.group(1) if version else '?'}, pas en LUKS2.",
    )


def test_le_fichier_cle_ouvre_le_volume(host):
    _uuid_luks(host)
    res = host.run("sudo cryptsetup open --test-passphrase --key-file %s %s", CLE, PARTITION)
    assert res.rc == 0, message(
        en=f"{CLE} does not open the `coffre` partition: no key slot accepts it, so the "
        "volume could not be unlocked at boot.",
        fr=f"{CLE} n'ouvre pas la partition `coffre` : aucun emplacement de clé ne "
        "l'accepte, le volume ne pourrait pas se déverrouiller au démarrage.",
    )


def test_volume_ouvert_et_monte(host):
    _uuid_luks(host)
    # Interrogé seul, un périphérique mappé ne dit pas son parent : on lit les
    # enfants de la partition.
    enfants = host.run("lsblk -lno NAME,TYPE %s", PARTITION).stdout.split("\n")
    assert f"{NOM} crypt" in [" ".join(e.split()) for e in enfants], message(
        en=f"No volume named `{NOM}` is open on the `coffre` partition.",
        fr=f"Aucun volume nommé `{NOM}` n'est ouvert sur la partition `coffre`.",
    )
    source = host.run("findmnt -no SOURCE %s", MONTAGE).stdout.strip()
    fstype = host.run("findmnt -no FSTYPE %s", MONTAGE).stdout.strip()
    assert source == f"/dev/mapper/{NOM}" and fstype == "xfs", message(
        en=f"{MONTAGE} must be the XFS filesystem of /dev/mapper/{NOM}; seen: "
        f"{source or 'nothing mounted'} {fstype}.",
        fr=f"{MONTAGE} doit être le système de fichiers XFS de /dev/mapper/{NOM} ; "
        f"vu : {source or 'rien de monté'} {fstype}.",
    )


def test_crypttab_deverrouille_au_demarrage(host):
    uuid = _uuid_luks(host)
    champs = _ligne(host, "/etc/crypttab", 0, NOM)
    assert champs is not None and len(champs) >= 3, message(
        en=f"/etc/crypttab has no complete line for `{NOM}`: the volume would stay "
        "locked after a reboot.",
        fr=f"/etc/crypttab n'a pas de ligne complète pour `{NOM}` : le volume "
        "resterait verrouillé après un redémarrage.",
    )
    partition = host.run("realpath %s", PARTITION).stdout.strip()
    assert _resout(host, champs[1]) == partition, message(
        en=f"The `{NOM}` line of /etc/crypttab designates {champs[1]}, which is not the "
        f"`coffre` partition (LUKS UUID {uuid}).",
        fr=f"La ligne `{NOM}` de /etc/crypttab désigne {champs[1]}, qui n'est pas la "
        f"partition `coffre` (UUID LUKS {uuid}).",
    )
    assert champs[2] == CLE, message(
        en=f"The `{NOM}` line of /etc/crypttab does not use {CLE} (seen: {champs[2]}): "
        "at boot, the machine would wait for a passphrase.",
        fr=f"La ligne `{NOM}` de /etc/crypttab n'utilise pas {CLE} (vu : {champs[2]}) : "
        "au démarrage, la machine attendrait une phrase de passe.",
    )
    etat = host.run("systemctl show -p LoadState --value systemd-cryptsetup@%s.service", NOM)
    assert etat.stdout.strip() == "loaded", message(
        en="/etc/crypttab was changed but systemd has not read it again: the unit "
        f"that unlocks `{NOM}` at boot is not generated yet.",
        fr="/etc/crypttab a été modifié mais systemd ne l'a pas relu : l'unité qui "
        f"déverrouille `{NOM}` au démarrage n'est pas encore générée.",
    )


def test_fstab_remonte_le_volume(host):
    _uuid_luks(host)
    champs = _ligne(host, "/etc/fstab", 1, MONTAGE)
    assert champs is not None, message(
        en=f"/etc/fstab has no active line for {MONTAGE}: the volume would be unlocked "
        "at boot, but not mounted.",
        fr=f"/etc/fstab n'a aucune ligne active pour {MONTAGE} : le volume serait "
        "déverrouillé au démarrage, mais pas monté.",
    )
    mappe = host.run("realpath /dev/mapper/%s", NOM).stdout.strip()
    assert _resout(host, champs[0]) == mappe, message(
        en=f"The {MONTAGE} line of /etc/fstab mounts {champs[0]}, not the filesystem "
        f"of /dev/mapper/{NOM}.",
        fr=f"La ligne {MONTAGE} de /etc/fstab monte {champs[0]}, pas le système de "
        f"fichiers de /dev/mapper/{NOM}.",
    )
    assert "noauto" not in (champs[3].split(",") if len(champs) > 3 else []), message(
        en=f"The {MONTAGE} line of /etc/fstab carries `noauto`: nothing would mount it "
        "at boot.",
        fr=f"La ligne {MONTAGE} de /etc/fstab porte `noauto` : rien ne la monterait "
        "au démarrage.",
    )


def test_en_tete_sauvegarde(host):
    uuid = _uuid_luks(host)
    res = host.run("sudo cryptsetup luksUUID %s", SAUVEGARDE)
    assert res.rc == 0, message(
        en=f"{SAUVEGARDE} is missing or is not a LUKS header backup.",
        fr=f"{SAUVEGARDE} manque ou n'est pas une sauvegarde d'en-tête LUKS.",
    )
    assert res.stdout.strip() == uuid, message(
        en=f"{SAUVEGARDE} is the header of another volume (UUID {res.stdout.strip()}, "
        f"expected {uuid}).",
        fr=f"{SAUVEGARDE} est l'en-tête d'un autre volume (UUID {res.stdout.strip()}, "
        f"attendu {uuid}).",
    )


@pytest.mark.garde_fou
def test_findmnt_verify_sans_erreur(host):
    """`findmnt --verify` ne signale ni parse error ni error dans /etc/fstab."""
    res = host.run("findmnt --verify")
    sortie = f"{res.stdout}\n{res.stderr}".strip()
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
