# brain.md — Margin Analyzer

## Project requirements
Per-product revenue + direct costs in; gross margin %, contribution margin, blended margin, margin rank, below-floor flags out. No invented costs.

## Current architecture
- `app.py` — stdlib-only HTTP server (same pattern as the other free-ai-apps).
- Engine module — pure logic (`parse_inputs`, `build`, `export_text`); no I/O, no secrets, no external deps.
- `index.html` — fully functional standalone page: all compute in client-side JS (mirror of the engine), localStorage persistence, CSV/JSON export, no CDN.
- `storage.py` + `data/items.json` — local saved results, capped at 100.
- `test_sim.py` (engine maths) + `test_live.py` (real HTTP) + Node client-JS harness.
margin_engine.py: parse_inputs (floor -100..100), build (rank, blended, below-floor). Best/worst exclude zero-revenue products (margin undefined).

## Current state / progress
- Built, sim-tested, live-tested, client-JS verified. Private GitHub repo + Cloudflare Pages deploy: see final batch report (coordinator's tracker).
- Zero-revenue product has margin None and is ranked last; best/worst are computed over products with a defined margin.

## Important decisions
- Margin floor is the user's own threshold; the tool never judges a product good or bad.
- Security: all user-rendered output escaped; security headers on every response; 1 MB body cap; row caps on all lists; no secrets anywhere.
- Scores/thresholds are labelled as aids / rules of thumb, never as ratings or advice.
- Never break existing code: engine changes are verified by re-running test_sim.py + test_live.py in the same run.
