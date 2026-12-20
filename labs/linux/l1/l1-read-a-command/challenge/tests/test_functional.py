"""test_functional.py : l1-read-a-command, lire une commande puis l'écrire

À partir de `source.txt` (5 lignes, copié par `dsoxlab run`), l'apprenant
produit trois fichiers avec trois commandes :
  - copie.txt    : copie exacte de source.txt              (cp)
  - debut.txt    : les trois premières lignes de source.txt (head -n 3 >)
  - numerote.txt : source.txt avec un numéro devant chaque ligne (cat -n >)
et source.txt doit rester intact, ce que vérifie chacun des trois tests.
Tout est comparé au fichier de DÉPART
(fixtures/source.txt), jamais au source.txt actuel : un source.txt vidé par
erreur rendrait sinon une copie vide « conforme ».
"""
from __future__ import annotations

import pathlib
import re

from conftest import message

WORK = pathlib.Path(".")
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "source.txt"


def _depart() -> list[str]:
    return DEPART.read_text(encoding="utf-8").splitlines()


def _lire(nom: str) -> str:
    chemin = WORK / nom
    assert chemin.is_file(), message(
        en=f"{nom} is missing from the lab's work folder.",
        fr=f"{nom} est absent du dossier de travail du lab.",
    )
    return chemin.read_text(encoding="utf-8")


def _source_intacte() -> None:
    """source.txt doit être resté tel que dsoxlab run l'a posé.

    Appelé en tête de chaque test, et non test à part : seul, il serait vrai
    avant tout travail, donc il ne prouverait rien.
    """
    assert (WORK / "source.txt").is_file(), message(
        en="source.txt is gone. `dsoxlab reset l1-read-a-command` gives it back.",
        fr="source.txt a disparu. `dsoxlab reset l1-read-a-command` vous le rend.",
    )
    assert (WORK / "source.txt").read_text(encoding="utf-8").splitlines() == _depart(), message(
        en="source.txt has changed. The mission asks you not to modify it: a "
        "redirection to the file you are reading empties it. "
        "`dsoxlab reset l1-read-a-command` gives the starting file back.",
        fr="source.txt a changé. La mission demande de ne pas le modifier : une "
        "redirection vers le fichier qu'on lit le vide. "
        "`dsoxlab reset l1-read-a-command` vous rend le fichier de départ.",
    )


def test_copie_est_exacte() -> None:
    """copie.txt doit avoir exactement le contenu de départ de source.txt."""
    _source_intacte()
    assert _lire("copie.txt").splitlines() == _depart(), message(
        en="copie.txt is not an exact copy of source.txt. Use the command that "
        "copies a file, with the source first and the destination second.",
        fr="copie.txt n'est pas une copie exacte de source.txt. Employez la "
        "commande qui copie un fichier, la source d'abord, la destination ensuite.",
    )


def test_debut_contient_les_trois_premieres_lignes() -> None:
    """debut.txt doit contenir les trois premières lignes de source.txt, et elles seules."""
    _source_intacte()
    attendu = _depart()[:3]
    lignes = _lire("debut.txt").splitlines()
    assert lignes == attendu, message(
        en=f"debut.txt holds {len(lignes)} line(s), not the first three lines of "
        "source.txt. The option that sets how many lines head prints takes a "
        "value.",
        fr=f"debut.txt contient {len(lignes)} ligne(s), et non les trois premières "
        "lignes de source.txt. L'option qui fixe le nombre de lignes de head "
        "prend une valeur.",
    )


def test_numerote_a_un_numero_par_ligne() -> None:
    """numerote.txt doit être source.txt avec un numéro croissant devant chaque ligne."""
    _source_intacte()
    contenu = _lire("numerote.txt")
    lignes = [ligne for ligne in _depart() if ligne]
    for i, ligne in enumerate(lignes, start=1):
        assert re.search(rf"^\s*{i}\s+{re.escape(ligne)}\s*$", contenu, re.MULTILINE), message(
            en=f"Line {i} of source.txt is not found with its number in "
            "numerote.txt. cat has an option that numbers the lines: look for it "
            "in its --help.",
            fr=f"La ligne {i} de source.txt n'apparaît pas avec son numéro dans "
            "numerote.txt. cat a une option qui numérote les lignes : cherchez-la "
            "dans son --help.",
        )
