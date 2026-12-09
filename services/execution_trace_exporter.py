from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

DEFAULT_TRACE_OUTPUT_PATH = Path("output/ava_execution_trace.json")

_RUN_ID_PATTERNS = (
    re.compile(r"\brunId=([A-Za-z0-9_-]+)\b"),
    re.compile(r"\brun_id=['\"]?([A-Za-z0-9_-]+)['\"]?"),
)
_TEMPLATE_ID_PATTERNS = (
    re.compile(r"\btemplateId=([A-Za-z0-9-]+)\b"),
    re.compile(r"Template ID:\s*`?([A-Za-z0-9-]+)`?", re.IGNORECASE),
)
_TOOL_CALLED_RE = re.compile(r"\b([a-z][a-z0-9_]+)\s+called:\s*(.*)$")
_TOOL_SUCCEEDED_RE = re.compile(
    r"\b([a-z][a-z0-9_]+)\s+succeeded in\s+(\d+)\s*ms:\s*(.*)$"
)
_STATE_VERSION_RE = re.compile(r"\bstateVersion=(\d+)\b")
_PHASE_RE = re.compile(r"\bphase=([A-Z_]+)\b")


def _buscar_primer_match(texto: str, patrones: tuple[re.Pattern[str], ...]) -> str | None:
    for patron in patrones:
        match = patron.search(texto)
        if match:
            return match.group(1)
    return None


def _parsear_tools_desde_log(log_contenido: str) -> list[dict[str, Any]]:
    tools_por_nombre: dict[str, dict[str, Any]] = {}

    for linea in log_contenido.splitlines():
        match_called = _TOOL_CALLED_RE.search(linea)
        if match_called:
            nombre, detalle = match_called.group(1), match_called.group(2).strip()
            tools_por_nombre[nombre] = {
                "name": nombre,
                "source": "asset-template-mcp",
                "status": "called",
                "durationMs": None,
                "stateVersion": None,
                "inputSummary": detalle or None,
                "results": None,
            }
            continue

        match_ok = _TOOL_SUCCEEDED_RE.search(linea)
        if match_ok:
            nombre = match_ok.group(1)
            duracion_ms = int(match_ok.group(2))
            detalle_resultado = match_ok.group(3).strip()

            version_match = _STATE_VERSION_RE.search(detalle_resultado)
            phase_match = _PHASE_RE.search(detalle_resultado)

            entrada = tools_por_nombre.setdefault(
                nombre,
                {
                    "name": nombre,
                    "source": "asset-template-mcp",
                    "status": "succeeded",
                    "durationMs": None,
                    "stateVersion": None,
                    "inputSummary": None,
                    "results": None,
                },
            )
            entrada["status"] = "succeeded"
            entrada["durationMs"] = duracion_ms
            if version_match:
                entrada["stateVersion"] = int(version_match.group(1))
            entrada["results"] = {
                "phase": phase_match.group(1) if phase_match else None,
                "raw": detalle_resultado,
            }

    return list(tools_por_nombre.values())


def construir_traza_ejecucion(
    log_contenido: str,
    respuesta_ava: str = "",
    session_id: str | None = None,
    run_id: str | None = None,
    template_id: str | None = None,
    agents: list[dict[str, Any]] | None = None,
    skills: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Construye el diccionario estructurado con templateId, runId, agents, skills y tools."""
    texto_combinado = f"{respuesta_ava}\n{log_contenido}"

    run_id_resuelto = run_id or _buscar_primer_match(texto_combinado, _RUN_ID_PATTERNS)
    template_id_resuelto = template_id or _buscar_primer_match(
        texto_combinado, _TEMPLATE_ID_PATTERNS
    )

    return {
        "templateId": template_id_resuelto,
        "runId": run_id_resuelto,
        "sessionId": session_id,
        "agents": agents if agents is not None else [],
        "skills": skills if skills is not None else [],
        "tools": _parsear_tools_desde_log(log_contenido),
    }


def guardar_traza_json(
    traza: dict[str, Any],
    output_path: Path | str = DEFAULT_TRACE_OUTPUT_PATH,
) -> Path:
    """Guarda la traza de AVA en su propio archivo JSON sin modificar resultados de test."""
    destino = Path(output_path)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        json.dumps(traza, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return destino