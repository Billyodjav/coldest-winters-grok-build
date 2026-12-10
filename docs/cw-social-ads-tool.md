# Coldest Winters — social ad graphics tool

Local Python toolkit that builds **layout-driven social ads** from the live [coldestwinters.com](https://coldestwinters.com) catalog.

**Does not post.** **Does not touch Shopify.** Free tools only. Real products only.

## Quick start

```bash
pip install -r requirements.txt
python make_ads.py --template all
```

## What it does

1. Paginates `https://coldestwinters.com/products.json?page=N&limit=250`
2. Keeps live/available products; skips foreign brands; writes `data/products.csv`
3. Downloads images → **rembg** cutouts → edge cleanup → soft drop shadows
4. Renders templates into `output/<template>/` at **1080×1350**, **1080×1920**, **1000×1500**
5. Writes Andre-voice `captions.md` per template (IG, Threads, X, Pinterest, Snapchat)

## Templates

| Name | Status |
| --- | --- |
| `holiday_tree` | Overhead Christmas-tree flat-lay (pants base, throw trunk, ice-blue snowflake) |
| `blank` | Stub + guide in `cw_social_ads/templates/README.md` |

## Brand note

Optional ice blue `#5BA4D9` is allowed **for these ad graphics**. Site social tiles elsewhere stay white+black.

See repo root README section and `cw_social_ads/brand.py` for enforced rules.
