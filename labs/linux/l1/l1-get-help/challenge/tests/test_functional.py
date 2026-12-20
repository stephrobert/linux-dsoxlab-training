"""test_functional.py : l1-get-help, trouver la commande puis s'en servir

À partir de `donnees.txt` (un petit fichier de log, copié par `dsoxlab run`),
l'apprenant produit trois fichiers, chacun avec une commande trouvée par les
outils d'aide :
  - fin.txt     : les trois dernières lignes de donnees.txt (tail)
  - compte.txt  : le nombre de lignes de donnees.txt         (wc -l)
  - erreurs.txt : les seules lignes qui contiennent ERROR    (grep)
et donnees.txt doit rester intact, ce que vérifie chacun des trois tests.
Tout est comparé au fichier de DÉPART
(fixtures/donnees.txt) : un donnees.txt vidé par erreur ne rend plus 100.
Les messages ne donnent ni la commande ni la valeur attendue.
"""
from __future__ import annotations

import pathlib
import re

from conftest import message

WORK = pathlib.Path(".")
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "donnees.txt"


def _depart() -> list[str]:
    return [ligne for ligne in DEPART.read_text(encoding="utf-8").splitlines() if ligne]


def _lire(nom: str) -> str:
    chemin = WORK / nom
    assert chemin.is_file(), message(
        en=f"{nom} is missing from the lab's work folder.",
        fr=f"{nom} est absent du dossier de travail du lab.",
    )
    return chemin.read_text(encoding="utf-8")


def _donnees_intact() -> None:
    """donnees.txt doit être resté tel que dsoxlab run l'a posé.

    Appelé en tête de chaque test, et non test à part : seul, il serait vrai
    avant tout travail, donc il ne prouverait rien.
    """
    assert (WORK / "donnees.txt").is_file(), message(
        en="donnees.txt is gone. `dsoxlab reset l1-get-help` gives it back.",
        fr="donnees.txt a disparu. `dsoxlab reset l1-get-help` vous le rend.",
    )
    actuel = [ligne for ligne in (WORK / "donnees.txt").read_text(encoding="utf-8").splitlines() if ligne]
    assert actuel == _depart(), message(
        en="donnees.txt has changed. The mission asks you not to modify it: a "
        "redirection to the file you are reading empties it. "
        "`dsoxlab reset l1-get-help` gives the starting file back.",
        fr="donnees.txt a changé. La mission demande de ne pas le modifier : une "
        "redirection vers le fichier qu'on lit le vide. "
        "`dsoxlab reset l1-get-help` vous rend le fichier de départ.",
    )


def test_fin_contient_les_trois_dernieres_lignes() -> None:
    """fin.txt doit contenir les trois dernières lignes de donnees.txt, et elles seules."""
    _donnees_intact()
    lignes = [ligne for ligne in _lire("fin.txt").splitlines() if ligne]
    assert lignes == _depart()[-3:], message(
        en="fin.txt does not hold the last three lines of donnees.txt, and only "
        "them. Find the command that prints the end of a file, then its option "
        "for the number of lines.",
        fr="fin.txt ne contient pas les trois dernières lignes de donnees.txt, et "
        "elles seules. Trouvez la commande qui affiche la fin d'un fichier, puis "
        "son option pour le nombre de lignes.",
    )


def test_compte_donne_le_nombre_de_lignes() -> None:
    """compte.txt doit commencer par le nombre de lignes de donnees.txt."""
    _donnees_intact()
    m = re.search(r"\d+", _lire("compte.txt"))
    assert m, message(
        en="compte.txt holds no number. Find the command that counts the lines "
        "of a file.",
        fr="compte.txt ne contient aucun nombre. Trouvez la commande qui compte "
        "les lignes d'un fichier.",
    )
    assert int(m.group()) == len(_depart()), message(
        en="The number in compte.txt is not the number of lines of donnees.txt. "
        "That command counts several things: take the option for lines only.",
        fr="Le nombre de compte.txt n'est pas le nombre de lignes de donnees.txt. "
        "Cette commande compte plusieurs choses : prenez l'option des lignes "
        "seules.",
    )


def test_erreurs_contient_les_lignes_error() -> None:
    """erreurs.txt doit contenir toutes les lignes ERROR de donnees.txt, et elles seules."""
    _donnees_intact()
    attendu = [ligne for ligne in _depart() if "ERROR" in ligne]
    lignes = [ligne for ligne in _lire("erreurs.txt").splitlines() if ligne]
    assert lignes == attendu, message(
        en="erreurs.txt does not hold exactly the lines of donnees.txt that "
        "contain ERROR. Find the command that keeps the lines matching a word.",
        fr="erreurs.txt ne contient pas exactement les lignes de donnees.txt qui "
        "contiennent ERROR. Trouvez la commande qui garde les lignes contenant "
        "un mot.",
    )
