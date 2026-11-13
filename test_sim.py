#!/usr/bin/env python3
"""Sim tests for margin-analyzer (no server). Run: python3 test_sim.py"""
import sys

import margin_engine as E

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def approx(a, b, tol=0.01):
    return a is not None and abs(a - b) <= tol


def base(**kw):
    d = {"margin_floor_pct": 20,
         "products": [
             {"product": "Alpha", "revenue": 100000, "direct_cost": 60000},
             {"product": "Beta", "revenue": 50000, "direct_cost": 45000},
             {"product": "Gamma", "revenue": 20000, "direct_cost": 5000},
             {"product": "Delta", "revenue": 0, "direct_cost": 0},
         ]}
    d.update(kw)
    return d


def main():
    r = E.build(E.parse_inputs(base()))
    by = {p["product"]: p for p in r["products"]}
    check("Alpha margin 40%", approx(by["Alpha"]["gross_margin_pct"], 40.0), str(by["Alpha"]["gross_margin_pct"]))
    check("Alpha profit 40000", by["Alpha"]["gross_profit"] == 40000.0)
    check("Beta margin 10%", approx(by["Beta"]["gross_margin_pct"], 10.0))
    check("Gamma margin 75%", approx(by["Gamma"]["gross_margin_pct"], 75.0))
    check("Delta margin None (zero revenue)", by["Delta"]["gross_margin_pct"] is None)
    check("contribution == profit", by["Beta"]["contribution_margin"] == 5000.0)
    check("rank Gamma 1", by["Gamma"]["margin_rank"] == 1)
    check("rank Alpha 2", by["Alpha"]["margin_rank"] == 2)
    check("rank Beta 3", by["Beta"]["margin_rank"] == 3)
    check("Beta below floor", by["Beta"]["below_floor"] is True)
    check("Alpha not below floor", by["Alpha"]["below_floor"] is False)
    check("below floor count 1", r["below_floor_count"] == 1)
    check("below floor list", r["below_floor_products"] == ["Beta"])
    check("total revenue 170000", r["total_revenue"] == 170000.0)
    check("total cost 110000", r["total_direct_cost"] == 110000.0)
    check("total profit 60000", r["total_gross_profit"] == 60000.0)
    check("blended 35.29%", approx(r["blended_margin_pct"], 60000 / 170000 * 100), str(r["blended_margin_pct"]))
    check("best Gamma", r["best_margin_product"] == "Gamma")
    check("worst Beta", r["worst_margin_product"] == "Beta")
    # floor change: floor 50 flags Alpha + Beta
    r2 = E.build(E.parse_inputs(base(margin_floor_pct=50)))
    check("floor 50 flags 2", r2["below_floor_count"] == 2, str(r2["below_floor_products"]))
    # loss-making product
    r3 = E.build(E.parse_inputs({"products": [{"product": "Loss", "revenue": 1000, "direct_cost": 1500}]}))
    check("negative margin -50%", approx(r3["products"][0]["gross_margin_pct"], -50.0))
    check("loss below floor", r3["products"][0]["below_floor"] is True)
    # validation
    for bad, why in [
        (base(products=[]), "empty products"),
        (base(products=[{"product": "A", "revenue": -1, "direct_cost": 0}]), "negative revenue"),
        (base(products=[{"product": "A", "revenue": 1, "direct_cost": -1}]), "negative cost"),
        (base(products=[{"product": "", "revenue": 1, "direct_cost": 0}]), "empty name"),
        (base(margin_floor_pct=101), "floor > 100"),
        ("nope", "non-dict"),
    ]:
        try:
            E.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    md = E.export_text(r, "md")
    check("export has Alpha", "Alpha" in md)
    check("export txt has blended", "35.29" in E.export_text(r, "txt"))
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
