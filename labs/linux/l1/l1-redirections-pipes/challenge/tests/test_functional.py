"""test_functional.py : l1-redirections-pipes

À partir de `journal.log` (un petit journal, copié par `dsoxlab run`),
l'apprenant produit quatre fichiers avec des redirections et un tube :
  - nb-erreurs.txt : le nombre de lignes ERROR      (grep | wc -l >)
  - erreurs.txt    : les seules lignes ERROR        (grep >)
  - stderr.txt     : le message d'erreur d'une commande qui lit inexistant.txt (2>)
  - tout.txt       : sortie et erreur fusionnées d'une même commande   (> 2>&1)
et journal.log doit rester intact. Les attendus se calculent sur le fichier de
DÉPART (fixtures/journal.log). Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import pathlib
import re

from conftest import message

WORK = pathlib.Path(".")
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "journal.log"


def _depart() -> list[str]:
    return [ligne for ligne in DEPART.read_text(encoding="utf-8").splitlines() if ligne]


def _lire(nom: str) -> str:
    chemin = WORK / nom
    assert chemin.is_file(), message(
        en=f"{nom} is missing from the lab's work folder.",
        fr=f"{nom} est absent du dossier de travail du lab.",
    )
    return chemin.read_text(encoding="utf-8")


def _source_intacte() -> None:
    """journal.log doit être resté tel que dsoxlab run l'a posé."""
    assert (WORK / "journal.log").is_file(), message(
        en="journal.log is gone. `dsoxlab reset l1-redirections-pipes` gives it back.",
        fr="journal.log a disparu. `dsoxlab reset l1-redirections-pipes` vous le rend.",
    )
    actuel = [ligne for ligne in (WORK / "journal.log").read_text(encoding="utf-8").splitlines() if ligne]
    assert actuel == _depart(), message(
        en="journal.log has changed. A redirection to the file you are reading "
        "empties it. `dsoxlab reset l1-redirections-pipes` gives the starting "
        "file back.",
        fr="journal.log a changé. Une redirection vers le fichier qu'on lit le "
        "vide. `dsoxlab reset l1-redirections-pipes` vous rend le fichier de "
        "départ.",
    )


def test_nb_erreurs_par_un_tube() -> None:
    """nb-erreurs.txt contient le nombre de lignes ERROR de journal.log."""
    _source_intacte()
    m = re.search(r"\d+", _lire("nb-erreurs.txt"))
    attendu = sum(1 for ligne in _depart() if "ERROR" in ligne)
    assert m and int(m.group()) == attendu, message(
        en="nb-erreurs.txt does not hold the number of ERROR lines of journal.log. "
        "Keep the ERROR lines, pass them through a pipe to the command that "
        "counts lines, and write the result to the file.",
        fr="nb-erreurs.txt ne contient pas le nombre de lignes ERROR de "
        "journal.log. Gardez les lignes ERROR, passez-les par un tube à la "
        "commande qui compte les lignes, et écrivez le résultat dans le fichier.",
    )


def test_erreurs_contient_les_lignes_error() -> None:
    """erreurs.txt contient toutes les lignes ERROR, et elles seules, dans l'ordre."""
    _source_intacte()
    lignes = [ligne for ligne in _lire("erreurs.txt").splitlines() if ligne]
    assert lignes == [ligne for ligne in _depart() if "ERROR" in ligne], message(
        en="erreurs.txt does not hold exactly the ERROR lines of journal.log, in "
        "their order.",
        fr="erreurs.txt ne contient pas exactement les lignes ERROR de journal.log, "
        "dans leur ordre.",
    )


def test_stderr_contient_le_message_d_erreur() -> None:
    """stderr.txt contient le message d'erreur d'une commande qui lit inexistant.txt."""
    _source_intacte()
    contenu = _lire("stderr.txt").strip()
    assert contenu and "inexistant" in contenu, message(
        en="stderr.txt does not hold the error message of a command that reads "
        "inexistant.txt. The error does not follow > alone: send channel 2 to "
        "the file.",
        fr="stderr.txt ne contient pas le message d'erreur d'une commande qui lit "
        "inexistant.txt. L'erreur ne suit pas > seul : envoyez le canal 2 dans "
        "le fichier.",
    )


def test_tout_fusionne_sortie_et_erreur() -> None:
    """tout.txt contient la sortie (journal.log) ET l'erreur (inexistant.txt) d'une même commande."""
    _source_intacte()
    contenu = _lire("tout.txt")
    assert "journal.log" in contenu and "inexistant" in contenu, message(
        en="tout.txt must hold both the output (journal.log) and the error "
        "(inexistant.txt) of the same command. Send the output to the file, then "
        "the error to the same place as the output; the order matters.",
        fr="tout.txt doit contenir la sortie (journal.log) et l'erreur "
        "(inexistant.txt) d'une même commande. Envoyez la sortie dans le fichier, "
        "puis l'erreur au même endroit que la sortie ; l'ordre compte.",
    )
