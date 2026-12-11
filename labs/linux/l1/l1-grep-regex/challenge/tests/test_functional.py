"""test_functional.py : l1-grep-regex

À partir de `acces.log` (un journal d'accès de dix lignes « IP - MÉTHODE
/chemin CODE », copié par `dsoxlab run`), l'apprenant produit quatre fichiers
avec grep :
  - erreurs5xx.txt : les lignes dont le code HTTP est 5xx      (ancre, classe)
  - sans-200.txt   : toutes les lignes sauf les 200             (-v)
  - ips.txt        : les adresses IP distinctes, triées         (-o, sort -u)
  - nb-post.txt    : le nombre de requêtes POST                 (-c)
et acces.log doit rester intact. Les attendus se calculent sur le fichier de
DÉPART (fixtures/acces.log). Les messages ne donnent ni la commande ni la valeur.
"""
from __future__ import annotations

import pathlib
import re

from conftest import message

WORK = pathlib.Path(".")
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "acces.log"

IP_RE = re.compile(r"^(?:[0-9]+\.){3}[0-9]+")


def _depart() -> list[str]:
    return [ligne for ligne in DEPART.read_text(encoding="utf-8").splitlines() if ligne]


def _lire(nom: str) -> list[str]:
    chemin = WORK / nom
    assert chemin.is_file(), message(
        en=f"{nom} is missing from the lab's work folder.",
        fr=f"{nom} est absent du dossier de travail du lab.",
    )
    return [ligne for ligne in chemin.read_text(encoding="utf-8").splitlines() if ligne]


def _ecart(obtenu: list[str], attendu: list[str]) -> tuple[str, str]:
    """Décrit l'écart sans donner l'attendu : lignes en trop, manquantes, ordre."""
    en: list[str] = []
    fr: list[str] = []
    if any(ligne not in attendu for ligne in obtenu):
        en.append("it holds lines that should not be there")
        fr.append("il contient des lignes qui ne devraient pas y être")
    if any(ligne not in obtenu for ligne in attendu):
        en.append("lines are missing")
        fr.append("des lignes manquent")
    if not en and obtenu != attendu:
        en.append("the lines are not in the order of acces.log")
        fr.append("les lignes ne sont pas dans l'ordre d'acces.log")
    return "; ".join(en), " ; ".join(fr)


def _source_intacte() -> None:
    """acces.log doit être resté tel que dsoxlab run l'a posé."""
    assert (WORK / "acces.log").is_file(), message(
        en="acces.log is gone. `dsoxlab reset l1-grep-regex` gives it back.",
        fr="acces.log a disparu. `dsoxlab reset l1-grep-regex` vous le rend.",
    )
    actuel = [ligne for ligne in (WORK / "acces.log").read_text(encoding="utf-8").splitlines() if ligne]
    assert actuel == _depart(), message(
        en="acces.log has changed. Your results go into new files, never into "
        "acces.log. `dsoxlab reset l1-grep-regex` gives the starting file back.",
        fr="acces.log a changé. Vos résultats vont dans de nouveaux fichiers, "
        "jamais dans acces.log. `dsoxlab reset l1-grep-regex` vous rend le "
        "fichier de départ.",
    )


def test_erreurs_5xx() -> None:
    """erreurs5xx.txt = les lignes dont le code HTTP, en fin de ligne, est 5xx."""
    _source_intacte()
    obtenu = _lire("erreurs5xx.txt")
    attendu = [ligne for ligne in _depart() if re.search(r" 5\d\d$", ligne)]
    en, fr = _ecart(obtenu, attendu)
    assert obtenu == attendu, message(
        en=f"erreurs5xx.txt must hold the lines whose HTTP code, at the end of "
        f"the line, starts with 5, unchanged: {en}.",
        fr=f"erreurs5xx.txt doit contenir les lignes dont le code HTTP, en fin "
        f"de ligne, commence par 5, sans les modifier : {fr}.",
    )


def test_sans_200() -> None:
    """sans-200.txt = toutes les lignes SAUF celles dont le code vaut 200."""
    _source_intacte()
    obtenu = _lire("sans-200.txt")
    attendu = [ligne for ligne in _depart() if not re.search(r" 200$", ligne)]
    en, fr = _ecart(obtenu, attendu)
    assert obtenu == attendu, message(
        en=f"sans-200.txt must keep every line of acces.log except those whose "
        f"HTTP code is 200, unchanged: {en}.",
        fr=f"sans-200.txt doit garder toutes les lignes d'acces.log sauf celles "
        f"dont le code HTTP vaut 200, sans les modifier : {fr}.",
    )


def test_ips_distinctes() -> None:
    """ips.txt = chaque adresse IP une seule fois, triée."""
    _source_intacte()
    obtenu = _lire("ips.txt")
    attendu = sorted({m.group() for ligne in _depart() if (m := IP_RE.match(ligne))})
    en: list[str] = []
    fr: list[str] = []
    if any(not IP_RE.fullmatch(ligne) for ligne in obtenu):
        en.append("some lines hold more than an address")
        fr.append("des lignes contiennent plus qu'une adresse")
    if len(set(obtenu)) < len(obtenu):
        en.append("some addresses appear more than once")
        fr.append("des adresses apparaissent plusieurs fois")
    if obtenu != sorted(obtenu):
        en.append("the list is not sorted")
        fr.append("la liste n'est pas triée")
    if not en and obtenu != attendu:
        en.append("addresses are missing or do not come from acces.log")
        fr.append("des adresses manquent ou ne viennent pas d'acces.log")
    assert obtenu == attendu, message(
        en="ips.txt must hold each IP address of acces.log once, sorted: "
        + "; ".join(en) + ".",
        fr="ips.txt doit contenir chaque adresse IP d'acces.log une seule fois, "
        "triée : " + " ; ".join(fr) + ".",
    )


def test_nb_post() -> None:
    """nb-post.txt = le NOMBRE de requêtes POST, seul dans le fichier."""
    _source_intacte()
    lignes = _lire("nb-post.txt")
    attendu = sum(1 for ligne in _depart() if " POST " in ligne)
    assert len(lignes) == 1 and lignes[0].strip().isdigit(), message(
        en="nb-post.txt must hold a single number, not lines of the log.",
        fr="nb-post.txt doit contenir un seul nombre, pas des lignes du journal.",
    )
    assert int(lignes[0]) == attendu, message(
        en="nb-post.txt does not hold the number of POST requests of acces.log. "
        "Check that you count only the POST requests.",
        fr="nb-post.txt ne contient pas le nombre de requêtes POST d'acces.log. "
        "Vérifiez que vous ne comptez que les requêtes POST.",
    )
