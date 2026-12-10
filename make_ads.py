#!/usr/bin/env python3
"""Coldest Winters social ad graphics — one-command entrypoint.

Examples:
  python make_ads.py --template all
  python make_ads.py --template holiday_tree
  python make_ads.py --template holiday_tree --skip-fetch   # reuse data/products.csv
  python make_ads.py --template holiday_tree --headline alt

Does NOT post to social platforms. Does NOT write to Shopify.
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cw_social_ads.brand import OUTPUT_SIZES  # noqa: E402
from cw_social_ads.captions import write_captions  # noqa: E402
from cw_social_ads.fetch import build_catalog, load_products_csv  # noqa: E402
from cw_social_ads.fonts import ensure_fonts  # noqa: E402
from cw_social_ads.images import prepare_product_cutout, product_image_url  # noqa: E402
from cw_social_ads.templates import TEMPLATES, get_template  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logging.getLogger("PIL").setLevel(logging.INFO)
logging.getLogger("numba").setLevel(logging.WARNING)
logging.getLogger("rembg").setLevel(logging.INFO)
log = logging.getLogger("make_ads")


def run_template(
    name: str,
    catalog: list[dict[str, str]],
    *,
    data_dir: Path,
    cache_dir: Path,
    output_dir: Path,
    fonts_dir: Path,
    headline: str,
    force_cutouts: bool,
) -> list[Path]:
    tmpl_cls = get_template(name)
    tmpl = tmpl_cls()
    products = tmpl.select_products(catalog)
    cutouts: dict[str, Path] = {}
    for p in products:
        cutouts[p["handle"]] = prepare_product_cutout(
            product_image_url(p),
            p["handle"],
            cache_dir,
            force=force_cutouts,
        )

    out_root = output_dir / name
    out_root.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for size in tmpl.output_sizes():
        img = tmpl.render(
            size=size,
            products=products,
            cutouts=cutouts,
            fonts_dir=fonts_dir,
            headline_mode=headline,
        )
        path = out_root / size.filename
        img.save(path, format="PNG", optimize=True)
        log.info("Wrote %s", path)
        written.append(path)

    cap = write_captions(name, out_root)
    written.append(cap)
    log.info("Wrote %s", cap)
    return written


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Build Coldest Winters social ad graphics")
    p.add_argument(
        "--template",
        default="all",
        help="Template name or 'all' (default). Known: " + ", ".join(sorted(TEMPLATES)),
    )
    p.add_argument("--data-dir", type=Path, default=ROOT / "data")
    p.add_argument("--cache-dir", type=Path, default=ROOT / "cache")
    p.add_argument("--output-dir", type=Path, default=ROOT / "output")
    p.add_argument("--fonts-dir", type=Path, default=ROOT / "assets" / "fonts")
    p.add_argument(
        "--skip-fetch",
        action="store_true",
        help="Reuse existing data/products.csv instead of hitting products.json",
    )
    p.add_argument(
        "--headline",
        choices=("merry", "alt"),
        default="merry",
        help="holiday_tree: 'merry' → MERRY COLDMAS; 'alt' → COLDEST WINTERS (ice blue)",
    )
    p.add_argument("--force-cutouts", action="store_true", help="Re-run rembg even if cached")
    p.add_argument("-v", "--verbose", action="store_true")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    ensure_fonts(args.fonts_dir)

    csv_path = args.data_dir / "products.csv"
    if args.skip_fetch and csv_path.exists():
        catalog = load_products_csv(csv_path)
        log.info("Loaded %s products from %s", len(catalog), csv_path)
    else:
        catalog = build_catalog(args.data_dir)

    if args.template == "all":
        names = sorted(TEMPLATES.keys())
    else:
        names = [args.template]

    all_written: list[Path] = []
    for name in names:
        log.info("=== template: %s ===", name)
        all_written.extend(
            run_template(
                name,
                catalog,
                data_dir=args.data_dir,
                cache_dir=args.cache_dir,
                output_dir=args.output_dir,
                fonts_dir=args.fonts_dir,
                headline=args.headline,
                force_cutouts=args.force_cutouts,
            )
        )

    log.info("Done. %s files under %s", len(all_written), args.output_dir)
    # Sanity: sizes exist for non-blank when products selected
    _ = OUTPUT_SIZES
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
