"""test_functional.py : l1-first-terminal, validation de l'état réel

Principe : un lab prouve un état, il ne fait pas confiance au texte saisi.
Ce lab tourne en runtime shell, donc sur la machine de l'apprenant. Chaque
champ de premiers-pas.txt est comparé à la VALEUR RÉELLE du système
(`getpass.getuser()`, `socket.gethostname()`, `Path.home()`, l'horloge). Un
apprenant qui invente une valeur au lieu de lancer la commande échoue.
"""
from __future__ import annotations

import datetime
import getpass
import pathlib
import re
import socket

from conftest import message

WORK = pathlib.Path(".")
ANSWER_FILE = WORK / "premiers-pas.txt"
PLACEHOLDER = "<value>"
#: Une ligne de l'en-tête fourni. Elle ne survit QUE si le fichier a été
#: édité : une redirection « > » le recrée de zéro et l'emporte.
SENTINELLE_EN_TETE = "N'effacez pas ces lignes d'en-tête"


def _read() -> str:
    assert ANSWER_FILE.exists(), message(
        en="premiers-pas.txt cannot be found. Run this first: "
        "dsoxlab run l1-first-terminal",
        fr="premiers-pas.txt introuvable. Lancez d'abord : "
        "dsoxlab run l1-first-terminal",
    )
    return ANSWER_FILE.read_text(encoding="utf-8")


def _field(text: str, key: str) -> str:
    """Retourne la valeur de la ligne `KEY: valeur`, ou '' si absente."""
    m = re.search(rf"^{re.escape(key)}:\s*(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


# ── Présence & complétude ─────────────────────────────────────────────────────

def test_no_placeholder() -> None:
    """Tous les placeholders <value> doivent être remplacés."""
    assert PLACEHOLDER not in _read(), message(
        en=f"The file still contains '{PLACEHOLDER}'. Replace each one with "
        "the real value, then save the file.",
        fr=f"Le fichier contient encore '{PLACEHOLDER}'. Remplacez chacun par "
        "la vraie valeur, puis enregistrez le fichier.",
    )


def test_le_fichier_a_ete_edite_et_non_recree() -> None:
    """L'en-tête fourni doit avoir survécu : on ÉDITE, on ne recrée pas.

    C'est la contrainte que l'énoncé annonce. Sans ce test, elle était fausse :
    recréer le fichier avec « > » donnait 100/100, et une contrainte annoncée
    que rien ne tient apprend à ignorer les contraintes.
    """
    contenu = _read()
    # Les DEUX moitiés de ce que le nom annonce. Le test ne gardait que la
    # seconde, « non recréé », qui est vraie avant tout travail puisque le
    # fichier de départ porte sa sentinelle : il rendait donc 1 point sur 6 à
    # un apprenant qui n'avait rien fait, et le validateur du catalogue le
    # refuse à juste titre (« un test vert sur l'état de départ n'est pas un
    # test, c'est une hypothèse du setup »). Exiger aussi que le fichier ait
    # été ÉDITÉ le rend faux au départ, vrai à l'arrivée, et toujours faux si
    # le fichier a été recréé.
    assert PLACEHOLDER not in contenu, message(
        en="The file has not been edited yet: the four fields still hold "
        f"'{PLACEHOLDER}'.",
        fr="Le fichier n'a pas encore été édité : les quatre champs portent "
        f"toujours '{PLACEHOLDER}'.",
    )
    assert SENTINELLE_EN_TETE in contenu, message(
        en="The header lines starting with # are gone from premiers-pas.txt. "
        "They must stay: change only the four values, in an editor. "
        "`dsoxlab reset l1-first-terminal` gives you the starting file back.",
        fr="Les lignes d'en-tête qui commencent par # ont disparu de "
        "premiers-pas.txt. Elles doivent rester : modifiez seulement les quatre "
        "valeurs, dans un éditeur. `dsoxlab reset l1-first-terminal` vous rend "
        "le fichier de départ.",
    )


# ── Validation contre l'état RÉEL du système ──────────────────────────────────

def test_user_matches_real() -> None:
    """USER doit être l'utilisateur réel (sortie de `whoami`)."""
    value = _field(_read(), "USER")
    real = getpass.getuser()
    assert value, message(
        en="USER field empty: write your user name after `USER: `.",
        fr="Champ USER vide : écrivez votre nom d'utilisateur après `USER: `.",
    )
    assert value == real, message(
        en=f"USER is '{value}', which is not your real user name. "
        "Do not guess it: ask the system with the command seen in the course.",
        fr=f"USER vaut '{value}', ce n'est pas votre nom d'utilisateur réel. "
        "Ne le devinez pas : demandez-le au système avec la commande vue dans "
        "le cours.",
    )


def test_machine_matches_real() -> None:
    """MACHINE doit être le nom réel de la machine (sortie de `hostname`)."""
    value = _field(_read(), "MACHINE")
    real = socket.gethostname()
    real_short = real.split(".")[0]
    assert value, message(
        en="MACHINE field empty: write the machine name after `MACHINE: `.",
        fr="Champ MACHINE vide : écrivez le nom de la machine après `MACHINE: `.",
    )
    assert value in (real, real_short), message(
        en=f"MACHINE is '{value}', which is not the name of this machine. "
        "Ask the system with the command seen in the course.",
        fr=f"MACHINE vaut '{value}', ce n'est pas le nom de cette machine. "
        "Demandez-le au système avec la commande vue dans le cours.",
    )


def test_home_matches_real() -> None:
    """HOME doit être le répertoire personnel réel (`echo $HOME`)."""
    value = _field(_read(), "HOME")
    real = str(pathlib.Path.home())
    assert value, message(
        en="HOME field empty: write your home directory after `HOME: `.",
        fr="Champ HOME vide : écrivez votre répertoire personnel après `HOME: `.",
    )
    assert value.rstrip("/") == real.rstrip("/"), message(
        en=f"HOME is '{value}', which is not your home directory. "
        "Its full path is stored in the HOME variable: display that variable.",
        fr=f"HOME vaut '{value}', ce n'est pas votre répertoire personnel. "
        "Son chemin complet est rangé dans la variable HOME : affichez cette "
        "variable.",
    )


def test_date_is_real() -> None:
    """DATE doit être une vraie sortie de `date` (contient l'année courante)."""
    value = _field(_read(), "DATE")
    # `date.today()` lit l'horloge locale sans fuseau explicite ; on veut
    # l'année telle que la machine du lab la voit, donc son heure locale
    # assumée, pas une conversion implicite.
    year = str(datetime.datetime.now().astimezone().year)
    assert value, message(
        en="DATE field empty: write the output of `date` after `DATE: `.",
        fr="Champ DATE vide : écrivez la sortie de `date` après `DATE: `.",
    )
    assert year in value, message(
        en=f"DATE ('{value}') does not contain the current year ({year}). "
        "Run `date` now and copy its fresh output, not an example date.",
        fr=f"DATE ('{value}') ne contient pas l'année courante ({year}). "
        "Lancez `date` maintenant et recopiez sa sortie, pas une date d'exemple.",
    )


# ── Structure ─────────────────────────────────────────────────────────────────
