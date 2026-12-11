"""test_functional.py : l1-links-hard-sym

Prouve l'ÉTAT du système de fichiers : inode partagé (lien physique), compteur
de liens, et cible réelle des liens symboliques. Une copie échoue le test
d'inode, un fichier régulier échoue le test de lien symbolique.

Point de départ : `original.txt`, copié par `dsoxlab run`. Son contenu se
compare au fichier de DÉPART (fixtures/original.txt). Les messages ne donnent
pas la commande.
"""
from __future__ import annotations

import os
import pathlib

from conftest import message

WORK = pathlib.Path(".")
SOURCE = WORK / "original.txt"
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "original.txt"


def _source_intacte() -> None:
    assert SOURCE.is_file() and not SOURCE.is_symlink(), message(
        en="original.txt is gone or is no longer a regular file. "
        "`dsoxlab reset l1-links-hard-sym` gives the starting file back.",
        fr="original.txt a disparu ou n'est plus un fichier ordinaire. "
        "`dsoxlab reset l1-links-hard-sym` vous rend le fichier de départ.",
    )
    assert SOURCE.read_bytes() == DEPART.read_bytes(), message(
        en="original.txt has changed. A link gives access to the file, it does "
        "not change it: `dsoxlab reset l1-links-hard-sym` gives it back.",
        fr="original.txt a changé. Un lien donne accès au fichier, il ne le "
        "modifie pas : `dsoxlab reset l1-links-hard-sym` vous le rend.",
    )


def test_lien_physique_partage_l_inode() -> None:
    """copie-dure.txt = second nom du même inode que original.txt."""
    _source_intacte()
    dur = WORK / "copie-dure.txt"
    assert dur.exists() or dur.is_symlink(), message(
        en="copie-dure.txt is missing from the lab's work folder.",
        fr="copie-dure.txt est absent du dossier de travail du lab.",
    )
    assert not dur.is_symlink(), message(
        en="copie-dure.txt is a symbolic link: it stores a path. It must be a "
        "second name for the same data, which survives if original.txt is "
        "removed.",
        fr="copie-dure.txt est un lien symbolique : il stocke un chemin. Ce doit "
        "être un second nom pour les mêmes données, qui survit si original.txt "
        "est supprimé.",
    )
    assert dur.stat().st_ino == SOURCE.stat().st_ino, message(
        en="copie-dure.txt does not share the inode of original.txt: it is a "
        "separate file, a copy. Compare the first column of `ls -li`.",
        fr="copie-dure.txt ne partage pas l'inode de original.txt : c'est un "
        "fichier à part, une copie. Comparez la première colonne de `ls -li`.",
    )


def test_compteur_de_liens_a_deux() -> None:
    """original.txt porte exactement deux noms : le sien et copie-dure.txt."""
    _source_intacte()
    n = SOURCE.stat().st_nlink
    assert n == 2, message(
        en=f"original.txt has {n} name(s) in its link count. It must have "
        "exactly two: its own and copie-dure.txt.",
        fr=f"original.txt compte {n} nom(s) dans son compteur de liens. Il doit "
        "en avoir exactement deux : le sien et copie-dure.txt.",
    )


def test_lien_symbolique_vers_le_fichier() -> None:
    """raccourci.txt = lien symbolique valide qui pointe vers original.txt."""
    _source_intacte()
    lien = WORK / "raccourci.txt"
    assert lien.is_symlink(), message(
        en="raccourci.txt is missing or is not a symbolic link: it must store "
        "the path of original.txt.",
        fr="raccourci.txt est absent ou n'est pas un lien symbolique : il doit "
        "stocker le chemin de original.txt.",
    )
    cible = os.readlink(lien)
    assert pathlib.PurePath(cible).name == "original.txt", message(
        en=f"raccourci.txt points to {cible!r}, not to original.txt.",
        fr=f"raccourci.txt pointe vers {cible!r}, pas vers original.txt.",
    )
    assert lien.exists() and lien.resolve() == SOURCE.resolve(), message(
        en=f"raccourci.txt is dangling: the path {cible!r} leads nowhere from "
        "the folder of the link.",
        fr=f"raccourci.txt pend dans le vide : le chemin {cible!r} ne mène nulle "
        "part depuis le dossier du lien.",
    )


def test_lien_symbolique_vers_le_dossier() -> None:
    """lien-data = lien symbolique vers le dossier data."""
    data = WORK / "data"
    assert data.is_dir() and not data.is_symlink(), message(
        en="The data folder is missing from the lab's work folder, or it is a "
        "link instead of a real folder.",
        fr="Le dossier data est absent du dossier de travail du lab, ou c'est un "
        "lien au lieu d'un vrai dossier.",
    )
    lien = WORK / "lien-data"
    assert lien.is_symlink(), message(
        en="lien-data is missing or is not a symbolic link.",
        fr="lien-data est absent ou n'est pas un lien symbolique.",
    )
    assert lien.resolve() == data.resolve(), message(
        en="lien-data does not lead to the data folder of the work folder.",
        fr="lien-data ne mène pas au dossier data du dossier de travail.",
    )
