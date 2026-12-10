# Coldest Winters — Grok Build showcase

**Coldest Winters — Grok Build cloud agents, social catalog rollout, Founders Dashboard**

Public builder handbook for what [Billyodjav](https://github.com/Billyodjav) shipped with **[Grok Build](https://cursor.com)** and **Cursor Projects**: multi-platform catalog mirroring, dual-brand governance, and ops UI prototypes for **[Coldest Winters](https://coldestwinters.com)** — Chicago-rooted premium winterwear.

> Portfolio snapshot only. Credentials, private media masters, and live agent stores stay in a private Project workspace. No secrets in this repo.

---

## What Billy built

| Area | Outcome |
| --- | --- |
| **Multi-platform catalog** | Same 25 SKUs mirrored across social with an **add-only** safety rule |
| **Unified multi-image spec** | Stitch → on-model → Shopify gallery → hanger, per product |
| **Platform progress** | Pinterest **25/25**, Threads **25/25**; Snap / FB / IG / TikTok / X in flight |
| **Founders Dashboard** | Dual-brand ops UI (from *iDashboard*): job board, CMO pre-vet, founder approve |
| **Account maps** | MAIN email lock, CW vs Closely separation, no banned Closely IG pursuit |
| **Commerce drafting** | Half-zip mapped to Printful CO200; Shopify draft PDP planned |

**Store:** [coldestwinters.com](https://coldestwinters.com) · **Support:** support@coldestwinters.com

---

## Architecture

```mermaid
flowchart TB
  subgraph founder["Founder (MAIN Grok Build)"]
    B[Priorities + approvals]
  end

  subgraph project["Cursor Project — Coldest Winters"]
    C[Coordinator agent]
    W1[Catalog workers]
    W2[Try Live desktop]
    W3[Docs in Agent Store]
    FD[Founders Dashboard prototype]
  end

  subgraph brands["Brands (isolated)"]
    CW[Coldest Winters — Shopify + CW socials]
    CB[Closely Books — Workspace lane only]
  end

  subgraph platforms["Social catalog targets"]
    P[Pinterest 25/25]
    TH[Threads 25/25]
    SC[Snapchat]
    FB[Facebook]
    IG[Instagram 9+cat]
    TT[TikTok 9]
    X[X 25]
  end

  B --> C
  C --> W1
  W1 --> W2
  W1 --> platforms
  C --> W3
  C --> FD
  W1 --> CW
  FD --> CW
  FD --> CB
```

### Agents model (simplified)

- **One Project** = shared Agent Store (`docs/`, `internal/`, `media/`) every run can read/write per rules.
- **Coordinator** dispatches workers (catalog, email triage, dashboard polish); workers return evidence to the store, not chat-only state.
- **Try Live** = authenticated browser on the cloud VM when APIs or headless auth are insufficient.
- **Board-style lanes:** CW social execution vs Closely content stay separated ([account governance](./docs/account-governance.md)).
- **Add-only catalog rule** prevents destructive “fix” loops on live pins and posts.

---

## Platforms table

| Platform | Account | Target | Status |
| --- | --- | --- | --- |
| Pinterest | `@billyodjav8` | 25 | **Complete** |
| Threads | `@coldestwintersco` | 25 | **Complete** (multi-image enrich queued) |
| Snapchat | `@coldestwinterco` | 25 | In progress |
| Facebook | Coldest Winters Page | 25 | Pending |
| Instagram | `@coldestwintersco` | 9 + catalog | Pending |
| TikTok | `@coldestwinterco` | 9 | Pending |
| X | CW | 25 | Pending |

Details: [docs/catalog-rollout.md](./docs/catalog-rollout.md)

---

## Unified multi-image policy

Per product, in order:

1. Embroidery / stitch macro  
2. On-model (reel / Higgsfield frame)  
3. Shopify PDP gallery stills  
4. Hanger  

Hero grid for IG/TikTok is a **locked nine** (mock-neck, Sherpa mountain hero, bomber frames, roster). Filters: Chicago-studio realism, stitch-first, no sample composites, B&W CW marks.

---

## Founders Dashboard

Browser-local dual-brand ops UI: Closely Books, Coldest Winters, and overview tabs; job composer; CMO pre-vet before founder approve; best / compromise / custom choice — **no production sheet or posts** in the prototype.

→ [docs/founders-dashboard.md](./docs/founders-dashboard.md)

---

## Account governance

MAIN Grok Build lock, Closely nested Workspace, CW vs Closely Meta portfolios, **Closely IG off table**.

→ [docs/account-governance.md](./docs/account-governance.md)

---

## How to replicate this stack

If you are **looking for the same thing** (commerce + social + agents):

1. **Cursor Project** — Create a Project; use the **Agent Store** for durable `docs/` (status, maps, rollout counts) and `internal/` (working notes). Agents cite store paths across sessions.
2. **Grok Build / Cloud Agents** — Coordinator + workers on one repo or store-backed workspace; branch per task; push PRs when code changes.
3. **Try Live desktop** — Hand founder login for captcha/2FA surfaces; workers checkpoint and stop instead of guessing passwords.
4. **Add-only social** — Mirror catalog SKUs with explicit image order; never delete live content during rollout.
5. **Dual-brand hygiene** — Document email → surface maps early; block wrong-lane agent claims in UI prototypes.
6. **Agent SDK (optional)** — For bots on Slack/Teams/GitHub, use [@grok/agent-sdk](https://www.npmjs.com/package/@grok/agent-sdk) with evals and hosted deploy; keep ops docs in the store either way.

**Apply to Grok for Builders:** [grok.com/builders](https://grok.com/builders) — links + short pitch, not an essay.

---

## Social ad graphics tool

Local Python pipeline that builds layout-driven social ads from live `products.json` (rembg cutouts, brand-safe copy, multi-size PNGs). **Does not post. Does not touch Shopify.**

```bash
pip install -r requirements.txt
python make_ads.py --template all
```

→ [SOCIAL_ADS.md](./SOCIAL_ADS.md) · [docs/cw-social-ads-tool.md](./docs/cw-social-ads-tool.md)

## Repo map

| Path | Contents |
| --- | --- |
| [SOCIAL_ADS.md](./SOCIAL_ADS.md) | Social ads tool — runbook + brand rules |
| [docs/cw-social-ads-tool.md](./docs/cw-social-ads-tool.md) | Short tool status / quick start |
| [docs/catalog-rollout.md](./docs/catalog-rollout.md) | Multi-platform counts, image policy, resume order |
| [docs/founders-dashboard.md](./docs/founders-dashboard.md) | Ops UI prototype behavior |
| [docs/account-governance.md](./docs/account-governance.md) | MAIN lock, dual-brand, lane rules |

## License

[MIT](./LICENSE) — documentation and structure only; Coldest Winters branding and product assets remain with the brand.
