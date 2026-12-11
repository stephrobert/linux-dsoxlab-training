"""test_functional.py : l1-ssl-certificates

Prouve l'ÉTAT des quatre fichiers de diagnostic : chacun se compare EXACTEMENT
à la sortie d'openssl sur le certificat de DÉPART (fixtures/serveur.crt),
lancé sur la même machine que l'apprenant. Le format de la sortie change avec
la version d'OpenSSL (« C = FR » en 3.0, « C=FR » en 3.5) : la comparaison se
fait donc avec l'openssl local, jamais avec un texte figé. L'empreinte, qui
ne dépend pas de la version, est en plus écrite en dur.

Le serveur.crt du dossier de travail n'est jamais lu : un certificat remplacé
ne fait pas passer le lab. Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import pathlib
import shutil
import subprocess

from conftest import message

WORK = pathlib.Path(".")
DEPART = pathlib.Path(__file__).resolve().parents[2] / "fixtures" / "serveur.crt"
EMPREINTE = (
    "7E:49:9A:A1:B9:8C:F5:A2:EA:51:9F:15:EA:D5:68:39:"
    "24:58:89:CE:3F:3A:99:04:F0:84:DF:BB:01:AC:3F:FB"
)


def _openssl(*options: str) -> list[str]:
    assert shutil.which("openssl"), message(
        en="openssl is not installed on this machine: install it first.",
        fr="openssl n'est pas installé sur cette machine : installez-le d'abord.",
    )
    res = subprocess.run(
        ["openssl", "x509", "-in", str(DEPART), "-noout", *options],
        capture_output=True, text=True, timeout=15, check=True,
    )
    return [ligne.strip() for ligne in res.stdout.splitlines() if ligne.strip()]


def _lire(nom: str) -> list[str]:
    chemin = WORK / nom
    assert chemin.is_file(), message(
        en=f"{nom} is missing from the lab's work folder.",
        fr=f"{nom} est absent du dossier de travail du lab.",
    )
    lignes = [ligne.strip() for ligne in chemin.read_text(encoding="utf-8").splitlines() if ligne.strip()]
    assert lignes, message(
        en=f"{nom} is empty: the command that should fill it failed, or wrote "
        "nothing. Run it again and read its message.",
        fr=f"{nom} est vide : la commande qui devait le remplir a échoué, ou n'a "
        "rien écrit. Relancez-la et lisez son message.",
    )
    return lignes


def test_sujet() -> None:
    """sujet.txt = la ligne subject= d'openssl pour serveur.crt."""
    obtenu = _lire("sujet.txt")
    assert obtenu == _openssl("-subject"), message(
        en="sujet.txt does not hold exactly what openssl prints for the subject "
        "of serveur.crt: one line, which starts with subject=, and nothing "
        "else. The encoded block must not be there.",
        fr="sujet.txt ne contient pas exactement ce qu'openssl affiche pour le "
        "sujet de serveur.crt : une ligne, qui commence par subject=, et rien "
        "d'autre. Le bloc codé ne doit pas y figurer.",
    )


def test_dates() -> None:
    """dates.txt = les lignes notBefore= et notAfter= d'openssl pour serveur.crt."""
    obtenu = _lire("dates.txt")
    assert obtenu == _openssl("-dates"), message(
        en="dates.txt does not hold exactly the two validity lines openssl "
        "prints for serveur.crt, notBefore= then notAfter=, and nothing else.",
        fr="dates.txt ne contient pas exactement les deux lignes de validité "
        "qu'openssl affiche pour serveur.crt, notBefore= puis notAfter=, et "
        "rien d'autre.",
    )


def test_empreinte() -> None:
    """empreinte.txt = l'empreinte SHA-256 de serveur.crt."""
    obtenu = _lire("empreinte.txt")
    attendu = _openssl("-fingerprint", "-sha256")
    assert attendu and attendu[0].endswith(EMPREINTE), "la fixture serveur.crt a changé"
    assert len(obtenu) == 1 and obtenu[0].upper().endswith("=" + EMPREINTE), message(
        en="empreinte.txt does not hold the SHA-256 fingerprint of serveur.crt, "
        "alone on its line. Another algorithm, or another certificate, gives "
        "another fingerprint.",
        fr="empreinte.txt ne contient pas l'empreinte SHA-256 de serveur.crt, "
        "seule sur sa ligne. Un autre algorithme, ou un autre certificat, donne "
        "une autre empreinte.",
    )


def test_cle_publique() -> None:
    """cle-publique.pem = la clé publique PEM de serveur.crt, et rien d'autre."""
    obtenu = _lire("cle-publique.pem")
    assert obtenu == _openssl("-pubkey"), message(
        en="cle-publique.pem does not hold exactly the public key of serveur.crt: "
        "one block between BEGIN PUBLIC KEY and END PUBLIC KEY, without the "
        "certificate block.",
        fr="cle-publique.pem ne contient pas exactement la clé publique de "
        "serveur.crt : un bloc entre BEGIN PUBLIC KEY et END PUBLIC KEY, sans "
        "le bloc du certificat.",
    )
