from __future__ import annotations

import json
import time

from services.ava_sut_client import enviar_mensaje_ava, esperar_mtf_nuevo


def main() -> None:
    inicio = time.time()

    # 1. Envía el prompt inicial a AVA
    res = enviar_mensaje_ava("Generate an asset template for a centrifugal pump please")
    print("Respuesta AVA:\n", res["respuesta"])

    # 2. Si AVA pide confirmación, envía "Confirm generation" con el mismo session_id
    respuesta_lower = res["respuesta"].lower()
    if "confirm generation" in respuesta_lower or "confirm" in respuesta_lower:
        print(f"\nEnviando confirmación en session_id={res['session_id']}...")
        res_confirm = enviar_mensaje_ava(
            "Confirm generation",
            session_id=res["session_id"],
        )
        print("\nRespuesta tras confirmar:\n", res_confirm["respuesta"])
    else:
        print("\nNo se detectó solicitud de confirmación en la respuesta.")

    # 3. Espera y lee el archivo .mtf generado en la carpeta configurada
    print("\nEsperando archivo .mtf nuevo...")
    mtf_file = esperar_mtf_nuevo(started_at=inicio, timeout_s=180)
    print("\nArchivo .mtf generado:", mtf_file)

    with mtf_file.open("r", encoding="utf-8") as f:
        data = json.load(f)

    print("Claves principales del .mtf:", list(data.keys()))


if __name__ == "__main__":
    main()