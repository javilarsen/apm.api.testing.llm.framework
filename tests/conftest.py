import csv
import json
import os
from pathlib import Path
import pytest

# Carpeta raíz donde se guardan las subcarpetas con archivos .mtf
DEFAULT_MTF_OUTPUT_DIR = Path(
    r"C:\Users\E2827625\git\APM.DataScience.InnovationProjects\Sabbir\AVA\mcp-servers\asset-template-mcp\Output"
)
MTF_OUTPUT_DIR = Path(os.getenv("MTF_OUTPUT_DIR") or DEFAULT_MTF_OUTPUT_DIR)


def obtener_ultimo_mtf(carpeta: Path) -> Path:
    """Busca recursivamente todos los *.mtf y devuelve el más reciente por última escritura."""
    if not carpeta.exists() or not carpeta.is_dir():
        raise FileNotFoundError(f"La carpeta no existe: {carpeta}")

    archivos_mtf = [archivo for archivo in carpeta.rglob("*.mtf") if archivo.is_file()]
    if not archivos_mtf:
        raise FileNotFoundError(f"No se encontraron archivos .mtf en: {carpeta}")

    return max(archivos_mtf, key=lambda archivo: archivo.stat().st_mtime)


def leer_mft_como_json(ruta_mft: Path) -> dict:
    """Lee el archivo .mtf y lo convierte a diccionario de Python."""
    contenido = ruta_mft.read_text(encoding="utf-8").strip()
    try:
        return json.loads(contenido)
    except json.JSONDecodeError:
        inicio = contenido.find("{")
        fin = contenido.rfind("}")
        if inicio != -1 and fin != -1 and fin > inicio:
            return json.loads(contenido[inicio : fin + 1])
        raise ValueError(f"El archivo {ruta_mft.name} no contiene un JSON válido.")


@pytest.fixture(scope="session")
def global_template_config():
    config = {
        "equipment_name": "Motor",
        "inclusions": {
            "sections": ["kpi", "sensors", "Display Graphs", "failureModes", "offlineCondition"],
            "kpi_names": ["BearingTempMargin"],
            "sensor_names": ["Bearing Temperature", "Bearing Vibration"],
            "failure_modes": ["Bearing Overheating", "Excessive Bearing Vibration"],
            "display_graphs_caracteristics": [],
            "offline_condition_details": [],
        },
        "exclusions": {
            "kpi_names": ["BearingTempUtilization"],
            "sensor_names": ["Flow"],
            "failure_modes": ["Insufficient Pump Discharge Pressure"],
        },
    }

    for key in ("kpi_names", "sensor_names", "failure_modes", "sections"):
        inc = set(config["inclusions"].get(key, []))
        exc = set(config["exclusions"].get(key, []))
        overlap = inc & exc
        assert not overlap, f"Conflicto en '{key}': aparecen en inclusiones y exclusiones: {overlap}"

    return config


@pytest.fixture(scope="session")
def shared_asset_template(global_template_config):
    ultimo_mft = obtener_ultimo_mtf(MTF_OUTPUT_DIR)
    datos = leer_mft_como_json(ultimo_mft)

    if isinstance(datos, dict) and "raw_result" in datos:
        raw_result = datos["raw_result"]
        if isinstance(raw_result, str):
            raw_result = json.loads(raw_result)
        request_metadata = datos.get("request_metadata") or {
            "inclusions": global_template_config["inclusions"],
            "exclusions": global_template_config["exclusions"],
        }
    else:
        raw_result = datos
        request_metadata = {
            "inclusions": global_template_config["inclusions"],
            "exclusions": global_template_config["exclusions"],
        }

    return {
        "source_file": str(ultimo_mft),
        "request_metadata": request_metadata,
        "raw_result": raw_result,
    }


# Structure in memory to store test results
test_results = {}


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    nodeid = report.nodeid

    if nodeid not in test_results:
        test_results[nodeid] = {
            "test_name": item.name,
            "status": "PASSED",
            "failure_reason": "",
            "duration_seconds": 0.0,
        }

    # Accumulate the execution time (setup + call + teardown) for the test.
    test_results[nodeid]["duration_seconds"] += report.duration

    # If there is an error or failure in any phase
    if report.failed:
        test_results[nodeid]["status"] = "FAILED"

        # Extract the error/traceback text from pytest
        longrepr = getattr(
            report, "longreprtext", str(report.longrepr) if report.longrepr else "Error desconocido"
        )

        # Clean and compact line breaks so that the CSV does not break into multiple rows
        clean_reason = " | ".join([line.strip() for line in longrepr.splitlines() if line.strip()])
        test_results[nodeid]["failure_reason"] = clean_reason

    elif report.skipped and test_results[nodeid]["status"] != "FAILED":
        test_results[nodeid]["status"] = "SKIPPED"


def pytest_sessionfinish(session, exitstatus):
    """
    Generate CSV and JSON files with the new columns at the end of the session.
    """
    results_list = list(test_results.values())

    json_filepath = os.path.join(session.config.rootdir, "test_document.json")
    csv_filepath = os.path.join(session.config.rootdir, "test_document.csv")

    # Organized columns including the failure reason
    fieldnames = ["test_name", "status", "failure_reason", "duration_seconds"]

    # 1. Save JSON
    try:
        with open(json_filepath, "w", encoding="utf-8") as f:
            json.dump(results_list, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"[ERROR] Could not generate JSON: {e}")

    # 2. Save CSV
    try:
        with open(csv_filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results_list)

        print(f"\n\n[REPORT UPDATED SUCCESSFULLY]\n - CSV: {csv_filepath}\n - JSON: {json_filepath}\n")
    except Exception as e:
        print(f"[ERROR] Could not generate CSV: {e}")