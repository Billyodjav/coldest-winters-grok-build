"""Ad layout templates. Each template is one Python module."""

from __future__ import annotations

from .blank import BlankTemplate
from .holiday_tree import HolidayTreeTemplate

TEMPLATES = {
    "holiday_tree": HolidayTreeTemplate,
    "blank": BlankTemplate,
}


def get_template(name: str):
    if name not in TEMPLATES:
        known = ", ".join(sorted(TEMPLATES))
        raise KeyError(f"Unknown template {name!r}. Known: {known}")
    return TEMPLATES[name]
