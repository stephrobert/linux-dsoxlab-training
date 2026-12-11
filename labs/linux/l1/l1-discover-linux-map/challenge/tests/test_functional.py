"""test_functional.py : l1-discover-linux-map, exploration réelle de la machine

L'apprenant relève quatre faits sur sa machine. Chacun est comparé à l'état
du système : la version du noyau, l'identifiant de la distribution, un
fichier présent dans /etc, un fichier présent dans /var/log. Un dossier ne
compte pas comme fichier.
"""
from __future__ import annotations

import pathlib
import platform
import re

from conftest import message

WORK = pathlib.Path(".")
ANSWER_FILE = WORK / "notions.md"
PLACEHOLDER = "<value>"


def _read() -> str:
    assert ANSWER_FILE.exists(), message(
        en="notions.md cannot be found. Run: dsoxlab run l1-discover-linux-map",
        fr="notions.md introuvable. Lancez : dsoxlab run l1-discover-linux-map",
    )
    return ANSWER_FILE.read_text(encoding="utf-8")


def _field(text: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


def _sans_guillemets(valeur: str) -> str:
    """Retire les guillemets qui entourent une valeur recopiée d'os-release."""
    return valeur.strip().strip('"').strip("'")


def _real_distro_id() -> str:
    """Lit l'ID réel dans /etc/os-release (ex. 'debian', 'ubuntu', 'almalinux')."""
    osr = pathlib.Path("/etc/os-release")
    if not osr.exists():
        return ""
    for line in osr.read_text(encoding="utf-8").splitlines():
        if line.startswith("ID="):
            return _sans_guillemets(line.split("=", 1)[1]).lower()
    return ""


def _nom_de_fichier(valeur: str) -> str:
    """Le dernier élément d'un chemin, ou '' pour un nom vide, `.` ou `..`."""
    nom = valeur.strip().rstrip("/").split("/")[-1]
    return "" if nom in ("", ".", "..") else nom


# ── Présence & complétude ─────────────────────────────────────────────────────

def test_no_placeholder() -> None:
    assert PLACEHOLDER not in _read(), message(
        en=f"The file still contains '{PLACEHOLDER}'. Replace each one with a "
        "value read on your machine, then save the file.",
        fr=f"Le fichier contient encore '{PLACEHOLDER}'. Remplacez chacun par "
        "une valeur relevée sur votre machine, puis enregistrez le fichier.",
    )


# ── Validation contre l'état RÉEL du système ──────────────────────────────────

def test_kernel_matches_real() -> None:
    """KERNEL doit être la version réelle du noyau (`uname -r`)."""
    value = _field(_read(), "KERNEL")
    real = platform.release()
    assert value, message(
        en="KERNEL field empty: write the version of the running kernel.",
        fr="Champ KERNEL vide : écrivez la version du noyau qui tourne.",
    )
    assert value == real, message(
        en=f"KERNEL is '{value}', which is not the version of the running "
        "kernel. Ask the system with the command seen in the course, and copy "
        "its output exactly.",
        fr=f"KERNEL vaut '{value}', ce n'est pas la version du noyau qui tourne. "
        "Demandez-la au système avec la commande vue dans le cours, et "
        "recopiez sa sortie exactement.",
    )


def test_distro_id_matches_real() -> None:
    """DISTRO_ID doit être l'ID réel de /etc/os-release, guillemets acceptés."""
    value = _sans_guillemets(_field(_read(), "DISTRO_ID")).lower()
    real = _real_distro_id()
    assert value, message(
        en="DISTRO_ID field empty: write the value of the ID= line of "
        "/etc/os-release.",
        fr="Champ DISTRO_ID vide : écrivez la valeur de la ligne ID= de "
        "/etc/os-release.",
    )
    assert real, message(
        en="/etc/os-release cannot be read on this machine (a rare case).",
        fr="/etc/os-release illisible sur cette machine (cas rare).",
    )
    assert value == real, message(
        en=f"DISTRO_ID is '{value}', which is not the identifier of this "
        "distribution. Display /etc/os-release with cat and read the line "
        "that starts with ID= (not ID_LIKE=, not VERSION_ID=).",
        fr=f"DISTRO_ID vaut '{value}', ce n'est pas l'identifiant de cette "
        "distribution. Affichez /etc/os-release avec cat et lisez la ligne qui "
        "commence par ID= (ni ID_LIKE=, ni VERSION_ID=).",
    )


def test_etc_file_really_exists() -> None:
    """ETC_FILE doit nommer un fichier (pas un dossier) présent dans /etc."""
    value = _field(_read(), "ETC_FILE")
    name = _nom_de_fichier(value)
    assert name, message(
        en="ETC_FILE field empty: write the name of a file found in /etc.",
        fr="Champ ETC_FILE vide : écrivez le nom d'un fichier présent dans /etc.",
    )
    target = pathlib.Path("/etc") / name
    assert target.is_file(), message(
        en=f"/etc/{name} is not a file on your machine: it does not exist, or "
        "it is a folder. List /etc with ls -l, pick a line that starts with "
        "-, and complete the name with Tab to avoid typos.",
        fr=f"/etc/{name} n'est pas un fichier sur votre machine : il n'existe "
        "pas, ou c'est un dossier. Listez /etc avec ls -l, choisissez une ligne "
        "qui commence par -, et complétez le nom avec Tab pour éviter les "
        "fautes.",
    )


def test_log_file_really_exists() -> None:
    """LOG_FILE doit nommer un fichier (pas un dossier) présent dans /var/log."""
    value = _field(_read(), "LOG_FILE")
    name = _nom_de_fichier(value)
    assert name, message(
        en="LOG_FILE field empty: write the name of a file found in /var/log.",
        fr="Champ LOG_FILE vide : écrivez le nom d'un fichier présent dans "
        "/var/log.",
    )
    target = pathlib.Path("/var/log") / name
    assert target.is_file(), message(
        en=f"/var/log/{name} is not a file on your machine: it does not exist, "
        "or it is a folder. List /var/log with ls -l, pick a line that starts "
        "with -, and complete the name with Tab to avoid typos.",
        fr=f"/var/log/{name} n'est pas un fichier sur votre machine : il "
        "n'existe pas, ou c'est un dossier. Listez /var/log avec ls -l, "
        "choisissez une ligne qui commence par -, et complétez le nom avec Tab "
        "pour éviter les fautes.",
    )
