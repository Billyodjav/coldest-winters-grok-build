# Founders Dashboard

**Product name (UI):** **Founders Dashboard** (renamed from the earlier *iDashboard* prototype).

A **local, browser-only** operations surface for dual-brand work: **Coldest Winters** and **Closely Books**. It mirrors an approved three-view shape without touching production spreadsheets or posting to social.

## Goals

| Goal | How the prototype handles it |
| --- | --- |
| Separate brand lanes | Tabs for Closely Books, Coldest Winters, and a main overview |
| Job intake | Plain-language job board; post syncs to the active brand view |
| Agent routing | CW jobs → CW lane staff; Closely → content lane; wrong-lane claims blocked |
| CMO pre-vet | Pass → founder approve queue; send-back never reaches the founder |
| Founder decision | Best / compromise / free-text option → approve (local only) |
| Fast UX | `localStorage`; no production sheet round-trips |

## What it is not (yet)

- No production Command Center sheet writes
- No TEST sheet bridge or Supabase live bridge (blocked until explicit approval)
- No Slack / GrokBot delivery wiring
- **No social posts or ads** from this UI

## Flow (demonstrated)

1. Founder posts a job on the board (brand + plain text).
2. An allowed agent claims → synthetic draft enters **CMO pre-vet** (wrong-lane agent fails with a toast).
3. CMO **pre-approve** → item appears on **founder approve**; CMO **send back** never reaches the founder.
4. Founder picks best / compromise / typed option → **Approve this choice** (local “Approved, awaiting worker”; **no post**).

## Preview locally

```bash
# From your own clone of this repo after copying the prototype from your private Project store:
cd founders-dashboard   # if you vendored the HTML/CSS/JS slice
python3 -m http.server 8765 --bind 127.0.0.1
# open http://127.0.0.1:8765/
```

The live HTML/CSS/JS slice lives in the private Grok Build Project store (`internal/idashboard/`). This public repo documents the **pattern**; vendored assets can be added later if Billy chooses.

## Related public surfaces

- Storefront: [coldestwinters.com](https://coldestwinters.com)
- Support: support@coldestwinters.com
