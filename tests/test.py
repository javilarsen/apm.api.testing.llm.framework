from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any

from services.ava_sut_client import enviar_mensaje_ava
from services.execution_trace_exporter import (
    construir_traza_ejecucion,
    guardar_traza_json,
)
from services.mcp_log_reader import DEFAULT_MCP_LOGS_DIR, obtener_ultimo_log
from services.mtf_artifact_finder import DEFAULT_MTF_OUTPUT_DIR, obtener_ultimo_mtf


def _extraer_run_id(texto: str) -> str | None:
    match = re.search(r"\brun_id=([A-Za-z0-9_-]+)\b", texto)
    if match:
        return match.group(1)
    match_alt = re.search(r"\bRun ID:\s*`?([A-Za-z0-9_-]+)`?", texto, re.IGNORECASE)
    return match_alt.group(1) if match_alt else None


def _es_pregunta_equipo(texto: str) -> bool:
    t = texto.lower()
    return (
        "what equipment should the template cover" in t
        or "equipment should the template cover" in t
    )


def responder_pregunta_equipo(
    respuesta_ava: dict[str, Any],
    equipo: str = "Centrifugal pump",
    max_reintentos: int = 2,
) -> dict[str, Any]:
    """Si AVA pregunta qué equipo cubrirá la plantilla, responde en la misma sesión."""
    actual = respuesta_ava
    for _ in range(max_reintentos):
        if not _es_pregunta_equipo(actual.get("respuesta", "")):
            return actual
        print(
            f"\nAVA preguntó por el equipo; respondiendo '{equipo}' "
            f"en session_id={actual['session_id']}..."
        )
        actual = enviar_mensaje_ava(
            equipo,
            session_id=actual["session_id"],
        )
        print("\nRespuesta tras indicar equipo:\n", actual["respuesta"])
    return actual


def _cargar_mtf_json(mtf_path: Path) -> dict[str, Any]:
    with mtf_path.open("r", encoding="utf-8") as archivo:
        contenido = json.load(archivo)
    if not isinstance(contenido, dict):
        raise ValueError(f"El archivo .mtf no contiene un objeto JSON válido: {mtf_path}")
    return contenido


def main() -> None:
    inicio = time.time()
    equipo = "Centrifugal pump"

    # 1. Envía el prompt inicial a AVA y responde si pregunta por el equipo
    res = enviar_mensaje_ava(f"Generate an asset template for a {equipo.lower()} please")
    print("Respuesta AVA:\n", res["respuesta"])
    res = responder_pregunta_equipo(res, equipo=equipo)

    run_id: str | None = None
    respuesta_final_ava = res["respuesta"]
    confirmado = False

    # 2. Si AVA pide confirmación, envía "Confirm generation" con el mismo session_id
    respuesta_lower = res["respuesta"].lower()
    if "confirm generation" in respuesta_lower or "confirm" in respuesta_lower:
        print(f"\nEnviando confirmación en session_id={res['session_id']}...")
        res_confirm = enviar_mensaje_ava(
            "Confirm generation",
            session_id=res["session_id"],
        )
        res_confirm = responder_pregunta_equipo(res_confirm, equipo=equipo)
        print("\nRespuesta tras confirmar:\n", res_confirm["respuesta"])
        respuesta_final_ava = res_confirm["respuesta"]
        run_id = _extraer_run_id(res_confirm["respuesta"])

        confirm_lower = res_confirm["respuesta"].lower()
        if "confirm generation" in confirm_lower or "confirm" in confirm_lower:
            print(
                f"\nEnviando segunda confirmación en session_id={res_confirm['session_id']}..."
            )
            res_confirm_2 = enviar_mensaje_ava(
                "Confirm generation",
                session_id=res_confirm["session_id"],
            )
            print("\nRespuesta tras segunda confirmación:\n", res_confirm_2["respuesta"])
            respuesta_final_ava = res_confirm_2["respuesta"]
            run_id = _extraer_run_id(res_confirm_2["respuesta"])

        confirmado = True
    else:
        print("\nNo se detectó solicitud de confirmación en la respuesta.")

    if not confirmado:
        log_path, contenido = obtener_ultimo_log(
            logs_dir=DEFAULT_MCP_LOGS_DIR,
            run_id=run_id,
            max_lineas=40,
        )
        print("\nÚltimo log:", log_path)
        print(contenido)
        return

    # 3. Busca el último archivo .mtf generado y valida su estructura básica
    print("\nBuscando el último archivo .mtf generado...")
    mtf_file = obtener_ultimo_mtf(
        output_dir=DEFAULT_MTF_OUTPUT_DIR,
        started_at=inicio,
        timeout_s=180,
    )
    print("\nArchivo .mtf encontrado:", mtf_file)

    data = _cargar_mtf_json(mtf_file)
    print("Claves principales del .mtf:", list(data.keys()))

    # 4. Consulta el último log de asset-template-mcp y exporta la traza en JSON
    print("\nConsultando último log de asset-template-mcp...")
    log_path, contenido = obtener_ultimo_log(
        logs_dir=DEFAULT_MCP_LOGS_DIR,
        run_id=run_id,
        max_lineas=80,
    )
    print("Último log:", log_path)
    print(contenido)

    traza = construir_traza_ejecucion(
        log_contenido=contenido,
        respuesta_ava=respuesta_final_ava,
        session_id=res["session_id"],
        run_id=run_id,
    )
    ruta_json = guardar_traza_json(traza)
    print("\nTraza JSON guardada en:", ruta_json)


if __name__ == "__main__":
    main()