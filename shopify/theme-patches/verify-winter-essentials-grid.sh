#!/usr/bin/env bash
# Verify Coldest Winters homepage winter essentials grid after theme publish.
set -euo pipefail
URL="${1:-https://coldestwinters.com/}"
TMP=$(mktemp)
curl -sL "$URL" -o "$TMP"

shop_start=$(grep -ob '<div class="cwa-shop">' "$TMP" | head -1 | cut -d: -f1)
if [[ -z "${shop_start}" ]]; then
  echo "FAIL: cwa-shop not found"
  exit 1
fi

shop_html=$(tail -c +"$((shop_start + 1))" "$TMP" | head -c 12000)

grid_count=$(printf '%s' "$shop_html" | { grep -o 'class="cwa-grid' || true; } | wc -l | tr -d ' ')
card_count=$(printf '%s' "$shop_html" | { grep -o 'class="cwa-card"' || true; } | wc -l | tr -d ' ')
extra_count=$(printf '%s' "$shop_html" | { grep -o 'cwa-card--mobile-extra' || true; } | wc -l | tr -d ' ')

echo "cwa-grid count in cwa-shop (first 12k): $grid_count (want 1)"
echo "cwa-card count: $card_count (want 9)"
echo "mobile-extra count: $extra_count (want 3)"

fail=0
[[ "$grid_count" -eq 1 ]] || { echo "FAIL: expected single cwa-grid"; fail=1; }
[[ "$card_count" -eq 9 ]] || { echo "FAIL: expected 9 cards"; fail=1; }
[[ "$extra_count" -eq 3 ]] || { echo "FAIL: expected 3 mobile-extra cards"; fail=1; }

if grep -q 'cwa-card--mobile-extra' "$TMP" && grep -q '@media (min-width: 750px)' "$TMP"; then
  if grep -q 'cwa-card--mobile-extra.*display: none' "$TMP" || grep -q '\.cwa-card--mobile-extra { display: none' "$TMP"; then
    echo "desktop hide rule: found"
  else
    echo "WARN: mobile-extra desktop hide rule not found in HTML (may be in separate asset)"
  fi
fi

for handle in tweed-gold-button-jacket heavyweight-sunfade-oversized-hoodie 380-gsm-heavyweight-zip-vest; do
  av=$(curl -s "https://coldestwinters.com/products/${handle}.js" | python3 -c "import json,sys; print(json.load(sys.stdin).get('available'))")
  echo "product $handle available=$av"
  [[ "$av" == "True" ]] || fail=1
done

if [[ "$fail" -eq 0 ]]; then
  echo "PASS: winter essentials grid checks"
else
  echo "FAIL: one or more checks failed (theme may not be published yet)"
  exit 1
fi

rm -f "$TMP"