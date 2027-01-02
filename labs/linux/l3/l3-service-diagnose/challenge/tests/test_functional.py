"""Tests pytest+testinfra : challenge l3-service-diagnose.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` officiel du formateur (côté `solution/...`) via
ansible-runner avant les tests — utile pour la CI / validation de
la solution. Quand l'apprenant invoque `dsoxlab check`, la fixture
est désactivée (LAB_NO_REPLAY=1) pour tester son travail manuel
sur la VM.
"""

from __future__ import annotations

import pytest

from conftest import lab_host, lab_target_host, message

# Lab MULTI-DISTRIB : le diagnostic d'un service en crash-loop est identique
# sur RHEL et Debian (unité systemd + journal), d'où les deux targets du
# lab.yaml. On demande donc l'hôte de la target CHOISIE (dsoxlab check
# --target ubuntu) au lieu d'en coder un en dur — sinon la target Ubuntu
# serait déclarée mais jamais testée.
TARGET_HOST = lab_target_host("alma-rhcsa-1.lab")
SERVICE_NAME = "demo-crashloop"
CONFIG_FILE = "/etc/demo-crashloop/config.yml"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def test_config_file_exists(host):
    f = host.file(CONFIG_FILE)
    assert f.exists, message(
        en="The configuration file the service expects is still missing. "
        "Its path is in the service's own journal lines.",
        fr="Le fichier de configuration attendu par le service manque "
        "toujours. Son chemin est dans les lignes du journal du service.",
    )
    assert f.is_file, message(
        en=f"{CONFIG_FILE} exists but is not a regular file.",
        fr=f"{CONFIG_FILE} existe mais n'est pas un fichier ordinaire.",
    )


def test_config_file_permissions(host):
    """Une configuration système appartient à root, et root seul la modifie.

    Le mode exact n'est pas imposé : 0644 comme 0600 conviennent, puisque le
    service tourne en root. Seule l'écriture par le groupe ou les autres est
    refusée.
    """
    f = host.file(CONFIG_FILE)
    assert f.user == "root", message(
        en=f"The configuration file must belong to root (seen: {f.user}).",
        fr=f"Le fichier de configuration doit appartenir à root (vu : {f.user}).",
    )
    assert f.mode & 0o022 == 0, message(
        en=f"Only root may modify the configuration file (mode seen: "
        f"{oct(f.mode)}): the group and the others must not have write access.",
        fr=f"Seul root doit pouvoir modifier le fichier de configuration (mode "
        f"vu : {oct(f.mode)}) : le groupe et les autres n'ont pas le droit "
        "d'écriture.",
    )


def test_config_file_has_port(host):
    content = host.file(CONFIG_FILE).content_string
    assert "port:" in content, message(
        en="The configuration file exists, but the program still refuses it: "
        "read what the program expects in it.",
        fr="Le fichier de configuration existe, mais le programme le refuse "
        "encore : lisez ce que le programme y attend.",
    )


def test_service_is_active(host):
    svc = host.service(SERVICE_NAME)
    assert svc.is_running, message(
        en=f"{SERVICE_NAME} must be active. Check `systemctl status "
        f"{SERVICE_NAME}` on the VM.",
        fr=f"{SERVICE_NAME} doit être actif. Vérifiez `systemctl status "
        f"{SERVICE_NAME}` sur la VM.",
    )


def test_service_is_enabled(host):
    """Le setup laisse le service désactivé : il doit démarrer avec la machine."""
    svc = host.service(SERVICE_NAME)
    assert svc.is_enabled, message(
        en=f"{SERVICE_NAME} is running now but will not start with the "
        "machine: `systemctl is-enabled` answers `disabled`.",
        fr=f"{SERVICE_NAME} tourne maintenant, mais ne démarrera pas avec la "
        "machine : `systemctl is-enabled` répond `disabled`.",
    )


def test_service_not_crash_looping(host):
    """Le service doit tourner de façon STABLE, pas en boucle de redémarrage.

    On lit l'état réel : un service réparé est en SubState 'running' ; un
    service qui crash-loop est en 'auto-restart' ou 'failed'. (On ne grep pas
    le journal, qui garde l'historique des crashs d'avant le correctif.)
    """
    substate = host.check_output(
        "systemctl show -p SubState --value %s", SERVICE_NAME
    ).strip()
    assert substate == "running", message(
        en=f"{SERVICE_NAME} must be stable (SubState 'running'), seen: "
        f"{substate!r}. A service in a crash loop shows 'auto-restart' or "
        "'failed': read its first error in the journal.",
        fr=f"{SERVICE_NAME} doit être stable (SubState 'running'), vu : "
        f"{substate!r}. Un service en crash-loop affiche 'auto-restart' ou "
        "'failed' : lisez sa première erreur dans le journal.",
    )
