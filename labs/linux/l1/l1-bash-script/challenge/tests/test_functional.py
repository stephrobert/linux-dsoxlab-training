"""test_functional.py : l1-bash-script

Prouve le COMPORTEMENT du script exécuté, pas son texte : on lance
`./rapport.sh <fichier>` (ce qui exige un shebang et le bit exécutable), on lit
sa sortie et son code de retour, puis on le rejoue sur un fichier tout-up
généré à la volée, pour prouver que le comptage et la condition dépendent du
fichier reçu.

Le fichier d'état passé au script est celui de DÉPART (fixtures/serveurs.txt) :
les attendus s'y calculent. Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import pathlib
import stat
import subprocess

from conftest import message

WORK = pathlib.Path(".")
SCRIPT = WORK / "rapport.sh"
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "serveurs.txt"


def _attendu(chemin: pathlib.Path) -> tuple[int, int]:
    etats = [ligne.split()[1] for ligne in chemin.read_text(encoding="utf-8").splitlines() if ligne.strip()]
    return etats.count("up"), etats.count("down")


def _present() -> None:
    assert SCRIPT.is_file(), message(
        en="rapport.sh is missing from the lab's work folder.",
        fr="rapport.sh est absent du dossier de travail du lab.",
    )


def _lancer(fichier: pathlib.Path) -> subprocess.CompletedProcess[str]:
    _present()
    try:
        return subprocess.run(
            ["./rapport.sh", str(fichier)],
            capture_output=True, text=True, timeout=15, check=False,
        )
    except PermissionError:
        raise AssertionError(message(
            en="rapport.sh cannot be run: it is not executable.",
            fr="rapport.sh ne peut pas être lancé : il n'est pas exécutable.",
        )) from None
    except OSError:
        raise AssertionError(message(
            en="rapport.sh cannot be run: its first line does not name the "
            "program that must read it.",
            fr="rapport.sh ne peut pas être lancé : sa première ligne ne nomme "
            "pas le programme qui doit le lire.",
        )) from None


def _comptes(res: subprocess.CompletedProcess[str]) -> tuple[int, int]:
    lignes = [ligne.strip() for ligne in res.stdout.splitlines() if ligne.strip()]
    forme = (
        len(lignes) == 2
        and lignes[0].startswith("UP=") and lignes[0][3:].isdigit()
        and lignes[1].startswith("DOWN=") and lignes[1][5:].isdigit()
    )
    assert forme, message(
        en="rapport.sh must print exactly two lines, UP=<n> then DOWN=<n>, "
        f"and nothing else. It printed {len(lignes)} line(s).",
        fr="rapport.sh doit afficher exactement deux lignes, UP=<n> puis "
        f"DOWN=<n>, et rien d'autre. Il a affiché {len(lignes)} ligne(s).",
    )
    return int(lignes[0][3:]), int(lignes[1][5:])


def test_shebang() -> None:
    """rapport.sh commence par un shebang."""
    _present()
    premiere = SCRIPT.read_text(encoding="utf-8").splitlines()[:1]
    assert premiere and premiere[0].startswith("#!"), message(
        en="The first line of rapport.sh must say which program reads the "
        "script: it starts with #!.",
        fr="La première ligne de rapport.sh doit dire quel programme lit le "
        "script : elle commence par #!.",
    )


def test_executable() -> None:
    """rapport.sh porte le bit exécutable pour son propriétaire."""
    _present()
    assert stat.S_IMODE(SCRIPT.stat().st_mode) & 0o100, message(
        en="rapport.sh is not executable for you: ./rapport.sh would be refused.",
        fr="rapport.sh n'est pas exécutable pour vous : ./rapport.sh serait "
        "refusé.",
    )


def test_comptes_en_deux_lignes() -> None:
    """Sur le fichier de départ : les bons comptes, en exactement deux lignes."""
    up, down = _comptes(_lancer(DEPART))
    attendu_up, attendu_down = _attendu(DEPART)
    assert (up, down) == (attendu_up, attendu_down), message(
        en=f"On serveurs.txt, rapport.sh prints UP={up} DOWN={down}: the counts "
        "do not match the file. Count the up and the down lines again by hand.",
        fr=f"Sur serveurs.txt, rapport.sh affiche UP={up} DOWN={down} : les "
        "comptes ne correspondent pas au fichier. Recomptez à la main les "
        "lignes up et down.",
    )


def test_code_non_nul_si_down() -> None:
    """Sur le fichier de départ, qui contient des down : code de retour non nul."""
    res = _lancer(DEPART)
    assert res.returncode != 0, message(
        en="On serveurs.txt, which has down hosts, rapport.sh exits with code 0. "
        "It must exit with an error code when at least one host is down.",
        fr="Sur serveurs.txt, qui contient des hôtes down, rapport.sh sort avec "
        "le code 0. Il doit sortir en erreur quand au moins un hôte est down.",
    )


def test_tout_up(tmp_path: pathlib.Path) -> None:
    """Sur un fichier sans down : DOWN=0 et code de retour 0."""
    fichier = tmp_path / "tout-up.txt"
    fichier.write_text("alpha up\nbeta up\ngamma up\n", encoding="utf-8")
    up, down = _comptes(_lancer(fichier))
    assert (up, down) == (3, 0), message(
        en=f"On another file, with three up hosts, rapport.sh prints UP={up} "
        f"DOWN={down}: it must read the file it receives as first argument.",
        fr=f"Sur un autre fichier, avec trois hôtes up, rapport.sh affiche "
        f"UP={up} DOWN={down} : il doit lire le fichier reçu en premier "
        "argument.",
    )
    res = _lancer(fichier)
    assert res.returncode == 0, message(
        en="On a file without any down host, rapport.sh exits with an error. "
        "The exit code must depend on the real count, not be written in advance.",
        fr="Sur un fichier sans hôte down, rapport.sh sort en erreur. Le code de "
        "sortie doit dépendre du vrai comptage, pas être écrit d'avance.",
    )
