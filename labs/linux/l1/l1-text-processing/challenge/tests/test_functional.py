"""test_functional.py : l1-text-processing

À partir de `ventes.csv` (huit lignes « date;region;produit;montant », copié
par `dsoxlab run`), l'apprenant produit quatre fichiers :
  - regions.txt       : les régions distinctes, triées      (cut, sort -u)
  - nb-par-region.txt : « <nombre> <region> » par région     (sort, uniq -c)
  - total.txt         : la somme de la colonne montant        (awk)
  - en-csv.txt        : le fichier avec « , » au lieu de « ; » (tr ou sed)
et ventes.csv doit rester intact. Les attendus se calculent sur le fichier de
DÉPART (fixtures/ventes.csv). Les messages ne donnent ni la commande ni la valeur.
"""
from __future__ import annotations

import collections
import pathlib

from conftest import message

WORK = pathlib.Path(".")
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "ventes.csv"


def _depart() -> list[str]:
    return [ligne for ligne in DEPART.read_text(encoding="utf-8").splitlines() if ligne]


def _colonnes() -> list[list[str]]:
    return [ligne.split(";") for ligne in _depart()]


def _lire(nom: str) -> list[str]:
    chemin = WORK / nom
    assert chemin.is_file(), message(
        en=f"{nom} is missing from the lab's work folder.",
        fr=f"{nom} est absent du dossier de travail du lab.",
    )
    return [ligne for ligne in chemin.read_text(encoding="utf-8").splitlines() if ligne.strip()]


def _source_intacte() -> None:
    """ventes.csv doit être resté tel que dsoxlab run l'a posé."""
    assert (WORK / "ventes.csv").is_file(), message(
        en="ventes.csv is gone. `dsoxlab reset l1-text-processing` gives it back.",
        fr="ventes.csv a disparu. `dsoxlab reset l1-text-processing` vous le rend.",
    )
    actuel = [ligne for ligne in (WORK / "ventes.csv").read_text(encoding="utf-8").splitlines() if ligne]
    assert actuel == _depart(), message(
        en="ventes.csv has changed. Your results go into new files, never into "
        "ventes.csv. `dsoxlab reset l1-text-processing` gives the starting file "
        "back.",
        fr="ventes.csv a changé. Vos résultats vont dans de nouveaux fichiers, "
        "jamais dans ventes.csv. `dsoxlab reset l1-text-processing` vous rend le "
        "fichier de départ.",
    )


def test_regions_distinctes() -> None:
    """regions.txt = chaque région une seule fois, triée."""
    _source_intacte()
    obtenu = [ligne.strip() for ligne in _lire("regions.txt")]
    attendu = sorted({c[1] for c in _colonnes()})
    en: list[str] = []
    fr: list[str] = []
    if any(ligne not in attendu for ligne in obtenu):
        en.append("some lines are not region names of ventes.csv: check the column")
        fr.append("des lignes ne sont pas des noms de région de ventes.csv : vérifiez la colonne")
    if len(set(obtenu)) < len(obtenu):
        en.append("some regions appear more than once")
        fr.append("des régions apparaissent plusieurs fois")
    if obtenu != sorted(obtenu):
        en.append("the list is not sorted")
        fr.append("la liste n'est pas triée")
    if not en and obtenu != attendu:
        en.append("regions are missing")
        fr.append("des régions manquent")
    assert obtenu == attendu, message(
        en="regions.txt must hold each region of ventes.csv once, sorted: "
        + "; ".join(en) + ".",
        fr="regions.txt doit contenir chaque région de ventes.csv une seule fois, "
        "triée : " + " ; ".join(fr) + ".",
    )


def test_nb_par_region() -> None:
    """nb-par-region.txt = une ligne « <nombre> <region> » par région."""
    _source_intacte()
    obtenu: dict[str, int] = {}
    for ligne in _lire("nb-par-region.txt"):
        morceaux = ligne.split()
        assert len(morceaux) == 2 and morceaux[0].isdigit(), message(
            en=f"nb-par-region.txt holds a line that is not of the form "
            f"\"<count> <region>\": {ligne.strip()!r}.",
            fr=f"nb-par-region.txt contient une ligne qui n'a pas la forme "
            f"« <nombre> <region> » : {ligne.strip()!r}.",
        )
        assert morceaux[1] not in obtenu, message(
            en=f"nb-par-region.txt counts the region {morceaux[1]!r} on several "
            "lines: the lines were not sorted before being counted.",
            fr=f"nb-par-region.txt compte la région {morceaux[1]!r} sur plusieurs "
            "lignes : les lignes n'ont pas été triées avant d'être comptées.",
        )
        obtenu[morceaux[1]] = int(morceaux[0])
    attendu = dict(collections.Counter(c[1] for c in _colonnes()))
    assert set(obtenu) == set(attendu), message(
        en="nb-par-region.txt must hold one line per region of ventes.csv, and "
        "only regions: check the column you count.",
        fr="nb-par-region.txt doit contenir une ligne par région de ventes.csv, "
        "et seulement des régions : vérifiez la colonne que vous comptez.",
    )
    fausses = sorted(r for r in attendu if obtenu[r] != attendu[r])
    assert not fausses, message(
        en="The count is wrong for: " + ", ".join(fausses) + ".",
        fr="Le compte est faux pour : " + ", ".join(fausses) + ".",
    )


def test_total_montant() -> None:
    """total.txt = la somme de la colonne montant, seule dans le fichier."""
    _source_intacte()
    lignes = _lire("total.txt")
    attendu = sum(int(c[3]) for c in _colonnes())
    assert len(lignes) == 1 and lignes[0].strip().isdigit(), message(
        en="total.txt must hold a single number, and nothing else.",
        fr="total.txt doit contenir un seul nombre, et rien d'autre.",
    )
    assert int(lignes[0]) == attendu, message(
        en="total.txt does not hold the sum of the amount column, the last one "
        "of ventes.csv. Check the separator and the column number.",
        fr="total.txt ne contient pas la somme de la colonne des montants, la "
        "dernière de ventes.csv. Vérifiez le séparateur et le numéro de colonne.",
    )


def test_en_csv() -> None:
    """en-csv.txt = ventes.csv ligne à ligne, chaque « ; » remplacé par « , »."""
    _source_intacte()
    obtenu = _lire("en-csv.txt")
    attendu = [ligne.replace(";", ",") for ligne in _depart()]
    if any(";" in ligne for ligne in obtenu):
        detail_en, detail_fr = "some ';' are left on the lines", "il reste des « ; » sur les lignes"
    elif len(obtenu) != len(attendu):
        detail_en, detail_fr = "the file does not have as many lines as ventes.csv", (
            "le fichier n'a pas autant de lignes que ventes.csv"
        )
    else:
        detail_en, detail_fr = "some lines differ from ventes.csv by more than the separator", (
            "des lignes diffèrent de ventes.csv par autre chose que le séparateur"
        )
    assert obtenu == attendu, message(
        en=f"en-csv.txt must repeat ventes.csv line by line, every ';' replaced "
        f"by ',': {detail_en}.",
        fr=f"en-csv.txt doit reprendre ventes.csv ligne à ligne, chaque « ; » "
        f"remplacé par « , » : {detail_fr}.",
    )
