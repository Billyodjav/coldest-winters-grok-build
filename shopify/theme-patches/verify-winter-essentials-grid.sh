#!/usr/bin/env bash
# Validate the published Winter Essentials links, images and card count.
set -euo pipefail
URL="${1:-https://coldestwinters.com/}"
python3 - "$URL" <<'PY'
import json
import sys
from subprocess import check_output
from html.parser import HTMLParser
from urllib.parse import urljoin

expected = [
    "/collections/women",
    "/products/coldest-winters-fleece-hoodie",
    "/products/personalized-mock-neck-white",
    "/products/coldest-winters-sherpa-wearable-hoodie",
    "/products/290-gsm-stand-collar-bomber-jacket?variant=68592316449018",
    "/products/double-breasted-oversized-coat?variant=68592807969018",
    "/products/tweed-gold-button-jacket",
    "/products/heavyweight-sunfade-oversized-hoodie",
    "/products/380-gsm-heavyweight-zip-vest",
]
model_images = {
    1: "CW-Homepage-Mens-Fleece-Andre.png",
    3: "raw_de9d65f3-4aa1-4449-ba03-2055ba580a56.png",
    4: "AI-generated__CW-MEN-08__Shot-02__Model-Ellis__2K-resized.png",
}

class EssentialsParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.shop_depth = 0
        self.grid_depth = 0
        self.grids = []
        self.cards = []
        self.card = None

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        classes = attrs.get("class", "").split()
        if tag == "div":
            if self.shop_depth or "cwa-shop" in classes:
                self.shop_depth += 1
            if self.shop_depth and "cwa-grid" in classes:
                self.grids.append(classes)
                self.grid_depth = 1
            elif self.grid_depth:
                self.grid_depth += 1
        if self.grid_depth and tag == "a" and "cwa-card" in classes:
            self.card = [attrs.get("href"), None]
            self.cards.append(self.card)
        if self.card is not None and tag == "img":
            self.card[1] = attrs.get("src")

    def handle_endtag(self, tag):
        if tag == "div":
            self.shop_depth = max(0, self.shop_depth - 1)
            self.grid_depth = max(0, self.grid_depth - 1)
        if tag == "a":
            self.card = None

def fetch(url):
    return check_output(["curl", "-fsSL", "--max-time", "15", url])

url = sys.argv[1]
parser = EssentialsParser()
parser.feed(fetch(url).decode("utf-8"))
assert len(parser.grids) == 1 and "cw5-feature-grid" in parser.grids[0], parser.grids
assert [href for href, _ in parser.cards] == expected, parser.cards
assert all(image for _, image in parser.cards), parser.cards
for index, name in model_images.items():
    assert name in parser.cards[index][1], parser.cards[index]
for path in expected[-3:]:
    assert json.loads(fetch(urljoin(url, path + ".js")))["available"], path
print("PASS: one grid, nine ordered links, three model images, three added products available")
PY
