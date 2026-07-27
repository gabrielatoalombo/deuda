"""Calcula variaciones porcentuales y estructura public/data/indicators.json usando la biblioteca estándar."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROCESSED_CSV = ROOT / "data" / "processed" / "indicators.csv"
OUT_CSV = ROOT / "outputs" / "tables" / "indicators_with_growth.csv"
OUT_JSON = ROOT / "public" / "data" / "indicators.json"

def main():
    if not PROCESSED_CSV.exists():
        raise SystemExit(f"Falta la base procesada: {PROCESSED_CSV}")
    
    rows = []
    with PROCESSED_CSV.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            rows.append({
                "country": r["country"],
                "year": int(r["year"]),
                "indicator": r["indicator"],
                "value": float(r["value"]) if r["value"] != "" else None
            })
            
    # Group by (country, indicator) and sort by year
    groups: dict[tuple[str, str], list[dict]] = {}
    for r in rows:
        key = (r["country"], r["indicator"])
        groups.setdefault(key, []).append(r)
        
    out_rows = []
    for key, item_list in groups.items():
        item_list.sort(key=lambda x: x["year"])
        prev_val = None
        for item in item_list:
            val = item["value"]
            growth_pct = None
            if prev_val is not None and prev_val != 0 and val is not None:
                growth_pct = round(((val - prev_val) / abs(prev_val)) * 100, 2)
            
            out_rows.append({
                "country": item["country"],
                "year": item["year"],
                "indicator": item["indicator"],
                "value": val,
                "growth_pct": growth_pct
            })
            prev_val = val

    out_rows.sort(key=lambda r: (r["indicator"], r["country"], r["year"]))
    
    # Save CSV
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["country", "year", "indicator", "value", "growth_pct"])
        writer.writeheader()
        writer.writerows(out_rows)
    print(f"Guardado: {OUT_CSV}")
    
    # Save JSON for dashboard
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out_rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Guardado: {OUT_JSON}")

if __name__ == "__main__":
    main()
