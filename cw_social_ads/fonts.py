"""Download and cache free Google Fonts (Playfair Display, DM Serif Display, Inter)."""

from __future__ import annotations

import logging
from pathlib import Path

import requests
from PIL import ImageFont

log = logging.getLogger(__name__)

# fontsource CDN mirrors of Google Fonts (OFL). Free, no API key.
FONT_FILES: dict[str, list[str]] = {
    "PlayfairDisplay-Bold.ttf": [
        "https://cdn.jsdelivr.net/fontsource/fonts/playfair-display@latest/latin-700-normal.ttf",
        "https://github.com/google/fonts/raw/main/ofl/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    ],
    "PlayfairDisplay-Regular.ttf": [
        "https://cdn.jsdelivr.net/fontsource/fonts/playfair-display@latest/latin-400-normal.ttf",
        "https://github.com/google/fonts/raw/main/ofl/playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf",
    ],
    "DMSerifDisplay-Regular.ttf": [
        "https://cdn.jsdelivr.net/fontsource/fonts/dm-serif-display@latest/latin-400-normal.ttf",
        "https://github.com/google/fonts/raw/main/ofl/dmserifdisplay/DMSerifDisplay-Regular.ttf",
    ],
    "Inter-Regular.ttf": [
        "https://cdn.jsdelivr.net/fontsource/fonts/inter@latest/latin-400-normal.ttf",
        "https://github.com/rsms/inter/raw/master/docs/font-files/Inter-Regular.otf",
    ],
    "Inter-SemiBold.ttf": [
        "https://cdn.jsdelivr.net/fontsource/fonts/inter@latest/latin-600-normal.ttf",
        "https://github.com/rsms/inter/raw/master/docs/font-files/Inter-SemiBold.otf",
    ],
}


def ensure_fonts(fonts_dir: Path) -> Path:
    fonts_dir.mkdir(parents=True, exist_ok=True)
    session = requests.Session()
    session.headers.update({"User-Agent": "ColdestWintersSocialAds/0.1"})

    for filename, urls in FONT_FILES.items():
        dest = fonts_dir / filename
        if dest.exists() and dest.stat().st_size > 1000:
            continue
        last_err: Exception | None = None
        for url in urls:
            try:
                log.info("Downloading font %s", url)
                r = session.get(url, timeout=60)
                r.raise_for_status()
                dest.write_bytes(r.content)
                if dest.exists() and dest.stat().st_size > 1000:
                    break
            except Exception as exc:  # noqa: BLE001 — try next mirror
                last_err = exc
                log.warning("Font download failed (%s): %s", url, exc)
        if not dest.exists() or dest.stat().st_size < 1000:
            raise RuntimeError(f"Could not download font {filename}: {last_err}")
    return fonts_dir


def load_font(fonts_dir: Path, name: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = fonts_dir / name
    if not path.exists():
        ensure_fonts(fonts_dir)
    try:
        return ImageFont.truetype(str(path), size=size)
    except OSError:
        log.warning("Falling back to default font for %s", name)
        return ImageFont.load_default()


def headline_font(fonts_dir: Path, size: int) -> ImageFont.ImageFont:
    return load_font(fonts_dir, "PlayfairDisplay-Bold.ttf", size)


def display_font(fonts_dir: Path, size: int) -> ImageFont.ImageFont:
    return load_font(fonts_dir, "DMSerifDisplay-Regular.ttf", size)


def body_font(fonts_dir: Path, size: int, semibold: bool = False) -> ImageFont.ImageFont:
    name = "Inter-SemiBold.ttf" if semibold else "Inter-Regular.ttf"
    return load_font(fonts_dir, name, size)
