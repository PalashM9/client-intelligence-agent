"""CLI: python portfolio.py [--by risk|growth] [--top 10]"""
import argparse
from app.portfolio import portfolio

ap = argparse.ArgumentParser()
ap.add_argument("--by", choices=["risk", "growth"], default="risk")
ap.add_argument("--top", type=int, default=25)
a = ap.parse_args()
for r in portfolio(by=a.by)[: a.top]:
    s, band, drv = (r["growth_score"], r["growth_band"], r["growth_drivers"]) if a.by == "growth" else (r["risk_score"], r["risk_band"], r["risk_drivers"])
    print(f"{r['rank']:>2}. {r['client_id']} {r['client_name'][:28]:28s} {s:5.1f} {band:6s} | " + "; ".join(drv))
