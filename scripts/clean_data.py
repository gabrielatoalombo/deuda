"""Procesa datos originales de WEO y BCRP EMBIG hacia data/processed/ usando la biblioteca estándar de Python."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"

COUNTRIES = {"ECU": "Ecuador", "COL": "Colombia", "PER": "Perú", "CHL": "Chile"}
WEO_SERIES = {
    "GGXWDG_NGDP": "Deuda pública bruta (% del PIB)",
    "GGXCNL_NGDP": "Balance fiscal (% del PIB)",
    "NGDP_RPCH": "Crecimiento real del PIB (%)",
    "PCPIPCH": "Inflación promedio del IPC (%)",
}
EMBIG_SERIES = {
    "PN01134XM": "Ecuador",
    "PN01133XM": "Colombia",
    "PN01129XM": "Perú",
    "PN01132XM": "Chile",
}

def load_weo() -> list[dict[str, str | float | int]]:
    weo_files = sorted(RAW.glob("*IMF.RES_WEO*.csv"))
    if len(weo_files) != 1:
        raise SystemExit(f"Falta archivo WEO original único en {RAW}")
    
    records = []
    with weo_files[0].open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            code = row["SERIES_CODE"]
            parts = code.split(".")
            if len(parts) >= 2 and parts[0] in COUNTRIES and parts[1] in WEO_SERIES:
                country_name = COUNTRIES[parts[0]]
                indicator_name = WEO_SERIES[parts[1]]
                for year in range(2015, 2026):
                    val_str = row.get(str(year), "").strip()
                    if val_str:
                        records.append({
                            "country": country_name,
                            "year": int(year),
                            "indicator": indicator_name,
                            "value": float(val_str)
                        })
    return records

def load_embig() -> list[dict[str, str | float | int]]:
    dirs = sorted(RAW.glob("20*T*Z/bcrp_embig_selected_countries"))
    if not dirs:
        raise SystemExit(f"No se encontró directorio EMBIG BCRP en {RAW}")
    latest_dir = dirs[-1]
    
    # country -> year -> list of values
    grouped: dict[str, dict[int, list[float]]] = {}
    for series_code, country_name in EMBIG_SERIES.items():
        files = list(latest_dir.glob(f"{series_code}_*.json"))
        if len(files) != 1:
            raise SystemExit(f"Archivo de serie EMBIG ausente para {country_name} ({series_code})")
        
        payload = json.loads(files[0].read_text(encoding="utf-8"))
        if country_name not in grouped:
            grouped[country_name] = {}
            
        for period in payload.get("periods", []):
            name = period.get("name", "")
            vals = period.get("values", [])
            if name and vals and vals[0]:
                year = int(name.split(".")[-1])
                val = float(vals[0])
                grouped[country_name].setdefault(year, []).append(val)
    
    records = []
    for country_name, years_dict in grouped.items():
        for year, vals in sorted(years_dict.items()):
            if vals:
                records.append({
                    "country": country_name,
                    "year": year,
                    "indicator": "Riesgo país (EMBIG, puntos básicos)",
                    "value": round(mean(vals), 2)
                })
    return records

def main():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    
    weo_records = load_weo()
    embig_records = load_embig()
    
    all_records = weo_records + embig_records
    
    # Sort indicators
    all_records.sort(key=lambda r: (r["indicator"], r["country"], r["year"]))
    
    # Save indicators.csv
    indicators_csv = PROCESSED / "indicators.csv"
    with indicators_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["country", "year", "indicator", "value"])
        writer.writeheader()
        writer.writerows(all_records)
    print(f"Guardado: {indicators_csv} ({len(all_records)} filas)")
    
    # Build panel_data (wide format)
    # Key: (country, year) -> dict of indicators
    panel: dict[tuple[str, int], dict[str, str | float]] = {}
    for r in all_records:
        key = (r["country"], r["year"])
        if key not in panel:
            panel[key] = {"country": r["country"], "year": r["year"]}
        panel[key][r["indicator"]] = r["value"]
        
    panel_field_map = {
        "Deuda pública bruta (% del PIB)": "deuda_pib",
        "Riesgo país (EMBIG, puntos básicos)": "riesgo_pais",
        "Balance fiscal (% del PIB)": "balance_fiscal_pib",
        "Crecimiento real del PIB (%)": "crecimiento_pib",
        "Inflación promedio del IPC (%)": "inflacion",
    }
    
    panel_rows = []
    for (country, year), data in sorted(panel.items()):
        row = {"country": country, "year": year}
        for ind_orig, col_name in panel_field_map.items():
            row[col_name] = data.get(ind_orig, "")
        panel_rows.append(row)
        
    panel_csv = PROCESSED / "panel_data.csv"
    panel_fields = ["country", "year", "deuda_pib", "riesgo_pais", "balance_fiscal_pib", "crecimiento_pib", "inflacion"]
    with panel_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=panel_fields)
        writer.writeheader()
        writer.writerows(panel_rows)
    print(f"Guardado: {panel_csv} ({len(panel_rows)} filas)")
    
    # Build model_data.csv for econometric estimation (y = riesgo_pais, x = deuda_pib)
    model_rows = []
    for r in panel_rows:
        if r["riesgo_pais"] != "" and r["deuda_pib"] != "":
            model_rows.append({
                "country": r["country"],
                "year": r["year"],
                "y": r["riesgo_pais"],
                "x": r["deuda_pib"],
                "balance_fiscal": r["balance_fiscal_pib"],
                "crecimiento": r["crecimiento_pib"],
                "inflacion": r["inflacion"]
            })
            
    model_csv = PROCESSED / "model_data.csv"
    model_fields = ["country", "year", "y", "x", "balance_fiscal", "crecimiento", "inflacion"]
    with model_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=model_fields)
        writer.writeheader()
        writer.writerows(model_rows)
    print(f"Guardado: {model_csv} ({len(model_rows)} filas)")

if __name__ == "__main__":
    main()
