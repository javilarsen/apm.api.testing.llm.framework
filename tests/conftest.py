import pytest
import json
import csv
import os
from pathlib import Path
from services.asset_template_client import AssetTemplateClient
from services.template_artifact_service import (
    build_asset_template_request,
    save_template_bundle,
    load_template_bundle,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SHARED_TEMPLATE_JSON_PATH = PROJECT_ROOT / "output" / "shared_asset_template.json"

def _parse_raw_result(raw_result):
    return json.loads(raw_result) if isinstance(raw_result, str) else raw_result

@pytest.fixture(scope="session")
def asset_client() -> AssetTemplateClient:
    client = AssetTemplateClient()
    try:
        client.check_health()
    except Exception as e:
        raise pytest.UsageError(f"API not available: {e}")
    return client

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
def shared_asset_template(asset_client, global_template_config):
    request_data, metadata = build_asset_template_request(global_template_config)
    raw_result = _parse_raw_result(asset_client.generate_asset_template(request_data))

    save_template_bundle(SHARED_TEMPLATE_JSON_PATH, metadata, raw_result)
    return load_template_bundle(SHARED_TEMPLATE_JSON_PATH)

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
            "duration_seconds": 0.0
        }

    # Accumulate the execution time (setup + call + teardown) for the test.
    test_results[nodeid]["duration_seconds"] += report.duration

    # If there is an error or failure in any phase
    if report.failed:
        test_results[nodeid]["status"] = "FAILED"
        
        # Extract the error/traceback text from pytest
        longrepr = getattr(report, "longreprtext", str(report.longrepr) if report.longrepr else "Error desconocido")
        
        # Clean and compact line breaks so that the CSV does not break into multiple rows
        clean_reason = " | ".join([line.strip() for line in longrepr.splitlines() if line.strip()])
        test_results[nodeid]["failure_reason"] = clean_reason
        
    elif report.skipped and test_results[nodeid]["status"] != "FAILED":
        test_results[nodeid]["status"] = "SKIPPED"


def pytest_sessionfinish(session, exitstatus):
    """
    Generate CSV and JSON files with the new columns at the end of the session.
    """

    if SHARED_TEMPLATE_JSON_PATH.exists():
        print(f"\n[Shared Asset Template] Saved at: {SHARED_TEMPLATE_JSON_PATH.resolve()}")
    results_list = list(test_results.values())

    json_filepath = os.path.join(session.config.rootdir, "test_document.json")
    csv_filepath = os.path.join(session.config.rootdir, "test_document.csv")

    # Organized columns including the failure reason
    fieldnames = [ "test_name", "status", "failure_reason", "duration_seconds"]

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