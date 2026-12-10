"""Blank template stub — starting point for new reference layouts.

See templates/README.md for how to add grid lookbook, single hero,
price comparison, gift guide, and other layouts from a reference image.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from ..brand import CHARCOAL, GREY, WARM_GREY_PAPER, OutputSize, assert_safe_copy
from ..fonts import body_font, headline_font
from .base import Template


class BlankTemplate(Template):
    """Minimal stub that renders a labeled canvas. Not for production posts."""

    name = "blank"
    show_prices = False

    def select_products(self, catalog: list[dict[str, str]]) -> list[dict[str, str]]:
        # Stub: take nothing — subclasses should pick real products.
        return []

    def render(
        self,
        size: OutputSize,
        products: list[dict[str, str]],
        cutouts: dict[str, Path],
        fonts_dir: Path,
        **kwargs: Any,
    ) -> Image.Image:
        w, h = size.width, size.height
        canvas = Image.new("RGB", (w, h), WARM_GREY_PAPER[:3])
        draw = ImageDraw.Draw(canvas)
        title = "BLANK TEMPLATE"
        assert_safe_copy(title)
        font = headline_font(fonts_dir, max(36, int(w * 0.06)))
        sub = body_font(fonts_dir, max(16, int(w * 0.028)))
        bbox = draw.textbbox((0, 0), title, font=font)
        draw.text(((w - (bbox[2] - bbox[0])) / 2, h * 0.4), title, font=font, fill=CHARCOAL)
        tip = "Copy this module. See templates/README.md"
        tb = draw.textbbox((0, 0), tip, font=sub)
        draw.text(((w - (tb[2] - tb[0])) / 2, h * 0.52), tip, font=sub, fill=GREY)
        return canvas
