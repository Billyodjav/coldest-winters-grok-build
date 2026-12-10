"""Platform captions in first-person Andre voice. Never posts — write-only files."""

from __future__ import annotations

from pathlib import Path

from .brand import (
    OWNERSHIP_LINE,
    SIGNED_ANDRE_CAPTIONS,
    SITE_URL,
    assert_safe_copy,
    filter_hashtags,
)

HASHTAGS = filter_hashtags(
    ["#ColdestWinters", "#ChicagoWinter", "#HolidayCollection", "#BuiltForTheCold", "#MerryColdmas"]
)


def holiday_tree_captions() -> str:
    ig = (
        "I laid the 2026 Holiday Collection out on paper the way we build for winter — "
        "piece by piece, no filler. Pants hold the base. A throw keeps the trunk honest. "
        f"{OWNERSHIP_LINE}. "
        f"Shop the flat-lay: {SITE_URL}\n\n"
        f"{SIGNED_ANDRE_CAPTIONS}\n"
        f"{' '.join(HASHTAGS)}"
    )
    threads = (
        "Merry Coldmas from the studio. Real products only — overhead, warm grey paper, "
        "ice-blue flake on top. Chicago roots. Built for the cold.\n"
        f"{SITE_URL}\n\n"
        f"{SIGNED_ANDRE_CAPTIONS}\n"
        f"{' '.join(HASHTAGS[:3])}"
    )
    x = (
        "MERRY COLDMAS. 2026 Holiday Collection flat-lay — pants as the base, throw as the trunk. "
        f"{OWNERSHIP_LINE}. {SITE_URL}\n\n"
        f"{SIGNED_ANDRE_CAPTIONS}\n"
        f"{' '.join(HASHTAGS[:3])}"
    )
    pinterest_title = "Merry Coldmas — Coldest Winters 2026 Holiday Collection Flat-Lay"
    pinterest_desc = (
        "Overhead Christmas-tree layout of real Coldest Winters products on warm grey paper. "
        f"{OWNERSHIP_LINE}. Chicago roots. Built for the cold. "
        f"Shop: {SITE_URL}\n\n"
        f"{SIGNED_ANDRE_CAPTIONS}\n"
        f"{' '.join(HASHTAGS)}"
    )
    snapchat = (
        "Holiday flat-lay from Andre — Merry Coldmas. "
        f"Tap through: {SITE_URL}\n\n"
        f"{SIGNED_ANDRE_CAPTIONS}"
    )

    for block in (ig, threads, x, pinterest_title, pinterest_desc, snapchat):
        assert_safe_copy(block)

    return f"""# Captions — holiday_tree
# Generated locally. Do NOT auto-post. Human review required.

## Instagram
{ig}

## Threads
{threads}

## X
{x}

## Pinterest
**Title:** {pinterest_title}

**Description:**
{pinterest_desc}

## Snapchat
{snapchat}
"""


def blank_captions() -> str:
    body = (
        "Blank template stub — replace with layout-specific copy before publishing.\n"
        f"{SITE_URL}\n\n"
        f"{SIGNED_ANDRE_CAPTIONS}\n"
        f"{' '.join(HASHTAGS[:3])}"
    )
    assert_safe_copy(body)
    return f"""# Captions — blank
# Stub only. Do NOT post.

## Instagram
{body}

## Threads
{body}

## X
{body}

## Pinterest
**Title:** Coldest Winters — layout stub

**Description:**
{body}

## Snapchat
{body}
"""


CAPTION_BUILDERS = {
    "holiday_tree": holiday_tree_captions,
    "blank": blank_captions,
}


def write_captions(template: str, out_dir: Path) -> Path:
    builder = CAPTION_BUILDERS.get(template)
    if builder is None:
        text = blank_captions().replace("blank", template)
    else:
        text = builder()
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "captions.md"
    path.write_text(text, encoding="utf-8")
    return path
