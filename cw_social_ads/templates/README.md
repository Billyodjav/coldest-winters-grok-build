# Adding a new social ad layout

Each layout is **one Python module** under `cw_social_ads/templates/`. Start from `blank.py`.

## Workflow (from a reference image)

1. **Drop the reference** into `assets/references/` (gitignored if private) and note the composition: grid, hero, comparison, gift guide, etc.
2. **Copy the stub**
   ```bash
   cp cw_social_ads/templates/blank.py cw_social_ads/templates/my_layout.py
   ```
3. **Subclass `Template`**
   - `name` — short snake_case id (also the output folder name).
   - `select_products(catalog)` — pick **live** rows from `products.csv` only. Prefer apparel/roles that match the reference. Never invent SKUs.
   - `render(size, products, cutouts, fonts_dir, **kwargs)` — draw on a warm-grey or snow-white canvas; paste rembg cutouts from `cutouts[handle]`.
4. **Register** the class in `cw_social_ads/templates/__init__.py` → `TEMPLATES`.
5. **Captions** — add a builder in `cw_social_ads/captions.py` (Andre first-person; signed; 3–5 hashtags; never `#fyp` / `#viral`).
6. **Run**
   ```bash
   python make_ads.py --template my_layout
   ```
   Outputs land in `output/my_layout/` as `1080x1350.png`, `1080x1920.png`, `1000x1500.png`, plus `captions.md`.

## Layout ideas mapped to references

| Reference vibe | Module sketch | Notes |
| --- | --- | --- |
| Grid lookbook | `grid_lookbook.py` | Even columns; equal max_side; thin margins; no cards |
| Single hero | `single_hero.py` | One large cutout full-bleed-ish on paper; sparse type |
| Price comparison | `price_compare.py` | Only print prices that match `products.csv` / products.json **exactly** |
| Gift guide | `gift_guide.py` | Group by tag/`product_type`; short Inter labels; no fake scarcity |
| Holiday tree | `holiday_tree.py` | Implemented — pants base, throw trunk, ice-blue flake |

## Brand rules (enforced)

- Colors: black, charcoal, grey, snow white, optional ice blue `#5BA4D9`. **No gold. No red/green.**
- Fonts: Playfair Display, DM Serif Display, Inter only (see `fonts.py`).
- Skip foreign brands (`brand.contains_foreign_brand`).
- Say **Chicago-area owned and operated** — never “made in Chicago”.
- No health claims, no fake scarcity, no “AI” wording on the graphic or in captions.
- Free tools only — Pillow, rembg, requests, OpenCV/numpy. No paid APIs. No AI-generated products.

## Checklist before opening a PR

- [ ] Real products only from live `products.json`
- [ ] All three PNG sizes + `captions.md`
- [ ] No Shopify writes, no social posts
- [ ] `python make_ads.py --template all` succeeds
