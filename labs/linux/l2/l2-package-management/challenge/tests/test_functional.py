"""Tests pytest+testinfra : l2-package-management.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve l'ÉTAT logiciel, lu dans la base RPM, et l'effet du verrou :
- tree installé, et la commande tree disponible ;
- zip retiré ;
- rsync en version 3.5.0-3.el10_2, la version validée ;
- une mise à jour de rsync ne trouve rien à faire : le verrou la bloque.
  Le test exige d'abord la bonne version, sinon un rsync déjà à jour
  passerait sans verrou.

Mesuré sur AlmaLinux 10 (dnf 4.20.0, versionlock 4.7.0). Les messages ne
donnent pas la commande.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
RSYNC = "rsync-3.5.0-3.el10_2"


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _version_rsync(host) -> str:
    return host.run("rpm -q --qf %s rsync", "%{NAME}-%{VERSION}-%{RELEASE}").stdout.strip()


def test_tree_est_installe_et_utilisable(host):
    assert host.package("tree").is_installed, message(
        en="The `tree` package is not installed.",
        fr="Le paquet `tree` n'est pas installé.",
    )
    assert host.run("command -v tree").rc == 0, message(
        en="The `tree` command cannot be found.",
        fr="La commande `tree` est introuvable.",
    )


def test_zip_est_retire(host):
    assert not host.package("zip").is_installed, message(
        en="The `zip` package is still installed.",
        fr="Le paquet `zip` est toujours installé.",
    )


def test_rsync_est_a_la_version_validee(host):
    version = _version_rsync(host)
    assert version == RSYNC, message(
        en=f"rsync is at {version or 'no version'}, not at the validated version {RSYNC}.",
        fr=f"rsync est en {version or 'aucune version'}, pas dans la version validée {RSYNC}.",
    )


def test_rsync_ne_peut_plus_etre_mis_a_jour(host):
    version = _version_rsync(host)
    assert version == RSYNC, message(
        en=f"rsync is at {version or 'no version'}: the lock is only checked on the "
        f"validated version {RSYNC}.",
        fr=f"rsync est en {version or 'aucune version'} : le verrou ne se vérifie que "
        f"sur la version validée {RSYNC}.",
    )
    res = host.run("sudo dnf -q --assumeno upgrade rsync")
    assert res.rc == 0, message(
        en="An upgrade of rsync would still go through: nothing holds it at its "
        "validated version.",
        fr="Une mise à jour de rsync passerait encore : rien ne le retient à sa "
        "version validée.",
    )
