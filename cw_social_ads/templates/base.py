"""Shared template interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from PIL import Image

from ..brand import OUTPUT_SIZES, OutputSize


class Template(ABC):
    name: str = "base"
    show_prices: bool = False  # Prices on image only if exact products.json match AND template opts in

    @abstractmethod
    def select_products(self, catalog: list[dict[str, str]]) -> list[dict[str, str]]:
        ...

    @abstractmethod
    def render(
        self,
        size: OutputSize,
        products: list[dict[str, str]],
        cutouts: dict[str, Path],
        fonts_dir: Path,
        **kwargs: Any,
    ) -> Image.Image:
        ...

    def output_sizes(self) -> tuple[OutputSize, ...]:
        return OUTPUT_SIZES
