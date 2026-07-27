"""Valida los datos originales antes de cualquier transformación."""

from __future__ import annotations

import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
REPORT = ROOT / "outputs" / "reports" / "data_quality.md"
COUNTRIES = {"ECU": "Ecuador", "COL": "Colombia", "PER": "Perú", "CHL": "Chile"}
SERIES = {
    "GGXWDG_NGDP": "deuda pública bruta (% del PIB)",
    "GGXCNL_NGDP": "balance fiscal (% del PIB)",
    "NGDP_RPCH": "crecimiento real del PIB (%)",
    "PCPIPCH": "inflación promedio del IPC (%)",
}


def validate_weo() -> tuple[list[str], list[str]]:
    files = sorted(RAW.glob("*IMF.RES_WEO*.csv"))
    if len(files) != 1:
        return [], [f"CRÍTICA: se esperaba un único CSV WEO original; encontrados: {len(files)}."]

    found: dict[str, dict[str, str]] = {}
    with files[0].open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            code = row["SERIES_CODE"]
            if code.split(".")[0] in COUNTRIES and code.split(".")[1] in SERIES:
                found[code] = row

    checks: list[str] = []
    issues: list[str] = []
    for country_code, country in COUNTRIES.items():
        for series_code, label in SERIES.items():
            code = f"{country_code}.{series_code}.A"
            row = found.get(code)
            if not row:
                issues.append(f"CRÍTICA: falta {label} para {country} ({code}).")
                continue
            missing = [year for year in range(2015, 2026) if not row.get(str(year), "").strip()]
            if missing:
                issues.append(f"CRÍTICA: {label} para {country} tiene faltantes: {missing}.")
            else:
                checks.append(f"WEO: {country} — {label}, cobertura completa 2015–2025.")
    return checks, issues


def validate_embig() -> tuple[list[str], list[str]]:
    dirs = sorted(RAW.glob("20*T*Z/bcrp_embig_selected_countries"))
    if not dirs:
        return [], ["CRÍTICA: no se encontró el directorio de series EMBIG del BCRP."]
    latest = dirs[-1]
    mapping = {"PN01134XM": "Ecuador", "PN01133XM": "Colombia", "PN01129XM": "Perú", "PN01132XM": "Chile"}
    checks: list[str] = []
    issues: list[str] = []
    for code, country in mapping.items():
        files = list(latest.glob(f"{code}_*.json"))
        if len(files) != 1:
            issues.append(f"CRÍTICA: archivo EMBIG ausente o ambiguo para {country} ({code}).")
            continue
        payload = json.loads(files[0].read_text(encoding="utf-8"))
        periods = payload.get("periods", [])
        blanks = sum(not item.get("values") or not item["values"][0] for item in periods)
        names = [item.get("name", "") for item in periods]
        expected = 108 if country == "Chile" else 132
        if len(periods) != expected or blanks:
            issues.append(
                f"CRÍTICA: EMBIG de {country} tiene {len(periods)} meses y {blanks} valores vacíos; se esperaban {expected} meses."
            )
        else:
            start, end = names[0], names[-1]
            checks.append(f"EMBIG: {country} — {len(periods)} meses sin valores vacíos ({start} a {end}).")
    issues.append(
        "ALERTA: Chile no tiene EMBIG para 2015–2016 en esta fuente; el análisis comparable de riesgo país queda limitado a 2017–2025 conforme al alcance aprobado."
    )
    return checks, issues


def main() -> None:
    checks, issues = validate_weo()
    embig_checks, embig_issues = validate_embig()
    checks.extend(embig_checks)
    issues.extend(embig_issues)
    critical = [item for item in issues if item.startswith("CRÍTICA")]

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    content = ["# Calidad de datos originales", "", "## Pruebas superadas", ""]
    content.extend(f"- {item}" for item in checks)
    content.extend(["", "## Alertas y acciones", ""])
    content.extend(f"- {item}" for item in issues)
    content.extend(["", "## Resultado", ""])
    content.append(
        "- **No apto para procesamiento**: existen incidencias críticas." if critical
        else "- **Apto para procesamiento, sujeto a aprobación humana**: no se detectaron incidencias críticas."
    )
    REPORT.write_text("\n".join(content) + "\n", encoding="utf-8")
    if critical:
        raise SystemExit(f"Validación con incidencias críticas. Revise {REPORT}")
    print(f"Validación de datos originales superada: {REPORT}")


if __name__ == "__main__":
    main()
