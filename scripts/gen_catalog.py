#!/usr/bin/env python3
"""Génère la table des labs (id, titre, niveau, runtime, guide) dans les README.

Source de vérité : l'ordre des sections de meta.yml + chaque labs/**/lab.yaml
(et lab.fr.yaml pour le titre français). Écrit entre les marqueurs
<!-- LABS:START --> et <!-- LABS:END --> de README.md et README.fr.md.

Usage :
    python3 scripts/gen_catalog.py           # régénère les README
    python3 scripts/gen_catalog.py --check    # échoue (exit 1) si un README est périmé
"""
from __future__ import annotations

import sys
from pathlib import Path

# Un seul chemin de lecture pour tout le catalogue : voir scripts/lecture_yaml.py.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lecture_yaml import YamlIllisible, lire_yaml

ROOT = Path(__file__).resolve().parent.parent
META = ROOT / "meta.yml"
START, END = "<!-- LABS:START -->", "<!-- LABS:END -->"

# En-têtes de colonnes par langue.
HEAD = {
    "en": ("Lab (id)", "Title", "Level", "Certif", "Runtime", "Companion guide"),
    "fr": ("Lab (id)", "Titre", "Niveau", "Certif", "Runtime", "Guide compagnon"),
}
SECTION_LABEL = {"en": "Section", "fr": "Section"}


def _runtime_label(lab: dict) -> str:
    rt = lab.get("runtime") or {}
    return str(rt.get("type", "shell"))


def _titres_de_sections(lang: str) -> dict[str, str]:
    """Les titres de sections dans une langue, appariés par `id`.

    La surcharge `meta.<lang>.yml` porte le français ; son absence n'est pas
    une erreur, c'est le cas de la langue par défaut. L'appariement se fait par
    `id` et JAMAIS par position, comme dsoxlab le fait depuis la 0.1.54 : un
    bloc inséré au milieu ne décale donc rien.
    """
    if lang == "en":
        return {}
    fichier = ROOT / f"meta.{lang}.yml"
    if not fichier.exists():
        return {}
    try:
        traduit = lire_yaml(fichier)
    except YamlIllisible as exc:
        print(f"  surcharge {lang} ignorée : {exc}", file=sys.stderr)
        return {}
    return {
        str(s.get("id", "")): str(s.get("title", ""))
        for s in (traduit.get("sections") or [])
        if s.get("title")
    }


def _rows_by_section() -> list[tuple[str, str, list[dict]]]:
    """Retourne [(section_id, section_title, [lab_dict, ...]), ...] dans l'ordre meta.yml."""
    try:
        meta = lire_yaml(META)
    except YamlIllisible as exc:
        # Sans meta.yml il n'y a pas de catalogue du tout : on s'arrête. Mais on
        # s'arrête en DISANT quoi, pas sur une trace d'appels.
        sys.exit(f"catalogue ingénérable — {exc}")
    out: list[tuple[str, str, list[dict]]] = []
    for section in meta.get("sections", []):
        labs: list[dict] = []
        for rel in section.get("labs") or []:
            lab_dir = ROOT / "labs" / rel
            lab_yaml = lab_dir / "lab.yaml"
            if not lab_yaml.exists():
                continue
            try:
                lab = lire_yaml(lab_yaml)
            except YamlIllisible as exc:
                print(f"  lab écarté du catalogue — {rel}/{exc}", file=sys.stderr)
                continue
            fr_yaml = lab_dir / "lab.fr.yaml"
            lab["_title_fr"] = lab.get("title", "")
            if fr_yaml.exists():
                try:
                    fr = lire_yaml(fr_yaml)
                except YamlIllisible as exc:
                    print(f"  {rel}/{exc}", file=sys.stderr)
                    fr = {}
                lab["_title_fr"] = fr.get("title", lab.get("title", ""))
            labs.append(lab)
        if labs:
            out.append((section.get("id", ""), section.get("title", ""), labs))
    return out


def _certif_cell(lab: dict) -> str:
    """Rend les certifications visées (certification_tags), ex. « RHCSA · LFCS »."""
    tags = lab.get("certification_tags") or []
    if not tags:
        return "-"
    return " · ".join(str(t).upper() for t in tags)


# doc_url (français) -> URL du guide anglais. Le README anglais renvoyait vers
# les guides français alors que 69 avaient leur traduction (constaté le
# 2026-10-02). La table est produite depuis les `translationOf` du site, pas
# écrite à la main ; un lab absent de la table garde son guide français, marqué.
DOC_URL_EN = ROOT / "scripts" / "doc_url_en.json"


def _doc_url_en() -> dict[str, str]:
    if not DOC_URL_EN.exists():
        return {}
    import json

    return json.loads(DOC_URL_EN.read_text(encoding="utf-8"))


#: La vidéo de chaque lab qui en a une, par identifiant de lab. Règle du
#: 2026-12-26 : le catalogue cite la vidéo d'un lab dès qu'elle existe, sur la
#: ligne qui porte son identifiant. Le fichier est facultatif.
VIDEOS_YML = ROOT / "videos.yml"
LIBELLE_VIDEO = {"en": "video", "fr": "vidéo"}


def charger_videos(fichier: Path = VIDEOS_YML) -> dict[str, str]:
    """Les vidéos déclarées, `{identifiant de lab: URL}`. Absent : aucune.

    Une valeur qui n'est pas une URL http(s) arrête le rendu en le disant :
    un lien cassé publié dans le README est pire qu'un lien absent.
    """
    if not fichier.exists():
        return {}
    try:
        brut = lire_yaml(fichier) or {}
    except YamlIllisible as exc:
        raise SystemExit(f"vidéos illisibles — {exc}") from exc
    if not isinstance(brut, dict):
        raise SystemExit(f"{fichier.name} : attendu une table identifiant: URL")
    videos = {str(k): str(v) for k, v in brut.items()}
    for identifiant, url in videos.items():
        if not url.startswith(("https://", "http://")):
            raise SystemExit(f"{fichier.name} : {identifiant} n'a pas d'URL http(s) ({url})")
    return videos


def verifier_videos(videos: dict[str, str], identifiants: set[str]) -> None:
    """Une vidéo rattachée à un lab qui n'existe pas arrête le rendu.

    Sans ce contrôle, un identifiant mal tapé ferait disparaître le lien sans
    un mot, et le README sortirait « à jour ».
    """
    inconnus = sorted(set(videos) - identifiants)
    if inconnus:
        raise SystemExit("videos.yml cite des labs absents du catalogue : " + ", ".join(inconnus))


def _guide_cell(lab: dict, lang: str, videos: dict[str, str] | None = None) -> str:
    url = lab.get("doc_url", "")
    if not url:
        cellule = ""
    elif lang == "en":
        en = _doc_url_en().get(url)
        cellule = f"[guide]({en})" if en else f"[guide (FR)]({url})"
    else:
        cellule = f"[guide]({url})"
    video = (videos or {}).get(str(lab.get("id", "")))
    if video:
        lien = f"[{LIBELLE_VIDEO[lang]}]({video})"
        cellule = f"{cellule} · {lien}" if cellule else lien
    return cellule or "-"


def _table(lang: str) -> str:
    head = HEAD[lang]
    lines: list[str] = []
    titres = _titres_de_sections(lang)
    sections = _rows_by_section()
    videos = charger_videos()
    verifier_videos(videos, {str(lab.get("id", "")) for _s, _t, labs in sections for lab in labs})
    for _sid, stitle, labs in sections:
        lines.append(f"### {titres.get(_sid) or stitle}")
        lines.append("")
        lines.append("| " + " | ".join(head) + " |")
        lines.append("|" + "|".join(["---"] * len(head)) + "|")
        for lab in labs:
            title = lab["_title_fr"] if lang == "fr" else lab.get("title", "")
            lines.append(
                "| `{id}` | {title} | {level} | {certif} | {rt} | {guide} |".format(
                    id=lab.get("id", ""),
                    title=title,
                    level=lab.get("level", ""),
                    certif=_certif_cell(lab),
                    rt=_runtime_label(lab),
                    guide=_guide_cell(lab, lang, videos),
                )
            )
        lines.append("")
    total = sum(len(labs) for _s, _t, labs in _rows_by_section())
    # Les deux branches étaient identiques : le README anglais affichait donc
    # sa légende en français. La condition existait, la traduction non.
    caption = (
        f"_{total} labs, table generated by `scripts/gen_catalog.py`._"
        if lang == "en"
        else f"_{total} labs, table générée par `scripts/gen_catalog.py`._"
    )
    lines.append(caption)
    return "\n".join(lines)


def _rendered(path: Path, block: str) -> str:
    text = path.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit(f"marqueurs absents dans {path}")
    pre = text.split(START)[0]
    post = text.split(END)[1]
    return f"{pre}{START}\n{block}\n{END}{post}"


TARGETS = {"README.md": "en", "README.fr.md": "fr"}


def _check() -> int:
    stale = []
    for name, lang in TARGETS.items():
        path = ROOT / name
        if path.read_text(encoding="utf-8") != _rendered(path, _table(lang)):
            stale.append(name)
    if stale:
        print(
            "Catalogue périmé dans : "
            + ", ".join(stale)
            + "\nLance `python3 scripts/gen_catalog.py` puis recommite.",
            file=sys.stderr,
        )
        return 1
    print("catalogue à jour")
    return 0


def _write() -> None:
    for name, lang in TARGETS.items():
        path = ROOT / name
        path.write_text(_rendered(path, _table(lang)), encoding="utf-8")
    print("catalogue régénéré dans README.md et README.fr.md")


def main() -> None:
    if "--check" in sys.argv[1:]:
        raise SystemExit(_check())
    _write()


if __name__ == "__main__":
    main()
