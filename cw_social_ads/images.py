"""Download product images, rembg cutouts, edge cleanup, soft drop shadows."""

from __future__ import annotations

import hashlib
import logging
from functools import lru_cache
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageFilter

log = logging.getLogger(__name__)

USER_AGENT = "ColdestWintersSocialAds/0.1 (+https://coldestwinters.com)"


@lru_cache(maxsize=1)
def _rembg_session():
    from rembg import new_session

    # u2net is free/local via rembg; first run downloads model weights.
    return new_session("u2net")


def _hash_url(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]


def download_image(url: str, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    r = requests.get(url, timeout=90, headers={"User-Agent": USER_AGENT})
    r.raise_for_status()
    dest.write_bytes(r.content)
    return dest


def clean_alpha_edges(img: Image.Image, erode: int = 1, feather: float = 1.2) -> Image.Image:
    """Remove rembg halos: slight alpha erode + feather, keep RGB of opaque pixels."""
    rgba = img.convert("RGBA")
    arr = np.array(rgba)
    alpha = arr[:, :, 3].astype(np.float32)

    # Binary-ish mask then morphological erode via min filter on alpha
    mask = (alpha > 8).astype(np.uint8) * 255
    mask_img = Image.fromarray(mask, mode="L")
    for _ in range(max(0, erode)):
        mask_img = mask_img.filter(ImageFilter.MinFilter(3))
    if feather > 0:
        mask_img = mask_img.filter(ImageFilter.GaussianBlur(radius=feather))

    new_alpha = np.array(mask_img).astype(np.float32)
    # Soften remaining fringe: zero RGB where nearly transparent
    out = arr.copy()
    out[:, :, 3] = np.clip(new_alpha, 0, 255).astype(np.uint8)
    fringe = out[:, :, 3] < 40
    out[fringe, 0:3] = 0
    return Image.fromarray(out, mode="RGBA")


def remove_background(src: Path, dest: Path) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    from io import BytesIO

    from rembg import remove

    with Image.open(src) as im:
        im = im.convert("RGBA")
        cut = remove(im, session=_rembg_session())
        if not isinstance(cut, Image.Image):
            cut = Image.open(BytesIO(cut)).convert("RGBA")
        cleaned = clean_alpha_edges(cut)
        cleaned.save(dest, format="PNG")
    return dest


def soft_drop_shadow(
    cutout: Image.Image,
    offset: tuple[int, int] = (8, 12),
    blur: float = 14.0,
    opacity: int = 70,
) -> Image.Image:
    """Return RGBA canvas of cutout with soft shadow underneath (same size + pad)."""
    cut = cutout.convert("RGBA")
    pad = int(blur * 2) + max(abs(offset[0]), abs(offset[1])) + 4
    w, h = cut.size
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))

    alpha = cut.split()[-1]
    shadow = Image.new("RGBA", cut.size, (0, 0, 0, 0))
    shadow_alpha = alpha.point(lambda a: int(a * opacity / 255) if a else 0)
    shadow.putalpha(shadow_alpha)
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=blur))

    sx = pad + offset[0]
    sy = pad + offset[1]
    canvas.alpha_composite(shadow, (sx, sy))
    canvas.alpha_composite(cut, (pad, pad))
    return canvas


def trim_transparent(img: Image.Image, padding: int = 4) -> Image.Image:
    rgba = img.convert("RGBA")
    bbox = rgba.getbbox()
    if not bbox:
        return rgba
    l, t, r, b = bbox
    l = max(0, l - padding)
    t = max(0, t - padding)
    r = min(rgba.width, r + padding)
    b = min(rgba.height, b + padding)
    return rgba.crop((l, t, r, b))


def product_image_url(row: dict[str, str]) -> str:
    """Accept either task CSV header ('image URL') or snake_case."""
    return row.get("image URL") or row.get("image_url") or ""


def prepare_product_cutout(
    image_url: str,
    handle: str,
    cache_dir: Path,
    force: bool = False,
) -> Path:
    """Download → rembg → clean edges. Returns path to cutout PNG."""
    raw_dir = cache_dir / "images"
    cut_dir = cache_dir / "cutouts"
    raw_dir.mkdir(parents=True, exist_ok=True)
    cut_dir.mkdir(parents=True, exist_ok=True)

    key = f"{handle}_{_hash_url(image_url)}"
    raw_path = raw_dir / f"{key}.bin"
    # Detect extension loosely
    ext = ".jpg"
    lower = image_url.lower().split("?", 1)[0]
    for candidate in (".png", ".webp", ".jpeg", ".jpg"):
        if lower.endswith(candidate):
            ext = candidate if candidate != ".jpeg" else ".jpg"
            break
    raw_path = raw_dir / f"{key}{ext}"
    cut_path = cut_dir / f"{key}.png"

    if force and cut_path.exists():
        cut_path.unlink()

    download_image(image_url, raw_path)
    if cut_path.exists() and cut_path.stat().st_size > 0 and not force:
        return cut_path

    log.info("Cutting out %s", handle)
    remove_background(raw_path, cut_path)
    return cut_path


def load_cutout_with_shadow(
    cut_path: Path,
    max_side: int,
    shadow: bool = True,
) -> Image.Image:
    with Image.open(cut_path) as im:
        cut = trim_transparent(im.convert("RGBA"))
    # Scale so longest side ≈ max_side
    w, h = cut.size
    scale = max_side / max(w, h)
    if scale != 1.0:
        cut = cut.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)
    if shadow:
        return soft_drop_shadow(cut)
    return cut
