from __future__ import annotations

import time
from pathlib import Path

from config.settings import settings

DEFAULT_MTF_OUTPUT_DIR = Path(
    r"C:\Users\E2827625\Innovation_project\APM.DataScience.InnovationProjects\Sabbir\AVA\mcp-servers\asset-template-output\output"
)


def _resolver_carpeta_salida(output_dir: Path | str | None) -> Path:
    if output_dir is not None:
        return Path(output_dir)

    config_dir = getattr(settings, "MCP_OUTPUT_ROOT", None)
    if config_dir:
        return Path(config_dir)

    return DEFAULT_MTF_OUTPUT_DIR


def _archivo_esta_listo(archivo: Path, espera_estabilidad_s: float = 0.5) -> bool:
    if not archivo.is_file():
        return False

    tamano_inicial = archivo.stat().st_size
    if tamano_inicial <= 0:
        return False

    time.sleep(espera_estabilidad_s)
    return archivo.is_file() and archivo.stat().st_size == tamano_inicial


def obtener_ultimo_mtf(
    output_dir: Path | str | None = None,
    started_at: float | None = None,
    timeout_s: float = 180.0,
    poll_interval_s: float = 2.0,
) -> Path:
    """Busca y devuelve el archivo .mtf más reciente en la carpeta de salida."""
    carpeta = _resolver_carpeta_salida(output_dir)
    if not carpeta.exists():
        raise FileNotFoundError(f"No existe la carpeta de salida de .mtf: {carpeta}")

    limite = time.monotonic() + timeout_s
    min_mtime = (started_at - 1.0) if started_at is not None else None

    while True:
        candidatos = [
            ruta
            for ruta in carpeta.rglob("*.mtf")
            if ruta.is_file()
            and (min_mtime is None or ruta.stat().st_mtime >= min_mtime)
        ]

        if candidatos:
            ultimo = max(candidatos, key=lambda ruta: ruta.stat().st_mtime)
            if _archivo_esta_listo(ultimo):
                return ultimo

        if time.monotonic() >= limite:
            raise TimeoutError(
                f"No apareció un archivo .mtf nuevo en '{carpeta}' en {timeout_s}s."
            )

        time.sleep(poll_interval_s)