"""test_functional.py : l1-navigate-filesystem, construire une arborescence

Cible, dans le dossier de travail :

    projet/
    ├── src/      app.py, utils.py      (fichiers vides, touch)
    ├── tests/    test_app.py           (fichier vide, touch)
    ├── docs/     README.txt            (brouillon.txt fourni, rangé avec mv)
    └── config/   settings.conf         (copie de modele.conf fourni, cp)

Les deux fichiers fournis sont comparés au fichier de DÉPART (fixtures/), et
rien d'autre ne doit se trouver dans projet/, fichiers cachés compris. Chaque
test pèse le même poids : la note est la part des tests réussis.
"""
from __future__ import annotations

import pathlib

import pytest

from conftest import message

WORK = pathlib.Path(".")
BASE = WORK / "projet"
FIXTURES = pathlib.Path(__file__).resolve().parents[2] / "fixtures"

DOSSIERS = ["src", "tests", "docs", "config"]
FICHIERS_VIDES = ["src/app.py", "src/utils.py", "tests/test_app.py"]
ATTENDU = (
    {f"projet/{d}" for d in DOSSIERS}
    | {f"projet/{f}" for f in FICHIERS_VIDES}
    | {"projet/docs/README.txt", "projet/config/settings.conf"}
)


def _depart(nom: str) -> str:
    return (FIXTURES / nom).read_text(encoding="utf-8")


def test_le_dossier_projet_existe() -> None:
    assert BASE.is_dir(), message(
        en="The projet/ folder is missing from the lab's work folder.",
        fr="Le dossier projet/ est absent du dossier de travail du lab.",
    )


@pytest.mark.parametrize("dossier", DOSSIERS)
def test_sous_dossier(dossier: str) -> None:
    assert (BASE / dossier).is_dir(), message(
        en=f"The folder projet/{dossier} is missing. mkdir creates a folder; one "
        "of its options also creates the missing parents.",
        fr=f"Le dossier projet/{dossier} est absent. mkdir crée un dossier ; une "
        "de ses options crée aussi les parents manquants.",
    )


@pytest.mark.parametrize("fichier", FICHIERS_VIDES)
def test_fichier_vide(fichier: str) -> None:
    chemin = BASE / fichier
    assert chemin.is_file(), message(
        en=f"The file projet/{fichier} is missing, or it is not a file. touch "
        "creates an empty file, but not its folder.",
        fr=f"Le fichier projet/{fichier} est absent, ou ce n'est pas un fichier. "
        "touch crée un fichier vide, mais pas son dossier.",
    )


def test_readme_est_le_brouillon_range() -> None:
    """brouillon.txt est rangé en projet/docs/README.txt : déplacé, pas recopié."""
    readme = BASE / "docs" / "README.txt"
    assert readme.is_file() and readme.read_text(encoding="utf-8") == _depart("brouillon.txt"), message(
        en="projet/docs/README.txt is not the provided brouillon.txt. Move that "
        "file there under its new name.",
        fr="projet/docs/README.txt n'est pas le brouillon.txt fourni. Déplacez ce "
        "fichier à cet endroit, sous son nouveau nom.",
    )
    assert not (WORK / "brouillon.txt").exists(), message(
        en="brouillon.txt is still in the work folder: it had to be moved, not "
        "copied.",
        fr="brouillon.txt est toujours dans le dossier de travail : il fallait le "
        "déplacer, pas le copier.",
    )


def test_settings_est_une_copie_du_modele() -> None:
    """modele.conf est copié en projet/config/settings.conf, et l'original reste."""
    settings = BASE / "config" / "settings.conf"
    assert settings.is_file() and settings.read_text(encoding="utf-8") == _depart("modele.conf"), message(
        en="projet/config/settings.conf is not a copy of the provided modele.conf.",
        fr="projet/config/settings.conf n'est pas une copie du modele.conf fourni.",
    )
    assert (WORK / "modele.conf").is_file(), message(
        en="modele.conf is gone from the work folder: it had to be copied, not "
        "moved. `dsoxlab reset l1-navigate-filesystem` gives it back.",
        fr="modele.conf a disparu du dossier de travail : il fallait le copier, pas "
        "le déplacer. `dsoxlab reset l1-navigate-filesystem` vous le rend.",
    )


def test_rien_en_trop_dans_projet() -> None:
    """Aucun fichier ni dossier non demandé dans projet/, fichiers cachés compris."""
    present = {str(p.relative_to(WORK)) for p in BASE.rglob("*")} if BASE.is_dir() else set()
    en_trop = sorted(present - ATTENDU)
    assert BASE.is_dir() and not en_trop, message(
        en=f"projet/ holds something that was not asked for: {', '.join(en_trop) or 'projet/ missing'}.",
        fr=f"projet/ contient ce qui n'était pas demandé : {', '.join(en_trop) or 'projet/ absent'}.",
    )
