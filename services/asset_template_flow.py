from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

from services.ava_sut_client import enviar_mensaje_ava, esperar_mtf_nuevo

DEFAULT_PROMPT = "Hi Ava, please generate an asset for a centrifugal pump"
CONFIRM_MESSAGE = "Confirm generation"
EQUIPMENT_QUESTION_MARKERS = (
    "what equipment should the template cover",
    "provide its name or a short description",
)


@dataclass
class AssetTemplateResult:
    session_id: str
    mtf_path: Path
    turnos: list[dict[str, str]] = field(default_factory=list)

    @property
    def respuesta_final(self) -> str:
        return self.turnos[-1]["respuesta"] if self.turnos else ""


def _necesita_especificar_equipo(respuesta: str) -> bool:
    texto = respuesta.lower()
    return any(marcador in texto for marcador in EQUIPMENT_QUESTION_MARKERS)


def solicitar_asset_template(
    equipo: str = "centrifugal pump",
    prompt_inicial: str | None = None,
    session_id: str | None = None,
    timeout_mtf_s: float = 180.0,
) -> AssetTemplateResult:
    """Ejecuta el flujo multi-turno para generar un .mtf en AVA y espera el archivo."""
    sid = session_id or uuid.uuid4().hex
    started_at = time.time()
    turnos: list[dict[str, str]] = []

    mensaje_1 = prompt_inicial or f"Hi Ava, please generate an asset for a {equipo}"
    res_1 = enviar_mensaje_ava(mensaje_1, session_id=sid)
    turnos.append({"enviado": mensaje_1, "respuesta": res_1["respuesta"]})

    res_2 = enviar_mensaje_ava(CONFIRM_MESSAGE, session_id=sid)
    turnos.append({"enviado": CONFIRM_MESSAGE, "respuesta": res_2["respuesta"]})

    if _necesita_especificar_equipo(res_2["respuesta"]):
        res_3 = enviar_mensaje_ava(equipo, session_id=sid)
        turnos.append({"enviado": equipo, "respuesta": res_3["respuesta"]})

    mtf_path = esperar_mtf_nuevo(started_at=started_at, timeout_s=timeout_mtf_s)
    return AssetTemplateResult(session_id=sid, mtf_path=mtf_path, turnos=turnos)