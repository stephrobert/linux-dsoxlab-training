"""test_functional.py : l1-paths-absolute-relative

Neuf tests, de même poids :
  - les deux copies de source.txt (backup/absolute/ et backup/relative/),
    comparées au fichier de DÉPART ;
  - la ligne ABSOLUTE : le chemin absolu de la copie backup/absolute/source.txt,
    vérifié avec samefile ;
  - aucun <value> restant ;
  - les cinq énigmes : le plus court chemin relatif, sensible à la casse (Linux
    distingue majuscules et minuscules), un ./ en tête accepté.
Les messages ne donnent jamais la réponse attendue.
"""
from __future__ import annotations

import os
import pathlib
import re

import pytest

from conftest import message

WORK = pathlib.Path(".")
PLACEHOLDER = "<value>"
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "source.txt"
ABSOLUTE_COPY = WORK / "backup" / "absolute" / "source.txt"
RELATIVE_COPY = WORK / "backup" / "relative" / "source.txt"
PUZZLES_FILE = WORK / "puzzles.txt"

# Les 5 énigmes : départ, arrivée, plus court chemin relatif.
PUZZLES = [
    ("/home/bob/projects/web/", "/home/bob/projects/docs/index.html", "../docs/index.html"),
    ("/var/log/nginx/", "/var/log/syslog", "../syslog"),
    ("/home/alice/scripts/", "/home/alice/data/2024/report.csv", "../data/2024/report.csv"),
    ("/etc/ssl/certs/", "/etc/nginx/nginx.conf", "../../nginx/nginx.conf"),
    ("/home/bob/", "/home/bob/projects/web/index.html", "projects/web/index.html"),
]


def read_puzzles() -> str:
    assert PUZZLES_FILE.is_file(), message(
        en="puzzles.txt is gone. `dsoxlab reset l1-paths-absolute-relative` gives it back.",
        fr="puzzles.txt a disparu. `dsoxlab reset l1-paths-absolute-relative` vous le rend.",
    )
    return PUZZLES_FILE.read_text(encoding="utf-8")


def _champ(text: str, cle: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(rf"^{cle}:\s*(.+)$", text, re.MULTILINE)]


def normaliser(reponse: str) -> str:
    """Retire les `./` de tête : `./../docs` et `../docs` désignent le même fichier."""
    while reponse.startswith("./"):
        reponse = reponse[2:]
    return reponse


@pytest.mark.parametrize("copie", [ABSOLUTE_COPY, RELATIVE_COPY], ids=["absolute", "relative"])
def test_copie(copie: pathlib.Path) -> None:
    """La copie existe, c'est un fichier, et son contenu est celui de départ."""
    contenu = DEPART.read_text(encoding="utf-8")
    assert copie.is_file() and copie.read_text(encoding="utf-8") == contenu, message(
        en=f"{copie} is not a copy of source.txt. cp does not create folders: "
        "create the folder first.",
        fr=f"{copie} n'est pas une copie de source.txt. cp ne crée pas de "
        "dossier : créez d'abord le dossier.",
    )


def test_chemin_absolu_de_la_copie() -> None:
    """ABSOLUTE désigne, par un chemin absolu, la copie backup/absolute/source.txt."""
    valeurs = _champ(read_puzzles(), "ABSOLUTE")
    valeur = valeurs[0] if valeurs else ""
    assert valeur.startswith("/"), message(
        en=f"ABSOLUTE must be an absolute path, starting with / (seen: '{valeur}').",
        fr=f"ABSOLUTE doit être un chemin absolu, qui commence par / (vu : '{valeur}').",
    )
    assert ABSOLUTE_COPY.is_file() and os.path.exists(valeur) and os.path.samefile(valeur, ABSOLUTE_COPY), message(
        en=f"ABSOLUTE ('{valeur}') does not lead to your copy backup/absolute/source.txt. "
        "pwd prints the absolute path of the folder you are in.",
        fr=f"ABSOLUTE (« {valeur} ») ne mène pas à votre copie backup/absolute/source.txt. "
        "pwd affiche le chemin absolu du dossier où vous êtes.",
    )


def test_no_placeholder() -> None:
    assert PLACEHOLDER not in read_puzzles(), message(
        en=f"puzzles.txt still contains {PLACEHOLDER}.",
        fr=f"puzzles.txt contient encore {PLACEHOLDER}.",
    )


@pytest.mark.parametrize(
    "idx,depart,arrivee,attendu",
    [(i, *p) for i, p in enumerate(PUZZLES, start=1)],
    ids=[f"puzzle_{i}" for i in range(1, 6)],
)
def test_puzzle_answer(idx: int, depart: str, arrivee: str, attendu: str) -> None:
    """Chaque réponse est le plus court chemin relatif (un ./ en tête est accepté)."""
    answers = _champ(read_puzzles(), "ANSWER")
    assert len(answers) >= idx, message(
        en=f"Answer to puzzle {idx} not found.",
        fr=f"La réponse à l'énigme {idx} est introuvable.",
    )
    answer = answers[idx - 1]
    assert not answer.startswith("/"), message(
        en=f"Puzzle {idx}: '{answer}' is an absolute path. Write the path from {depart}.",
        fr=f"Énigme {idx} : « {answer} » est un chemin absolu. Écrivez le chemin depuis {depart}.",
    )
    assert normaliser(answer) == attendu, message(
        en=f"Puzzle {idx}: '{answer}' does not lead from {depart} to {arrivee} "
        "by the shortest relative path. Go up to the folder both share, then down.",
        fr=f"Énigme {idx} : « {answer} » ne mène pas de {depart} à {arrivee} "
        "par le plus court chemin relatif. Remontez jusqu'au dossier commun, puis "
        "redescendez.",
    )
