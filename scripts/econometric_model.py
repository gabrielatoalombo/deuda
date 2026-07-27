"""Realiza estimación econométrica exploratoria OLS de riesgo país vs. deuda pública usando biblioteca estándar."""

from __future__ import annotations

import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_DATA = ROOT / "data" / "processed" / "model_data.csv"
OUT_CSV = ROOT / "outputs" / "tables" / "model_results.csv"
OUT_TXT = ROOT / "outputs" / "reports" / "econometric_results.txt"

def main():
    if not MODEL_DATA.exists():
        raise SystemExit(f"Falta base de modelo: {MODEL_DATA}")
    
    rows = []
    with MODEL_DATA.open(encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            if r["y"] != "" and r["x"] != "":
                rows.append({
                    "country": r["country"],
                    "year": int(r["year"]),
                    "y": float(r["y"]),
                    "x": float(r["x"])
                })
                
    n = len(rows)
    if n < 3:
        raise SystemExit("Datos insuficientes para estimación econométrica.")
        
    x_vals = [r["x"] for r in rows]
    y_vals = [r["y"] for r in rows]
    
    x_bar = sum(x_vals) / n
    y_bar = sum(y_vals) / n
    
    ss_xx = sum((x - x_bar) ** 2 for x in x_vals)
    ss_xy = sum((x - x_bar) * (y - y_bar) for x, y in zip(x_vals, y_vals))
    ss_yy = sum((y - y_bar) ** 2 for y in y_vals)
    
    beta_1 = ss_xy / ss_xx
    beta_0 = y_bar - beta_1 * x_bar
    
    residuals = [y - (beta_0 + beta_1 * x) for x, y in zip(x_vals, y_vals)]
    ssr = sum(e ** 2 for e in residuals)
    r_squared = 1 - (ssr / ss_yy) if ss_yy != 0 else 0.0
    
    df_residual = n - 2
    mse = ssr / df_residual if df_residual > 0 else 0.0
    se_beta_1 = math.sqrt(mse / ss_xx) if ss_xx > 0 else 0.0
    se_beta_0 = math.sqrt(mse * (1 / n + (x_bar ** 2) / ss_xx)) if ss_xx > 0 else 0.0
    
    t_beta_1 = beta_1 / se_beta_1 if se_beta_1 > 0 else 0.0
    t_beta_0 = beta_0 / se_beta_0 if se_beta_0 > 0 else 0.0

    # Save CSV
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    csv_records = [
        {"parameter": "Intercepto (beta_0)", "coef": round(beta_0, 4), "std_err": round(se_beta_0, 4), "t_stat": round(t_beta_0, 4)},
        {"parameter": "Deuda pública (% PIB) (beta_1)", "coef": round(beta_1, 4), "std_err": round(se_beta_1, 4), "t_stat": round(t_beta_1, 4)},
    ]
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["parameter", "coef", "std_err", "t_stat"])
        writer.writeheader()
        writer.writerows(csv_records)
    print(f"Guardado: {OUT_CSV}")
    
    # Save Summary TXT
    OUT_TXT.parent.mkdir(parents=True, exist_ok=True)
    summary_text = (
        "==============================================================================\n"
        "             RESULTADOS DE REGRESIÓN EXPLORATORIA OLS (PANEL)                \n"
        "==============================================================================\n"
        f"Variable Dependiente (Y): Riesgo País (EMBIG, puntos básicos)\n"
        f"Variable Independiente (X): Deuda Pública Bruta (% del PIB)\n"
        f"Número de observaciones (N): {n}\n"
        f"R-cuadrado (R^2): {r_squared:.4f}\n"
        "------------------------------------------------------------------------------\n"
        f"Coeficiente beta_1 (Deuda PIB): {beta_1:.4f} (SE: {se_beta_1:.4f}, t: {t_beta_1:.4f})\n"
        f"Intercepto beta_0:             {beta_0:.4f} (SE: {se_beta_0:.4f}, t: {t_beta_0:.4f})\n"
        "------------------------------------------------------------------------------\n"
        "Nota: Estimación exploratoria descriptiva. No implica relación de causalidad.\n"
        "==============================================================================\n"
    )
    OUT_TXT.write_text(summary_text, encoding="utf-8")
    print(f"Guardado: {OUT_TXT}")

if __name__ == "__main__":
    main()
