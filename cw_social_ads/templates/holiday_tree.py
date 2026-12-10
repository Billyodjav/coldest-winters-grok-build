"""Holiday tree flat-lay template — 15–25 real products as a Christmas tree."""

from __future__ import annotations

import logging
import math
import random
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from ..brand import (
    BLACK,
    CHARCOAL,
    FOOTER_DOMAIN,
    GREY,
    ICE_BLUE,
    OWNERSHIP_LINE,
    SIGNED_ANDRE,
    SNOW_WHITE,
    WARM_GREY_PAPER,
    OutputSize,
    assert_safe_copy,
)
from ..fonts import body_font, display_font, headline_font
from ..images import load_cutout_with_shadow
from .base import Template

log = logging.getLogger(__name__)

PANT_TYPES = {
    "pants",
    "jeans",
    "denim",
    "denim jeans",
    "women's bottoms",
}
PANT_TITLE_HINTS = ("pant", "jogger", "sweatpant", "cargo", "denim", "trouser")
THROW_TYPES = {"throws", "blankets", "wearable blanket"}
THROW_TITLE_HINTS = ("throw", "blanket")
APPAREL_TYPES = {
    "hoodie",
    "hoodies",
    "jacket",
    "coat",
    "sweatshirt",
    "crewneck",
    "mock neck",
    "fleece",
    "fleece sets",
    "sherpa",
    "cardigan",
    "vest",
    "blazer",
    "t-shirt",
    "t-shirts",
    "beanies",
    "scarves",
    "socks",
}


def _is_pant(row: dict[str, str]) -> bool:
    pt = (row.get("product_type") or "").strip().lower()
    title = (row.get("title") or "").lower()
    if pt in PANT_TYPES:
        return True
    return any(h in title for h in PANT_TITLE_HINTS)


def _is_throw(row: dict[str, str]) -> bool:
    pt = (row.get("product_type") or "").strip().lower()
    title = (row.get("title") or "").lower()
    if pt in THROW_TYPES:
        return True
    return any(h in title for h in THROW_TITLE_HINTS) and "hoodie" not in title


def _is_apparel(row: dict[str, str]) -> bool:
    if _is_pant(row) or _is_throw(row):
        return False
    pt = (row.get("product_type") or "").strip().lower()
    title = (row.get("title") or "").lower()
    if pt in APPAREL_TYPES:
        return True
    hints = (
        "hoodie",
        "jacket",
        "crew",
        "mock",
        "fleece",
        "beanie",
        "scarf",
        "tee",
        "sweatshirt",
        "bomber",
        "vest",
        "coat",
        "quarter-zip",
        "quarter zip",
    )
    return any(h in title for h in hints)


def draw_snowflake(
    draw: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    radius: float,
    color: tuple[int, int, int, int] = ICE_BLUE,
    width: int = 3,
) -> None:
    """Simple drawn 6-point ice-blue snowflake (vector strokes, not a logo)."""
    for i in range(6):
        angle = math.radians(i * 60)
        x2 = cx + radius * math.cos(angle)
        y2 = cy + radius * math.sin(angle)
        draw.line([(cx, cy), (x2, y2)], fill=color, width=width)
        # Side branches
        for t in (0.45, 0.72):
            bx = cx + radius * t * math.cos(angle)
            by = cy + radius * t * math.sin(angle)
            for sign in (-1, 1):
                ba = angle + sign * math.radians(40)
                bl = radius * 0.22
                draw.line(
                    [(bx, by), (bx + bl * math.cos(ba), by + bl * math.sin(ba))],
                    fill=color,
                    width=max(1, width - 1),
                )
    # Center hub
    hub = max(2, int(radius * 0.08))
    draw.ellipse([cx - hub, cy - hub, cx + hub, cy + hub], fill=color)


def tree_slot_centers(
    width: int,
    height: int,
    rows: list[int],
    top_y: float,
    bottom_y: float,
) -> list[tuple[float, float, float]]:
    """Return (x, y, max_side) for each product slot in a triangular tree."""
    slots: list[tuple[float, float, float]] = []
    n_rows = len(rows)
    usable_h = bottom_y - top_y
    for ri, count in enumerate(rows):
        y = top_y + (ri + 0.5) * (usable_h / n_rows)
        # Row width grows toward base
        row_span = width * (0.22 + 0.55 * (ri / max(1, n_rows - 1)))
        # max product size for this row
        max_side = min(width * 0.22, (row_span / max(count, 1)) * 0.95, usable_h / n_rows * 1.15)
        if count == 1:
            xs = [width / 2]
        else:
            left = (width - row_span) / 2
            xs = [left + (i + 0.5) * (row_span / count) for i in range(count)]
        # slight stagger
        for i, x in enumerate(xs):
            jitter_y = ((i % 3) - 1) * max_side * 0.04
            slots.append((x, y + jitter_y, max_side))
    return slots


class HolidayTreeTemplate(Template):
    name = "holiday_tree"
    show_prices = False
    headline = "MERRY COLDMAS"
    alt_headline = "COLDEST WINTERS"
    subtitle = "2026 / HOLIDAY / Collection"
    note_lines = (
        "Winter gear, laid out like we mean it.",
        "Real products. Real cold.",
        "Chicago roots. Built for the cold.",
    )

    def select_products(self, catalog: list[dict[str, str]]) -> list[dict[str, str]]:
        # Prefer neutrals for this layout (palette rule: no gold/red/green accents).
        def _neutral_ok(row: dict[str, str]) -> bool:
            t = (row.get("title") or "").lower().replace("-", " ")
            banned = ("gold", "golden", "crimson", "scarlet", "emerald kelly")
            # Avoid Christmas red/green naming and metallic gold SKUs in this layout.
            if any(b in t for b in banned):
                return False
            if " red " in f" {t} " or t.endswith(" red") or t.startswith("red "):
                return False
            if " green " in f" {t} " or t.endswith(" green") or t.startswith("green "):
                return False
            return True

        usable = [r for r in catalog if _neutral_ok(r)]
        pants = [r for r in usable if _is_pant(r)]
        throws = [r for r in usable if _is_throw(r)]
        apparel = [r for r in usable if _is_apparel(r)]
        other = [
            r
            for r in usable
            if r not in pants and r not in throws and r not in apparel
        ]

        rng = random.Random(2026)  # deterministic holiday pick
        rng.shuffle(pants)
        rng.shuffle(throws)
        rng.shuffle(apparel)
        rng.shuffle(other)

        # Tree body rows: 1+2+3+4+5 = 15 (+ optional extras) → target 18–22
        body_n = 18
        body: list[dict[str, str]] = []
        for pool in (apparel, other, pants[4:], throws[1:]):
            for r in pool:
                if r in body:
                    continue
                body.append(r)
                if len(body) >= body_n:
                    break
            if len(body) >= body_n:
                break

        base_pants = pants[:4] if len(pants) >= 4 else pants
        # If not enough pants, fill from body leftovers
        while len(base_pants) < 3 and body:
            # Prefer leftover bottoms-like from other
            cand = next((r for r in other if r not in body and r not in base_pants), None)
            if cand is None:
                break
            base_pants.append(cand)

        trunk = throws[:1]
        if not trunk:
            # fallback: largest-looking blanket-ish from catalog
            trunk = [r for r in catalog if "sherpa" in (r.get("title") or "").lower()][:1]
        if not trunk and catalog:
            trunk = [catalog[0]]

        # Deduplicate while preserving roles: body → base → trunk
        chosen: list[dict[str, str]] = []
        seen: set[str] = set()

        def add(rows: list[dict[str, str]]) -> None:
            for r in rows:
                h = r["handle"]
                if h in seen:
                    continue
                seen.add(h)
                chosen.append(r)

        add(body)
        add(base_pants)
        add(trunk)

        # Clamp 15–25
        if len(chosen) < 15:
            for r in catalog:
                if r["handle"] not in seen:
                    chosen.append(r)
                    seen.add(r["handle"])
                if len(chosen) >= 15:
                    break
        if len(chosen) > 25:
            # keep trunk + base + trimmed body
            trunk_h = {r["handle"] for r in trunk}
            base_h = {r["handle"] for r in base_pants}
            keep = [r for r in chosen if r["handle"] in trunk_h or r["handle"] in base_h]
            rest = [r for r in chosen if r["handle"] not in trunk_h and r["handle"] not in base_h]
            chosen = rest[: 25 - len(keep)] + keep

        trunk_handles = {r["handle"] for r in trunk}
        base_handles = {r["handle"] for r in base_pants}
        out: list[dict[str, str]] = []
        for r in chosen:
            rr = dict(r)
            if rr["handle"] in trunk_handles:
                rr["_role"] = "trunk"
            elif rr["handle"] in base_handles:
                rr["_role"] = "base"
            else:
                rr["_role"] = "tree"
            out.append(rr)

        log.info(
            "holiday_tree selected %s products (tree=%s base=%s trunk=%s)",
            len(out),
            sum(1 for r in out if r["_role"] == "tree"),
            sum(1 for r in out if r["_role"] == "base"),
            sum(1 for r in out if r["_role"] == "trunk"),
        )
        return out

    def render(
        self,
        size: OutputSize,
        products: list[dict[str, str]],
        cutouts: dict[str, Path],
        fonts_dir: Path,
        headline_mode: str = "merry",
        **kwargs: Any,
    ) -> Image.Image:
        w, h = size.width, size.height
        canvas = Image.new("RGBA", (w, h), WARM_GREY_PAPER)
        draw = ImageDraw.Draw(canvas)

        # --- Typography regions ---
        margin = int(w * 0.055)
        # Subtitle top-left
        sub_font = body_font(fonts_dir, max(18, int(w * 0.028)), semibold=True)
        draw.text((margin, int(h * 0.035)), self.subtitle, font=sub_font, fill=CHARCOAL)

        # Top-right note
        note_font = body_font(fonts_dir, max(14, int(w * 0.022)))
        sign_font = body_font(fonts_dir, max(13, int(w * 0.02)))
        note_block = "\n".join(self.note_lines)
        assert_safe_copy(note_block + "\n" + SIGNED_ANDRE + "\n" + OWNERSHIP_LINE)
        # Measure and right-align
        note_y = int(h * 0.03)
        for i, line in enumerate(self.note_lines):
            bbox = draw.textbbox((0, 0), line, font=note_font)
            tw = bbox[2] - bbox[0]
            draw.text((w - margin - tw, note_y + i * int(h * 0.022)), line, font=note_font, fill=GREY)
        sign = SIGNED_ANDRE
        bbox = draw.textbbox((0, 0), sign, font=sign_font)
        tw = bbox[2] - bbox[0]
        draw.text(
            (w - margin - tw, note_y + len(self.note_lines) * int(h * 0.022) + 4),
            sign,
            font=sign_font,
            fill=CHARCOAL,
        )

        # Headline
        if headline_mode == "alt":
            title = self.alt_headline
            title_color = ICE_BLUE
        else:
            title = self.headline
            title_color = BLACK
        assert_safe_copy(title)
        h_font = headline_font(fonts_dir, max(42, int(w * 0.078)))
        bbox = draw.textbbox((0, 0), title, font=h_font)
        tw = bbox[2] - bbox[0]
        title_y = int(h * 0.12)
        draw.text(((w - tw) / 2, title_y), title, font=h_font, fill=title_color)

        # Ownership whisper under headline (compliant wording)
        own_font = body_font(fonts_dir, max(12, int(w * 0.018)))
        ob = draw.textbbox((0, 0), OWNERSHIP_LINE, font=own_font)
        draw.text(((w - (ob[2] - ob[0])) / 2, title_y + (bbox[3] - bbox[1]) + 8), OWNERSHIP_LINE, font=own_font, fill=GREY)

        tree_products = [p for p in products if p.get("_role") == "tree"]
        base_products = [p for p in products if p.get("_role") == "base"]
        trunk_products = [p for p in products if p.get("_role") == "trunk"]

        # Layout bands (scale with aspect)
        tree_top = int(h * 0.22)
        tree_bottom = int(h * 0.72)
        base_y = int(h * 0.76)
        trunk_y = int(h * 0.86)
        footer_y = int(h * 0.945)

        # Snowflake above tree tip
        flake_r = w * 0.045
        flake_cy = tree_top - flake_r * 0.2
        draw_snowflake(draw, w / 2, flake_cy, flake_r, color=ICE_BLUE, width=max(2, int(w * 0.004)))

        # Tree row structure based on count
        n = len(tree_products)
        if n <= 15:
            rows = [1, 2, 3, 4, 5]
        elif n <= 18:
            rows = [1, 2, 3, 4, 5, 3]
        elif n <= 21:
            rows = [1, 2, 3, 4, 5, 6]
        else:
            rows = [1, 2, 3, 4, 5, 6, 4]
        # Trim rows to product count
        flat = []
        for c in rows:
            flat.append(c)
        while sum(flat) > n and flat:
            if flat[-1] > 1:
                flat[-1] -= 1
            else:
                flat.pop()
        while sum(flat) < n:
            flat[-1] = flat[-1] + 1 if flat else 1
            if not flat:
                flat = [n]
                break

        slots = tree_slot_centers(w, h, flat, tree_top, tree_bottom)
        for product, (cx, cy, max_side) in zip(tree_products, slots):
            path = cutouts.get(product["handle"])
            if not path:
                continue
            sprite = load_cutout_with_shadow(path, max_side=int(max_side))
            canvas.alpha_composite(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)))

        # Base row — pants
        if base_products:
            span = w * 0.78
            left = (w - span) / 2
            max_side = min(w * 0.2, h * 0.12)
            for i, product in enumerate(base_products[:5]):
                path = cutouts.get(product["handle"])
                if not path:
                    continue
                sprite = load_cutout_with_shadow(path, max_side=int(max_side))
                x = left + (i + 0.5) * (span / max(len(base_products[:5]), 1)) - sprite.width / 2
                canvas.alpha_composite(sprite, (int(x), int(base_y - sprite.height / 2)))

        # Trunk — throw
        if trunk_products:
            product = trunk_products[0]
            path = cutouts.get(product["handle"])
            if path:
                sprite = load_cutout_with_shadow(path, max_side=int(min(w * 0.28, h * 0.12)))
                canvas.alpha_composite(
                    sprite,
                    (int(w / 2 - sprite.width / 2), int(trunk_y - sprite.height / 2)),
                )

        # Footer
        foot_font = display_font(fonts_dir, max(16, int(w * 0.032)))
        fb = draw.textbbox((0, 0), FOOTER_DOMAIN, font=foot_font)
        draw.text(((w - (fb[2] - fb[0])) / 2, footer_y), FOOTER_DOMAIN, font=foot_font, fill=CHARCOAL)

        return canvas.convert("RGB")
