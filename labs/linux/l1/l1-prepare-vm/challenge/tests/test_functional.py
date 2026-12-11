"""test_functional.py : l1-prepare-vm, inventaire des ressources de la machine

L'apprenant relève le nombre de processeurs, l'architecture, la mémoire totale
et le nom d'un disque. Chaque champ est comparé à l'état réel du système. Les
messages disent ce qui ne va pas sans donner la valeur attendue.
"""
from __future__ import annotations

import os
import pathlib
import platform
import re

from conftest import message

WORK = pathlib.Path(".")
ANSWER_FILE = WORK / "vm-info.txt"
PLACEHOLDER = "<value>"


def _read() -> str:
    assert ANSWER_FILE.exists(), message(
        en="vm-info.txt cannot be found. Run: dsoxlab run l1-prepare-vm",
        fr="vm-info.txt introuvable. Lancez : dsoxlab run l1-prepare-vm",
    )
    return ANSWER_FILE.read_text(encoding="utf-8")


def _field(text: str, key: str) -> str:
    m = re.search(rf"^{re.escape(key)}:\s*(.+)$", text, re.MULTILINE)
    return m.group(1).strip() if m else ""


def _real_mem_total_kb() -> int:
    for line in pathlib.Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        if line.startswith("MemTotal:"):
            m = re.search(r"(\d+)", line)
            return int(m.group(1)) if m else -1
    return -1


def _real_cpu_count() -> int:
    """Le nombre de processeurs que `nproc` affiche : ceux que le processus peut utiliser."""
    return len(os.sched_getaffinity(0))


def _first_int(value: str) -> int | None:
    m = re.search(r"\d+", value)
    return int(m.group()) if m else None


def _nom_de_disque(valeur: str) -> str:
    """Le dernier élément d'un chemin (`/dev/sda` donne `sda`), ou '' s'il est vide."""
    nom = valeur.strip().rstrip("/").split("/")[-1]
    return "" if nom in ("", ".", "..", "dev") else nom


# ── Présence & complétude ─────────────────────────────────────────────────────

def test_no_placeholder() -> None:
    assert PLACEHOLDER not in _read(), message(
        en=f"The file still contains '{PLACEHOLDER}'. Replace each one with a "
        "value read on your machine, then save the file.",
        fr=f"Le fichier contient encore '{PLACEHOLDER}'. Remplacez chacun par "
        "une valeur relevée sur votre machine, puis enregistrez le fichier.",
    )


# ── Validation contre l'état RÉEL du système ──────────────────────────────────

def test_cpu_count_matches_real() -> None:
    """CPU_COUNT doit être le nombre de processeurs (`nproc`)."""
    value = _first_int(_field(_read(), "CPU_COUNT"))
    assert value is not None, message(
        en="CPU_COUNT field empty or not a number: write the number of processors.",
        fr="Champ CPU_COUNT vide ou sans nombre : écrivez le nombre de "
        "processeurs.",
    )
    assert value == _real_cpu_count(), message(
        en=f"CPU_COUNT is '{value}', which is not the number of processors of "
        "this machine. Read it again in the output seen in exercise 1 of the "
        "course.",
        fr=f"CPU_COUNT vaut '{value}', ce n'est pas le nombre de processeurs de "
        "cette machine. Relisez-le dans la sortie vue à l'exercice 1 du cours.",
    )


def test_arch_matches_real() -> None:
    """ARCH doit être l'architecture réelle (`uname -m`)."""
    value = _field(_read(), "ARCH")
    assert value, message(
        en="ARCH field empty: write the processor architecture.",
        fr="Champ ARCH vide : écrivez l'architecture du processeur.",
    )
    assert value == platform.machine(), message(
        en=f"ARCH is '{value}', which is not the architecture of this machine. "
        "Copy it exactly as the system prints it.",
        fr=f"ARCH vaut '{value}', ce n'est pas l'architecture de cette machine. "
        "Recopiez-la exactement comme le système l'affiche.",
    )


def test_mem_total_matches_real() -> None:
    """MEM_TOTAL_KB doit être le MemTotal réel de /proc/meminfo."""
    value = _first_int(_field(_read(), "MEM_TOTAL_KB"))
    assert value is not None, message(
        en="MEM_TOTAL_KB field empty or not a number: write the total memory "
        "in kB, without the unit.",
        fr="Champ MEM_TOTAL_KB vide ou sans nombre : écrivez la mémoire totale "
        "en kB, sans l'unité.",
    )
    assert value == _real_mem_total_kb(), message(
        en=f"MEM_TOTAL_KB is '{value}', which is not the total memory of this "
        "machine. Read the MemTotal line of /proc/meminfo, not MemFree or "
        "MemAvailable.",
        fr=f"MEM_TOTAL_KB vaut '{value}', ce n'est pas la mémoire totale de "
        "cette machine. Lisez la ligne MemTotal de /proc/meminfo, ni MemFree "
        "ni MemAvailable.",
    )


#: Ce que /sys/block liste et que lsblk ne classe pas en `disk` : fichiers
#: présentés comme disques, mémoire, volumes logiques, lecteurs de CD, RAID.
PAS_UN_DISQUE = ("loop", "ram", "zram", "dm-", "sr", "md", "fd")


def test_block_device_really_exists() -> None:
    """BLOCK_DEVICE doit nommer un disque entier de /sys/block (TYPE disk dans lsblk)."""
    name = _nom_de_disque(_field(_read(), "BLOCK_DEVICE"))
    assert name, message(
        en="BLOCK_DEVICE field empty: write the name of a disk, without /dev/.",
        fr="Champ BLOCK_DEVICE vide : écrivez le nom d'un disque, sans /dev/.",
    )
    disque = pathlib.Path("/sys/block") / name
    assert disque.exists() and not name.startswith(PAS_UN_DISQUE), message(
        en=f"'{name}' is not a disk of this machine: it is a partition, a loop "
        "device, or a name that does not exist. In lsblk, take a line whose "
        "TYPE is disk.",
        fr=f"'{name}' n'est pas un disque de cette machine : c'est une "
        "partition, un périphérique loop, ou un nom qui n'existe pas. Dans "
        "lsblk, prenez une ligne dont le TYPE est disk.",
    )
