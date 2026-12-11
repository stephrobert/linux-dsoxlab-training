"""test_functional.py : l1-git-basics

Prouve l'ÉTAT du dépôt Git réel : on interroge le dépôt avec git lui-même
(log, ls-files, branch, status). Taper les commandes sans obtenir l'état
attendu (rien commité, aucune branche) échoue.

Point de départ : un dossier de travail vide. L'apprenant y crée le dépôt
`monprojet/`. Ce dossier de travail vit souvent dans le clone du catalogue,
lui-même un dépôt Git : chaque test exige donc `monprojet/.git`, et git est
empêché de remonter au-dessus de `monprojet` (GIT_CEILING_DIRECTORIES), sans
quoi il répondrait avec l'historique du catalogue. La branche principale peut
s'appeler master ou main. Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import os
import pathlib
import subprocess

from conftest import message

WORK = pathlib.Path(".")
REPO = WORK / "monprojet"


def _depot() -> None:
    assert (REPO / ".git").is_dir(), message(
        en="monprojet is not a Git repository: the monprojet folder must exist "
        "directly in the lab's work folder, and be turned into a repository.",
        fr="monprojet n'est pas un dépôt Git : le dossier monprojet doit exister "
        "directement dans le dossier de travail du lab, et être transformé en "
        "dépôt.",
    )


def _git(*args: str) -> subprocess.CompletedProcess[str]:
    _depot()
    env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(WORK.resolve()), LC_ALL="C")
    return subprocess.run(
        ["git", "-C", str(REPO), *args],
        capture_output=True, text=True, timeout=15, check=False, env=env,
    )


def test_depot_initialise() -> None:
    """monprojet/ est un dépôt Git."""
    _depot()


def test_au_moins_deux_commits() -> None:
    """Le dépôt porte au moins deux commits."""
    res = _git("log", "--oneline")
    commits = [ligne for ligne in res.stdout.splitlines() if ligne.strip()] if res.returncode == 0 else []
    assert len(commits) >= 2, message(
        en=f"The monprojet repository has {len(commits)} commit(s): it needs at "
        "least two.",
        fr=f"Le dépôt monprojet compte {len(commits)} commit(s) : il en faut au "
        "moins deux.",
    )


def test_fichiers_suivis() -> None:
    """README.md et app.sh sont suivis par Git."""
    suivis = set(_git("ls-files").stdout.split())
    manquants = [nom for nom in ("README.md", "app.sh") if nom not in suivis]
    assert not manquants, message(
        en="These files are not tracked by Git in monprojet: "
        + ", ".join(manquants) + ". A file on disk is not tracked until it has "
        "been committed.",
        fr="Ces fichiers ne sont pas suivis par Git dans monprojet : "
        + ", ".join(manquants) + ". Un fichier présent sur le disque n'est suivi "
        "qu'une fois commité.",
    )


def test_branche_feature() -> None:
    """Une branche feature existe."""
    branches = _git("branch", "--format=%(refname:short)").stdout.split()
    assert "feature" in branches, message(
        en="The monprojet repository has no branch named feature. A repository "
        "without any commit cannot hold a branch.",
        fr="Le dépôt monprojet n'a pas de branche nommée feature. Un dépôt sans "
        "aucun commit ne peut pas porter de branche.",
    )


def test_arbre_propre() -> None:
    """Tout est commité : git status ne signale rien en attente."""
    statut = _git("status", "--porcelain")
    en_attente = [ligne for ligne in statut.stdout.splitlines() if ligne.strip()]
    assert statut.returncode == 0 and not en_attente, message(
        en=f"monprojet still has {len(en_attente)} pending change(s): new, "
        "changed or not yet committed files. `git status` lists them.",
        fr=f"monprojet a encore {len(en_attente)} changement(s) en attente : "
        "fichiers nouveaux, modifiés ou pas encore commités. `git status` les "
        "liste.",
    )
