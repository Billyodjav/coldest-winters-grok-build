"""Brand rules enforced in code for Coldest Winters social ad graphics."""

from __future__ import annotations

import re
from dataclasses import dataclass

# Palette — black / charcoal / grey / snow white + optional ice blue.
# Task CW social-ads exception: ice blue #5BA4D9 is allowed for these ad
# graphics (site social tiles remain white+black elsewhere).
BLACK = (0, 0, 0, 255)
CHARCOAL = (36, 36, 36, 255)
GREY = (120, 120, 120, 255)
WARM_GREY_PAPER = (232, 228, 222, 255)
SNOW_WHITE = (250, 250, 248, 255)
ICE_BLUE = (91, 164, 217, 255)  # #5BA4D9

FORBIDDEN_ACCENT_HINTS = (
    "gold",
    "golden",
    "#ffd700",
    "#c9a227",
    "christmas red",
    "holiday green",
)

# Free Google Fonts only.
ALLOWED_FONTS = ("Playfair Display", "DM Serif Display", "Inter")

SITE_URL = "https://coldestwinters.com"
FOOTER_DOMAIN = "COLDESTWINTERS.COM"

# Ownership line — never "made in Chicago".
OWNERSHIP_LINE = "Chicago-area owned and operated"

SIGNED_ANDRE = "— Andre, Creative Director"
SIGNED_ANDRE_CAPTIONS = "— Andre, Coldest Winters Creative Director"

FORBIDDEN_HASHTAGS = {"#fyp", "#viral"}

# Third-party / competitor brand signals in titles, handles, or alt text.
FOREIGN_BRAND_PATTERNS = [
    r"\bnobis\b",
    r"\bnike\b",
    r"\badidas\b",
    r"\bnorth\s*face\b",
    r"\bpatagonia\b",
    r"\bcanada\s*goose\b",
    r"\bcarhartt\b",
    r"\bcolumbia\b",
    r"\bthe\s*north\s*face\b",
    r"\blululemon\b",
    r"\bugg\b",
    r"\bsupreme\b",
    r"\bgucci\b",
    r"\blouis\s*vuitton\b",
    r"\bapple\b",
    r"\bsamsung\b",
    r"\bsony\b",
    r"\banker\b",
    r"\brazer\b",
    r"\blogitech\b",
    r"\bdyson\b",
    r"\byeti\b",
    r"\bstanley\b",
    r"\bhydro\s*flask\b",
]

_CW_OK = re.compile(
    r"\b(coldest\s*winters?|cw\s*studio|coldest\s*winter\s*(heritage|games))\b",
    re.I,
)

FORBIDDEN_CLAIM_PATTERNS = [
    r"\bmade\s+in\s+chicago\b",
    r"\bonly\s+\d+\s+left\b",
    r"\blimited\s+stock\b",
    r"\bselling\s+out\b",
    r"\bact\s+fast\b",
    r"\bcures?\b",
    r"\bheals?\b",
    r"\bmedical\b",
    r"\bFDA\b",
    r"\bAI[- ]?(generated|made|created)\b",
    r"\bartificial\s+intelligence\b",
]


@dataclass(frozen=True)
class OutputSize:
    name: str
    width: int
    height: int
    filename: str


OUTPUT_SIZES = (
    OutputSize("4x5", 1080, 1350, "1080x1350.png"),
    OutputSize("9x16", 1080, 1920, "1080x1920.png"),
    OutputSize("pinterest", 1000, 1500, "1000x1500.png"),
)


def contains_foreign_brand(text: str) -> bool:
    """Return True if text mentions a non-CW brand we must never feature."""
    if not text:
        return False
    if _CW_OK.search(text):
        # Still block if a foreign brand co-occurs (e.g. "Nike x Coldest Winters").
        pass
    for pat in FOREIGN_BRAND_PATTERNS:
        if re.search(pat, text, flags=re.I):
            # Allow if the match is inside a CW phrase only — re-check whole string.
            # Simple rule: any foreign brand token → skip.
            return True
    return False


def violates_copy_rules(text: str) -> list[str]:
    """Return list of violated copy-rule descriptions."""
    hits: list[str] = []
    for pat in FORBIDDEN_CLAIM_PATTERNS:
        if re.search(pat, text, flags=re.I):
            hits.append(f"forbidden claim pattern: {pat}")
    if re.search(r"\bmade\s+in\s+chicago\b", text, flags=re.I):
        hits.append('must say Chicago-area owned and operated, never "made in Chicago"')
    return hits


def assert_safe_copy(text: str) -> None:
    hits = violates_copy_rules(text)
    if hits:
        raise ValueError("Copy fails brand rules: " + "; ".join(hits))


def filter_hashtags(tags: list[str]) -> list[str]:
    cleaned = []
    for t in tags:
        tag = t if t.startswith("#") else f"#{t}"
        if tag.lower() in FORBIDDEN_HASHTAGS:
            continue
        cleaned.append(tag)
    return cleaned[:5]
