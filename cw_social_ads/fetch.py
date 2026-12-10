"""Fetch live catalog from coldestwinters.com/products.json and write products.csv."""

from __future__ import annotations

import csv
import json
import logging
from pathlib import Path
from typing import Any
from urllib.parse import urljoin

import requests

from .brand import SITE_URL, contains_foreign_brand

log = logging.getLogger(__name__)

PRODUCTS_JSON = urljoin(SITE_URL + "/", "products.json")
USER_AGENT = "ColdestWintersSocialAds/0.1 (+https://coldestwinters.com; free-tools-local)"


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
    return s


def fetch_all_products(limit: int = 250) -> list[dict[str, Any]]:
    """Paginate products.json (?page=N&limit=250) until empty page."""
    session = _session()
    products: list[dict[str, Any]] = []
    page = 1
    while True:
        resp = session.get(
            PRODUCTS_JSON,
            params={"page": page, "limit": limit},
            timeout=60,
        )
        resp.raise_for_status()
        payload = resp.json()
        batch = payload.get("products") or []
        if not batch:
            break
        products.extend(batch)
        log.info("Fetched page %s (%s products)", page, len(batch))
        if len(batch) < limit:
            break
        page += 1
    return products


def is_live_available(product: dict[str, Any]) -> bool:
    variants = product.get("variants") or []
    return any(bool(v.get("available")) for v in variants)


def primary_price(product: dict[str, Any]) -> str | None:
    """Return first available variant price as string from products.json (exact)."""
    for v in product.get("variants") or []:
        if v.get("available") and v.get("price") is not None:
            return str(v["price"])
    for v in product.get("variants") or []:
        if v.get("price") is not None:
            return str(v["price"])
    return None


def primary_image_url(product: dict[str, Any]) -> str | None:
    images = product.get("images") or []
    if images:
        src = images[0].get("src")
        if src:
            return src
    # Fallback: featured_image style not always present on products.json
    return None


def product_url(handle: str) -> str:
    return f"{SITE_URL}/products/{handle}"


def should_skip_product(product: dict[str, Any]) -> str | None:
    """Return skip reason or None if product may be used in ads."""
    if not is_live_available(product):
        return "not available"
    title = product.get("title") or ""
    handle = product.get("handle") or ""
    vendor = product.get("vendor") or ""
    body = product.get("body_html") or ""
    blob = f"{title}\n{handle}\n{vendor}\n{body}"
    if contains_foreign_brand(blob):
        return "foreign brand in title/vendor/body"
    # Image alt text may expose other brands
    for img in product.get("images") or []:
        alt = img.get("alt") or ""
        if contains_foreign_brand(alt):
            return "foreign brand in image alt"
    if not primary_image_url(product):
        return "no image"
    return None


def normalize_row(product: dict[str, Any]) -> dict[str, str] | None:
    reason = should_skip_product(product)
    if reason:
        log.debug("Skip %s: %s", product.get("handle"), reason)
        return None
    handle = product["handle"]
    price = primary_price(product)
    image = primary_image_url(product)
    if price is None or image is None:
        return None
    return {
        "title": product.get("title") or "",
        "handle": handle,
        "URL": product_url(handle),
        "price": price,
        "image URL": image,
        "product_type": (product.get("product_type") or "").strip(),
        "vendor": (product.get("vendor") or "").strip(),
        "tags": ",".join(product.get("tags") or []),
    }


def write_products_csv(rows: list[dict[str, str]], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "title",
        "handle",
        "URL",
        "price",
        "image URL",
        "product_type",
        "vendor",
        "tags",
    ]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})
    return path


def load_products_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_raw_json(products: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(products, indent=2), encoding="utf-8")


def build_catalog(data_dir: Path) -> list[dict[str, str]]:
    """Fetch live products, filter, write products.csv, return rows."""
    raw = fetch_all_products()
    save_raw_json(raw, data_dir / "products_raw.json")
    rows: list[dict[str, str]] = []
    skipped = 0
    for p in raw:
        row = normalize_row(p)
        if row is None:
            skipped += 1
            continue
        rows.append(row)
    csv_path = write_products_csv(rows, data_dir / "products.csv")
    log.info(
        "Catalog ready: %s live products → %s (%s skipped)",
        len(rows),
        csv_path,
        skipped,
    )
    return rows
