"""test_functional.py — l1-paths-absolute-relative
Validates: both copies exist + 5 path puzzles solved correctly.
Total: 100 points (8 tests).
"""
import pathlib
import re

import pytest

from conftest import message

WORK = pathlib.Path(".")
PLACEHOLDER = "<value>"

ABSOLUTE_COPY = WORK / "backup" / "absolute" / "source.txt"
RELATIVE_COPY = WORK / "backup" / "relative" / "source.txt"
PUZZLES_FILE = WORK / "puzzles.txt"

# Les 5 énigmes : départ, arrivée, plus court chemin relatif.
PUZZLES = [
    ("/home/bob/projects/web/", "/home/bob/projects/docs/index.html", "../docs/index.html"),
    ("/var/log/nginx/", "/var/log/syslog", "../syslog"),
    ("/home/alice/scripts/", "/home/alice/data/2024/report.csv", "../data/2024/report.csv"),
    ("/etc/ssl/certs/", "/etc/nginx/nginx.conf", "../../nginx/nginx.conf"),
    ("/home/bob/", "/home/bob/projects/web/index.html", "projects/web/index.html"),
]


def read_puzzles():
    return PUZZLES_FILE.read_text(encoding="utf-8")


def get_answers(text: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^ANSWER:\s*(.+)$", text, re.MULTILINE)]


def normaliser(reponse: str) -> str:
    """Retire les `./` de tête : `./../docs` et `../docs` désignent le même fichier."""
    while reponse.startswith("./"):
        reponse = reponse[2:]
    return reponse


# ── T1 — Absolute copy exists (15 pts) ───────────────────────────────────────
@pytest.mark.points(15)
def test_absolute_copy_exists():
    """backup/absolute/source.txt must exist"""
    assert ABSOLUTE_COPY.exists(), (
        message(
            en=f"{ABSOLUTE_COPY} not found: copy source.txt using an absolute path",
            fr=f"{ABSOLUTE_COPY} est introuvable : copie source.txt avec un chemin absolu",
        )
    )


# ── T2 — Relative copy exists (15 pts) ───────────────────────────────────────
@pytest.mark.points(15)
def test_relative_copy_exists():
    """backup/relative/source.txt must exist"""
    assert RELATIVE_COPY.exists(), (
        message(
            en=f"{RELATIVE_COPY} not found: copy source.txt using a relative path",
            fr=f"{RELATIVE_COPY} est introuvable : copie source.txt avec un chemin relatif",
        )
    )


# ── T3 — puzzles.txt exists (5 pts) ──────────────────────────────────────────
# ── T4 — No placeholder (5 pts) ──────────────────────────────────────────────
@pytest.mark.points(5)
def test_no_placeholder():
    assert PLACEHOLDER not in read_puzzles(), message(
        en=f"puzzles.txt still contains {PLACEHOLDER}",
        fr=f"puzzles.txt contient encore {PLACEHOLDER}",
    )


# ── T5-T9 — Puzzle answers correct (12 pts each = 60 pts) ────────────────────
@pytest.mark.points(12)
@pytest.mark.parametrize(
    "idx,depart,arrivee,attendu",
    [(i, *p) for i, p in enumerate(PUZZLES, start=1)],
    ids=[f"puzzle_{i}" for i in range(1, 6)],
)
def test_puzzle_answer(idx: int, depart: str, arrivee: str, attendu: str):
    """Each puzzle answer must be the shortest relative path (a leading ./ is accepted)."""
    answers = get_answers(read_puzzles())
    assert len(answers) >= idx, message(
        en=f"Answer to puzzle {idx} not found",
        fr=f"La réponse à l'énigme {idx} est introuvable",
    )
    answer = answers[idx - 1]
    assert not answer.startswith("/"), message(
        en=f"Puzzle {idx}: '{answer}' is an absolute path. Write the path from {depart}.",
        fr=f"Énigme {idx} : « {answer} » est un chemin absolu. Écris le chemin depuis {depart}.",
    )
    # Le message ne donne jamais la réponse attendue : il rappelle le trajet.
    assert normaliser(answer).lower() == attendu.lower(), message(
        en=f"Puzzle {idx}: '{answer}' does not lead from {depart} to {arrivee} "
        "by the shortest relative path.",
        fr=f"Énigme {idx} : « {answer} » ne mène pas de {depart} à {arrivee} "
        "par le plus court chemin relatif.",
    )
