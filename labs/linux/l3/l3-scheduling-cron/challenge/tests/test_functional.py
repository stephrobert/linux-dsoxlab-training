"""Tests pytest+testinfra : l3-scheduling-cron.

La fixture autouse `_apply_lab_state` (conftest.py racine) joue le
`solution.yaml` chiffré du formateur avant les tests (mode CI). En
`dsoxlab check`, elle est désactivée (LAB_NO_REPLAY=1).

On prouve ce que crond fera vraiment, sans attendre 02:30 :

- la tâche existe, à 02:30 chaque jour, pour le compte `rapport`, dans un
  fichier de /etc/cron.d ;
- crond accepte ce fichier : propriétaire root, droits dont
  `mode & 0o7533 == 0o400`. Mesuré sur AlmaLinux 10 (cronie 1.7.0) : 0644,
  0640, 0600 et 0444 sont exécutés ; 0664, 0646, 0744 et 0755 donnent
  « BAD FILE MODE », un autre propriétaire « WRONG FILE OWNER » ;
- la commande réussit dans l'environnement que cron lui donne : compte
  `rapport`, `env -i`, PATH de cron, plus les variables que le fichier pose
  avant la ligne. Le script appelle `collecte` sans chemin, qui vit dans
  /usr/local/bin, absent du PATH de cron ;
- crond tourne et redémarrera au boot. La préparation le laisse désactivé.
"""
from __future__ import annotations

import re
import shlex

import pytest

from conftest import lab_host, message

TARGET_HOST = "alma-rhcsa-1.lab"
EMPREINTE = "/root/.lab-cron-scripts.sha256"
SCRIPT = "/usr/local/bin/report.sh"
JOURNAL = "/var/log/rapport/report.log"
COMPTE = "rapport"
# Environnement que crond donne à une tâche, mesuré sur AlmaLinux 10 en
# faisant exécuter `env` par cron.
PATH_DE_CRON = "/usr/bin:/bin:/usr/sbin:/sbin"
VARIABLE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$")


class Tache:
    def __init__(self, fichier: str, systeme: bool, ligne: str, env: dict[str, str]):
        self.fichier = fichier
        self.systeme = systeme
        self.ligne = ligne
        self.env = env
        champs = ligne.split(None, 6 if systeme else 5)
        self.temps = champs[:5]
        if systeme:
            self.compte = champs[5] if len(champs) > 5 else ""
            self.commande = champs[6] if len(champs) > 6 else ""
        else:
            self.compte = fichier.rsplit("/", 1)[-1]
            self.commande = champs[5] if len(champs) > 5 else ""


def _lire(host, fichier: str, systeme: bool) -> list[Tache]:
    res = host.run("sudo cat %s", fichier)
    if res.rc != 0:
        return []
    taches: list[Tache] = []
    env: dict[str, str] = {}
    for brute in res.stdout.splitlines():
        ligne = brute.strip()
        if not ligne or ligne.startswith("#"):
            continue
        variable = VARIABLE.match(ligne)
        if variable:
            valeur = variable.group(2).strip()
            if len(valeur) >= 2 and valeur[0] == valeur[-1] and valeur[0] in "'\"":
                valeur = valeur[1:-1]
            env[variable.group(1)] = valeur
            continue
        taches.append(Tache(fichier, systeme, ligne, dict(env)))
    return taches


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


@pytest.fixture(scope="module")
def taches(host) -> list[Tache]:
    systeme = ["/etc/crontab"] + host.check_output(
        "sudo find /etc/cron.d -maxdepth 1 -type f"
    ).split()
    utilisateur = host.check_output(
        "sudo find /var/spool/cron -maxdepth 2 -type f"
    ).split()
    trouvees: list[Tache] = []
    for fichier in systeme:
        trouvees += _lire(host, fichier, True)
    for fichier in utilisateur:
        trouvees += _lire(host, fichier, False)
    return [t for t in trouvees if "report.sh" in t.commande]


def _la_tache(taches: list[Tache]) -> Tache:
    assert taches, message(
        en="No cron entry runs report.sh.",
        fr="Aucune entrée cron ne lance report.sh.",
    )
    return taches[0]


def _commande_vue_par_cron(commande: str) -> str:
    """Ce que crond passe au shell : tout ce qui suit un `%` non échappé part
    sur l'entrée standard, et `\\%` devient `%`."""
    morceaux = re.split(r"(?<!\\)%", commande, maxsplit=1)
    return morceaux[0].replace("\\%", "%")


def _lignes_du_rapport(host) -> int:
    return int(host.check_output("sudo cat %s 2>/dev/null | wc -l", JOURNAL) or 0)


def test_une_tache_lance_le_script(taches):
    _la_tache(taches)


def test_tous_les_jours_a_2h30(taches):
    tache = _la_tache(taches)
    minute, heure, jour, mois, semaine = tache.temps
    a_l_heure = minute.isdigit() and heure.isdigit() and int(minute) == 30 and int(heure) == 2
    assert a_l_heure and (jour, mois, semaine) == ("*", "*", "*"), message(
        en=f"The schedule must be every day at 02:30. Seen: {' '.join(tache.temps)}",
        fr=f"L'horaire doit être tous les jours à 02:30. Vu : {' '.join(tache.temps)}",
    )


def test_lancee_par_rapport_depuis_cron_d(taches):
    tache = _la_tache(taches)
    assert tache.fichier.startswith("/etc/cron.d/"), message(
        en=f"The entry lives in {tache.fichier}: the job belongs in a file of /etc/cron.d.",
        fr=f"L'entrée est dans {tache.fichier} : la tâche se range dans un fichier de "
        "/etc/cron.d.",
    )
    assert tache.compte == COMPTE, message(
        en=f"The job runs as {tache.compte!r}, not as the `rapport` account.",
        fr=f"La tâche tourne sous {tache.compte!r}, pas sous le compte `rapport`.",
    )


def test_fichier_accepte_par_crond(host, taches):
    tache = _la_tache(taches)
    fichier = host.file(tache.fichier)
    assert fichier.user == "root", message(
        en=f"{tache.fichier} belongs to {fichier.user}: crond ignores it.",
        fr=f"{tache.fichier} appartient à {fichier.user} : crond l'ignore.",
    )
    assert fichier.mode & 0o7533 == 0o400, message(
        en=f"{tache.fichier} has mode {fichier.mode:04o}: crond ignores it. "
        "Look for its name in the crond journal.",
        fr=f"{tache.fichier} a les droits {fichier.mode:04o} : crond l'ignore. "
        "Cherchez son nom dans le journal de crond.",
    )


def test_la_commande_marche_dans_l_environnement_de_cron(host, taches):
    tache = _la_tache(taches)
    env = {
        "HOME": f"/home/{COMPTE}",
        "LOGNAME": COMPTE,
        "USER": COMPTE,
        "SHELL": "/bin/sh",
        "PATH": PATH_DE_CRON,
    }
    env.update(tache.env)
    avant = _lignes_du_rapport(host)
    affectations = " ".join(shlex.quote(f"{k}={v}") for k, v in env.items())
    commande = shlex.quote(_commande_vue_par_cron(tache.commande))
    res = host.run(
        f"sudo -u {COMPTE} env -i {affectations} {shlex.quote(env['SHELL'])} -c {commande}"
    )
    apres = _lignes_du_rapport(host)
    assert res.rc == 0 and apres > avant, message(
        en="Run the way cron runs it, the job fails or writes no report:\n"
        + (res.stdout + res.stderr).strip(),
        fr="Lancée comme cron la lance, la tâche échoue ou n'écrit aucun rapport :\n"
        + (res.stdout + res.stderr).strip(),
    )


def test_crond_tourne_et_demarre_au_boot(host):
    crond = host.service("crond")
    assert crond.is_running, message(
        en="crond is not running: no job will start.",
        fr="crond ne tourne pas : aucune tâche ne partira.",
    )
    assert crond.is_enabled, message(
        en="crond is not enabled: after a reboot, no job will start.",
        fr="crond n'est pas activé au démarrage : après un redémarrage, aucune tâche "
        "ne partira.",
    )


@pytest.mark.garde_fou
def test_les_scripts_n_ont_pas_change(host):
    res = host.run("sudo sha256sum -c --quiet %s", EMPREINTE)
    assert res.rc == 0, message(
        en="report.sh or collecte was modified: the job must work as they are, "
        "the fix belongs in the cron file.",
        fr="report.sh ou collecte a été modifié : la tâche doit marcher avec eux tels "
        "quels, la correction se fait dans le fichier cron.",
    )
