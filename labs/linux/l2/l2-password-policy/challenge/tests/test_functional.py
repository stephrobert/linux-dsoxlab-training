"""Tests pytest+testinfra : l2-password-policy.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'EFFET, pas le texte des fichiers :
- les durées de bob sont lues dans /etc/shadow ;
- le défaut système se lit sur un compte sonde créé puis retiré par le test :
  c'est ce que reçoit vraiment un nouveau compte ;
- la longueur minimale se mesure en soumettant à `pwscore` un mot de passe
  solide de 11 caractères. Une valeur posée dans un fragment de
  pwquality.conf.d, alors que le fichier principal garde la sienne, ne passe
  donc pas : c'est le fichier principal qui l'emporte (mesuré sur AlmaLinux 10,
  libpwquality 1.4.5).

Les messages ne donnent pas la commande.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
SONDE = "sonde-politique"
# 11 caractères, quatre classes : seul le critère de longueur peut le refuser.
ONZE = "Kx9#mQ2!vLp"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _duree(host, compte: str, champ: int) -> str:
    """Champ de /etc/shadow : 3 = âge minimal, 4 = âge maximal, 5 = avertissement."""
    champs = host.run("sudo getent shadow %s", compte).stdout.strip().split(":")
    return champs[champ] if len(champs) > champ else ""


def test_age_maximal_de_bob(host):
    valeur = _duree(host, "bob", 4)
    assert valeur == "60", message(
        en=f"The password of `bob` must be changed at most every 60 days; seen: {valeur}.",
        fr=f"Le mot de passe de `bob` doit changer au plus tous les 60 jours ; vu : {valeur}.",
    )


def test_age_minimal_de_bob(host):
    valeur = _duree(host, "bob", 3)
    assert valeur == "7", message(
        en=f"`bob` must keep a new password at least 7 days; seen: {valeur}.",
        fr=f"`bob` doit garder un nouveau mot de passe au moins 7 jours ; vu : {valeur}.",
    )


def test_avertissement_de_bob(host):
    valeur = _duree(host, "bob", 5)
    assert valeur == "7", message(
        en=f"`bob` must be warned 7 days before expiry; seen: {valeur}.",
        fr=f"`bob` doit être prévenu 7 jours avant l'expiration ; vu : {valeur}.",
    )


def test_un_nouveau_compte_recoit_60_jours(host):
    host.run("sudo userdel -r %s", SONDE)
    creation = host.run("sudo useradd -M %s", SONDE)
    try:
        assert creation.rc == 0, f"le correcteur n'a pas pu créer le compte sonde : {creation.stderr}"
        valeur = _duree(host, SONDE, 4)
    finally:
        host.run("sudo userdel %s", SONDE)
    assert valeur == "60", message(
        en=f"A newly created account gets a maximum password age of {valeur} days, "
        "not 60: the system default was not changed.",
        fr=f"Un compte créé maintenant reçoit un âge maximal de {valeur} jours, pas 60 : "
        "le défaut système n'a pas changé.",
    )


def test_un_mot_de_passe_de_11_caracteres_est_refuse(host):
    res = host.run("echo %s | pwscore", ONZE)
    sortie = (res.stdout + res.stderr).strip()
    assert res.rc != 0 and "shorter than" in sortie, message(
        en=f"A strong 11-character password is still accepted (score: {sortie}): the "
        "minimum length that applies is below 12.",
        fr=f"Un mot de passe solide de 11 caractères est encore accepté (score : {sortie}) : "
        "la longueur minimale qui s'applique est inférieure à 12.",
    )
