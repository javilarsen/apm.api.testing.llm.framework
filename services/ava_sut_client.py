from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any

import httpx

from config.settings import settings


def enviar_mensaje_ava(
    mensaje: str,
    session_id: str | None = None,
    timeout_s: float = 180.0,
    max_reintentos_409: int = 3,
    espera_409_s: float = 3.0,
) -> dict[str, Any]:
    """Envía un mensaje al backend de AVA y junta lo que responde."""
    sid = session_id or uuid.uuid4().hex
    payload = {"message": mensaje, "sessionId": sid}
    respuesta: list[str] = []

    with httpx.Client(base_url=settings.AVA_BACKEND_URL, timeout=httpx.Timeout(timeout_s)) as client:
        for intento in range(max_reintentos_409 + 1):
            with client.stream(
                "POST",
                "/qa/sut/chat",
                json=payload,
                headers={"Accept": "text/event-stream"},
            ) as resp:
                if resp.status_code == 409:
                    detalle = resp.read().decode("utf-8", errors="replace").strip()
                    if intento < max_reintentos_409:
                        time.sleep(espera_409_s)
                        continue
                    raise RuntimeError(
                        f"409 Conflict en /qa/sut/chat (sessionId={sid}): {detalle or 'Conflicto en backend'}"
                    )

                resp.raise_for_status()
                for line in resp.iter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    raw = line[5:].strip()
                    if not raw or raw == "[DONE]":
                        continue
                    try:
                        evt = json.loads(raw)
                    except json.JSONDecodeError:
                        continue

                    tipo = evt.get("type")
                    if tipo == "text_chunk":
                        respuesta.append(evt.get("content", ""))
                    elif tipo == "workflow_message":
                        respuesta.append(evt.get("message", ""))
                    elif tipo == "done":
                        break
                break

    return {
        "session_id": sid,
        "respuesta": "".join(respuesta),
    }


def esperar_mtf_nuevo(started_at: float, timeout_s: float = 180.0) -> Path:
    """Espera hasta que aparezca un archivo .mtf nuevo en la carpeta de salida."""
    carpeta = Path(settings.MCP_OUTPUT_ROOT)
    limite = time.monotonic() + timeout_s

    while time.monotonic() < limite:
        archivos = [
            p for p in carpeta.rglob("*.mtf")
            if p.is_file() and p.stat().st_mtime >= started_at - 1.0
        ]
        if archivos:
            ultimo = max(archivos, key=lambda p: p.stat().st_mtime)
            t1 = ultimo.stat().st_size
            time.sleep(0.5)
            t2 = ultimo.stat().st_size
            if t1 > 0 and t1 == t2:
                return ultimo
        time.sleep(2.0)

    raise TimeoutError(f"No apareció ningún .mtf nuevo en {carpeta} en {timeout_s}s.")


def obtener_log_reciente(
    started_at: float | None = None,
    max_lineas: int | None = None,
    run_id: str | None = None,
) -> tuple[Path, str]:
    """Devuelve (ruta_log, contenido) del log de asset-template-mcp más reciente."""
    carpeta = Path(settings.MCP_LOGS_ROOT)
    if not carpeta.exists():
        raise FileNotFoundError(f"No existe la carpeta de logs: {carpeta}")

    archivos = [
        p for p in carpeta.iterdir()
        if p.is_file()
        and p.name.startswith("asset-template-mcp-")
        and (p.suffix == ".log" or p.suffix == "")
    ]
    if not archivos:
        raise FileNotFoundError(f"No se encontraron logs en {carpeta}")

    ultimo = max(archivos, key=lambda p: p.stat().st_mtime)

    if started_at is not None and ultimo.stat().st_mtime < started_at - 1.0:
        raise TimeoutError(
            f"El log más reciente ({ultimo.name}) no se actualizó después del inicio de la prueba."
        )

    lineas = ultimo.read_text(encoding="utf-8", errors="replace").splitlines()
    if run_id:
        lineas_filtradas = [ln for ln in lineas if run_id in ln]
        if lineas_filtradas:
            lineas = lineas_filtradas

    if max_lineas is not None and max_lineas > 0:
        lineas = lineas[-max_lineas:]

    return ultimo, "\n".join(lineas)