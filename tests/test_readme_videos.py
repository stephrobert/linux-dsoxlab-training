"""Le README du catalogue cite la vidéo d'un lab quand elle existe.

Règle posée le 2026-12-26 : le tableau des labs des deux README pointe vers la
vidéo du lab, s'il en a une, sur la ligne qui porte son identifiant. Le tableau
est généré par `scripts/gen_catalog.py`, et un hook refuse un README retouché
à la main : le lien part donc de `videos.yml`, que le générateur lit.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE / "scripts"))
gen_catalog = importlib.import_module("gen_catalog")

URL = "https://youtu.be/exemple"
LAB = {"id": "l1-exemple", "doc_url": "https://www.stephane-robert.info/docs/x/"}


@pytest.mark.parametrize(("lang", "libelle"), [("fr", "vidéo"), ("en", "video")])
def test_lab_avec_video(lang: str, libelle: str) -> None:
    cellule = gen_catalog._guide_cell(LAB, lang, {"l1-exemple": URL})
    assert cellule.endswith(f" · [{libelle}]({URL})")
    assert cellule.startswith("[guide")


def test_lab_sans_video() -> None:
    assert "youtu" not in gen_catalog._guide_cell(LAB, "fr", {"autre": URL})


def test_lab_sans_guide_avec_video() -> None:
    lab = {"id": "l1-exemple"}
    assert gen_catalog._guide_cell(lab, "fr", {"l1-exemple": URL}) == f"[vidéo]({URL})"


def test_videos_absent(tmp_path: Path) -> None:
    assert gen_catalog.charger_videos(tmp_path / "videos.yml") == {}


def test_videos_lu(tmp_path: Path) -> None:
    fichier = tmp_path / "videos.yml"
    fichier.write_text(f"l1-exemple: {URL}\n", encoding="utf-8")
    assert gen_catalog.charger_videos(fichier) == {"l1-exemple": URL}


def test_video_qui_n_est_pas_une_url(tmp_path: Path) -> None:
    fichier = tmp_path / "videos.yml"
    fichier.write_text("l1-exemple: bientôt\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        gen_catalog.charger_videos(fichier)


def test_video_d_un_lab_inconnu() -> None:
    """Un identifiant mal tapé ne doit pas disparaître en silence."""
    with pytest.raises(SystemExit):
        gen_catalog.verifier_videos({"l1-exempel": URL}, {"l1-exemple"})
