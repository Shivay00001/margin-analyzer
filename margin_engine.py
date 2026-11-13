#!/usr/bin/env python3
"""Margin Analyzer engine — pure logic, stdlib only.

Inputs (all from the user; no costs are invented):
  products: [{product, revenue, direct_cost}]
  margin_floor_pct: number (default 20) — products below this are flagged.

Outputs: per-product gross profit, gross margin %, contribution margin
(same as gross margin here: revenue minus direct cost), blended margin,
margin rank, below-floor flags, totals.
"""
import math


def _num(v, name):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError("%s must be a number" % name)
    if isinstance(v, float) and (math.isnan(v) or math.isinf(v)):
        raise ValueError("%s must be finite" % name)
    return float(v)


def _str(v, name, maxlen=200):
    if not isinstance(v, str) or not v.strip():
        raise ValueError("%s must be a non-empty string" % name)
    return v.strip()[:maxlen]


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("input must be a JSON object")
    products = payload.get("products")
    if not isinstance(products, list) or not products:
        raise ValueError("products must be a non-empty list")
    if len(products) > 200:
        raise ValueError("products: at most 200 rows")
    parsed = []
    for i, row in enumerate(products):
        if not isinstance(row, dict):
            raise ValueError("products[%d] must be an object" % i)
        name = _str(row.get("product"), "products[%d].product" % i)
        rev = _num(row.get("revenue"), "products[%d].revenue" % i)
        cost = _num(row.get("direct_cost"), "products[%d].direct_cost" % i)
        if rev < 0:
            raise ValueError("products[%d].revenue must be >= 0" % i)
        if cost < 0:
            raise ValueError("products[%d].direct_cost must be >= 0" % i)
        parsed.append({"product": name, "revenue": rev, "direct_cost": cost})
    floor = payload.get("margin_floor_pct", 20)
    floor = _num(floor, "margin_floor_pct")
    if not (-100 <= floor <= 100):
        raise ValueError("margin_floor_pct must be between -100 and 100")
    return {"products": parsed, "margin_floor_pct": floor}


def build(inp):
    rows = []
    for p in inp["products"]:
        profit = p["revenue"] - p["direct_cost"]
        margin = (profit / p["revenue"] * 100.0) if p["revenue"] > 0 else None
        rows.append({"product": p["product"], "revenue": p["revenue"],
                     "direct_cost": p["direct_cost"],
                     "gross_profit": profit,
                     "contribution_margin": profit,
                     "gross_margin_pct": margin,
                     "below_floor": margin is not None and margin < inp["margin_floor_pct"]})
    ranked = sorted(rows, key=lambda r: (r["gross_margin_pct"] is None, -(r["gross_margin_pct"] or 0)))
    for i, r in enumerate(ranked):
        r["margin_rank"] = i + 1
    with_margin = [r for r in ranked if r["gross_margin_pct"] is not None]
    total_rev = sum(r["revenue"] for r in rows)
    total_cost = sum(r["direct_cost"] for r in rows)
    total_profit = total_rev - total_cost
    blended = (total_profit / total_rev * 100.0) if total_rev > 0 else None
    below = [r for r in rows if r["below_floor"]]
    best = with_margin[0] if with_margin else None
    worst = with_margin[-1] if with_margin else None
    return {
        "title": "Margin Analyzer — %d products" % len(rows),
        "margin_floor_pct": inp["margin_floor_pct"],
        "products": ranked,
        "total_revenue": total_rev,
        "total_direct_cost": total_cost,
        "total_gross_profit": total_profit,
        "blended_margin_pct": blended,
        "below_floor_count": len(below),
        "below_floor_products": [r["product"] for r in below],
        "best_margin_product": best["product"] if best else None,
        "worst_margin_product": worst["product"] if worst else None,
        "footnotes": [
            "All costs come only from the direct costs you entered; no costs are assumed or added.",
            "Gross margin % = (revenue - direct cost) / revenue x 100. Contribution margin here is the same rupee amount (revenue minus direct cost).",
            "The margin floor is your own threshold — products below it are flagged for your review, not judged good or bad by this tool.",
        ],
    }


def _inr(v):
    return "Rs.%s" % format(round(v, 2), ",.2f")


def export_text(r, fmt):
    lines = [r["title"], "",
             "Total revenue: %s" % _inr(r["total_revenue"]),
             "Total direct cost: %s" % _inr(r["total_direct_cost"]),
             "Total gross profit: %s" % _inr(r["total_gross_profit"]),
             "Blended margin: %s%%" % ("n/a" if r["blended_margin_pct"] is None else round(r["blended_margin_pct"], 2)),
             "Margin floor: %s%% — %d product(s) below floor: %s" % (
                 r["margin_floor_pct"], r["below_floor_count"],
                 ", ".join(r["below_floor_products"]) or "none")]
    for p in r["products"]:
        lines.append("Rank %d: %s — revenue %s, cost %s, profit %s, margin %s%% %s" % (
            p["margin_rank"], p["product"], _inr(p["revenue"]),
            _inr(p["direct_cost"]), _inr(p["gross_profit"]),
            "n/a" if p["gross_margin_pct"] is None else round(p["gross_margin_pct"], 2),
            "BELOW FLOOR" if p["below_floor"] else ""))
    if fmt == "md":
        return "# " + r["title"] + "\n\n" + "\n".join("- " + l for l in lines[1:]) + "\n"
    return "\n".join(lines) + "\n"
