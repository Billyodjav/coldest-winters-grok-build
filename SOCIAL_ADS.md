# Social ad graphics tool

Build Coldest Winters social creatives that **mirror reference layouts** using **only real, live products** from [coldestwinters.com](https://coldestwinters.com).

```bash
pip install -r requirements.txt
python make_ads.py --template all
```

| Flag | Purpose |
| --- | --- |
| `--template all` | Run every registered template |
| `--template holiday_tree` | Holiday flat-lay only |
| `--headline alt` | Ice-blue **COLDEST WINTERS** instead of **MERRY COLDMAS** |
| `--skip-fetch` | Reuse `data/products.csv` |
| `--force-cutouts` | Redo rembg |

## Pipeline

```
products.json (paginated)
        ↓
 data/products.csv   (title, handle, URL, price, image URL + helpers)
        ↓
 cache/images → rembg → cache/cutouts (halo-cleaned + soft shadow at paste)
        ↓
 output/<template>/{1080x1350,1080x1920,1000x1500}.png + captions.md
```

## Templates

- **`holiday_tree`** — warm-grey paper; 15–25 products as a tree; ice-blue drawn snowflake; pants as base row; throw as trunk; headline **MERRY COLDMAS** (alt **COLDEST WINTERS**); subtitle `2026 / HOLIDAY / Collection`; Andre note; footer `COLDESTWINTERS.COM`.
- **`blank`** — stub. How to add grid lookbook / hero / price compare / gift guide: [`cw_social_ads/templates/README.md`](cw_social_ads/templates/README.md).

## Brand rules (code-enforced)

- Palette: black, charcoal, grey, snow white, optional **ice blue `#5BA4D9`**. No gold, no red/green.
- Fonts: Playfair Display, DM Serif Display, Inter (Google Fonts / OFL).
- Skip products whose title/vendor/body/alt show another brand.
- Prices on image only when a template opts in **and** the string matches `products.json` exactly (holiday_tree does not print prices).
- Copy: **Chicago-area owned and operated** — never “made in Chicago”. No fake scarcity, health claims, or “AI” wording.
- Captions: Andre first-person; signed `— Andre, Coldest Winters Creative Director`; 3–5 hashtags (never `#fyp` / `#viral`); link `https://coldestwinters.com`.

## Safety

- Free / local tools only (Pillow, rembg, onnxruntime CPU, requests, OpenCV).
- **No paid APIs. No AI-generated products. No Shopify writes. No social posting.**

## Layout

```
make_ads.py
requirements.txt
cw_social_ads/
  brand.py fonts.py fetch.py images.py captions.py
  templates/
    holiday_tree.py
    blank.py
    README.md
data/          # products.csv (generated)
cache/         # images + cutouts (generated)
output/        # PNGs + captions (generated)
assets/fonts/  # downloaded OFL fonts
```
