from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

FAL_KEY = os.environ.get("FAL_KEY", "").strip()
if not FAL_KEY:
    raise RuntimeError("FAL_KEY missing in .env")
# fal_client reads FAL_KEY from env — ensure it is set after dotenv load
os.environ["FAL_KEY"] = FAL_KEY

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()  # currently unused

# fal.ai nano-banana routes
FAL_NB_TEXT_ROUTE = "fal-ai/nano-banana"
FAL_NB_EDIT_ROUTE = "fal-ai/nano-banana/edit"

STORY_DIR      = ROOT / "story"
PROMPTS_DIR    = ROOT / "prompts"
ASSETS_DIR     = ROOT / "assets"
FONTS_DIR      = ASSETS_DIR / "fonts"
OUTPUT_DIR     = ROOT / "output"
ANCHORS_DIR    = OUTPUT_DIR / "anchors"
PANELS_DIR     = OUTPUT_DIR / "panels"
COMPOSED_DIR   = OUTPUT_DIR / "composed"

FONT_BOLD = FONTS_DIR / "NotoSansKR-Bold.otf"

STORYBOARD_PATH = STORY_DIR / "storyboard.json"
STYLE_GUIDE_PATH = PROMPTS_DIR / "style_guide.txt"
CHARACTER_SHEET_PROMPT_PATH = PROMPTS_DIR / "character_sheet.txt"

CHARACTER_SHEET_IMG = ANCHORS_DIR / "character_sheet.png"
STYLE_REFERENCE_IMG = ANCHORS_DIR / "style_reference.png"

RUN_LOG = OUTPUT_DIR / "run_log.jsonl"

CANVAS_WIDTH = 900
PANEL_GUTTER = 24
OUTER_MARGIN = 40
BG_COLOR = (10, 10, 10)

for d in (OUTPUT_DIR, ANCHORS_DIR, PANELS_DIR, COMPOSED_DIR):
    d.mkdir(parents=True, exist_ok=True)
