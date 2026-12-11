"""test_functional.py : l1-env-profiles

Prouve l'ÉTAT de l'environnement obtenu en SOURÇANT env.sh dans un sous-shell :
valeurs réelles des variables, export vérifié par un processus enfant, PATH
préfixé. Chaque sous-shell part d'un environnement RÉDUIT (env -i) : une
variable exportée dans le terminal de l'apprenant ne fait pas passer un env.sh
qui l'oublie.

GREETING doit être construit à partir de $PROJET : le test relance env.sh avec
une autre valeur de PROJET et vérifie que GREETING suit.

Point de départ : dossier de travail vide. On ne touche jamais au vrai profil
de l'utilisateur. Les messages ne donnent pas la ligne à écrire.
"""
from __future__ import annotations

import os
import pathlib
import re
import subprocess

from conftest import message

WORK = pathlib.Path(".")
ENV = WORK / "env.sh"
SENTINELLE = "autreprojet"


def _present() -> None:
    assert ENV.is_file(), message(
        en="env.sh is missing from the lab's work folder.",
        fr="env.sh est absent du dossier de travail du lab.",
    )


def _sourcer(expression: str, fichier: str = "env.sh") -> str:
    """Source le fichier dans un bash à environnement réduit, puis évalue l'expression."""
    _present()
    env = {"HOME": os.environ.get("HOME", "/tmp"), "PATH": "/usr/bin:/bin", "LC_ALL": "C"}
    res = subprocess.run(
        ["/usr/bin/env", "-i", *[f"{k}={v}" for k, v in env.items()],
         "bash", "--noprofile", "--norc", "-c", f"source {fichier} >/dev/null 2>&1; {expression}"],
        capture_output=True, text=True, timeout=15, check=False, cwd=WORK,
    )
    return res.stdout


def _vue_par_un_enfant(nom: str) -> str:
    """La valeur de la variable telle qu'un programme lancé après le source la reçoit."""
    return _sourcer(f"/usr/bin/printenv {nom}").rstrip("\n")


def test_env_existe() -> None:
    """env.sh existe dans le dossier de travail."""
    _present()


def test_projet_exporte() -> None:
    """PROJET vaut dsoxlab et un processus enfant la reçoit."""
    vue = _vue_par_un_enfant("PROJET")
    locale = _sourcer('printf "%s" "$PROJET"')
    assert locale == "dsoxlab", message(
        en=f"After sourcing env.sh, PROJET is {locale!r}: it must be dsoxlab.",
        fr=f"Après le source d'env.sh, PROJET vaut {locale!r} : il doit valoir "
        "dsoxlab.",
    )
    assert vue == "dsoxlab", message(
        en="PROJET is set but a program started afterwards does not receive it: "
        "the variable is not published to child processes.",
        fr="PROJET est définie, mais un programme lancé ensuite ne la reçoit "
        "pas : la variable n'est pas publiée aux processus enfants.",
    )


def test_editor_exporte() -> None:
    """EDITOR vaut vim et un processus enfant la reçoit."""
    vue = _vue_par_un_enfant("EDITOR")
    locale = _sourcer('printf "%s" "$EDITOR"')
    assert locale == "vim", message(
        en=f"After sourcing env.sh, EDITOR is {locale!r}: it must be vim.",
        fr=f"Après le source d'env.sh, EDITOR vaut {locale!r} : il doit valoir "
        "vim.",
    )
    assert vue == "vim", message(
        en="EDITOR is set but a program started afterwards does not receive it: "
        "the variable is not published to child processes.",
        fr="EDITOR est définie, mais un programme lancé ensuite ne la reçoit "
        "pas : la variable n'est pas publiée aux processus enfants.",
    )


def test_greeting_valeur() -> None:
    """GREETING vaut « Bienvenue sur dsoxlab » et un processus enfant la reçoit."""
    vue = _vue_par_un_enfant("GREETING")
    assert vue == "Bienvenue sur dsoxlab", message(
        en=f"After sourcing env.sh, a child process sees GREETING={vue!r}: it "
        "must receive « Bienvenue sur dsoxlab ».",
        fr=f"Après le source d'env.sh, un processus enfant voit GREETING={vue!r} : "
        "il doit recevoir « Bienvenue sur dsoxlab ».",
    )


def test_greeting_construit_sur_projet(tmp_path: pathlib.Path) -> None:
    """Si PROJET change dans env.sh, GREETING suit : il est construit sur $PROJET."""
    _present()
    texte = ENV.read_text(encoding="utf-8")
    modifie, n = re.subn(r"(PROJET=[\"']?)dsoxlab", rf"\g<1>{SENTINELLE}", texte)
    assert n >= 1, message(
        en="env.sh does not set PROJET to dsoxlab on a line of its own.",
        fr="env.sh ne donne pas à PROJET la valeur dsoxlab sur une ligne à part.",
    )
    copie = tmp_path / "env-modifie.sh"
    copie.write_text(modifie, encoding="utf-8")
    vue = _sourcer('printf "%s" "$GREETING"', fichier=str(copie))
    assert vue == f"Bienvenue sur {SENTINELLE}", message(
        en="GREETING does not follow PROJET: with another project name, it still "
        f"reads {vue!r}. Build GREETING from the PROJET variable instead of "
        "writing the name by hand.",
        fr="GREETING ne suit pas PROJET : avec un autre nom de projet, il vaut "
        f"toujours {vue!r}. Construisez GREETING à partir de la variable PROJET "
        "au lieu d'écrire le nom à la main.",
    )


def test_path_commence_par_bin() -> None:
    """Après le source, la première entrée de PATH est <dossier de travail>/bin."""
    premiere = _sourcer('printf "%s" "${PATH%%:*}"')
    attendu = str(WORK.resolve() / "bin")
    assert premiere == attendu, message(
        en=f"After sourcing env.sh, the first entry of PATH is {premiere!r}. It must "
        "be the bin folder of the directory you source the file from, placed "
        "before the system folders, which must stay.",
        fr=f"Après le source d'env.sh, la première entrée de PATH est {premiere!r}. "
        "Ce doit être le dossier bin du dossier depuis lequel on source le "
        "fichier, placé avant les dossiers du système, qui doivent rester.",
    )
    reste = _sourcer('printf "%s" "$PATH"').split(":")[1:]
    assert "/usr/bin" in reste, message(
        en="PATH lost the system folders: the existing PATH must be kept after "
        "the bin folder.",
        fr="PATH a perdu les dossiers du système : l'ancien PATH doit être gardé "
        "après le dossier bin.",
    )
