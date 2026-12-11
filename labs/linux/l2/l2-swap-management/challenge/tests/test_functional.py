"""Tests pytest+testinfra : l2-swap-management.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` du formateur sur la VM avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1) pour tester le travail
de l'apprenant.

`dsoxlab check` ne redémarre pas la VM : la persistance se prouve par la
configuration qui sera relue au démarrage. La ligne fstab est lue champ par
champ, et la swappiness déclarée est la DERNIÈRE valeur des fichiers sysctl,
dans l'ordre où systemd-sysctl les applique (nom de fichier, /etc avant /run
avant /usr/lib pour un même nom). tuned réapplique ces fichiers après son
profil (reapply_sysctl = 1, mesuré sur AlmaLinux 10). Les messages ne donnent
pas la commande.
"""
from __future__ import annotations

import pathlib
import re

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
SWAPFILE = "/swapfile"
TAILLE = 256 * 1024 * 1024
SWAPPINESS = "10"
DOSSIERS_SYSCTL = ("/etc/sysctl.d", "/run/sysctl.d", "/usr/lib/sysctl.d")


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def test_fichier_de_swap_securise(host):
    """/swapfile existe, appartient à root:root et est en 0600."""
    f = host.file(SWAPFILE)
    assert f.exists, message(
        en=f"{SWAPFILE} does not exist on {TARGET_HOST}. Check that you typed "
        "the commands on the lab machine, not on your own computer.",
        fr=f"{SWAPFILE} n'existe pas sur {TARGET_HOST}. Vérifiez que vous avez "
        "tapé les commandes sur la machine du lab, pas sur votre poste.",
    )
    assert f.user == "root" and f.group == "root", message(
        en=f"{SWAPFILE} belongs to {f.user}:{f.group}: it must belong to root:root.",
        fr=f"{SWAPFILE} appartient à {f.user}:{f.group} : il doit appartenir à "
        "root:root.",
    )
    assert f.mode == 0o600, message(
        en=f"{SWAPFILE} is in mode {oct(f.mode)[2:]}: it holds memory pages, "
        "only root may read and write it.",
        fr=f"{SWAPFILE} est en mode {oct(f.mode)[2:]} : il contient des pages "
        "mémoire, seul root doit pouvoir le lire et l'écrire.",
    )


def test_taille_256_mio(host):
    """/swapfile fait 256 MiB, à 1 MiB près."""
    out = host.run(f"stat -c %s {SWAPFILE}")
    assert out.rc == 0, message(
        en=f"{SWAPFILE} does not exist on {TARGET_HOST}.",
        fr=f"{SWAPFILE} n'existe pas sur {TARGET_HOST}.",
    )
    taille = int(out.stdout.strip())
    assert abs(taille - TAILLE) <= 1024 * 1024, message(
        en=f"{SWAPFILE} is {taille // (1024 * 1024)} MiB: it must be 256 MiB.",
        fr=f"{SWAPFILE} fait {taille // (1024 * 1024)} MiB : il doit faire "
        "256 MiB.",
    )


def test_swap_actif(host):
    """/swapfile est un swap actif."""
    out = host.run("swapon --show=NAME --noheadings")
    actifs = [x.strip() for x in out.stdout.splitlines() if x.strip()]
    assert SWAPFILE in actifs, message(
        en=f"{SWAPFILE} is not an active swap. A file must be formatted as swap "
        "before it can be enabled.",
        fr=f"{SWAPFILE} n'est pas un swap actif. Un fichier doit être formaté en "
        "swap avant de pouvoir être activé.",
    )


def test_ligne_fstab(host):
    """/etc/fstab déclare /swapfile avec le type swap, sur une ligne active."""
    lignes = [
        ligne.split() for ligne in host.file("/etc/fstab").content_string.splitlines()
        if ligne.strip() and not ligne.lstrip().startswith("#")
    ]
    pour_swapfile = [champs for champs in lignes if champs and champs[0] == SWAPFILE]
    assert pour_swapfile, message(
        en=f"/etc/fstab has no active line for {SWAPFILE}: the swap would not "
        "come back after a reboot.",
        fr=f"/etc/fstab n'a aucune ligne active pour {SWAPFILE} : le swap ne "
        "reviendrait pas après un redémarrage.",
    )
    champs = pour_swapfile[0]
    assert len(champs) >= 4 and champs[2] == "swap", message(
        en=f"The /etc/fstab line for {SWAPFILE} has the type "
        f"{champs[2] if len(champs) > 2 else 'missing'!r}: it must be swap. "
        "With another type, the line is skipped without any message.",
        fr=f"La ligne de /etc/fstab pour {SWAPFILE} a le type "
        f"{champs[2] if len(champs) > 2 else 'absent'!r} : il doit valoir swap. "
        "Avec un autre type, la ligne est ignorée sans aucun message.",
    )


def _swappiness_declaree(host) -> str | None:
    """La dernière valeur de vm.swappiness que systemd-sysctl appliquera."""
    trouves = host.run(
        "find " + " ".join(DOSSIERS_SYSCTL) + " -maxdepth 1 -name '*.conf' 2>/dev/null"
    ).stdout.split()
    par_nom: dict[str, str] = {}
    for dossier in reversed(DOSSIERS_SYSCTL):  # /etc l'emporte : écrit en dernier
        for chemin in trouves:
            if chemin.startswith(dossier + "/"):
                par_nom[pathlib.PurePosixPath(chemin).name] = chemin
    valeur = None
    for nom in sorted(par_nom):
        texte = host.run(f"cat {par_nom[nom]}").stdout
        for ligne in texte.splitlines():
            m = re.match(r"\s*vm[./]swappiness\s*=\s*(\S+)", ligne)
            if m:
                valeur = m.group(1)
    return valeur


def test_swappiness_durable(host):
    """vm.swappiness vaut 10 maintenant, et c'est la valeur que le démarrage reposera."""
    courante = host.run("sysctl -n vm.swappiness").stdout.strip()
    assert courante == SWAPPINESS, message(
        en=f"vm.swappiness is {courante} right now: it must be 10.",
        fr=f"vm.swappiness vaut {courante} en ce moment : elle doit valoir 10.",
    )
    declaree = _swappiness_declaree(host)
    assert declaree == SWAPPINESS, message(
        en="vm.swappiness is 10 right now, but the configuration files reapplied "
        f"at boot end on {declaree if declaree else 'no value'}. The value was set "
        "by hand, or a file read later overrides yours: it would not survive a "
        "reboot.",
        fr="vm.swappiness vaut 10 en ce moment, mais les fichiers de configuration "
        f"relus au démarrage aboutissent à {declaree if declaree else 'aucune valeur'}. "
        "La valeur a été posée à la main, ou un fichier lu après le vôtre l'écrase : "
        "elle ne survivrait pas à un redémarrage.",
    )
