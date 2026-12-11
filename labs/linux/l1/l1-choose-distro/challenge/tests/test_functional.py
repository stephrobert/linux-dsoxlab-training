"""test_functional.py : l1-choose-distro, reconnaître la famille de sa distribution

L'apprenant relève sur sa machine la famille de sa distribution, le
gestionnaire de paquets installé et la commande qui installe un paquet avec
lui. Chaque réponse est comparée à ce que la machine expose. Les messages
disent ce qui ne va pas sans donner la valeur attendue.
"""
from __future__ import annotations

import pathlib
import re
import shutil

from conftest import message

WORK = pathlib.Path(".")
ANSWER_FILE = WORK / "choix-distro.txt"
PLACEHOLDER = "<value>"

KNOWN_MANAGERS = {"apt", "apt-get", "dnf", "yum", "zypper", "pacman", "apk"}
FAMILY_MANAGERS = {
    "debian": {"apt", "apt-get"},
    "rhel": {"dnf", "yum"},
    "suse": {"zypper"},
    "arch": {"pacman"},
    "alpine": {"apk"},
}


def _read() -> str:
    assert ANSWER_FILE.exists(), message(
        en="choix-distro.txt cannot be found. Run: dsoxlab run l1-choose-distro",
        fr="choix-distro.txt introuvable. Lancez : dsoxlab run l1-choose-distro",
    )
    return ANSWER_FILE.read_text(encoding="utf-8")


def _field(text: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*(.+)$", text, re.MULTILINE)
    return m.group(1).strip().strip('"').strip("'") if m else ""


def _osr() -> dict[str, str]:
    data: dict[str, str] = {}
    osr = pathlib.Path("/etc/os-release")
    if osr.exists():
        for line in osr.read_text(encoding="utf-8").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                data[k] = v.strip().strip('"').lower()
    return data


def _real_family() -> str:
    """Déduit la famille réelle (debian/rhel/suse/arch/alpine) de /etc/os-release."""
    osr = _osr()
    tokens = f"{osr.get('ID', '')} {osr.get('ID_LIKE', '')}"
    for family, keys in {
        "debian": ("debian", "ubuntu"),
        "rhel": ("rhel", "fedora", "centos"),
        "suse": ("suse", "opensuse"),
        "arch": ("arch",),
        "alpine": ("alpine",),
    }.items():
        if any(k in tokens for k in keys):
            return family
    return ""


def _managers_of_real_family() -> set[str]:
    """Les gestionnaires de la famille réelle qui sont installés sur la machine."""
    return {m for m in FAMILY_MANAGERS.get(_real_family(), set()) if shutil.which(m)}


# ── Présence & complétude ─────────────────────────────────────────────────────

def test_no_placeholder() -> None:
    assert PLACEHOLDER not in _read(), message(
        en=f"The file still contains '{PLACEHOLDER}'. Replace each one with what "
        "you read on your machine, then save the file.",
        fr=f"Le fichier contient encore '{PLACEHOLDER}'. Remplacez chacun par ce "
        "que vous avez relevé sur votre machine, puis enregistrez le fichier.",
    )


# ── Validation contre l'état RÉEL du système ──────────────────────────────────

def test_family_matches_real() -> None:
    """FAMILY doit être la famille réelle de la distribution (via /etc/os-release)."""
    value = _field(_read(), "FAMILY").lower()
    real = _real_family()
    assert value, message(
        en="FAMILY field empty: write the family of your distribution "
        "(debian, rhel, suse, arch or alpine).",
        fr="Champ FAMILY vide : écrivez la famille de votre distribution "
        "(debian, rhel, suse, arch ou alpine).",
    )
    assert real, message(
        en="/etc/os-release cannot be read (a rare case).",
        fr="/etc/os-release illisible (cas rare).",
    )
    assert value == real, message(
        en=f"FAMILY is '{value}', which is not the family of this machine. Read "
        "the ID and ID_LIKE lines of /etc/os-release again, as in exercise 1 of "
        "the course.",
        fr=f"FAMILY vaut '{value}', ce n'est pas la famille de cette machine. "
        "Relisez les lignes ID et ID_LIKE de /etc/os-release, comme à "
        "l'exercice 1 du cours.",
    )


def test_package_manager_is_real() -> None:
    """PACKAGE_MANAGER doit être un gestionnaire de la famille réelle, installé."""
    value = _field(_read(), "PACKAGE_MANAGER").lower()
    assert value, message(
        en="PACKAGE_MANAGER field empty: write the name of the package manager "
        "installed on this machine.",
        fr="Champ PACKAGE_MANAGER vide : écrivez le nom du gestionnaire de "
        "paquets installé sur cette machine.",
    )
    assert value in KNOWN_MANAGERS, message(
        en=f"'{value}' is not a package manager. Write only the command name, "
        "with nothing else.",
        fr=f"'{value}' n'est pas un gestionnaire de paquets. Écrivez seulement le "
        "nom de la commande, sans rien d'autre.",
    )
    assert shutil.which(value), message(
        en=f"'{value}' is not installed on this machine. Check which manager "
        "exists here, with the move seen in exercise 3 of the course.",
        fr=f"'{value}' n'est pas installé sur cette machine. Vérifiez quel "
        "gestionnaire existe ici, avec le geste vu à l'exercice 3 du cours.",
    )
    assert value in FAMILY_MANAGERS.get(_real_family(), KNOWN_MANAGERS), message(
        en=f"'{value}' does not belong to the family of this machine.",
        fr=f"'{value}' n'appartient pas à la famille de cette machine.",
    )


def test_install_cmd_uses_real_manager() -> None:
    """INSTALL_CMD doit employer un gestionnaire installé de la bonne famille."""
    value = _field(_read(), "INSTALL_CMD").lower()
    assert value, message(
        en="INSTALL_CMD field empty: write the command that installs a package "
        "with this machine's manager.",
        fr="Champ INSTALL_CMD vide : écrivez la commande qui installe un paquet "
        "avec le gestionnaire de cette machine.",
    )
    mots = set(value.split())
    assert mots & _managers_of_real_family(), message(
        en=f"INSTALL_CMD ('{value}') does not use the package manager installed "
        "on this machine.",
        fr=f"INSTALL_CMD ('{value}') n'emploie pas le gestionnaire de paquets "
        "installé sur cette machine.",
    )
    assert re.search(r"\binstall\b|\badd\b|-s\b", value), message(
        en="INSTALL_CMD must be an install command: the manager, then the word "
        "that installs, then a package name.",
        fr="INSTALL_CMD doit être une commande d'installation : le gestionnaire, "
        "puis le mot qui installe, puis un nom de paquet.",
    )
