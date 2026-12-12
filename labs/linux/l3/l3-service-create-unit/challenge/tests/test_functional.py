"""Tests pytest+testinfra — l3-service-create-unit.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'ÉTAT, en quatre faits distincts :
  1. labapp.service tourne, et son processus principal exécute bien
     /usr/local/bin/labapp.sh (pas un autre programme) ;
  2. il est activé au démarrage ;
  3. il se relève seul quand son processus principal est tué : le test le
     tue et attend un nouveau processus principal ;
  4. la machine a redémarré depuis la préparation du lab, et le service a
     tourné pendant ce démarrage (/run est vidé à chaque démarrage).

Chacun échoue sur l'état posé par le setup, qui ne livre que le programme,
sans unité et sans bit d'exécution.
"""
from __future__ import annotations

import time

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
SERVICE = "labapp.service"
PROGRAMME = "/usr/local/bin/labapp.sh"
MARQUEUR = "/run/labapp.status"
BOOT_ID_DU_SETUP = "/var/lib/dsoxlab-l3-service-create-unit.boot_id"
ATTENTE_RELANCE = 20


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _pid_principal(host) -> int:
    valeur = host.run(f"systemctl show -p MainPID --value {SERVICE}").stdout.strip()
    return int(valeur) if valeur.isdigit() else 0


def _ligne_de_commande(host, pid: int) -> str:
    brut = host.run(f"cat /proc/{pid}/cmdline").stdout
    return brut.replace("\x00", " ").strip()


def test_le_service_tourne_et_execute_le_programme(host):
    """labapp.service est actif, et son processus principal est labapp.sh."""
    etat = host.run(f"systemctl is-active {SERVICE}").stdout.strip()
    assert etat == "active", message(
        en=f"On alma-rhcsa-1.lab, {SERVICE} is {etat!r}, not active. "
        "systemctl status and the service journal say why.",
        fr=f"Sur alma-rhcsa-1.lab, {SERVICE} est {etat!r}, pas active. "
        "systemctl status et le journal du service disent pourquoi.",
    )
    pid = _pid_principal(host)
    commande = _ligne_de_commande(host, pid) if pid else ""
    assert PROGRAMME in commande, message(
        en=f"On alma-rhcsa-1.lab, the main process of {SERVICE} runs "
        f"{commande or 'nothing'!r}, not {PROGRAMME}.",
        fr=f"Sur alma-rhcsa-1.lab, le processus principal de {SERVICE} exécute "
        f"{commande or 'rien'!r}, pas {PROGRAMME}.",
    )


def test_le_service_est_active_au_demarrage(host):
    """Le service est rattaché au démarrage de la machine."""
    etat = host.run(f"systemctl is-enabled {SERVICE}").stdout.strip()
    assert etat == "enabled", message(
        en=f"On alma-rhcsa-1.lab, systemctl is-enabled {SERVICE} says {etat!r}: "
        "the service would not come back at the next boot.",
        fr=f"Sur alma-rhcsa-1.lab, systemctl is-enabled {SERVICE} répond {etat!r} : "
        "le service ne reviendrait pas au prochain démarrage.",
    )


def test_le_service_se_releve_apres_un_crash(host):
    """Le test tue le processus principal : systemd doit en relancer un autre."""
    avant = _pid_principal(host)
    assert avant, message(
        en=f"On alma-rhcsa-1.lab, {SERVICE} has no main process: there is "
        "nothing to crash, so nothing proves it would restart.",
        fr=f"Sur alma-rhcsa-1.lab, {SERVICE} n'a pas de processus principal : il n'y "
        "a rien à faire tomber, donc rien ne prouve qu'il se relèverait.",
    )
    host.run(f"kill -KILL {avant}")
    apres = 0
    echeance = time.monotonic() + ATTENTE_RELANCE
    while time.monotonic() < echeance:
        time.sleep(1)
        apres = _pid_principal(host)
        if apres and apres != avant:
            break
    assert apres and apres != avant, message(
        en=f"The check killed the main process of {SERVICE} (PID {avant}), and "
        f"after {ATTENTE_RELANCE} s nothing had replaced it: the service stays down "
        "after a crash. It is stopped now; start it again once fixed.",
        fr=f"La vérification a tué le processus principal de {SERVICE} (PID {avant}), "
        f"et au bout de {ATTENTE_RELANCE} s rien ne l'avait remplacé : le service reste "
        "à terre après un crash. Il est arrêté maintenant ; relancez-le une fois corrigé.",
    )


def test_le_service_a_tourne_depuis_un_redemarrage(host):
    """La machine a redémarré depuis le setup, et le service a tourné depuis."""
    note = host.file(BOOT_ID_DU_SETUP)
    assert note.exists, message(
        en="The lab was not prepared on alma-rhcsa-1.lab: run dsoxlab run "
        "l3-service-create-unit from your workstation first.",
        fr="Le lab n'a pas été préparé sur alma-rhcsa-1.lab : lancez d'abord dsoxlab "
        "run l3-service-create-unit depuis votre poste.",
    )
    actuel = host.file("/proc/sys/kernel/random/boot_id").content_string.strip()
    assert actuel != note.content_string.strip(), message(
        en="alma-rhcsa-1.lab has not rebooted since the lab was prepared: nothing yet "
        "proves that the service comes back on its own at boot.",
        fr="alma-rhcsa-1.lab n'a pas redémarré depuis la préparation du lab : rien ne "
        "prouve encore que le service revient seul au démarrage.",
    )
    assert host.file(MARQUEUR).exists, message(
        en=f"alma-rhcsa-1.lab has rebooted, but {MARQUEUR} does not exist: "
        "the program has not run since that boot.",
        fr=f"alma-rhcsa-1.lab a redémarré, mais {MARQUEUR} n'existe pas : "
        "le programme n'a pas tourné depuis ce démarrage.",
    )
