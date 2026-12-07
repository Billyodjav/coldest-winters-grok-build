# Coldest Winters Shopify theme patches

The live storefront theme is edited in **Shopify Admin → Online Store → Themes → Customize**, in the homepage **Custom Liquid** section that contains the `.cwa` homepage block (`shopify-section-template--28206759575802__custom_liquid_RrUPbc` as of Dec 2026).

This folder holds copy-paste patches until a full theme repo exists.

## Winter essentials grid (mobile blank fix)

**File:** [`winter-essentials-grid-replace.html`](./winter-essentials-grid-replace.html)

**What it does**

- Replaces the split pair of `.cwa-grid` blocks under **Shop Winter Essentials** with one merged `.cwa-grid.cw5-feature-grid` (fixes mobile 2-column orphans from 3+3 split).
- Adds three `.cwa-card--mobile-extra` tiles (tweed, oversized hoodie, zip vest) for **9 tiles total** on desktop (**3×3**) and mobile (**2-col**).
- CSS centers the 9th tile on mobile only (odd 2-column count); desktop uses `repeat(3, …)` at `min-width: 750px`.

**Deploy**

1. Open [Shopify theme editor](https://admin.shopify.com/store/coldestwinters/themes) on the **published** theme.
2. Home page → locate the Custom Liquid section with `Shop Winter Essentials` / class `cwa-shop`.
3. Find the two consecutive blocks:
   - `<div class="cwa-grid cw5-feature-grid">` … `</div>`
   - `<div class="cwa-grid">` … `</div>`
4. Replace **both** grids (not the `cwa-shop-head`) with the contents of `winter-essentials-grid-replace.html` starting at `<div class="cwa-grid cw5-feature-grid">`.
5. If an older patch added `margin-bottom` on `.cw5-feature-grid` between split grids, the new `<style>` block zeroes it on desktop; you may also delete the old rule `.cwa .cw5-feature-grid{margin-bottom:clamp(24px,4vw,48px)}` from the section’s existing `<style>` tags.
6. **Save** and **Publish**.

**Verify (shell)**

```bash
./shopify/theme-patches/verify-winter-essentials-grid.sh
```

Expect `PASS` on all checks after publish.