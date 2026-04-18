from __future__ import annotations
import json
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageDraw, ImageFont

from . import config


FONT_BOLD_PATH = str(config.FONT_BOLD)


def _font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD_PATH, size=size)


def _wrap_korean(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    """Whitespace-boundary wrap; falls back to char-wrap for overlong tokens."""
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if font.getlength(trial) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            if font.getlength(w) <= max_width:
                cur = w
            else:
                chunk = ""
                for ch in w:
                    if font.getlength(chunk + ch) <= max_width:
                        chunk += ch
                    else:
                        lines.append(chunk)
                        chunk = ch
                cur = chunk
    if cur:
        lines.append(cur)
    return lines


def _text_block_size(
    lines: list[str], font: ImageFont.FreeTypeFont, line_gap: int
) -> tuple[int, int]:
    w = max((int(font.getlength(ln)) for ln in lines), default=0)
    line_h = int(font.size * 1.15)
    h = line_h * len(lines) + line_gap * max(0, len(lines) - 1)
    return w, h


def _draw_rounded_rect(
    img: Image.Image,
    xy: tuple[int, int, int, int],
    radius: int,
    fill,
    outline=None,
    outline_width: int = 2,
) -> None:
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=outline_width)


def _draw_text(
    img: Image.Image,
    xy: tuple[int, int],
    lines: list[str],
    font: ImageFont.FreeTypeFont,
    fill,
    line_gap: int,
    stroke_width: int = 0,
    stroke_fill=None,
    align: str = "center",
    block_w: int | None = None,
) -> None:
    d = ImageDraw.Draw(img, "RGBA")
    line_h = int(font.size * 1.15)
    x0, y0 = xy
    for i, ln in enumerate(lines):
        if align == "center" and block_w is not None:
            lw = int(font.getlength(ln))
            x = x0 + (block_w - lw) // 2
        else:
            x = x0
        y = y0 + i * (line_h + line_gap)
        d.text(
            (x, y), ln, font=font, fill=fill,
            stroke_width=stroke_width, stroke_fill=stroke_fill,
        )


def render_speech(panel_img: Image.Image, text: str, anchor: str) -> None:
    """White rounded bubble, top or bottom placement based on anchor."""
    W, H = panel_img.size
    font = _font(28)
    max_text_w = int(W * 0.62)
    lines = _wrap_korean(text, font, max_text_w)
    line_gap = 4
    pad_x, pad_y = 24, 18
    tw, th = _text_block_size(lines, font, line_gap)
    box_w = tw + pad_x * 2
    box_h = th + pad_y * 2

    x0 = (W - box_w) // 2
    if anchor == "bottom":
        y0 = H - box_h - 40
    else:
        y0 = 40
    x1, y1 = x0 + box_w, y0 + box_h

    _draw_rounded_rect(panel_img, (x0, y0, x1, y1), radius=22,
                       fill=(255, 255, 255, 245),
                       outline=(0, 0, 0, 255), outline_width=3)
    _draw_text(panel_img, (x0 + pad_x, y0 + pad_y), lines, font,
               fill=(0, 0, 0, 255), line_gap=line_gap,
               align="center", block_w=tw)


def render_thought(panel_img: Image.Image, text: str) -> None:
    """Cloud-ish ellipse with light fill and dashed-feel double outline."""
    W, H = panel_img.size
    font = _font(26)
    max_text_w = int(W * 0.58)
    lines = _wrap_korean(text, font, max_text_w)
    line_gap = 4
    pad_x, pad_y = 28, 22
    tw, th = _text_block_size(lines, font, line_gap)
    box_w = tw + pad_x * 2
    box_h = th + pad_y * 2
    x0 = (W - box_w) // 2
    y0 = 50
    x1, y1 = x0 + box_w, y0 + box_h

    d = ImageDraw.Draw(panel_img, "RGBA")
    d.ellipse((x0, y0, x1, y1), fill=(248, 248, 248, 235),
              outline=(80, 80, 80, 255), width=2)
    d.ellipse((x0 + 4, y0 + 4, x1 - 4, y1 - 4),
              outline=(150, 150, 150, 200), width=1)
    # small thought puffs pointing down
    for i, r in enumerate([10, 7, 4]):
        cx = W // 2 - 40 - i * 14
        cy = y1 + 12 + i * 16
        d.ellipse((cx - r, cy - r, cx + r, cy + r),
                  fill=(248, 248, 248, 235),
                  outline=(120, 120, 120, 255), width=1)

    _draw_text(panel_img, (x0 + pad_x, y0 + pad_y), lines, font,
               fill=(40, 40, 40, 255), line_gap=line_gap,
               align="center", block_w=tw)


def render_system(panel_img: Image.Image, text: str) -> None:
    """Blue holographic system window: sharp rect, glow border, cyan text."""
    W, H = panel_img.size
    font = _font(32)
    max_text_w = int(W * 0.72)
    lines = _wrap_korean(text, font, max_text_w)
    line_gap = 6
    pad_x, pad_y = 32, 24
    tw, th = _text_block_size(lines, font, line_gap)
    box_w = tw + pad_x * 2
    box_h = th + pad_y * 2
    x0 = (W - box_w) // 2
    y0 = (H - box_h) // 2
    x1, y1 = x0 + box_w, y0 + box_h

    d = ImageDraw.Draw(panel_img, "RGBA")
    # outer glow
    for k in range(6, 0, -1):
        d.rectangle((x0 - k, y0 - k, x1 + k, y1 + k),
                    outline=(91, 192, 255, max(20, 40 - k * 5)), width=1)
    # panel background
    d.rectangle((x0, y0, x1, y1), fill=(0, 30, 80, 215),
                outline=(91, 192, 255, 255), width=3)
    # corner accents
    corner = 14
    for (cx, cy) in [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]:
        d.line([(cx - corner, cy), (cx + corner, cy)], fill=(180, 230, 255, 255), width=2)
        d.line([(cx, cy - corner), (cx, cy + corner)], fill=(180, 230, 255, 255), width=2)

    _draw_text(panel_img, (x0 + pad_x, y0 + pad_y), lines, font,
               fill=(207, 235, 255, 255), line_gap=line_gap,
               stroke_width=1, stroke_fill=(10, 60, 120, 255),
               align="center", block_w=tw)


def render_narration(panel_img: Image.Image, text: str) -> None:
    W, H = panel_img.size
    font = _font(24)
    max_text_w = int(W * 0.86)
    lines = _wrap_korean(text, font, max_text_w)
    line_gap = 4
    pad_x, pad_y = 22, 16
    tw, th = _text_block_size(lines, font, line_gap)
    box_w = max(tw + pad_x * 2, int(W * 0.5))
    box_h = th + pad_y * 2
    x0 = (W - box_w) // 2
    y0 = 16
    x1, y1 = x0 + box_w, y0 + box_h

    d = ImageDraw.Draw(panel_img, "RGBA")
    d.rectangle((x0, y0, x1, y1), fill=(0, 0, 0, 200))
    _draw_text(panel_img, (x0 + pad_x, y0 + pad_y), lines, font,
               fill=(255, 255, 255, 255), line_gap=line_gap,
               align="center", block_w=box_w - pad_x * 2)


def render_sfx(panel_img: Image.Image, items: list[dict]) -> None:
    """Large bold SFX text with thick stroke; scatter by index."""
    W, H = panel_img.size
    positions = [
        (int(W * 0.12), int(H * 0.18)),
        (int(W * 0.62), int(H * 0.34)),
        (int(W * 0.22), int(H * 0.58)),
    ]
    for i, sfx in enumerate(items):
        text = sfx.get("text", "")
        if not text:
            continue
        size = 72 if len(text) <= 3 else 56
        font = _font(size)
        x, y = positions[i % len(positions)]
        d = ImageDraw.Draw(panel_img, "RGBA")
        d.text((x, y), text, font=font,
               fill=(255, 255, 255, 255),
               stroke_width=6, stroke_fill=(0, 0, 0, 255))


def compose_panel(panel: dict, panel_img_path: Path) -> Path:
    panel_img = Image.open(panel_img_path).convert("RGBA")
    target_w = panel["size"]["width"]
    if panel_img.width != target_w:
        ratio = target_w / panel_img.width
        panel_img = panel_img.resize(
            (target_w, int(panel_img.height * ratio)), Image.LANCZOS
        )

    dialogs = panel.get("dialog") or []
    sfx_items = panel.get("sfx") or []

    speech_seen = 0
    for d in dialogs:
        t = d["type"]
        text = d["text"]
        if t == "speech":
            anchor = "bottom" if speech_seen == 0 else "top"
            render_speech(panel_img, text, anchor)
            speech_seen += 1
        elif t == "thought":
            render_thought(panel_img, text)
        elif t == "system":
            render_system(panel_img, text)
        elif t == "narration":
            render_narration(panel_img, text)

    if sfx_items:
        render_sfx(panel_img, sfx_items)

    out = config.COMPOSED_DIR / f"panel_{panel['panel_id']:02d}_final.png"
    panel_img.convert("RGB").save(out, format="PNG")
    return out


def assemble_vertical(composed_paths: list[Path], title: str) -> Path:
    imgs = [Image.open(p).convert("RGB") for p in composed_paths]
    canvas_w = config.CANVAS_WIDTH
    heights = [i.height for i in imgs]
    total_h = (
        config.OUTER_MARGIN * 2
        + sum(heights)
        + config.PANEL_GUTTER * (len(imgs) - 1)
    )
    canvas = Image.new("RGB", (canvas_w, total_h), config.BG_COLOR)
    y = config.OUTER_MARGIN
    for img in imgs:
        canvas.paste(img, (0, y))
        y += img.height + config.PANEL_GUTTER

    out_png = config.OUTPUT_DIR / "final_webtoon.png"
    out_webp = config.OUTPUT_DIR / "final_webtoon.webp"
    canvas.save(out_png, format="PNG")
    canvas.save(out_webp, format="WEBP", quality=90, method=6)
    print(f"[compose] saved {out_png} ({canvas.size[0]}x{canvas.size[1]})")
    print(f"[compose] saved {out_webp}")
    return out_png


def compose(only: list[int] | None = None) -> Path:
    sb = json.loads(config.STORYBOARD_PATH.read_text(encoding="utf-8"))
    composed: list[Path] = []
    for panel in sb["panels"]:
        src_path = config.PANELS_DIR / f"panel_{panel['panel_id']:02d}.png"
        if not src_path.exists():
            raise RuntimeError(f"missing {src_path} — run panels stage first")
        if only and panel["panel_id"] not in only:
            composed.append(config.COMPOSED_DIR / f"panel_{panel['panel_id']:02d}_final.png")
            continue
        composed.append(compose_panel(panel, src_path))

    return assemble_vertical(composed, sb.get("title", "webtoon"))
