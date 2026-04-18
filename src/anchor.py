from __future__ import annotations
from . import config
from .nanobanana import generate_image, save_image


def _read(path) -> str:
    return path.read_text(encoding="utf-8").strip()


def build_character_sheet_prompt() -> str:
    style = _read(config.STYLE_GUIDE_PATH)
    char = _read(config.CHARACTER_SHEET_PROMPT_PATH)
    return (
        "Create a CHARACTER TURNAROUND SHEET on a single image.\n"
        "Layout: 3 full-body views (front, 3/4, side) across the top, "
        "and a row of 4 close-up expressions below (neutral, determined, shocked, fierce).\n"
        "Neutral light gray studio background, soft top lighting, no environment.\n"
        "This is a CONCEPT REFERENCE SHEET, not a story panel.\n\n"
        "=== ART STYLE ===\n" + style + "\n\n"
        "=== CHARACTER ===\n" + char + "\n"
    )


def build_style_reference_prompt() -> str:
    style = _read(config.STYLE_GUIDE_PATH)
    return (
        "Create a SCENE STYLE REFERENCE image.\n"
        "Subject: empty collapsed stone dungeon corridor, faint blue magical glow, "
        "dust particles in the air, cracked pillars, red haze at far end, NO characters present.\n"
        "This establishes the lighting, palette, and atmosphere for an entire webtoon series.\n\n"
        "=== ART STYLE ===\n" + style + "\n"
    )


def generate_anchors(force: bool = False) -> None:
    if config.CHARACTER_SHEET_IMG.exists() and not force:
        print(f"[skip] {config.CHARACTER_SHEET_IMG} exists")
    else:
        print("[anchor] generating character_sheet.png ...")
        res = generate_image(build_character_sheet_prompt(), label="character_sheet")
        save_image(res, config.CHARACTER_SHEET_IMG)
        print(f"[anchor] saved {config.CHARACTER_SHEET_IMG}")

    if config.STYLE_REFERENCE_IMG.exists() and not force:
        print(f"[skip] {config.STYLE_REFERENCE_IMG} exists")
    else:
        print("[anchor] generating style_reference.png ...")
        res = generate_image(build_style_reference_prompt(), label="style_reference")
        save_image(res, config.STYLE_REFERENCE_IMG)
        print(f"[anchor] saved {config.STYLE_REFERENCE_IMG}")
