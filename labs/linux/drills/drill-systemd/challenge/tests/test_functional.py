"""Tests fonctionnels — drill-systemd.

5 tests = 5 tâches. On vérifie l'état observable via systemd lui-même
(`systemctl show`), pas le contenu des fichiers : ce qui compte est la config
EFFECTIVE, pas ce qui est écrit dans l'unité.

Drill BI-DISTRIB : hôte non codé en dur (`lab_target_host()`, dsoxlab >= 0.1.7).
Deux pièges sondés sur les deux distribs et neutralisés :
  - le service cron s'appelle crond (alma) ou cron (ubuntu) : on ne teste que
    la crontab, jamais le nom du service ;
  - la cible par défaut diffère au départ : le setup la normalise à graphical.
"""
from __future__ import annotations

import pytest

from conftest import lab_host, lab_target_host, message

TARGET_HOST = lab_target_host("alma-rhcsa-1.lab")


@pytest.fixture(scope="module")
def host():
    return lab_host(TARGET_HOST)


def _show(host, unit: str, prop: str) -> str:
    """Valeur EFFECTIVE d'une propriété systemd (pas le fichier d'unité)."""
    out = host.check_output("systemctl show %s --property=%s", unit, prop)
    return out.split("=", 1)[1] if "=" in out else ""


@pytest.mark.points(20)
def test_task1_service_with_restart_policy(host):
    """labapi : activée, démarrée, et redémarrant en cas d'échec."""
    svc = host.service("labapi")
    assert svc.is_enabled, message(
        en="labapi.service is not enabled: it would not come back at reboot.",
        fr="labapi.service n'est pas enabled : elle ne reviendrait pas au reboot.",
    )
    assert svc.is_running, message(
        en="labapi.service is not started.",
        fr="labapi.service n'est pas démarrée.",
    )
    restart = _show(host, "labapi.service", "Restart")
    assert restart == "on-failure", message(
        en="labapi.service must restart only on failure (Restart=on-failure): "
        "Restart=always also restarts after a clean exit. "
        f"Seen: {restart!r}.",
        fr="labapi.service doit redémarrer uniquement en cas d'échec (Restart=on-failure) : "
        "Restart=always redémarre aussi après une sortie normale. "
        f"Vu : {restart!r}.",
    )


@pytest.mark.points(20)
def test_task2_weekly_timer(host):
    """labclean.timer : activé, actif, déclenché le lundi à 04:00."""
    timer = host.service("labclean.timer")
    assert timer.is_enabled, message(
        en="labclean.timer is not enabled.",
        fr="labclean.timer n'est pas enabled.",
    )
    assert timer.is_running, message(
        en="labclean.timer is not active.",
        fr="labclean.timer n'est pas actif.",
    )
    cal = _show(host, "labclean.timer", "TimersCalendar")
    # TimersCalendar vaut « { OnCalendar=... ; next_elapse=Mon 2026-... } » :
    # chercher « Mon » dans la chaîne entière donnerait un faux positif un jour
    # sur sept, un timer QUOTIDIEN à 04:00 ayant sa prochaine échéance un lundi.
    # On n'analyse donc que les expressions OnCalendar.
    oncal = " ; ".join(
        bloc.split(";", 1)[0].strip() for bloc in cal.split("OnCalendar=")[1:]
    )
    assert "04:00" in oncal, message(
        en=f"The timer must fire at 04:00. Seen: {oncal!r} (raw: {cal!r})",
        fr=f"Le timer doit se déclencher à 04:00. Vu : {oncal!r} (brut : {cal!r})",
    )
    assert "Mon" in oncal, message(
        en=f"The timer must fire on Monday (Mon). Seen: {oncal!r} "
        f"(raw: {cal!r})",
        fr=f"Le timer doit se déclencher le lundi (Mon). Vu : {oncal!r} "
        f"(brut : {cal!r})",
    )
    unit = host.file("/etc/systemd/system/labclean.service")
    assert unit.exists, message(
        en="The labclean.service unit is missing.",
        fr="L'unité labclean.service est absente.",
    )
    assert "labclean.sh" in unit.content_string, message(
        en="labclean.service must run /usr/local/bin/labclean.sh.",
        fr="labclean.service doit exécuter /usr/local/bin/labclean.sh.",
    )


def _minutes(champ: str) -> set[int] | None:
    """Les minutes que couvre le champ minute d'une ligne cron, None s'il est illisible.

    Accepte toutes les écritures de cron : `*`, `N`, `A-B`, chacune suivie ou
    non d'un pas `/S`, et des listes séparées par des virgules. Ainsi `*/15`,
    `0-59/15` et `0,15,30,45` désignent les mêmes minutes.
    """
    minutes: set[int] = set()
    for element in champ.split(","):
        plage, _, pas_txt = element.partition("/")
        try:
            pas = int(pas_txt) if pas_txt else 1
            if plage == "*":
                debut, fin = 0, 59
            elif "-" in plage:
                debut_txt, fin_txt = plage.split("-", 1)
                debut, fin = int(debut_txt), int(fin_txt)
            else:
                debut = int(plage)
                fin = 59 if pas_txt else debut
        except ValueError:
            return None
        if pas < 1 or not 0 <= debut <= fin <= 59:
            return None
        minutes.update(range(debut, fin + 1, pas))
    return minutes


@pytest.mark.points(20)
def test_task3_cron_job(host):
    """opsuser doit avoir une tâche cron toutes les 15 minutes."""
    cron = host.check_output("crontab -u opsuser -l 2>/dev/null || true")
    assert "labclean.sh" in cron, message(
        en=f"No cron job of opsuser calls labclean.sh. Seen: {cron!r}",
        fr=f"Aucune tâche cron d'opsuser n'appelle labclean.sh. Vu : {cron!r}",
    )
    ligne = next(
        (ligne for ligne in cron.splitlines()
         if "labclean.sh" in ligne and not ligne.strip().startswith("#")),
        "",
    )
    champs = ligne.split()
    assert _minutes(champs[0] if champs else "") == {0, 15, 30, 45}, message(
        en="The job must run every 15 minutes: the minute field must cover "
        f"minutes 0, 15, 30 and 45, and only those. Seen: {ligne!r}",
        fr="La tâche doit tourner toutes les 15 minutes : le champ minute doit "
        f"couvrir les minutes 0, 15, 30 et 45, et elles seules. Vu : {ligne!r}",
    )


@pytest.mark.points(20)
def test_task4_default_boot_target(host):
    """La cible de démarrage par défaut doit être multi-user (pas graphical)."""
    cible = host.check_output("systemctl get-default")
    assert cible == "multi-user.target", message(
        en="A server must not boot into graphical.target: the default "
        f"target must be multi-user.target. Seen: {cible!r}.",
        fr="Un serveur ne doit pas démarrer en graphical.target : la cible par "
        f"défaut doit être multi-user.target. Vu : {cible!r}.",
    )


@pytest.mark.points(20)
def test_task5_service_masked(host):
    """labdanger doit être MASQUÉ : disable ne suffit pas."""
    etat = host.run("systemctl is-enabled labdanger.service").stdout.strip()
    assert etat == "masked", message(
        en="labdanger.service must be MASKED. A plain disable would leave it "
        "startable by hand or through a dependency; masking links it to "
        f"/dev/null. Seen: {etat!r}.",
        fr="labdanger.service doit être MASQUÉ. Un simple disable le laisserait "
        "démarrable à la main ou par dépendance ; le masquage le lie à "
        f"/dev/null. Vu : {etat!r}.",
    )
    # Preuve : même un démarrage explicite doit échouer.
    res = host.run("systemctl start labdanger.service")
    assert res.rc != 0, message(
        en="labdanger.service started although it was supposed to be masked.",
        fr="labdanger.service a démarré alors qu'il devait être masqué.",
    )
