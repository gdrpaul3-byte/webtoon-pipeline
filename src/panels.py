from __future__ import annotations
import json
from pathlib import Path

from . import config
from .nanobanana import generate_image, save_image


def _read(path) -> str:
    return path.read_text(encoding="utf-8").strip()


def load_storyboard() -> dict:
    return json.loads(config.STORYBOARD_PATH.read_text(encoding="utf-8"))


def build_panel_prompt(panel: dict, style: str, char: str) -> str:
    w, h = panel["size"]["width"], panel["size"]["height"]
    sfx = panel.get("sfx") or []
    sfx_note = (
        "Leave uncluttered empty space where SFX text could be placed, but DO NOT draw the SFX."
        if sfx else ""
    )
    return (
        f"Create WEBTOON PANEL #{panel['panel_id']} of a vertical Korean webtoon.\n"
        f"Target aspect ratio: {w}x{h} (roughly {w/h:.2f}:1).\n\n"
        "The first attached image is the official CHARACTER SHEET for the protagonist Junho — "
        "his face, hair, scar, outfit, and weapon MUST match this sheet exactly.\n"
        "The second attached image is the STYLE REFERENCE — lighting, palette, linework, and "
        "atmosphere must match that reference.\n"
        "(If a third image is attached, it is the PREVIOUS PANEL; maintain continuity of outfit, "
        "wear-and-tear, and lighting mood across panels.)\n\n"
        f"=== SCENE ===\n"
        f"Shot: {panel['shot']}\n"
        f"Camera: {panel['camera']}\n"
        f"Subject: {panel['subject']}\n"
        f"Pose: {panel['pose']}\n"
        f"Setting: {panel['setting']}\n"
        f"Mood: {panel['mood']}\n"
        f"{sfx_note}\n\n"
        "=== ART STYLE (must follow) ===\n" + style + "\n\n"
        "=== CHARACTER (must stay consistent) ===\n" + char + "\n\n"
        "FINAL RULES: absolutely no text, letters, glyphs, speech bubbles, or UI in the image. "
        "Pure illustration only."
    )


def panel_output_path(panel_id: int) -> Path:
    return config.PANELS_DIR / f"panel_{panel_id:02d}.png"


def previous_panel_path(panel_id: int) -> Path | None:
    if panel_id <= 1:
        return None
    p = panel_output_path(panel_id - 1)
    return p if p.exists() else None


def generate_panel(panel: dict, style: str, char: str, force: bool) -> Path:
    out = panel_output_path(panel["panel_id"])
    if out.exists() and not force:
        print(f"[skip] {out.name} exists")
        return out

    refs = [config.CHARACTER_SHEET_IMG, config.STYLE_REFERENCE_IMG]
    prev = previous_panel_path(panel["panel_id"])
    if prev is not None:
        refs.append(prev)

    prompt = build_panel_prompt(panel, style, char)
    print(f"[panel] generating panel_{panel['panel_id']:02d} ... (refs={len(refs)})")
    res = generate_image(prompt, references=refs, label=f"panel_{panel['panel_id']:02d}")
    save_image(res, out)

    meta = out.with_suffix(".meta.json")
    meta.write_text(
        json.dumps({"panel": panel, "prompt": prompt[:4000]}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[panel] saved {out}")
    return out


def generate_panels(only: list[int] | None = None, force: bool = False) -> list[Path]:
    if not config.CHARACTER_SHEET_IMG.exists() or not config.STYLE_REFERENCE_IMG.exists():
        raise RuntimeError("anchors missing — run `python -m src.run anchors` first")

    sb = load_storyboard()
    style = _read(config.STYLE_GUIDE_PATH)
    char = _read(config.CHARACTER_SHEET_PROMPT_PATH)

    outputs: list[Path] = []
    for panel in sb["panels"]:
        if only and panel["panel_id"] not in only:
            continue
        outputs.append(generate_panel(panel, style, char, force))
    return outputs
