"""test_functional.py : l1-permissions-ugo

Prouve l'ÉTAT : les bits de permission réels lus par stat(), pas la commande
tapée. On compare `st_mode & 0o777` à la valeur attendue pour chaque cible.

Point de départ : `secret.txt`, `deploy.sh`, `notes.txt`, copiés par
`dsoxlab run` et mis en 0644 par setup.yaml. Attendus :
  - secret.txt : 0600 (vous seul lisez et modifiez)
  - deploy.sh  : 0750 (vous : tout ; le groupe : lire et exécuter ; autres : rien)
  - notes.txt  : 0640 (vous : lire et modifier ; le groupe : lire ; autres : rien)
  - prive/     : 0700 (dossier, vous seul)
Les messages décrivent le besoin en mots : ni la commande ni le mode attendu.
"""
from __future__ import annotations

import pathlib
import stat

from conftest import message

WORK = pathlib.Path(".")

_LETTRES = "rwxrwxrwx"


def _mode(chemin: pathlib.Path) -> int:
    return stat.S_IMODE(chemin.stat().st_mode)


def _symbolique(mode: int) -> str:
    """Le mode tel que ls -l l'affiche, sans le caractère de type : rw-r--r--."""
    return "".join(l if mode & (1 << (8 - i)) else "-" for i, l in enumerate(_LETTRES))


def _present(nom: str) -> pathlib.Path:
    chemin = WORK / nom
    assert chemin.exists(), message(
        en=f"{nom} is missing from the lab's work folder. "
        "`dsoxlab reset l1-permissions-ugo` gives the starting files back.",
        fr=f"{nom} est absent du dossier de travail du lab. "
        "`dsoxlab reset l1-permissions-ugo` vous rend les fichiers de départ.",
    )
    return chemin


def test_secret_est_prive() -> None:
    """secret.txt = 0600 : lu et modifié par le seul propriétaire."""
    chemin = _present("secret.txt")
    mode = _mode(chemin)
    assert mode == 0o600, message(
        en=f"secret.txt shows {_symbolique(mode)}. Only you must read and change "
        "it; your group and the others get nothing, and nobody runs it.",
        fr=f"secret.txt affiche {_symbolique(mode)}. Vous seul devez le lire et le "
        "modifier ; votre groupe et les autres n'ont rien, et personne ne "
        "l'exécute.",
    )


def test_script_executable_par_le_groupe() -> None:
    """deploy.sh = 0750 : propriétaire tout, groupe lecture et exécution, autres rien."""
    chemin = _present("deploy.sh")
    mode = _mode(chemin)
    assert mode == 0o750, message(
        en=f"deploy.sh shows {_symbolique(mode)}. You read, change and run it; "
        "your group reads and runs it without changing it; the others get "
        "nothing.",
        fr=f"deploy.sh affiche {_symbolique(mode)}. Vous le lisez, le modifiez et "
        "l'exécutez ; votre groupe le lit et l'exécute sans le modifier ; les "
        "autres n'ont rien.",
    )


def test_notes_lisibles_par_le_groupe() -> None:
    """notes.txt = 0640 : le groupe lit, les autres non."""
    chemin = _present("notes.txt")
    mode = _mode(chemin)
    assert mode == 0o640, message(
        en=f"notes.txt shows {_symbolique(mode)}. You read and change it; your "
        "group only reads it; the others get nothing, and nobody runs it.",
        fr=f"notes.txt affiche {_symbolique(mode)}. Vous le lisez et le modifiez ; "
        "votre groupe le lit seulement ; les autres n'ont rien, et personne ne "
        "l'exécute.",
    )


def test_dossier_prive() -> None:
    """prive/ = dossier en 0700 : listé, modifié et traversé par le seul propriétaire."""
    chemin = WORK / "prive"
    assert chemin.is_dir(), message(
        en="The prive folder is missing from the lab's work folder: create it.",
        fr="Le dossier prive est absent du dossier de travail du lab : créez-le.",
    )
    mode = _mode(chemin)
    assert mode == 0o700, message(
        en=f"prive shows {_symbolique(mode)}. Only you must list it, add files to "
        "it and enter it; your group and the others get nothing.",
        fr=f"prive affiche {_symbolique(mode)}. Vous seul devez le lister, y "
        "ajouter des fichiers et y entrer ; votre groupe et les autres n'ont "
        "rien.",
    )
