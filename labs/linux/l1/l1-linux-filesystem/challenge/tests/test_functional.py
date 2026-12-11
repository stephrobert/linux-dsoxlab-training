"""test_functional.py : l1-linux-filesystem, localiser de vrais éléments

L'apprenant localise sur sa machine quatre éléments rangés par la FHS, et
chaque chemin donné doit exister à l'endroit attendu. Les messages disent ce
qui ne va pas sans donner le chemin attendu.
"""
from __future__ import annotations

import pathlib
import re

from conftest import message

WORK = pathlib.Path(".")
ANSWER_FILE = WORK / "fhs.txt"
PLACEHOLDER = "<value>"


def _read() -> str:
    assert ANSWER_FILE.exists(), message(
        en="fhs.txt cannot be found. Run: dsoxlab run l1-linux-filesystem",
        fr="fhs.txt introuvable. Lancez : dsoxlab run l1-linux-filesystem",
    )
    return ANSWER_FILE.read_text(encoding="utf-8")


def _field(text: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


# ── Présence & complétude ─────────────────────────────────────────────────────

def test_no_placeholder() -> None:
    assert PLACEHOLDER not in _read(), message(
        en=f"The file still contains '{PLACEHOLDER}'. Replace each one with a "
        "path checked on your machine, then save the file.",
        fr=f"Le fichier contient encore '{PLACEHOLDER}'. Remplacez chacun par un "
        "chemin vérifié sur votre machine, puis enregistrez le fichier.",
    )


# ── Validation : chaque chemin doit exister RÉELLEMENT au bon endroit FHS ──────

def test_ls_path_is_real() -> None:
    """LS_PATH doit être le chemin absolu réel du programme `ls`."""
    value = _field(_read(), "LS_PATH")
    assert value, message(
        en="LS_PATH field empty: write the full path of the ls program.",
        fr="Champ LS_PATH vide : écrivez le chemin complet du programme ls.",
    )
    p = pathlib.Path(value)
    assert p.is_absolute(), message(
        en=f"LS_PATH must be an absolute path, starting with / (seen: '{value}'). "
        "An alias line is not a path: ask the shell for the file only.",
        fr=f"LS_PATH doit être un chemin absolu, qui commence par / (vu : '{value}'). "
        "Une ligne d'alias n'est pas un chemin : demandez au shell le fichier seul.",
    )
    assert p.exists() and p.name == "ls" and "bin" in p.parts, message(
        en=f"{value} is not the ls program of this machine. Ask the shell where "
        "the ls file is, with the command seen in exercise 2 of the course.",
        fr=f"{value} n'est pas le programme ls de cette machine. Demandez au shell "
        "où est le fichier ls, avec la commande vue à l'exercice 2 du cours.",
    )


def test_user_db_is_real() -> None:
    """USER_DB doit être le fichier réel des comptes : /etc/passwd."""
    value = _field(_read(), "USER_DB").rstrip("/")
    assert value, message(
        en="USER_DB field empty: write the path of the file that lists the "
        "local accounts.",
        fr="Champ USER_DB vide : écrivez le chemin du fichier qui liste les "
        "comptes locaux.",
    )
    assert value == "/etc/passwd", message(
        en=f"USER_DB is '{value}', which is not the file that lists the local "
        "accounts. Think of the directory that holds the system configuration.",
        fr=f"USER_DB vaut '{value}', ce n'est pas le fichier qui liste les comptes "
        "locaux. Pensez au répertoire qui range la configuration du système.",
    )
    assert pathlib.Path("/etc/passwd").exists(), message(
        en="/etc/passwd missing (a very rare case).",
        fr="/etc/passwd absent (cas très rare).",
    )


def test_log_dir_is_real() -> None:
    """LOG_DIR doit être le répertoire réel des journaux système : /var/log."""
    value = _field(_read(), "LOG_DIR").rstrip("/")
    assert value, message(
        en="LOG_DIR field empty: write the path of the directory of the system "
        "logs.",
        fr="Champ LOG_DIR vide : écrivez le chemin du répertoire des journaux du "
        "système.",
    )
    assert value == "/var/log", message(
        en=f"LOG_DIR is '{value}', which is not the directory of the system logs. "
        "Think of the directory that holds what changes while the system runs.",
        fr=f"LOG_DIR vaut '{value}', ce n'est pas le répertoire des journaux du "
        "système. Pensez au répertoire qui range ce qui change pendant que le "
        "système tourne.",
    )
    assert pathlib.Path("/var/log").is_dir(), message(
        en="/var/log missing (a very rare case).",
        fr="/var/log absent (cas très rare).",
    )


def test_home_parent_is_real() -> None:
    """HOME_PARENT doit être le répertoire réel parent des homes : /home."""
    value = _field(_read(), "HOME_PARENT").rstrip("/")
    assert value, message(
        en="HOME_PARENT field empty: write the path of the directory that holds "
        "the users' home directories.",
        fr="Champ HOME_PARENT vide : écrivez le chemin du répertoire qui contient "
        "les dossiers personnels des utilisateurs.",
    )
    assert value == "/home", message(
        en=f"HOME_PARENT is '{value}', which is not the directory that holds the "
        "ordinary users' home directories. The administrator's own folder does "
        "not count.",
        fr=f"HOME_PARENT vaut '{value}', ce n'est pas le répertoire qui contient les "
        "dossiers personnels des utilisateurs ordinaires. Celui de "
        "l'administrateur ne compte pas.",
    )
    assert pathlib.Path("/home").is_dir(), message(
        en="/home missing on this machine.",
        fr="/home absent sur cette machine.",
    )
