"""Thin wrapper over fal.ai's nano-banana (Gemini 2.5 Flash Image) routes.

Two modes:
  - text-to-image when no references are given (fal-ai/nano-banana)
  - edit mode when one or more reference images are passed (fal-ai/nano-banana/edit)
"""
from __future__ import annotations
import io
import json
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence, Union

from PIL import Image
import fal_client

from . import config
from .config import FAL_NB_TEXT_ROUTE, FAL_NB_EDIT_ROUTE, RUN_LOG

ImageInput = Union[Image.Image, Path, str]


@dataclass
class GenerationResult:
    image: Image.Image
    raw_bytes: bytes


def _log(event: dict) -> None:
    event = {"ts": time.time(), **event}
    with open(RUN_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def _ensure_path(item: ImageInput) -> Path:
    """Materialize any input into a local file path (fal_client uploads files)."""
    if isinstance(item, (str, Path)):
        return Path(item)
    # PIL.Image -> temp file
    import tempfile
    f = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    f.close()
    tmp = Path(f.name)
    item.save(tmp, format="PNG")
    return tmp


def _upload(path: Path) -> str:
    url = fal_client.upload_file(str(path))
    return url


def _download(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def generate_image(
    prompt: str,
    references: Sequence[ImageInput] = (),
    *,
    label: str = "",
    max_retries: int = 3,
) -> GenerationResult:
    route = FAL_NB_EDIT_ROUTE if references else FAL_NB_TEXT_ROUTE
    arguments: dict = {
        "prompt": prompt,
        "num_images": 1,
        "output_format": "png",
    }
    if references:
        ref_urls: list[str] = []
        for ref in references:
            p = _ensure_path(ref)
            ref_urls.append(_upload(p))
        arguments["image_urls"] = ref_urls

    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            result = fal_client.subscribe(
                route, arguments=arguments, with_logs=False,
            )
            images = result.get("images") or []
            if not images:
                raise RuntimeError(f"no images in result: {result!r}")
            img_url = images[0].get("url")
            if not img_url:
                raise RuntimeError(f"no url in first image: {images[0]!r}")
            img_bytes = _download(img_url)
            img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
            _log({
                "event": "image_ok",
                "label": label,
                "route": route,
                "attempt": attempt,
                "prompt_head": prompt[:200],
                "refs": len(arguments.get("image_urls", [])),
                "size": img.size,
            })
            return GenerationResult(image=img, raw_bytes=img_bytes)
        except Exception as e:
            last_err = e
            _log({"event": "image_err", "label": label, "attempt": attempt, "err": str(e)[:500]})
            if attempt < max_retries:
                time.sleep(1.0 * (3 ** (attempt - 1)))

    raise RuntimeError(f"generate_image failed for {label!r}: {last_err}")


def save_image(result: GenerationResult, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    result.image.save(path, format="PNG")
    return path
