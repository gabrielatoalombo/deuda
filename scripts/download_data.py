"""Descarga reproducible de datos originales aprobados.

No transforma series ni sobrescribe descargas previas. Cada ejecución crea un
directorio fechado en ``data/raw/`` y un manifiesto de trazabilidad.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import requests
import yaml


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "project_config.yaml"
SOURCES_PATH = ROOT / "config" / "sources.yaml"
RAW_ROOT = ROOT / "data" / "raw"
TIMEOUT_SECONDS = 60

def read_yaml(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def get_approved_sources() -> dict[str, dict[str, Any]]:
    sources = read_yaml(SOURCES_PATH).get("sources", [])
    approved = {source["id"]: source for source in sources if source.get("status") == "APROBADA"}
    required = {"imf_weo_apr_2026", "bcrp_embig_selected_countries"}
    missing = required.difference(approved)
    if missing:
        raise SystemExit(f"Fuentes aprobadas faltantes: {', '.join(sorted(missing))}")
    return approved


def fetch_content(
    url: str, params: dict[str, str] | None = None, expect_json: bool = True
) -> tuple[bytes, str]:
    response = requests.get(
        url,
        params=params,
        timeout=TIMEOUT_SECONDS,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/131.0 Safari/537.36"
            ),
            "Referer": "https://data.imf.org/en/datasets/IMF.RES:WEO?indicator_id=NGDP_FY",
        },
    )
    response.raise_for_status()
    if expect_json:
        # Verifica que la respuesta pueda conservarse como JSON antes de escribirla.
        json.loads(response.content.decode("utf-8"))
    return response.content, response.url


def save_raw_file(directory: Path, filename: str, content: bytes) -> dict[str, Any]:
    target = directory / filename
    target.write_bytes(content)
    return {
        "file": str(target.relative_to(ROOT)).replace("\\", "/"),
        "sha256": hashlib.sha256(content).hexdigest(),
        "bytes": len(content),
    }


def build_requests(sources: dict[str, dict[str, Any]], skip_imf: bool) -> list[dict[str, str | bool]]:
    requests_to_run: list[dict[str, str | bool]] = []
    if not skip_imf:
        requests_to_run.append(
            {
                "source_id": sources["imf_weo_apr_2026"]["id"],
                "filename": "WEOApr2026all.xlsx",
                "url": "https://data.imf.org/-/media/iData/External-Storage/Documents/2F78EE59F79143A7921E5E203D3AAA80/en/WEOApr2026all.xlsx",
                "params": "",
                "expect_json": False,
            }
        )

    # La descarga conserva la serie mensual original. La agregación anual aprobada
    # se aplicará solo más adelante, en data/processed/.
    for variable in sources["bcrp_embig_selected_countries"]["variables"]:
        code = variable["code"]
        requests_to_run.append(
            {
                "source_id": sources["bcrp_embig_selected_countries"]["id"],
                "filename": f"{code}_embig_mensual_2015_2025.json",
                "url": f"https://estadisticas.bcrp.gob.pe/estadisticas/series/api/{code}/json/2015-01/2025-12",
                "params": "",
                "expect_json": True,
            }
        )
    return requests_to_run


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Consulta y valida las respuestas, sin escribir archivos.")
    parser.add_argument(
        "--skip-imf",
        action="store_true",
        help="Omite el WEO cuando su archivo original ya fue colocado y documentado manualmente en data/raw/.",
    )
    args = parser.parse_args()

    project = read_yaml(CONFIG_PATH)
    sources = get_approved_sources()
    jobs = build_requests(sources, args.skip_imf)
    retrieved_at = datetime.now(UTC).replace(microsecond=0)

    downloaded: list[dict[str, Any]] = []
    failures: list[str] = []
    for job in jobs:
        params = {"periods": job["params"]} if job["params"] else None
        try:
            content, resolved_url = fetch_content(
                str(job["url"]), params=params, expect_json=bool(job.get("expect_json", True))
            )
        except requests.RequestException as error:
            failures.append(f"{job['source_id']} — {job['filename']}: {error}")
            print(f"Error de descarga: {failures[-1]}")
            continue
        downloaded.append({**job, "content": content, "resolved_url": resolved_url})
        print(f"Validada respuesta: {job['source_id']} — {job['filename']}")

    if failures:
        raise SystemExit(
            "No se escribieron archivos porque una o más descargas fallaron:\n- " + "\n- ".join(failures)
        )

    if args.dry_run:
        print(f"Simulación satisfactoria: {len(downloaded)} respuestas verificadas; no se escribieron archivos.")
        return

    run_dir = RAW_ROOT / retrieved_at.strftime("%Y-%m-%dT%H%M%SZ")
    run_dir.mkdir(parents=True, exist_ok=False)
    manifest: dict[str, Any] = {
        "retrieved_at_utc": retrieved_at.isoformat(),
        "project_period": project["project"]["period"],
        "files": [],
    }
    for item in downloaded:
        source_dir = run_dir / item["source_id"]
        source_dir.mkdir(parents=True, exist_ok=True)
        record = save_raw_file(source_dir, item["filename"], item["content"])
        record.update({"source_id": item["source_id"], "url": item["resolved_url"]})
        manifest["files"].append(record)

    (run_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Descarga completada: {len(manifest['files'])} archivos en {run_dir.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
