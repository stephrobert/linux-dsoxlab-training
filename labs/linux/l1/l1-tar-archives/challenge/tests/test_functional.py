"""test_functional.py : l1-tar-archives

À partir de `rapport.txt`, `config.yaml` et `notes.txt` (copiés par
`dsoxlab run`), l'apprenant produit avec tar :
  - docs.tar.gz         : archive gzip des trois fichiers           (tar czf)
  - liste.txt           : le listing de cette archive               (tar tf >)
  - extrait/rapport.txt : ce seul membre, extrait dans extrait/     (tar xzf -C)
  - docs.tar.xz         : archive xz des trois fichiers             (tar cJf)
et les trois fichiers de départ restent intacts. Les archives s'ouvrent avec
le module tarfile ; la compression se lit dans les premiers octets. Les
contenus se comparent aux fichiers de DÉPART (fixtures/). Les messages ne
donnent pas la commande.
"""
from __future__ import annotations

import pathlib
import tarfile

from conftest import message

WORK = pathlib.Path(".")
FIXTURES = pathlib.Path(__file__).resolve().parents[2] / "fixtures"
SOURCES = ("rapport.txt", "config.yaml", "notes.txt")

GZIP = b"\x1f\x8b"
XZ = b"\xfd7zXZ\x00"


def _depart(nom: str) -> bytes:
    return (FIXTURES / nom).read_bytes()


def _archive(nom: str, signature: bytes, compresseur: str) -> None:
    """Vérifie qu'une archive existe, est compressée comme annoncé, et contient
    exactement les trois fichiers sous leur nom, avec leur contenu de départ."""
    chemin = WORK / nom
    assert chemin.is_file(), message(
        en=f"{nom} is missing from the lab's work folder.",
        fr=f"{nom} est absent du dossier de travail du lab.",
    )
    assert chemin.stat().st_size > 0, message(
        en=f"{nom} is empty: tar stopped before writing it. Check that {compresseur} "
        "is installed, then create the archive again.",
        fr=f"{nom} est vide : tar s'est arrêté avant de l'écrire. Vérifiez que "
        f"{compresseur} est installé, puis recréez l'archive.",
    )
    assert chemin.read_bytes()[: len(signature)] == signature, message(
        en=f"{nom} is not compressed with {compresseur}: its name says so, but tar "
        "does not look at the name. Give tar the letter of that compressor.",
        fr=f"{nom} n'est pas compressé avec {compresseur} : son nom le dit, mais "
        "tar ne regarde pas le nom. Donnez à tar la lettre de ce compresseur.",
    )
    with tarfile.open(chemin) as archive:
        membres = {m.name: m for m in archive.getmembers() if m.isfile()}
        mal_nommes = sorted(n for n in membres if n not in SOURCES and pathlib.PurePath(n).name in SOURCES)
        assert not mal_nommes, message(
            en=f"{nom} stores its files under a path ({mal_nommes[0] if mal_nommes else ''}): "
            "create the archive from the lab's work folder, naming the files "
            "without a folder in front.",
            fr=f"{nom} range ses fichiers sous un chemin ({mal_nommes[0] if mal_nommes else ''}) : "
            "créez l'archive depuis le dossier de travail du lab, en nommant les "
            "fichiers sans dossier devant.",
        )
        assert set(membres) == set(SOURCES), message(
            en=f"{nom} must hold exactly the three starting files, and nothing else.",
            fr=f"{nom} doit contenir exactement les trois fichiers de départ, et rien "
            "d'autre.",
        )
        for source in SOURCES:
            fichier = archive.extractfile(membres[source])
            assert fichier is not None and fichier.read() == _depart(source), message(
                en=f"In {nom}, {source} differs from the starting file.",
                fr=f"Dans {nom}, {source} diffère du fichier de départ.",
            )


def _source_intacte() -> None:
    """Les trois fichiers de départ sont toujours là, inchangés."""
    for source in SOURCES:
        chemin = WORK / source
        assert chemin.is_file() and chemin.read_bytes() == _depart(source), message(
            en=f"{source} is gone or has changed. `dsoxlab reset l1-tar-archives` "
            "gives the starting files back.",
            fr=f"{source} a disparu ou a changé. `dsoxlab reset l1-tar-archives` "
            "vous rend les fichiers de départ.",
        )


def test_archive_gzip() -> None:
    """docs.tar.gz : vraie archive gzip des trois fichiers."""
    _source_intacte()
    _archive("docs.tar.gz", GZIP, "gzip")


def test_liste_correspond_a_l_archive() -> None:
    """liste.txt : le listing de docs.tar.gz, forme courte ou détaillée."""
    _source_intacte()
    chemin = WORK / "liste.txt"
    assert chemin.is_file(), message(
        en="liste.txt is missing from the lab's work folder.",
        fr="liste.txt est absent du dossier de travail du lab.",
    )
    archive = WORK / "docs.tar.gz"
    assert archive.is_file() and tarfile.is_tarfile(archive), message(
        en="liste.txt lists docs.tar.gz, which is missing or unreadable: create the "
        "archive first.",
        fr="liste.txt liste docs.tar.gz, absent ou illisible : créez d'abord "
        "l'archive.",
    )
    with tarfile.open(archive) as tar:
        membres = {m.name.rstrip("/") for m in tar.getmembers()}
    # La forme détaillée finit par le nom du membre, après droits, taille et date.
    lus = {ligne.split()[-1].rstrip("/") for ligne in chemin.read_text(encoding="utf-8").splitlines() if ligne.strip()}
    assert lus == membres, message(
        en="liste.txt does not match the members of docs.tar.gz: it must be the "
        "listing tar prints for that archive, with nothing added or removed.",
        fr="liste.txt ne correspond pas aux membres de docs.tar.gz : ce doit être "
        "le listing que tar affiche pour cette archive, sans ajout ni retrait.",
    )


def test_extraction_selective() -> None:
    """extrait/rapport.txt seul, identique au rapport.txt de départ."""
    _source_intacte()
    extrait = WORK / "extrait"
    assert extrait.is_dir(), message(
        en="The extrait folder is missing from the lab's work folder.",
        fr="Le dossier extrait est absent du dossier de travail du lab.",
    )
    present = sorted(p.relative_to(extrait).as_posix() for p in extrait.rglob("*") if p.is_file())
    assert present == ["rapport.txt"], message(
        en="extrait must hold rapport.txt alone, directly inside it: extract only "
        "that member of docs.tar.gz, into extrait.",
        fr="extrait doit contenir rapport.txt seul, directement dedans : "
        "extrayez seulement ce membre de docs.tar.gz, dans extrait.",
    )
    assert (extrait / "rapport.txt").read_bytes() == _depart("rapport.txt"), message(
        en="extrait/rapport.txt differs from the starting rapport.txt.",
        fr="extrait/rapport.txt diffère du rapport.txt de départ.",
    )


def test_archive_xz() -> None:
    """docs.tar.xz : vraie archive xz des trois fichiers."""
    _source_intacte()
    _archive("docs.tar.xz", XZ, "xz")
