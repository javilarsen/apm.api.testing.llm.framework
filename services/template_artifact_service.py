import json
from pathlib import Path
from models.request_models import AssetTemplateRequest

INCLUSION_TEMPLATES = {
    "sections": "It must contain the following sections: {}.",
    "kpi_names": "The KPIs that I need are: {}.",
    "sensor_names": "The sensors that I need are: {}.",
    "failure_modes": "The failure modes that I need are: {}.",
    "display_graphs_caracteristics": "The display graphs characteristics that I need are: {}.",
    "offline_condition_details": "The offline condition details that I need are: {}.",
}

EXCLUSION_TEMPLATES = {
    "sections": "It must NOT contain the following sections: {}.",
    "kpi_names": "Please exclude the following KPIs: {}.",
    "sensor_names": "Please exclude the following sensors: {}.",
    "failure_modes": "Please exclude the following failure modes: {}.",
    "display_graphs_caracteristics": "Please exclude the following display graphs characteristics: {}.",
}


def build_asset_template_request(config: dict | None = None) -> tuple[AssetTemplateRequest, dict]:
    config = config or {}
    equipment_name = config.get("equipment_name", "Motor")
    inclusions = config.get("inclusions", {})
    exclusions = config.get("exclusions", {})

    def _build_phrases(data_dict: dict, templates: dict) -> str:
        phrases = []
        for key, template in templates.items():
            values = data_dict.get(key) or []
            if values:
                phrases.append(template.format(", ".join(values)))
        return " ".join(phrases)

    phase_text = f"Please, generate an asset template for the next equipment: {equipment_name}."
    inc_text = _build_phrases(inclusions, INCLUSION_TEMPLATES)
    exc_text = _build_phrases(exclusions, EXCLUSION_TEMPLATES)

    if inc_text:
        phase_text += f" {inc_text}"
    if exc_text:
        phase_text += f" {exc_text}"

    request_data = AssetTemplateRequest(
        equipment_name=equipment_name,
        phase_text=phase_text,
    )

    metadata = {
        "equipment_name": equipment_name,
        "phase_text": phase_text,
        "inclusions": inclusions,
        "exclusions": exclusions,
    }
    return request_data, metadata


def save_template_bundle(output_path: Path, metadata: dict, raw_result: dict) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "request_metadata": metadata,
        "raw_result": raw_result,
    }
    output_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return output_path


def load_template_bundle(file_path: Path) -> dict:
    return json.loads(file_path.read_text(encoding="utf-8"))