# Margin Analyzer

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Per-product revenue and direct costs in — gross margin, contribution margin, blended margin and below-floor flags out.

> No secrets, no external requests, no paid service. Stdlib-only Python server for local runs; the page itself computes everything in the browser, so it also works as a static page.

## Quick start

```bash
python3 app.py            # serves on http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Open http://localhost:8000, fill in your numbers, and calculate. Or open `index.html` directly from any static host — all compute runs in client-side JavaScript, inputs persist in `localStorage`, and CSV/JSON export downloads locally. Nothing you enter is sent anywhere.

## Inputs

| Field | Format | Notes |
|---|---|---|
| `products` | `[{product, revenue, direct_cost}]` | Required, non-empty, max 200 rows |
| `margin_floor_pct` | number, default 20 | Your own threshold, −100 to 100 |

## Outputs

Per-product gross profit, gross margin %, contribution margin (rupees), margin rank, below-floor flag; totals (revenue, direct cost, gross profit); blended margin; below-floor count and list; best/worst margin product (products with zero revenue are excluded from best/worst, since their margin is undefined).

## Rules used

- Gross margin % = (revenue − direct cost) ÷ revenue × 100. Contribution margin is the same rupee amount: revenue minus direct cost.
- Blended margin = total gross profit ÷ total revenue × 100.
- The margin floor is your own threshold. Products below it are flagged for your review — the tool does not judge them good or bad. No costs are invented: every cost comes from the direct costs you enter.

## Design generations

Applied the Main Researcher System method (Divergence → Convergence → Validation; Sourced track where tests exist, Heilmeier gate where no benchmark exists). Three generations, no gut-feel picks:

- **Generation 1 — margin % only (Design Thinking prototype + Scientific Method test).** Engine + `/api/calc`, JSON input. Sourced-track verdict: formulae verified, but a bare percentage per product does not answer "which products need attention" — failed the Stage-Gate on usefulness.
- **Generation 2 — ranking and floor (Osborn-Parnes divergence → convergence).** Added margin rank, blended margin, and a user-set margin floor with below-floor flags. Sourced-track verdict: sim tests cover ranking order, floor changes, zero-revenue products and loss-making products (30 checks).
- **Generation 3 — standalone + hardening (Stage-Gate + production-readiness audit).** Client-side JS mirror of the engine, localStorage, CSV/JSON export, SVG margin chart with below-floor bars in red, security headers, escaping. Heilmeier gate: the floor is the user's own number, and the tool never calls a product good or bad.

## Architecture

```mermaid
flowchart LR
    subgraph Browser["Browser (static page)"]
        UI["index.html form + SVG chart"]
        JS["Client JS compute"]
        LS["localStorage inputs"]
    end
    subgraph Local["Local run (optional)"]
        PY["app.py stdlib server"]
        EN["margin_engine.py"]
        ST["storage.py → data/items.json"]
    end
    UI --> JS
    JS --> LS
    UI -. "POST /api/calc (local only)" .-> PY
    PY --> EN
    PY --> ST
```

## Production-readiness snapshot

| Domain | Status | Evidence |
|---|---|---|
| Functionality | PASS | sim + live tests (see below); client JS verified against the engine in Node |
| Security | PASS | No secrets; no external deps/CDN; all user-rendered output escaped; security headers on every response (`_headers` for the static deploy too); 1 MB body cap; row caps |
| Validation | PASS | Strict input validation in engine and client; bad input returns 400, never a crash |
| Data integrity | PASS | Pure functions over user inputs; saved results capped at 100, newest last |
| Testing | PASS | `test_sim.py` (real maths) + `test_live.py` (real HTTP) + Node client-JS harness |
| Deployment | PASS | Static `index.html` deploys to Cloudflare Pages; `app.py` is the optional local server |
| Cost | PASS | ₹0 — stdlib only, no paid service |

## Files

- `app.py` — stdlib-only HTTP server (`GET /`, `/api/status`, `/api/items`, `/api/item/<id>`, `/api/export/<id>`, `POST /api/calc`, `/api/save`, `/api/delete`)
- `margin_engine.py` — pure logic: `parse_inputs`, `build`, `export_text`
- `index.html` — fully functional standalone page (client-side compute, localStorage, CSV/JSON export)
- `storage.py` — local JSON storage under `data/`
- `test_sim.py`, `test_live.py` — tests (see below)
- `brain.md` — project memory (requirements, architecture, decisions)

## Tests

```bash
python3 test_sim.py   # engine maths, no server
python3 test_live.py  # boots app.py, exercises the real HTTP endpoints
node /tmp/verify_client.js  # client-side JS vs engine (batch harness, run from the batch root)
```

All figures come only from the numbers you enter. Scores and thresholds are labelled as aids / rules of thumb, never as ratings or advice.