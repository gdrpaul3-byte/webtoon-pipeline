# Webtoon Pipeline Design (Demo: "마지막 관문")

**Date:** 2026-04-18
**Status:** Approved
**Goal:** End-to-end prototype that produces a 7-panel vertical-scroll Korean webtoon in Solo-Leveling-style from scenario → storyboard → final PNG.

## Story

Title: **마지막 관문 (The Last Gate)**
Logline: E-rank hunter Junho awakens a system at the brink of death inside a collapsing dungeon.

7 panels:
1. Wide — ruined dungeon entrance, hunter corpses; Junho crawls bleeding
2. Medium — Junho's despairing face: "…이렇게 끝인가"
3. Low-angle — shadow of the Goblin Lord looms over him
4. Extreme close-up — his eyes reflect a blue system window: `[각성 조건 충족]`
5. Full shot — blue aura explodes around him
6. Dynamic — Junho with black rune-dagger dashes at the boss (motion lines, no video)
7. Wide — Junho's back; boss corpse; `[레벨 1 → 레벨 7]`

## Stack

- **Text (scenario / prompts):** Claude
- **Image generation:** nanobanana (Gemini 2.5 Flash Image) via `google-genai` SDK, using `GEMINI_API_KEY`
- **Assembly:** Python + Pillow + Noto Sans KR
- **No GPU, no ComfyUI, no LoRA, no motion.** FAL_KEY exists in `.env` but is unused for this demo.

## Pipeline

```
scenario.md → storyboard.json
            → (1x) character_sheet.png + style_reference.png   [anchors]
            → 7x panel_NN.png                                  [panels]
            → 7x panel_NN_final.png (Pillow speech bubbles)    [compose]
            → final_webtoon.png / .webp                        [compose]
```

Each stage is independently runnable. Outputs cached; `--force` to regenerate. `--only N,M` to regen specific panels.

## Directory

```
webtoon_project/
├── .env                     (existing; GEMINI_API_KEY, FAL_KEY)
├── .gitignore               (existing)
├── README.md
├── requirements.txt
├── story/
│   ├── scenario.md
│   └── storyboard.json
├── prompts/
│   ├── style_guide.txt
│   └── character_sheet.txt
├── src/
│   ├── __init__.py
│   ├── config.py            (.env loader, paths)
│   ├── nanobanana.py        (Gemini Image API wrapper)
│   ├── anchor.py            (character_sheet + style_reference)
│   ├── panels.py            (per-panel generation)
│   ├── compose.py           (Pillow bubbles + vertical assembly)
│   └── run.py               (CLI entrypoint)
├── assets/fonts/NotoSansKR-Bold.ttf
└── output/                  (gitignored)
    ├── anchors/
    ├── panels/
    └── final_webtoon.png
```

## Storyboard Schema (per panel)

```json
{
  "panel_id": 4,
  "shot": "extreme close-up",
  "camera": "eye-level",
  "subject": "Junho's eyes reflecting a blue system window",
  "pose": "wide-eyed, shocked, frozen",
  "setting": "dark dungeon debris, faint blue glow",
  "mood": "awe, turning point",
  "dialog": [{"type": "system", "text": "[각성 조건 충족]"}],
  "sfx": [],
  "size": {"width": 900, "height": 1000}
}
```

## Character & Style Anchors

**Style descriptor** (applied to every image call):
> Korean manhwa, vertical webtoon, dark urban fantasy, painterly digital rendering, high-contrast chiaroscuro, volumetric blue magical aura, desaturated palette with electric-blue accents, cinematic wide color grading, sharp linework, semi-realistic anatomy, no text, no watermark.

**Junho spec:**
> Male, late 20s, Korean, slim athletic, 178cm, black messy short hair, sharp dark eyes, small scar on left eyebrow, worn charcoal hunter jacket, dark cargo pants, black combat boots, dog tags, matte-black rune dagger.

**Anchor strategy:**
1. Generate `character_sheet.png` (turnaround + expression grid) once.
2. Generate `style_reference.png` (neutral dungeon scene) once.
3. Every panel call: pass character_sheet + style_reference + previous panel (from panel 2 on) as multimodal inputs plus per-panel prompt, instructing the model to keep Junho's face/outfit consistent.
4. No text/UI baked into images — all dialog rendered later by Pillow.

## Speech Bubbles (Pillow)

| Type | Shape | Background | Border | Font | Color |
|---|---|---|---|---|---|
| speech | rounded rect + tail | `#FFF` | 2px `#000` | Noto Sans KR Bold 22pt | `#000` |
| thought | cloud + dashed | `#F8F8F8` | dashed `#666` | Noto Sans KR Medium 20pt | `#333` |
| system | right-angle rect | `rgba(0,30,80,0.85)` | 2px `#5BC0FF` glow | Noto Sans KR Bold 24pt | `#CFEBFF` |
| narration | top banner rect | `rgba(0,0,0,0.75)` | none | Noto Sans KR Bold 20pt | `#FFF` |
| sfx | free placement | — | stroke outline | Black Han Sans 40pt+ | varies |

Rules:
- Placement respects top-to-bottom reading order.
- Word-wrap on 어절 (whitespace) boundaries, never mid-syllable.
- Subject safe-zone (`subject_bbox` in storyboard, optional) avoids covering faces.

## Vertical Assembly

- Canvas width: 900px
- Panel gutter: 24px solid `#0A0A0A`
- Top/bottom margin: 40px
- Final: `output/final_webtoon.png` + `.webp`

## Ops

- Retries: 3x exponential backoff on API errors
- Content-policy rejections: 1 softened retry, then surface to user
- Per-image meta sidecar (`panel_NN.meta.json`): prompt, seed, timestamp
- Run log: `output/run_log.jsonl`

## Est. Cost (one clean run)

~$0.56 (11 nanobanana calls × ~$0.04, including 5 regen buffer)

## CLI

```bash
python -m src.run anchors
python -m src.run panels [--only 3,5] [--force]
python -m src.run compose [--only 3,5]
python -m src.run all
```

## Out of scope

- Video/motion (Kling)
- Automatic quality scoring
- Multiple characters beyond Junho (boss is silhouetted only)
- Web UI
