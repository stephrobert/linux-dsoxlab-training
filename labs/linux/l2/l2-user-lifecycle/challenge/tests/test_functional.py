"""Tests pytest+testinfra : l2-user-lifecycle.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` du formateur sur la VM avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1) pour tester le travail
de l'apprenant.

Trois moments de la vie d'un compte, lus dans l'état réel de la machine
(`getent`, `id`, /etc/shadow) :
- arrivée : alice, UID 1500, /home/alice, /bin/bash, primaire staff,
  secondaire developers ;
- mutation : marc rejoint developers SANS perdre projets ni audit, le piège de
  `usermod -G` sans `-a` ;
- départ : paul ne peut plus se connecter, mais son dossier et son rapport
  restent.

Mesuré sur AlmaLinux 10 (shadow-utils 4.15). Les messages ne donnent pas la
commande.
"""
from __future__ import annotations

import time

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
RAPPORT = "/home/paul/rapport-annuel.txt"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _groupes(host, compte: str) -> set[str]:
    res = host.run("id -nG %s", compte)
    return set(res.stdout.split()) if res.rc == 0 else set()


def _shadow(host, compte: str) -> list[str]:
    return host.run("sudo getent shadow %s", compte).stdout.strip().split(":")


def test_alice_existe_avec_son_uid_son_dossier_et_son_shell(host):
    alice = host.user("alice")
    assert alice.exists, message(
        en="The `alice` account does not exist.",
        fr="Le compte `alice` n'existe pas.",
    )
    assert alice.uid == 1500, message(
        en=f"`alice` has UID {alice.uid}, not 1500.",
        fr=f"`alice` a l'UID {alice.uid}, pas 1500.",
    )
    assert alice.home == "/home/alice" and alice.shell == "/bin/bash", message(
        en=f"`alice` has home {alice.home} and shell {alice.shell}; expected "
        "/home/alice and /bin/bash.",
        fr=f"`alice` a pour dossier {alice.home} et pour shell {alice.shell} ; "
        "attendus : /home/alice et /bin/bash.",
    )
    dossier = host.file("/home/alice")
    assert dossier.is_directory and dossier.user == "alice", message(
        en="/home/alice does not exist, or does not belong to `alice`.",
        fr="/home/alice n'existe pas, ou n'appartient pas à `alice`.",
    )


def test_alice_a_staff_pour_groupe_primaire(host):
    alice = host.user("alice")
    assert alice.exists and alice.group == "staff", message(
        en=f"The primary group of `alice` is {alice.group if alice.exists else 'none'}, "
        "not `staff`.",
        fr=f"Le groupe primaire de `alice` est {alice.group if alice.exists else 'aucun'}, "
        "pas `staff`.",
    )


def test_alice_est_dans_developers(host):
    assert "developers" in _groupes(host, "alice"), message(
        en="`alice` is not a member of `developers`.",
        fr="`alice` n'est pas membre de `developers`.",
    )


def test_marc_rejoint_developers_sans_perdre_ses_groupes(host):
    groupes = _groupes(host, "marc")
    assert "developers" in groupes, message(
        en="`marc` is not a member of `developers`.",
        fr="`marc` n'est pas membre de `developers`.",
    )
    perdus = {"projets", "audit"} - groupes
    assert not perdus, message(
        en=f"`marc` joined `developers` but lost {', '.join(sorted(perdus))}: his "
        "supplementary groups were replaced instead of extended.",
        fr=f"`marc` a rejoint `developers` mais a perdu {', '.join(sorted(perdus))} : "
        "ses groupes secondaires ont été remplacés au lieu d'être complétés.",
    )


def test_paul_ne_peut_plus_se_connecter(host):
    champs = _shadow(host, "paul")
    assert len(champs) >= 8, message(
        en="The `paul` account no longer exists: it had to be disabled, not deleted.",
        fr="Le compte `paul` n'existe plus : il fallait le désactiver, pas le supprimer.",
    )
    assert champs[1].startswith("!"), message(
        en="The password of `paul` is not locked.",
        fr="Le mot de passe de `paul` n'est pas verrouillé.",
    )
    aujourd_hui = int(time.time() // 86400)
    assert champs[7] != "" and int(champs[7]) <= aujourd_hui, message(
        en="The `paul` account has no expiry date in the past: it could still be used "
        "with an SSH key.",
        fr="Le compte `paul` n'a pas de date d'expiration passée : il resterait "
        "utilisable avec une clé SSH.",
    )
    assert host.user("paul").shell in ("/sbin/nologin", "/usr/sbin/nologin"), message(
        en=f"`paul` still has an interactive shell ({host.user('paul').shell}).",
        fr=f"`paul` a encore un shell interactif ({host.user('paul').shell}).",
    )


@pytest.mark.garde_fou
def test_le_rapport_de_paul_est_conserve(host):
    # Le dossier de paul est en 0700 : seul root le traverse.
    proprietaire = host.run("sudo stat -c %%U %s", RAPPORT)
    assert proprietaire.rc == 0 and proprietaire.stdout.strip() == "paul", message(
        en=f"{RAPPORT} is gone, or no longer belongs to `paul`: his files had to be kept.",
        fr=f"{RAPPORT} a disparu, ou n'appartient plus à `paul` : ses fichiers "
        "devaient être conservés.",
    )
