"""test_functional.py : l1-find-files

`dsoxlab run` pose l'arborescence projet/ (extraite de fixtures/projet.tar.gz
par setup.yaml, modes compris). L'apprenant produit avec find quatre listes de
chemins, chacun commençant par projet/ :
  - logs.txt     : les fichiers *.log                          (-name)
  - dossiers.txt : les dossiers, projet/ compris               (-type d)
  - gros.txt     : les fichiers de plus de 1000 octets          (-type f -size)
  - prives.txt   : les fichiers en mode exactement 600          (-type f -perm)
et projet/ doit rester intact. Les attendus se lisent dans l'archive de DÉPART,
jamais dans l'arbre actuel. Les messages ne donnent ni la commande ni la liste.
"""
from __future__ import annotations

import os
import pathlib
import stat
import tarfile

from conftest import message

WORK = pathlib.Path(".")
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "projet.tar.gz"


def _archive() -> list[tarfile.TarInfo]:
    with tarfile.open(DEPART) as archive:
        return archive.getmembers()


def _chemin(nom: str) -> str:
    return os.path.normpath(nom)


def _fichiers() -> list[tarfile.TarInfo]:
    return [m for m in _archive() if m.isfile()]


def _lire(nom: str) -> list[str]:
    chemin = WORK / nom
    assert chemin.is_file(), message(
        en=f"{nom} is missing from the lab's work folder.",
        fr=f"{nom} est absent du dossier de travail du lab.",
    )
    return [ligne.strip() for ligne in chemin.read_text(encoding="utf-8").splitlines() if ligne.strip()]


def _comparer(nom: str, attendu: set[str], consigne_en: str, consigne_fr: str) -> None:
    lignes = _lire(nom)
    hors_projet = [ligne for ligne in lignes if not _chemin(ligne).startswith("projet")]
    assert not hors_projet, message(
        en=f"{nom}: every line must be a path that starts with projet/. "
        "Start the search from projet, from the lab's work folder.",
        fr=f"{nom} : chaque ligne doit être un chemin qui commence par projet/. "
        "Lancez la recherche sur projet, depuis le dossier de travail du lab.",
    )
    obtenu = {_chemin(ligne) for ligne in lignes}
    en: list[str] = []
    fr: list[str] = []
    if obtenu - attendu:
        en.append("it lists paths that do not match")
        fr.append("il liste des chemins qui ne correspondent pas")
    if attendu - obtenu:
        en.append("paths are missing")
        fr.append("des chemins manquent")
    assert obtenu == attendu, message(
        en=f"{nom} must list {consigne_en}: " + "; ".join(en) + ".",
        fr=f"{nom} doit lister {consigne_fr} : " + " ; ".join(fr) + ".",
    )


def _source_intacte() -> None:
    """projet/ doit garder les fichiers, tailles et modes posés par dsoxlab run."""
    assert (WORK / "projet").is_dir(), message(
        en="projet/ is gone. `dsoxlab reset l1-find-files` gives it back.",
        fr="projet/ a disparu. `dsoxlab reset l1-find-files` vous le rend.",
    )
    for membre in _fichiers():
        chemin = WORK / membre.name
        assert chemin.is_file(), message(
            en=f"{membre.name} is gone. The challenge only needs find to read, never -delete: "
            "`dsoxlab reset l1-find-files` gives the starting tree back.",
            fr=f"{membre.name} a disparu. Le challenge demande seulement à find de lire, "
            "jamais -delete : `dsoxlab reset l1-find-files` vous rend l'arborescence de départ.",
        )
        infos = chemin.stat()
        assert infos.st_size == membre.size and stat.S_IMODE(infos.st_mode) == membre.mode & 0o777, message(
            en=f"{membre.name} has changed size or mode. The lists must describe the "
            "tree as it was given: `dsoxlab reset l1-find-files` gives it back.",
            fr=f"{membre.name} a changé de taille ou de mode. Les listes doivent "
            "décrire l'arborescence telle qu'elle a été donnée : `dsoxlab reset "
            "l1-find-files` vous la rend.",
        )


def test_logs() -> None:
    """logs.txt = les chemins des fichiers *.log sous projet/."""
    _source_intacte()
    attendu = {_chemin(m.name) for m in _fichiers() if m.name.endswith(".log")}
    _comparer("logs.txt", attendu, "the .log files of projet/, at every depth",
              "les fichiers .log de projet/, à toutes les profondeurs")


def test_dossiers() -> None:
    """dossiers.txt = tous les dossiers de projet/, projet compris."""
    _source_intacte()
    attendu = {_chemin(m.name) for m in _archive() if m.isdir()}
    _comparer("dossiers.txt", attendu, "every folder of projet/, projet included, and no file",
              "tous les dossiers de projet/, projet compris, et aucun fichier")


def test_gros() -> None:
    """gros.txt = les fichiers réguliers de plus de 1000 octets."""
    _source_intacte()
    attendu = {_chemin(m.name) for m in _fichiers() if m.size > 1000}
    _comparer("gros.txt", attendu, "the regular files of projet/ larger than 1000 bytes",
              "les fichiers réguliers de projet/ de plus de 1000 octets")


def test_prives() -> None:
    """prives.txt = les fichiers réguliers en mode exactement 600."""
    _source_intacte()
    attendu = {_chemin(m.name) for m in _fichiers() if m.mode & 0o777 == 0o600}
    _comparer("prives.txt", attendu, "the regular files of projet/ whose mode is exactly 600",
              "les fichiers réguliers de projet/ dont le mode vaut exactement 600")
